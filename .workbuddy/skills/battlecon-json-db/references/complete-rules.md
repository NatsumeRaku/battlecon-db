# 完全规则（BattleConDB en 树）

> 来源：库内 `convention/` 现行版。规范有更新时以库内现行版为准，并同步本文件。
> 本文件是「改库前必读」。用户裁定优先于本文；新裁定须回写本文与库内规范。

## 1. 来源优先级（不可覆写）

**官方规则书是第一准则。** 用户的自定义硬指令。

英文卡名/效果文本补录来源，高→低：

1. 官方中文实卡照片 / 盒面
2. 官方中文规则书 PDF
3. 官方中文模式指南
4. 英文规则书（BGG 官方 PDF）
5. 官方 Wiki（indines.fandom.com）
6. RulesPal 规则书（rulespal.com）
7. 知乎译文 / 社区翻译
8. VL / OCR（仅辅助，不独立成源）
9. 库存 / 记忆拟合数据

裁定细则：
- 上级与下级冲突，以上级为准，下级标 `[待核]`。
- TTS 官方图包 = 官方实卡，但排在实卡照片/扫描图之后。
- 实卡扫描图 > TTS 图包 > Wiki > RulesPal > OCR > 社区。
- 口述仅作线索，须回官方资料核实；口述与官方资料冲突以官方为准。
- 来源字段封闭值：`官方实卡` / `官方规则书` / `DIY-工坊vN` / `待核验` / `官方实卡(TTS图包)` / `官方实卡(扫描图)`。
- en 树 `source` 实测用英文：`Official Card (TTS Mod)` / `Official Card` / `TTS Official Mod`。
- **来源≠官方实卡的条目不得当叙述参考、句式范例或规范依据。**

## 2. 最高铁律

1. **完全信息公开**：任何规则引用须能出示原文；先例须可验证；禁凭记忆编数值。
2. **术语锁定**：以 `convention/中英译名对照表.md` 为准。新术语须带「无官方先例 + 官方文本可覆写」双标签并标 `[待核]`。
3. **实卡逐字照录**：牌面文本不转写、不概括；数值/效果/时点以印刷值为准；角标/色彩层全保真。
4. **双轨制**：存储层只写字符串标签（`<g-b>`、`<red-diamond>`、`<initiative>`），展示层才渲染符号。JSON 禁存 ▲🛡👥 等图形字符。
5. **符号空心化**：空心 = 白色·正面·未激活；实心 = 灰色·背面·已激活。
6. **鉴别锁定**：用户说「○○已鉴别」→ 该目录只读，登记 `鉴别登记/manifest.json`。批量脚本须显式排除；出现 `◐` 原样呈报，不得自行修复/回滚/遮盖。入口 `python _verify_dir.py check`。此条高于工程便利。
7. **JSON 禁备注字段**：不得出现 `notes`/`note`/`备注`/`remark`/`memo`/`comment`。备注入 `convention/id_note.json`，工具 `scripts/note.py`。改库后跑 `python scripts/note.py audit`。
8. **`[blank-类别]` 占位**：卡片存在但内容不可得时不得省略、不得臆造。`name` 写 `[blank-<category>]`（小写英文卡类），未知字段留空（`effects: []`、`stats: {}`、`flavor: ""`、`crest: ""`、`source: ""`），已知字段照填。卡名已知则用真名。占位按普通卡编号并写 `linked`。实卡到手后原地补全同一 id。
   - 占位 ≠ 虚卡：虚卡 = 查无此卡，不建条目，挂账；占位 = 确认有卡、内容待补。

## 3. id 主键与编号

| 形态 | 格式 | 实例 |
|---|---|---|
| Fighter | 四位 `系列2+角色2` | `0101` |
| 卡牌正面 | 六位 `系列2+角色2+卡序2` | `010105` |
| 同一物理卡背面 | 六位 + `b` | `010105b` |

- `id` 在**单棵树内唯一**；en/zh 共用同一 id 不算重复。
- **文件名前缀必须等于 id**：`<id>_<slug>.json`。背面文件名前缀含 `b`。
- 卡序：01 = portrait + UA 共享；02 起参考牌；终结技 a/b 共享一号；style 顺延；switch 在 style 之后；unique_base 顺延；**Form 每张独立顺延不共用 b**；其他按类型名字典序。
- 非卡配件倒序：立像固定 `99`（预留），其他自 `98` 递减。多配件按 UA 文本出现顺序，先出现者编号更大。
- 缺项保留空位，不新建目录（例 03FAT 的 `0304` 空号）。

## 4. 卡类骨架

标准 Fighter 套件：Fighter 1、Style 5、Unique Base 1、Finisher 1（双面）、UA 1、特色配件不定。

- `category` 实测值（en）：`Fighter` / `Style` / `Unique Base` / `Finisher` / `Unique Ability` / `Form` / `Noncard Component` / `Module Card` / `Clone Card` / `Mercenary Card` / `Plane Card` / `Familiar Card` / `Trap Card` / `Artifact Card` / `Signature Move Card` / `Trait Card` / `Decision Card` / `Drink Card` / `Embellishment Card` / `Wish Card` / `Aspect Card` / `Reference Card` / `Genre Card` / `Shackle Card` / `Tactics Card` / `Deity Card` / `Fate Card` / `Weapon Card` / `Suggestion Card` / `Transgression Card`。新卡类先登记。
- **Noncard Component** 只收无牌框实物（立像、标记、指示物、计数物）；形态切换归 `Form`。UA 的 "Become X" 是形态切换，不是获得配件。
- 页脚写什么卡类就填什么，同一物理卡两面页脚类别不同 → 拆两个 JSON，禁止自造双面值。
- 卡背与纯立绘卡不建 JSON（判据：有无规则内容——卡名/数值/效果/卡类页脚至少其一）。

## 5. 键序（en 树强制）

顶层：`id, name, category, style_class, kind, shape, count, crest, alpha, beta, stats, blood_cost, flavor, effects, linked, source, unique_ability, mechanic_summary, special_mechanic, full_name, title, fighting_styles, level, component_list`

嵌套：
- `stats`: `range, power, speed, guard, gold_cost`
- `effects[]`: `timing, condition, effect, text, optional, background, notes`
- `effects`（对象）: `active, inactive`
- `flavor`: `active, inactive`
- `linked`: `side, id`

**插入新键必须先在 `convention/键序表.md`「锚点登记」写明 before/after 哪个键。** 禁私自补键。`fighter_en` 已清除，不得复用。

zh 树专属锚点（en/zh-diy 禁出现）：`name_zh` 紧接 `name`；`full_name_zh` 紧接 `full_name`（值暂 `[blank]`，待译名批次）。登记见 `convention/键序表.md`。

`effect` 短句规则：英文；去掉存储层标签、时点前缀、条件前缀；只保留效果本身。可安全识别的并列效果（如 `Armor 3, Stun Immunity`、`Stun Immunity, +2 Power, and ...`）拆成多条 `effects[]`，`text` 原文复用；复杂复合句保留单条，不强拆。`text` 始终是权威原文，冲突时改 `effect`。

## 6. 值域（en 树封闭）

### 6.1 crest（14 值）

`""`, `<gray-moon>`, `<red-diamond>`, `<yellow-hexagon>`, `<green-tri-down>`, `<orange-pentagon>`, `<star8-alpha>`, `<star8-beta>`, `<blue-circle>`, `<purple-star>`, `<black-spade>`, `<green-club>`, `<purple-diamond>`, `<purple-heart>`。

`N/A` 已于 2026-12-02 从 crest 清除，不得回写。

### 6.2 N/A

仅允许 `stats.range`/`power`/`speed`/`guard`（数值栏「不适用」是规则术语）。其余键出现精确值 `N/A` 视为异常。效果文本中的 `N/A` 属照录，不受限。

### 6.2-A kind / shape（Noncard Component，严格 1:1）

`Token`↔`Round`、`Marker`↔`Square`、`Counter`↔`Pentagon`、`Standup`↔`Arch`（行357 新增，立像）。双向唯一，禁交叉组合；`Arch` 中文拟译「拱形」带 `[待核]`。

### 6.3 linked

`side` ∈ `face`/`back`；`id` 必须存在。只有这两个键。

### 6.4 effects[]

必备三键：`timing`、`condition`、`text`（1860/1860 实测齐全）。`optional` 为 `True` 时出现；`background` 封闭值 `{Gray Bar, Orange Bar}`。

### 6.5 时点封闭集（en 值）

通用：`Setup`(初始设置) / `Ante`(投注) / `Reveal`(展示) / `Start`(开始) / `Before`(前置) / `Hit`(命中) / `Damage`(伤害) / `After`(后置) / `End`(结束) / `Recycle`(循环) / `When`(当，必带条件，触发一次) / `Whenever`(每当，必带条件，可多次)。
存储层：`Ongoing`(持续)。
非通用（登记制）：`Ante (Limited)`(限定投注)、`Break`(击破，Boss 通用)、`Sustain`(维持，Clinhyde Eight 专属)、`Bind`(束缚，Lucius 专属)。
常驻效果 `timing` 用空串 `""`。新时点先登记 `convention/时点词表.md` 再入库。

**字字精确原则**：效果字段照录原卡印字（原卡印"当…时"就照录），不因 `timing=Whenever` 反改文本。`When` 一次、`Whenever` 多次（规则书 B492/C60）。

### 6.6 数值语法

- 绝对值（招式/专属/终结技）：int 或范围字符串 `"1~2"`。
- 修正值（风格/架势）：带符号字符串，**含 `+0`**。
- `N/A` / `X` / `2X` / `"6<initiative>"` / `"<stun-shield>"` / `"1~5*"` 合法。
- 数值栏范围用 `~`；规则文本内移动关键词（Advance/Retreat/Push/Pull/Close/Move）引导的范围用 `-`；其余语义范围用 `~`。
- 多区卡（如 Facade 的 Transform/Stabilize/Exceed）：`stats`/`effects` 同时改为以栏名为键的对象，栏名照卡面英文原词；无修正的栏写 `{}` / `[]`。

## 7. 符号标签（存储层，禁图形字符）

角标/标记：`<red-diamond>` `<orange-pentagon>` `<yellow-hexagon>` `<green-tri-down>` `<blue-circle>` `<green-club>` `<purple-diamond>` `<purple-heart>` `<black-spade>` `<gray-moon>` `<purple-star>` `<initiative>` `<star8-alpha>` `<star8-beta>` `<stun-shield>` `<group-attack>` `<beta-base>` `<ex-base>` `<almighty-base>` `<pile-1>` `<pile-2>`。

格式标签：`<gy-b>`（展示前缀，深灰粗）、`<p-b>`（紫粗·当/每当）、`<bl-b>`（蓝粗·前置/后置）、`<r-b>`（红粗·伤害/命中）、`<o-b>`（橙粗·投注系）、`<g-b>`（绿粗·开始/结束）、`<b>`（Heavy·关键词/护甲N/削命N）、`<i-sb>`（斜半粗·专名/计数物/状态/修正值短语）、`<i>`（斜体括注）、`<sb>`、`<s>`。

时点色粗默认：展示=`<gy-b>`、开始/结束=`<g-b>`、前置/后置=`<bl-b>`、伤害/命中=`<r-b>`、当/每当=`<p-b>`、投注系=`<o-b>`、专属时点整行 `<i-sb>`。**UA 卡与未列时点按实卡照录，不机械套用。**

配件名默认（2026-12-02 用户裁定）：时点色粗前缀内的 Token/Counter/Marker 名**默认入 `<i-sb>`**，用内嵌式保持前缀色粗连续（`<gy-b>Reveal, Opponent on or adjacent to <i-sb>Magnetron</i-sb>:</gy-b>`）；仅卡面在该名后色粗确实中断时才拆收尾式（`<gy-b>Reveal,</gy-b> <i-sb>Frostflow</i-sb> not anted:`）。实拍确认为正体者例外，按「文件 id + 词」登记 `convention/符号映射表.md` §五，禁按词类/系列一刀切（同词跨卡字体可不同）。未核一律走默认，核出正体后回改并补登 §五。

## 8. 改前自检（官方 JSON 写操作前必过）

来源 `官方录入文本封闭规则.md` §八，三问：
1. 是否持有本回合用户给的实卡照片/扫描图/口述？—— 无则停手。
2. 是否动了效果/机制概述/条件里的任何一个字？—— 是则停手。
3. 是否只改了数值/角标结构字段？—— 否，回 1。

删除/改数值/改归类，一律先汇报用户裁定，不擅自执行。

## 9. 翻译交付（zh 树）

三硬指标全零：英文术语残留 0、时点误用 0、数字错 0；外加 14 项自检（`convention/翻译验收标准.md`）。修复键用 en 子串匹配，禁 `en[:20]` 硬切。

译名硬表：威力/速度（禁"先攻"）/距离/韧性/护甲/削命/激斗/招式/终结技/特技(UA)。`Base` = 招式（旧词全库禁写）。易混：Dispersal→散逸、Sonic→音波、Soak→吸收、Seize Control→夺控、Endrbyt＝安德伯特。

## 10. 变更留痕

- schema/值域变更顺序：`中英译名对照表.md` → `标准化修改表`追加行 → 动库。
- 提交信息格式：`行NNN: 摘要`；未获明确指令不提交。
- 日志追加 `.workbuddy/memory/<YYYY-MM-DD.md>`。

## 11. 关键教训（勿重犯）

- 文件名 186 档背面曾漏 `b`，Cesar 背面 `020713` 应为 `020712b`——已修，勿回退。
- 花体卡名曾误读：`angelbrando`→**Accelerando**、`sindower`→**Sundowner**。必须视觉逐字母 ≥2 次 + 页脚归属 + Wiki/规则书交叉 + 数值效果吻合，四步全过才录。
- `note.py audit` 只查顶层，曾漏 `effects[1].notes` 嵌套；用 `scripts/db_audit.py` 递归查。
- 背面 `linked` 目标缺失时，先查 TTS 图包是否真有该卡：有图才补录，无图列虚卡。
- 双面三套键并存（`α面/β面`、`角标:{α面,β面}`、`正面/背面`）在 zh 树仍可能遇到，校验/渲染须兼容。
