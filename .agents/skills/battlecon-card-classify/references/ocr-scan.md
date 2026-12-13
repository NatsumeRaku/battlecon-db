# 扫描图批量 OCR 与核验（PaddleOCR GPU 方案）

实体卡扫描图转录的标准流程。适用 `BattleCon解包\英文实卡扫描`、`tts_card\cards\sliced_by_code\待分类` 等一批卡图的批量识别。

## 一、为什么是 PaddleOCR（2026-12-12 定案）

**唯一引擎：PaddleOCR 3.7 + PP-OCRv6_medium，跑 GPU。** 入口脚本 `_plans/scripts/ocr_paddle.py`。

以前这份文档写着「Paddle 在本机不可用，改用 RapidOCR」，**那个结论是错的**，起因是 paddle 3.3.1 **CPU 版**的 oneDNN PIR bug：

```
(Unimplemented) ConvertPirAttribute2RuntimeAttribute not support [pir::ArrayAttribute<pir::DoubleAttr...]
```

加 `enable_mkldnn=False`（或 `FLAGS_use_mkldnn=0`）即可绕过；换成 GPU 版后根本不走 oneDNN，不会触发。

所以 2026-12-12 已把 **rapidocr 和 `paddle-ocr-venv` 全部删除**。不要再装回来：留两套引擎的结果就是每次会话都挑最省事那个跑。

同批 30 张实拍卡（2250×3054，`_refs\twilight-photos-rot`）对拍结果：

| 引擎 | 秒/张 | 相似度均值 | 中位 | 卡名命中 |
|---|---:|---:|---:|---:|
| **Paddle PP-OCRv6_medium（GPU）** | **0.33** | **0.663** | **0.813** | 26/30 |
| rapidocr（PP-OCRv3/v4 mobile） | 0.33 | 0.645 | 0.750 | 26/30 |

逐张胜负：Paddle 18 胜 / rapid 3 胜 / 9 平。速度持平、准确率更高，所以只留 Paddle。

## 二、环境配置（一处命令，无前置）

```powershell
cd D:\BattleConProject\BattleConDB
.\mt-venv\Scripts\python.exe _plans\scripts\ocr_paddle.py <图片目录> <输出目录> --side 2000
```

- 不需要 `-S`、不需要手动插 `sys.path`、不需要往 `PATH` 加 nvidia DLL 目录——那些是 rapidocr 时代绕 `onnxruntime-gpu` 的坑，Paddle 自己会找 `site-packages\nvidia\*`。
- **独显必须在标准/独显直连模式**。GHelper 的 Eco 会隐藏 dGPU，`nvidia-smi` 会报权限错误，脚本硬闸直接拒绝跑。
- **`--batch` 不写就自动**：按图片长边中位数选 16（≤1000）/ 8（≤1500）/ 4（大照片）。图小就该加大，别拿大照片的数字套小卡。
- 实测（RTX 4060 8G）：120 张 360×504 小卡 batch 4 → 16.9 s（util 25%、733 MiB），batch 16 → 13.5 s（36%、1.5 GiB），batch 32 → 13.0 s（37%、2.9 GiB）；30 张 2250×3054 照片 batch 4 → 0.33 s/张，显存 2.5 GiB，再加大不提速。
- **多进程无益**：小卡 1 进程 12.9 s / 2 进程 14.2 s / 4 进程 19.7 s，单进程即可。
- 调参判据看 `stats.json` 的 `util_avg`：低于 30% 且显存没满 → 加 batch；接近 8 GiB → 降。
- 首次启动约 **2~6 秒**（建模型），之后小卡约 0.11 s/张、大照片 0.33 s/张。
- 核对是否真上了 GPU：`paddle.device.is_compiled_with_cuda()` 为 `True`，日志里会出现 `GPU Compute Capability: 8.9`。
- 输出：`per/<相对路径>.json`（逐行 `text/score/box`）、`combined.json`、`summary.md`、`stats.json`（含 GPU 利用率采样）。

## 二·补、已删除的旧路径（别照着旧笔记装回来）

| 旧东西 | 处置 |
|---|---|
| `rapidocr-onnxruntime` + `onnxruntime-gpu` | 已从 `mt-venv` 卸载 |
| `D:\BattleConProject\paddle-ocr-venv`（paddle 2.6.2 CPU） | 整个 venv 已删 |
| `_plans/scripts/ocr_batch.py`（rapidocr 批处理） | 已删，改用 `ocr_paddle.py` |
| skill 里 `scripts/ocr_gpu.py`、`scripts/ocr_batch.py`、`scripts/gpu_guard.py` | 已删（rapid 专用） |
| `scripts/ua_ocr.py`、`scripts/title_gpu.py` | **仍是 rapid 版，暂时不可用**，要用先移植到 `ocr_paddle.py` 的输出格式 |


## 三、分区策略

按卡面纵向比例切四带（在整图上跑一次 OCR，再按 y 归带，比分区裁切快 3 倍）：

| 带 | 纵向比例 | 内容 |
|---|---|---|
| title | 0.00~0.14 | 卡名（艺术字，OCR 不可靠） |
| stats | 0.14~0.42 | 距离/威力/速度/韧性 |
| body | 0.42~0.88 | 效果正文 |
| footer | 0.88~1.00 | 页脚（角色+卡类+系列码） |

**注意**：页脚实际位置因卡而异，有的在 0.95，有的角色署名在 0.84~0.89。判卡类时**不要只用 footer 带**，
应把整图文本拼起来做关键词匹配，否则会漏掉 30% 以上。

## 四、各字段的可靠度与替代方案（核心）

实测 91 张（Havoc 24 / Udstad 23 / Dragon Burman 28 / Himel Nine 16）：

| 字段 | OCR 准确率 | 处置方式 |
|---|---|---|
| 页脚卡类/系列 | **≈95%** | 直接用，置信度 <0.6 的复核 |
| 正文效果 | **≈90%** | 用，但要修词间粘连（`thisattack'sRangeis3~6`） |
| 数值栏 | **差** | **禁用**。`84`/`54` 是相邻数值粘成一串，无法拆分 |
| 艺术字卡名 | **≈60%** | **禁用**，改拼图实读 |

### 卡名：拼图实读（准确率 100%）

OCR 对装饰字体的失败案例：
- `Bellowing Steam` → `ELLOVNG STEAMO`
- `Surging Tide` → `SURGINGT TD`
- `Ancient Ice` → `ANCENTICE`
- `Unyielding Stone` → `NOLSSNAPEKNN`

**做法**（`scripts/title_montage.py`）：
1. 每张卡裁顶部 `0.04~0.13` 高度的全宽条
2. 统一缩放到宽 880
3. 上方加 28px 白条，用红色写文件名前 26 字符
4. 全部纵向拼接成一张大图
5. 一次读完全部卡名

91 张拼一张，一次读全，比逐张读图快 20 倍且不受上下文长度限制。

### 数值：必须另找依据

优先级：
1. 已有 db 条目（同角色同卡）
2. `bases/通用招式库.md` 等规则文档的实卡确认表
3. 卡面图像人工读（裁 stats 区放大，见下）

### 数值栏的两种版式（2026-12-02 实卡复核，必读）

同一个角色里**两类卡的数值栏位置和项数都不同**，按同一坐标裁会整片读空：

| 卡类 | 数值栏位置 | 项数 | 数值形式 |
|---|---|---|---|
| **Foundation Card** | 卡片**左**侧 | 仅 **RANGE / POWER** 两项 | 常为绝对值（`3~6`、`4`） |
| **Platform Card** | 卡片**右**侧 | **RANGE / POWER / PRIORITY / GUARD** 四项 | 常为修正值（`+2`、`+0~1`） |

推论与陷阱：
- 裁数值带必须**整宽**裁（`x: 0~100%`），只裁右侧会让所有 Foundation 卡读成空白。
- 数值带纵向范围取 **`y: 0.09~0.52`**。取到 0.37 会切掉 PRIORITY 与 GUARD。
- 只有两项 ≠ 读数缺失，是卡面本来就只有两项，**不要补值**。
- 缩略图（宽 300px）会把 `PRIORITY 8` 看成 `0`、`1` 看成 `0`。**数值一律看放大拼图**，不看缩略图。
- 卡面印 `N/A`（如 POWER、RANGE）原样记 `"N/A"`；印 `+0` 记 `"+0"`，两者不可互换。

### 页脚 READ 不出时的兜底：按卡名条 + 角标判型

Dragon Burman 与 Himel Nine 的页脚 OCR 几乎全废（字迹被挤压成 `DRAGON BURMANPEATFORMCAR`、
`HIMEL` 后无类别）。此时**不要凭猜**，按下列顺序取证：

1. **卡名条拼图**：先拿到准确卡名（准确率 100%）。
2. **顶部 0.16 高度整宽条放大**：看两侧角标。
   - 左、右**同时**有八角星 → `Finisher`（再看右下角 α/β 定 a/b）
   - 右侧灰**弯月** → `Unique Base`
   - 左侧**彩色图标**（红菱/橙五边/黄六边/绿倒三角/蓝圆）→ `Style`
3. **页脚条单独拼图实读**（`y: 0.855~1.0` 全宽，4~8 张一页），比整图 OCR 精度高得多。

只有以上三步都拿不到类别时，才挂账待核，**不要自造类别值**。

### 卡类以译名对照表复核

写 `category` 前，除了页脚，还要查 `convention/中英译名对照表.md` 该卡名的既有登记。
本轮踩过：`Exposed` / `Invincible` 页脚印 `(FORM CARD)`、字体用状态效果牌色带，
但对照表明确登记为**状态效果牌**（`Status Effect`），不是 `Form`——按页脚直译会写错。

## 五、无卡名卡的判定

拼图里出现空条或纯插画，按以下规则判：

| 现象 | 判定 |
|---|---|
| 无标题、纯插画、有页脚 | **卡背** —— 一律**不建 JSON**，只在文件命名层面标 `_back` |
| 标题为 `BASES`/`STYLES`/`FINISHERS` | **参考卡**（`reference_bases` 等） |
| 标题为空但正文有 Setup/Ante/End 多段 | **首领规则卡**（`unique_ability`） |

**纯插画卡（含带名号横幅的立绘卡）一律不入库**（2026-12-02 用户裁定：卡背不录入 json）。

判断顺序：
1. 卡面除了插画还有没有规则内容（卡名、数值栏、效果文本、卡类页脚）？**没有 → 停手，不建条目。**
2. 只有插画、底部有「角色名 + 称号」横幅的立绘卡，也属于卡背性质，**同样不建条目**。

实测样本（这些都不要建 JSON）：

| 角色 | 纯插画卡 | 页脚 |
|---|---|---|
| Havoc | `00_60` / `00_61` | FOUNDATION / PLATFORM 卡背 |
| Havoc | `00_66`（带 HAVOC 名号横幅） | 无卡类 |
| Dragon Burman | `02_15` / `02_16` | PLATFORM / FOUNDATION 卡背 |
| Dragon Burman | `02_20`（带名字+称号横幅） | 无卡类 |
| Udstad | `02_62` / `02_63` | FOUNDATION / PLATFORM 卡背 |

**不要凭"这个角色应该有什么卡"去补条目。** 缺卡就挂账、在 `notes` 里记明，**不许推断补位**。
本轮两次踩坑：先凭「Udstad 是 Boss」编出一条 `boss_udstad_dragonslayer.json`；
又给两张带横幅的立绘卡建了 `card_back_portrait.json`。两者都无规则内容，已全部删除。

### 三种拼图的分工（按需选，不要只用一种）

| 拼图 | 裁切范围 | 一格放几张 | 用途 |
|---|---|---|---|
| 卡名条 | `y 0.04~0.13` 全宽，宽 880 | 竖向不限 | 只认卡名 |
| 数值条 | `y 0.09~0.52` 全宽，宽 500 | 2 列 × 6 | 只认四项数值 |
| 页脚条 | `y 0.855~1.0` 全宽，宽 760 | 竖向 4~8 | 只认卡类 |
| 全卡缩略 | 整卡，宽 300 | 4 列 × 16 | 判"有无数值栏/是否纯插画" |

参数要点：
- 每格上方留 24~30px 白条写红字文件名，否则拼完对不上号。
- 单张输出控制在 **5MB 以内**（读图上限），超了按 `per_img` 拆页，不要降采样到看不清。
- 2 列布局比 1 列更省图数，但列宽不要低于 440，否则 `+0~1` 这类值会糊。

## 六、页脚卡类对照（2026-12 实测）

| 页脚实读 | category |
|---|---|
| `<角色> (PLATFORM CARD)` | `Platform Card` |
| `<角色> (FOUNDATION CARD)` | `Foundation Card` |
| `<角色> (SPIRIT PLATFORM CARD)` | `Spirit Platform Card` |
| `<角色> (UNBOUND PLATFORM CARD)` | `Unbound Platform Card` |
| `<角色> (BOSS)` | `Unique Ability` |
| `β BETA ·DEV` | `Beta Base` |
| `ALMIGHTY ·DEV` | `Almighty Base` |

**卡背与立绘卡不在此表**：它们没有卡类页脚，或页脚只是卡背标注，
**一律不建 JSON 条目**（见第五节）。

**页脚写什么类别就填什么，两面可以不一样**（2026-12-02 用户裁定）——
`SPIRIT PLATFORM CARD` 与 `UNBOUND PLATFORM CARD` 是同一物理卡的正反面，拆成两个 JSON，
不合并为 `Eidolon Stance (Double-sided)` 之类自造值。

## 七、常见 OCR 误读纠正

| OCR 读成 | 实为 |
|---|---|
| `PLATPORM` / `PLATFORMCARD` | `PLATFORM CARD` |
| `FOUNDATON` / `FOUNDARON` | `FOUNDATION` |
| `DRAGONBJRMAN` / `DRRGONBURMAN` | `DRAGON BURMAN` |
| `TWILIGHY` / `WILIGHT` / `TWHIGHT` | `TWILIGHT` |
| `POVER` / `POMER` / `POVE` | `POWER` |
| `PRORITY` / `PR(OR(T>` / `PKIORITY` | `PRIORITY` |
| `KANGE` / `RANGL` | `RANGE` |

建纠错映射表，不要指望调参数解决——这些是训练集偏中文导致的系统性偏差。