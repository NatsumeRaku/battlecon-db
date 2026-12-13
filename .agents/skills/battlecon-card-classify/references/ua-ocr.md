# UA（Unique Ability）卡面批量识别参数

适用：把 tts 图包里每张 UA 卡（角色 XX01 号牌的**背面**）的文字，批量转成 `json-db/*/UA/unique_ability*.json` 的 `effects`。
不适用：招式/风格/终结技卡（有数值栏，走另一套）、卡名（艺术字，禁用 OCR）。

实测规模（2026-12-02，en 树）：95 张 UA 图 → 301 段效果；4 进程 40 s，0.42 s/卡。

## 一、跑起来的三道门槛

```bash
SP="D:/Arkham Horror PSD/BattleConDB/mt-venv/Lib/site-packages/nvidia"
export PATH="$SP/cudnn/bin:$SP/cublas/bin:$SP/cuda_nvrtc/bin:$PATH"
./mt-venv/Scripts/python.exe -S scripts/ua_ocr.py --ids 0101,0102
```

1. **必须 `-S`**：否则外部注入的 `sys.path` 会挡住标准库。
2. **PATH 必须含 nvidia 三个 bin**：`cudnn` / `cublas` / `cuda_nvrtc`，缺一个 CUDA EP 静默回退 CPU。
3. **必须确认 provider**：`ocr_gpu.active_providers()` 三个子模型都要出现 `CUDAExecutionProvider`。
   onnxruntime 1.32 传 `provider_options(device_id=...)` 会因插件 EP 报错，`scripts/ocr_gpu.py` 已把
   `OrtInferSession._get_ep_list` 改成只返回 provider 名。

只用 RapidOCR（PaddleOCR 本机 3.3.1 检测模型 PIR 缺陷，v4/v5/v6 全抛异常）。

## 二、模型与检测参数（`_work/rapid_gpu.yaml`）

| 段 | 参数 | 值 | 说明 |
|---|---|---|---|
| Global | text_score | 0.5 | 低于此丢行；UA 正文小字常掉到 0.6 左右，不要提到 0.7 |
| | min_height / width_height_ratio | 30 / 8 | 只影响整图检测 |
| | max_side_len | 2000 | 375×525 原图不缩放 |
| Det | limit_side_len / limit_type | 736 / min | |
| | thresh / box_thresh | 0.3 / 0.5 | |
| | unclip_ratio / use_dilation | 1.6 / true | 行距紧，1.6 恰好不并段 |
| | max_candidates / score_mode | 1000 / fast | |
| Cls | cls_image_shape / cls_thresh | [3,48,192] / 0.9 | UA 恒正向，cls 只做兜底 |
| Rec | rec_img_shape / rec_batch_num | [3,48,320] / 6 | |
| 三模型 | use_cuda | true | CPU 上 3~4 s/卡，不可接受 |

## 三、并行度（GPU 实测）

| 进程数 | GPU 利用率 | 显存 | 吞吐 |
|---|---|---|---|
| 1 | 10–25% | ~1.2 G | 0.8 s/卡 |
| 3 | 60–75% | ~1.8 G | 0.55 s/卡 |
| **4** | **88–94%** | **2.1 G** | **0.42 s/卡** |

瓶颈在**逐词 rec 调用**（每卡 40~60 次小图推理），不是整图检测，所以单进程喂不满 GPU。
`--shard k --n 4` 四进程并行是本机最优；5 进程起显存抖动、收益转负。

## 四、版面分区（按 `y_rel = y/h`，禁止绝对像素）

| 区 | 范围 | 处理 |
|---|---|---|
| 标题/美术字 | `< 0.13` | 取最小 y 行；同高差 `< 0.03` 且全大写的行并入标题 |
| 正文 | `0.10 ~ 0.82` 且 `score >= 0.55` | 主体 |
| 面板结束 | 相邻行距 `> max(0.075, 3×中位行距)` | 截断，之后是插画/页脚 |
| 描述段 | 首个时点行之前 | 入 `mechanic_summary`，逐字照录 |
| 垃圾行 | 全大写且长度 > 2（`WHEN`/`SETUP` 除外） | 丢 |

截断必须先做：面板下方的角色名美术字与页脚会被识别成 `VAANAH`、`WARRIOR` 之类噪声。

## 五、逐词切分与识别

整图检测返回的是**行框**，且 TTS 切图会造成行内词序错乱。管线固定为：

```
整图检测（行框）→ 行聚类（y 中心 ± max(6px, 0.45×行高中位数)，行内按 x 排序）
→ 墨迹投影切词 → 单词 rec 重识别 → 词色
```

| 参数 | 值 | 说明 |
|---|---|---|
| 词间距 `gap_px` | `max(3, 0.011 × 卡宽)` | 375 宽约 4 px；太小会把 `a` 与后词切开 |
| 墨迹阈值 | `gray < p75(gray) − 45` | 相对阈值，灰底卡同样成立 |
| 列空隙阈值 | 空隙列墨迹 `<= max(1, 2% × 行高)` | |
| 最小墨迹 | 单段 ≥ 8 px | 去掉噪点 |
| 破折号补位 | 无文本且 `w >= 1.4h` 且 `h <= 0.30 × 行高` | `1-2`、`0-2` 的连字符切不出墨迹 |
| 单词 rec | 裁框 ±2 px，**放大 3 倍**（`INTER_CUBIC`），`use_det=False, use_cls=False` | 放大是必需项，原尺寸小字准确率掉 20 点 |
| 合词 | 标点/右括号紧贴前词；`(` 后不加空格 | `(Cause a Clash.` 这类 |

**不要用整行文本直接入库**：行级 rec 会吞空格、丢标点，且无法定位错误。行级结果只保留在
`raw_line` 里做交叉校验（词级与行级词形不一致的行 = 待核行，实测 301 行里 54 行，涉及 36 卡）。

## 六、词色判定（存储层标签的唯一依据）

只对**行首词**判定，正文词不判（正文里也有彩色关键词，但颜色不代表时点）。

```
bgv   = p92(V of word patch)            # 局部背景亮度
ink   = V < max(0.42, 0.86 × bgv)       # 比背景暗即墨迹
colpx = ink & V > 0.15 & S > 0.42       # 有彩度的墨迹
frac  = colpx / ink
frac < 0.05 或 colpx < 12 → median(V) < 0.32 ? black : gray
否则按色相中位数 H（OpenCV 0~180）：
  H<8 或 H>170 → red      H<25 → orange    H<45 → yellow
  H<85 → green            H<140 → blue     其余 → purple
```

色带对照（规范值，写库以此为准，不按实拍）：

| 打印色 | 时点词 | 标签 |
|---|---|---|
| 黑 | Setup / Ongoing | `<b>` |
| 深灰 | Reveal / Recycle | `<gy-b>` |
| 绿 | Start / End | `<g-b>` |
| 蓝 | Before / After | `<bl-b>` |
| 红 | Hit / Damage | `<r-b>` |
| 橙 | Ante / Limited Ante | `<o-b>` |
| 紫 | When / Whenever | `<p-b>` |

已知误判来源，按此顺序排查：

1. **灰底卡上的黑字**读成 `gray`（Reveal 行常见）→ 先看该行是否有 `background`。
2. **深色插画/标题区**裁到的词，`frac` 偏低 → 被当黑字；这些行多在 0.10 以下，已被分区挡掉。
3. **黄/橙边界**：橙字 `H` 常落在 22~26，接近阈值；`orange` 与 `yellow` 混淆不影响标签（都不在词表）。

实测 301 行中 11 行实拍色与规范不符，仅 2 行为**真实印刷偏差**（`0110` Reveal 印绿、`0226` Reveal 印黑），
其余为底色干扰。处理原则：**标签一律按规范写**，真实偏差写进 `tag_overrides` 并在报告中注明卡号。

## 七、逐卡修正表 `_work/ua_fix.json`

OCR 无法靠通用规则修的错误集中在这里，逐卡、逐串替换（只修字形/符号，禁改措辞、禁回译）：

```json
{
  "0110": [["3 4 Time anted", "3-4 Time anted"], ["Advance 1 2.", "Advance 1-2."]],
  "0211": [["used S Vengeance", "used 5 Vengeance"]],
  "tag_overrides": {"0110|Reveal": "g-b", "0226|Reveal": "b"}
}
```

高频四类：

| 类型 | 例 | 规则 |
|---|---|---|
| 区间连字符丢失 | `1 2` / `0 2` / `3 4` | 只在「数字 空格 数字」且语义为区间时补 `-`，**不要**全局替换 |
| 数字↔字母 | `S`→5、`I`→1、`O`→0、`B`→8 | `ua_build.py` 会拿旧库同位置词自动对齐修一批，其余手写 |
| 粘连词 | `ifit`、`centerof`、`ina line` | `split_token` 按词表二分；二分不了的手写 |
| 拼写误读 | `modijfiers`→modifiers、`Shufle`→Shuffle | 查卡图确认后手写 |

## 八、分段、条件与前缀

1. **新段落条件**（三条同时成立才切，缺一不切，否则会把句中换行拆段）：
   - 与上一行距 `> max(0.055, 1.45×中位行距)`；
   - **且**上一行以 `. ! ? : )` 收尾；
   - 或本行左边界 `> 中位左边距 + max(6px, 0.018×卡宽)`（首行缩进）。
2. **时点行判据**（三条缺一不可）：首词命中词表 + 首字母大写 + 后接 `:`（When/Whenever 为 `,`）。
   只靠关键词会把正文里的 "When you..." 误判成时点。
3. **前缀拆分**：`When/Whenever` 条件在逗号前；其余在冒号前。`Start, 3-4 Time anted:` 的条件是 `3-4 Time anted`。
4. **无条件时点**：`condition` 写 `""`，前缀整体进标签内（`<g-b>End:</g-b> ...`）。
5. **无时点归属的后续段落**：`timing` 写 `持续`，`text` 不加标签（常驻卡面的持续效果段）。
6. **`background`**：When / Whenever → `Gray Bar`；Ante / Limited Ante → `Orange Bar`；其余不写。
   （en 树既有值就是 `Orange Bar`/`Gray Bar`，与中文规范「橙底/灰底」是同义不同写法。）
7. **内联标签**：`Armor/Chip/Stun Guard/Ignore Guard/Ignore Armor + 数字` → `<b>`；
   `±N Power/Priority/Range/Guard` → `<i-sb>`。只加这两类，别扩。

## 九、配件抽取

从 UA 正文取「`has|have` + 数量 + 名称（+ Tokens/Counters/Markers/Cards）」：

```
(?:has|have)\s+(\d+|an?)\s+([A-Z][A-Za-z'\-]*?(?:\s[A-Z][A-Za-z'\-]*?)?)\s+(Tokens?|Counters?|Markers?|Cards?)\b
(?:has|have)\s+(\d+|an?)\s+([A-Z][A-Za-z'\-]+)\b
```

数量词支持 `a/an/one…ten` 与阿拉伯数字。落地前**必须人工过滤**：

- **是牌就不是配件**：`Pact Cards`、`Paradigm Cards`、`Unique Bases`、`Draw`、`Forms`、`Signature`、
  `Embellishment Cards`、`Suggestion Cards`、`a Human`、`a Morph`、`Duplicated Card` 均排除。
- 名称歧义（`Chivalry`/`Energy`/`Spellbreakers`/`Firepower`/`Danger`/`Stoneskin`）先问用户是否实物配件，不猜。
- 已有条目只回填 `count`；新建条目 `id = XX98`，按 UA 出现顺序**从 98 往前**分配（`99` 留给立像）。
- UA 里的数量有可能是「总存量」，与 Setup 只激活的枚数不同（`0103 Crescendo` 存量 4、Setup 激活 2；
  条目录存量）。

## 十、写入与校验

- **只动 `json-db/en`**，zh 树等译文定稿后再同步（UA 文本是英文源）。
- 保留条目既有字段（`fighter/series/source/name/category/crest/stats/id`），**只替换 `effects`**；
  描述段写 `mechanic_summary`。
- `series` 去掉目录前缀数字（`01WAR` → `WAR`）。
- 写后必查：全部 JSON 可解析、`effects` 非空、`timing` 落在封闭集内、`condition` 与正文不重复。
- **双读互校**：`raw_line` 与词级拼回文本去标点比对，不一致且长度 >12 的行列为待核，出裁剪图目视。

## 十一、坑（按踩到频率排序）

1. **UA 在 XX01 号牌的背面**（`*_unique_ability_*_back.jpg`），不是正面；正面是角色卡。
2. **一个角色可能有多张 `unique_ability` 图**（参考卡、形态表被同名切片）。必须看卡面：只有
   「UNIQUE ABILITY」页脚 + 规则文本的那张才是；其余是武器表/形态表，跳过。
3. **vision 看整卡会漏行、串行**。复核一律裁 `y 0.10~0.82` 放大 1.9~2.2 倍，两卡一图，红字标卡号。
4. **卡名禁用 OCR**：花体 `RITHERWHYTE` 会被读成 `LRHERYE`，只能拼图实读。
5. **行级 OCR 与词级 OCR 会给出不同结果**，两者都不必然对；不一致 = 必须目视，不要按置信度选一个。
6. **`When…,` 与 `When…:`** 都要接受；个别卡印 `When` 后无逗号，属排版，照录并在修正表说明。
7. **`Ante` 前的 `Limited`** 单独成词且常掉色 → 词表把 `limited ante` 放在 `ante` 之前匹配。
8. **不要给 UA 写数值**：`stats` 全 `N/A`，UA 没有数值栏。
