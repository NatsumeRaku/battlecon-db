# 工作流二：从 TTS 卡图新增

适用：用户同时喂 TTS 卡图与 `@battlecon-card-classify`，要从图包补录 JSON 条目。

## 对接分类技能

先加载 `battlecon-card-classify`（用户级技能），按它完成：
- 图包枚举 / 切分 / 归一到统一宽度（三档分辨率 375×525、360×504、750×1050）；
- 角标 OCR + 图标模板匹配判卡类；
- 卡名识别（模板滑窗，字体 ANGRYBLU.TTF；或 GPU OCR + 候选集 difflib 纠错）；
- 批量场景走 `title_montage.py` 拼图实读、`stats` 拼图读数（数值栏禁用 OCR）。

分类技能只负责**图的处理与识别**，落库由本技能负责。

GPU 硬闸：`-S` 启动、PATH 加 nvidia 三个 bin、RapidOCR 三子模型必须 CUDA（回落 CPU 抛错）。逃生阀 `BCDB_ALLOW_CPU_OCR=1` 仅排查用。

## 落库前四步验证（花体卡名必过）

1. **视觉逐字母 ≥2 次**：两次独立读图，字母逐个列出比对。花体易误读（实测 `angelbrando`→Accelerando、`sindower`→Sundowner）。
2. **页脚归属**：确认页脚角色名与系列缩写（`·WAR`/`·DEV`/`·WAN`…）。旧版图包会混入其他系列同名角色，判系列看页脚不看文件名。
3. **Wiki / 规则书交叉**：WebFetch/WebSearch 查 `indines.fandom.com` 或官方规则书 PDF 印证卡名存在与归属。
4. **数值效果吻合**：卡面数值栏与效果文本自洽；与角色机制吻合（如 Demitras 的 Crescendo、Anya 的 Grounded/Flying）。

四步任一步不通过 → 停手问用户，不入库。

## 来源与命名

- `source` = `Official Card (TTS Mod)`（en 树英文值）。
- 文件名：`<id>_<角色slug>_<卡类slug>_<卡名slug>_<XX>_<YY>_<face|back>.<ext>`。
- `id` 取卡图六位前缀（TTS 已编号，系列2+角色2+卡序2）；背面加 `b`。**卡图前缀前 6 位可配对，不要靠 slug 猜身份。**
- 若双面页脚类别不同 → 拆两个 JSON；若背面是纯插画/立绘 → 不建条目。

## 落库

1. 确认该 id 不存在（避免覆盖）。
2. 按 `complete-rules.md` §5 键序构造对象：
   - `id`, `name`, `category`, `crest`, `stats`, `flavor`, `effects`, `linked`, `source`；
   - `stats` = `{range, power, speed, guard}`，绝对值用 int / `"1~2"` / `"N/A"`，▲ 写 `<initiative>`；
   - `effects[]` = `{timing, condition, text}`，文本逐字照录，时点色粗按 §7 标签；
   - `linked` = `{side, id}` 指向对面卡。
3. 更新对应 Fighter 的 `component_list`：补入 id，按字典序排（b 紧贴非 b）。
4. 备份 → 写入 → `db_audit.py` 核查 → `linked` 悬空必须为 0。

## 反例（勿重犯）

- 只用文件名 slug 猜卡名或归属。
- OCR 直接读卡名就入库（花体 OCR 不可靠）。
- 数值靠 OCR 不目视（多位数字会粘成 84/54）。
- 图有卡无就一律建条目——先确认页脚系列与规则内容，纯背面装饰跳过。
- 补录后忘记同步 `component_list` 或 `linked`。
