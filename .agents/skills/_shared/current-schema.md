# BattleCON 现行 schema 速查（2026-12-05）

> 本文件是各技能共享的**唯一 schema 摘要**。技能里的旧示例若与本文件冲突，以本文件与库内实际 JSON 为准。
> 权威顺序：官方规则书 > `battlecon-diy-zh/convention/` > 项目 `AGENTS.md` / `常驻指令-v2.md` > 技能文档。

## 1. 目录与 id

- 三棵树：`json-db/en`、`json-db/zh`、`json-db/zh-diy`。
- id：前 2 位系列、前 4 位角色；4 位 Fighter、6 位卡、6 位+b 背面。
- `name` 及文件名只是展示层；`id` 定身份，JSON 内容定价值。

## 2. 通用键（zh 树同构）

```text
id, name, name_zh, category, category_zh?, series, series_zh,
series_full, series_full_zh, crest?, stats?, flavor?, effects?,
linked?, source
```

- 键名一律英文，snake_case；**不存中文键**。
- 6 位卡条目不含 `series`/`fighter`；Fighter 见下。
- `effects[]` 元素：`{timing, condition?, optional?, effect, text, background?}`；`background` 值 `Gray Bar` / `Orange Bar`。
- 非卡配件（`Noncard Component`）的 `effects` 是**纯字符串数组**，不加 `<b>`/`<i-sb>` 等标签。

## 3. 各卡类键

| category | 关键键 |
|---|---|
| `Fighter` | `full_name`, `full_name_zh`, `title`, `title_zh`, `fighting_styles`, `level`, `special_mechanic`, `special_mechanic_zh`, `unique_ability`, `component_list` |
| `Style` | `crest`, `stats`（四项修正值，带 `+0`） |
| `Unique Base` | `crest`, `stats`（绝对值 int） |
| `Finisher` | `crest`, `stats`, `flavor`, `linked{side,id}`，α/β 为两条独立 id |
| `Unique Ability` | `flavor`, `effects`, `mechanic_summary` |
| `Status Effect` | `crest`, `effects` |
| `Noncard Component` | `kind`,`shape`,`count`,`effects[]`(纯字符串) |
| `Tuckbox` | `title`, `title_zh`, `archetype`, `level`, `intro`, `intro_zh`, `quote_on_box`, `quote_on_box_zh`, `kit_content`, `age`, `gender`, `race` |

## 4. 值域（实测，2026-12-05）

- **category**（zh 树实测 35 值）：`Fighter` `Tuckbox` `Style` `Unique Base` `Unique Ability` `Finisher` `Status Effect` `Noncard Component` `Form` `Stim Card` `Module Card` `Clone Card` `Mercenary Card` `Plane Card` `Familiar Card` `Trap Card` `Artifact Card` `Signature Move Card` `Trait Card` `Decision Card` `Draw Card` `Drink Card` `Embellishment Card` `Wish Card` `Function Card` `Aspect Card` `Genre Card` `Shackle Card` `Tactics Card` `Deity Card` `Fate Card` `Weapon Card` `Suggestion Card` `Transgression Card`。
- **timing**（实测 16 值）：`Setup` `Reveal` `Start` `Before` `Hit` `Damage` `After` `End` `Recycle` `Ante` `Ante (Limited)` `Ongoing` `When` `Whenever` `Rush` `Sustain`。
- **crest**：`<red-diamond>` `<orange-pentagon>` `<yellow-hexagon>` `<green-tri-down>` `<blue-circle>` `<purple-square>` `<green-club>` `<purple-diamond>` `<purple-heart>` `<black-spade>` `<gray-moon>` `<star8-alpha>` `<star8-beta>` `<purple-star>` `<special-spade>`。
- **source**（实测 6 值，**存在中英混用，待统一**）：`Official Card (TTS Mod)` `Official Card` `Official Card (Scan)` `官方实卡(TTS图包)` `TTS Official Mod` `Pending Verification`。
- **stats**：修正值（Style/Form）带符号字符串含 `+0`；绝对值（Unique Base/Finisher）int；区间 `1~2`；符号后缀 `0<initiative>`；`N/A` 保留。

## 5. 富文本标签

- 色粗：`<gy-b>`（展示/初始设置）`<g-b>`（开始/结束）`<bl-b>`（前置/后置）`<r-b>`（命中/伤害）`<p-b>`（当/每当，只包四词）`<o-b>`（投注）。
- 字形：`<b>` `<sb>` `<i>` `<i-sb>` `<b-i>` `<s>` `<br>`；符号标签见 `convention/符号映射表.md`。
- 一律闭合写法；禁图形字符（▲🛡👥）。

## 6. 译名来源台账（2026-12-05 起）

- **不在 JSON 里加来源键**。来源与「待核」状态统一登记在 `convention/译名来源.json`，按 `tree:id:field` 关联，`valueHash` 校验。
- 值里不再写 `[待核]`；状态进台账。

## 7. 写入流程（中英一致：OCR 优先）

1. OCR：`python _plans\scripts\ocr_paddle.py <图目录> <输出目录>`（PaddleOCR 3.7 + PP-OCRv6 GPU）
2. 核对表：`python _plans\scripts\ocr_review.py` → `_plans\ocr-*.csv/md`（文件 / 名字猜测 / 最低分 / 标记 / 原始行）
3. **视觉复核**：卡名与四项数值必须对照原图；OCR 只作候选，空值不猜
4. 读同目录既有条目确认同构 → 写库
5. `python _verify_dir.py check` → 台账追加一行

中文卡与英文卡走同一条流水线，不再有人工逐张转录技能（`battlecon-zh-card-entry` 已废除，归档在 `BattleConDB/_tools/workbuddy-skills/_retired/`）。
