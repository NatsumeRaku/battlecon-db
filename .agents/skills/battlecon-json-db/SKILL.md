---
name: battlecon-json-db
description: 维护 BattleConDB 的 json-db 条目。三种场景：①标准化现有 JSON（键序/值域/id/引用/换行/禁备注），②从 TTS 卡图新增条目（配合 battlecon-card-classify 技能先切图识别，再四步验证卡名与数值后入库），③从规则书/Wiki/RulesPal/用户口述文本新增条目（先判来源与实卡佐证，无图列虚卡挂账，有据才建条目）。涉及"改 JSON / 补录 / 标准化 / 键序 / 值域 / 核查完整性 / 从卡图或文本新增卡"时使用。
agent_created: true
---

> **2026-12-05 更新**：schema 与值域以 `.agents/skills/_shared/current-schema.md` 及库内实际 JSON 为准。本文件若与 `battlecon-diy-zh/convention/` 冲突，以 `convention/` 为准；旧中文键示例已作废。

# BattleConDB JSON 维护

## 适用对象

仓库根：`D:/BattleConProject/BattleConDB/battlecon-diy-zh`（下列相对路径均以此为准）。

| 树 | 规范强度 |
|---|---|
| `json-db/en/` | **完全规范**：键序表、值域表、id 主键、封闭字符全部强制 |
| `json-db/zh/` | 中文树，结构与 en 同构，术语与翻译另按 `convention/中英译名对照表.md`；不套用 en 键序；唯一键序锚点：`name_zh` 紧随 `name`（仅 zh 树，见 `convention/键序表.md`） |
| `json-db/zh-diy/` | DIY，暂不纳入本技能自动化 |

**默认只动 en 树**。动 zh/zh-diy 前必须用户明确指令，并在报告中单列。

## 第一准则（不可覆写）

**官方规则书是第一准则。** 与任何拟合、记忆、社区译文冲突时，以官方规则书/官方实卡为准。来源优先级见 `references/complete-rules.md` §1。

## 三条工作流（按用户意图路由）

| 意图 | 流程 |
|---|---|
| 标准化 / 修复 / 核查 / 键序值域调整 | `references/workflow-standardize.md` |
| 从 TTS 卡图新增（用户会同时提到 `@battlecon-card-classify`） | `references/workflow-tts-add.md` |
| 从规则书/Wiki/RulesPal/用户口述文本新增 | `references/workflow-text-add.md` |

三路共用同一条底线：**先判来源 → 后动库；先备份 → 后写入；写完必核查；核查结果必须上报。**

## 每次动库前必过

1. 读 `references/complete-rules.md`（完全规则：铁律、id/键序/值域/时点/数值/符号/来源/占位）。
2. 确认目标树与范围。用户说"仅 en"就绝不碰其他树。
3. 检查鉴别锁定：`python _verify_dir.py check`；已鉴别目录只读，出现 `◐` 原样呈报，不自行修复。
4. 备份到 `BattleConDB/backup/<操作>_<YYYYMMDD_HHMM>/`，保留相对目录结构。
5. 只按明确指令写入。**禁止私自补键、补值、猜测、回写禁存字段。**

## 写库格式（en 树强制）

- `json.dump(obj, indent=1, ensure_ascii=False)`，文件末尾一个 `\n`。
- 键顺序按 `convention/键序表.md`；未知键先登记锚点，不得直接写。
- `id` 为主键，且必须与文件名前缀完全一致：Fighter 四位、卡六位、同一物理卡背面加 `b`。
- `component_list` / `linked` 只存 id；`component_list` 按字符串字典序（b 紧贴对应非 b）。
- `linked` 只有 `side`(`face`/`back`) 与 `id` 两个键，目标必须存在。
- JSON 内禁任何备注字段（`notes`/`note`/`备注`/`remark`/`memo`/`comment`）；备注入 `convention/id_note.json`，`python scripts/note.py audit` 复核。

## 标准核查

每次写库后运行（脚本见 `scripts/`）：

```bash
python scripts/db_audit.py <db_root>
```

核查项：解析错误、重复键、末尾换行、键序、id 格式/重复/文件名一致、`component_list` 悬空/有序、`linked` 悬空、crest 越界、N/A 越界、备注字段、中文残留、图形字符残留、时点值域。

**报告必须列出具体档数与样例，不能只说"通过"。** 未修复项明确标注"已知待核"。

## 收尾

- 追加简短日志到 `.workbuddy/memory/<YYYY-MM-DD>.md`（append-only）。
- 未获用户明确指令不得 git commit / push。

## 资源

- `references/complete-rules.md` — 完全规则全集（改库前必读）
- `references/workflow-standardize.md` — 标准化流程
- `references/workflow-tts-add.md` — TTS 卡图新增流程
- `references/workflow-text-add.md` — 文本新增流程
- `scripts/dbcore.py` — 键序、值域、id、写盘等公共函数
- `scripts/db_audit.py` — 只读完整性核查
- `scripts/db_apply.py` — 按键序安全写入（接受 patch，自动备份，禁未知键）
