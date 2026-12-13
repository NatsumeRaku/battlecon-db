---
name: battlecon-zh-translate
description: BattleCON 卡面英译中（汉化）流水线。en 只读；动手前先把 en 同名条目的非中文层差异覆盖到 zh（component_list/fighting_styles/level/special_mechanic 等），再最小化汉化：新增 name_zh / full_name_zh / special_mechanic_zh，只译 effects[].text / flavor / title，其余字段（timing/condition/effect/stats/source/level/fighting_styles/标签）保持 en 英文原样，跑三硬指标审计（英文残留/时点误用/数字错）与标签保真校验。机制词风味汉化来源优先级：模式指南 > 赤鸮覆盖 > 网络资源；规则术语以官方规则书为第一准则。当用户要求汉化某角色、推进某系列汉化、补机制中文键、对齐 en 差异、或核对已汉化条目的标签/数字一致性时使用。触发词：汉化、翻译卡面、推进汉化、英译中、name_zh、special_mechanic_zh、对齐 en、补标签、三硬指标。
when_to_use: 用户要求把 en 树条目汉化到 zh 树、推进某系列汉化、补机制词中文键、对齐 en 非中文层差异、或审计已汉化条目的字段白名单/标签/数字保真。
effort: high
---

> **2026-12-05 更新**：schema 与值域以 `.agents/skills/_shared/current-schema.md` 及库内实际 JSON 为准。本文件若与 `battlecon-diy-zh/convention/` 冲突，以 `convention/` 为准；旧中文键示例已作废。

# BattleCON 卡面汉化（en → zh）

只操作 `battlecon-diy-zh/json-db/zh/`。**en 与 zh-diy 全程只读**，绝不改动。

## 一、开工前

```bash
cd "D:/BattleConProject/BattleConDB/battlecon-diy-zh"
python _verify_dir.py check          # 非 0 立即停，原样呈报
```

备份目标目录到 `BattleConDB/backup/<角色>-zh-pre<动作>-<时间戳>/`，再动笔。
**en 与 zh-diy 全程只读**：收尾用 `find json-db/en -type f -newermt "<开工时间>"` 核验 en 零写入。

## 二、七步流程

1. **先对齐 en 非中文层差异**（2026-12-03 用户定规，已有 zh 条目必做）：
   - 对 en 同名条目逐个比对共有键，凡 `component_list` / `fighting_styles` / `level` / `special_mechanic` / `stats` / `crest` / `source` 等非中文层差异，**按 en 覆盖到 zh**。
   - `fighting_styles`、`level` 存 en 英文（如 `Slugger` / `Novice`），旧中译值作废。
   - 中文独有键 `name_zh` / `full_name_zh` / `special_mechanic_zh` / `unique_ability_zh` / `title_zh` 与中文字段 `flavor` / `effects[].text` **保留不动**；`title` 已改为存 en 原值（中文只存 `title_zh`），差异一律按 en 覆盖。
   - en 只读；只改 zh。
2. **整目录复制**（新角色时；保格式）
   ```bash
   mkdir -p "json-db/zh/<系列目录>" && cp -r "json-db/en/<系列目录>/<角色目录>" "json-db/zh/<系列目录>/"
   diff -rq en目录 zh目录   # 必须零差异
   ```
3. **读 en 全文**：`name` / `title` / `special_mechanic` / `flavor` / `effects[].{timing,condition,effect,text}`。
4. **查译名**（顺序见 `references/merge-rules.md` §译名检索）。每个中文名必须有出处；无出处 → 拟译 + `[待核]`，并登记 `rulebook/待核拟译卡名表.csv`。
5. **写回**（键序：`name_zh` 紧跟 `name`；`special_mechanic_zh` 紧跟 `special_mechanic`；`unique_ability_zh` 紧跟 `unique_ability`；`title_zh` 紧跟 `title`；均为 zh 独有）：
   - 新增 `name_zh` / `full_name_zh`（有 `full_name` 时）/ `special_mechanic_zh`（有 `special_mechanic` 时）/ `unique_ability_zh`（有 `unique_ability` 时）/ `title_zh`（有 `title` 时）
   - 译 `effects[].text`、`flavor`、`title_zh`（`title` 保持 en 原值）
   - `title_zh`＝称号中文译名；en `title` 为 `""` 时同填 `""`；无 `title` 键则不建
   - `special_mechanic_zh`＝角色专属机制的中文风味译名；斜杠复合词**逐项翻译、保留斜杠**（例 `Firepower/Charge`→`火力/充能`）；来源优先级：**模式指南 > 赤鸮覆盖 CSV > 网络资源**；术语/规则仍以官方规则书为准
   - `unique_ability_zh`＝UA 卡名的中文译名，**取同名卡文件 `name_zh` 保持一致**（含 `[待核]` 原样保留）；`unique_ability` 为 `[blank]` 时同填 `[blank]`
   - **不译**：`name`（英文）、`title`（英文原值）、`level`、`fighting_styles`（存 en 英文）、`timing`、`condition`、`effect`、`category`、`source`、`stats`、`id`、`crest`、标签
   - 文件内其它键、键序、缩进（`indent=1` + 末行换行）保持不变
6. **审计**（见 §四），ERROR 清零后才算完成。
7. **展示**：每个汉化键三行——键名 / 中文值 / 英文原值。

## 三、标签与措辞硬规则

- 存储层标签原样保留，禁图形字符：`<b>` `<i>` `<i-sb>` `<g-b>` `<bl-b>` `<r-b>` `<o-b>` `<p-b>`
- 闭合形式：**一律闭合富文本** `<i>…</i>` / `<i-sb>…</i-sb>` / `<b>…</b>`。禁同形重复开标签充当闭合（2026-12-03 用户更正，旧「同形闭合 `<i>…<i>`」作废）
- `<b>` 被 `<i>` 括注套住时降级 `<i-sb>`（例：`<i>（来获得</i> <i-sb>眩晕免疫</i-sb> <i>）</i>`）
- 计数物/指示物的**数量连同名词整体包裹**：`<i-sb>3 护盾</i-sb>`、`<i-sb>5 报仇</i-sb>`
- 量词数字化：`a Shield` → `1 护盾`，`Use a Shield` → `使用 1 护盾`
- `spend` 宾语为 counters/tokens → **支付**；其它宾语 → 消耗
- `per` → `每……就`（`+1 Power per damage taken` → `每受到 1 伤害就 +1 威力`）
- 时点前缀：Setup 初始设置 / Start 开始 / Before 前置 / Hit 命中 / End 结束 / Reveal 展示 / Ante 投注 / Limited Ante 限定投注 / Whenever 每当 / Ongoing 常驻
- `当`＝一次，`每当`＝多次；`Whenever` 短语拆到 condition 时正文仍用「每当」
- 数值符号原样：`+2`、`1-3`、`2~6`、`+X`；中文与数字间加半角空格（`前进 1`、`+2 威力`）

## 四、审计（必须全绿）

```bash
python .agents/skills/battlecon-zh-translate/scripts/audit_zh.py \
  --zh "json-db/zh/01WAR/0102 Cherri Seneca" \
  --en "json-db/en/01WAR/0102 Cherri Seneca"
```

判定：
- ERROR：键序错、白名单外字段被改、effects 非 text 子字段变动、en 数字缺失、标签序列不等、英文残留（去标签后 `[A-Za-z]{2,}`）、JSON 非法
- WARN：zh 多出数字（量词数字化预期）、标签次序因中文语序调整（计数相等）

另跑 `python _verify_dir.py check`，exit 0。

## 五、交付

- 汇报：改了几档、译名出处、`[blank]/[待核]` 清单、审计结果、备份路径
- 未提交（提交须用户明确要求，格式「行NNN: 摘要」）
- 台账：`rulebook/待核拟译卡名表.csv` 追加行（id/系列/角色/卡类/英文名/中文名/状态/依据/日期）
- **用户对 DEV 译文的改正来源一律记作「官方来源」**（2026-12-03 用户定规）：台账状态/依据、对照表来源栏均照此写；赤鸮/旧zh/网络只作线索，不入来源栏。不改 JSON `source` 封闭值。

## 六、禁用与反例

- 不参考 `BattleCon解包/zh_old/`（旧 zh 手录），除非用户明确指示
- 赤鸮（`【赤鸮】官方中文权威内容`，3.5 级部分覆盖）只作译名线索，不作对齐源；2026-12-03 用户放宽：**人名/地点/风格等风味汉化可查** `rulebook/赤鸮用词库对照_已覆盖.csv`、`赤鸮覆盖变更清单.csv`、`赤鸮散词需人工清单.csv`；规则术语/卡面效果/数值仍以官方规则书为第一准则，不得用赤鸮覆盖。表内笔误（如 `Stun the Opponent`→「眩晕免疫」）须人工识别
- 只有 DEV 是官方中文实卡（封闭，文本只进不出）；WAR 等非 DEV 不受实卡封闭约束
- 展示层（`name`/`full_name`/文件名）不反复校准；`id` 定身份、json 内容定价值，工时优先投在 `text`/`effects`/数值/引用
- 不要把整篇卡库语料喂给本地模型（v3 全文喂入导致退化）；逐角色摘要级
- 修复字符串用 en 子串定位，禁 `en[:20]` 硬切
