# AGENTS.md — BattleCON 卡库（battlecon-db / battlecon-diy-zh）

本文件为本仓库会话入口。完整操作规程见 `常驻指令-v2.md`，交接现状见 `HANDOVER.md`。

## 1. 权威顺序与必读

- 冲突裁定：官方规则书（`rulebook/`）> `convention/` 封闭规范 > `常驻指令-v2.md` > `.agents/skills/`。
- 项目技能目录：`.agents/skills/`
  - `battlecon-json-db`：入库 / 标准化 / 校验
  - `battlecon-zh-translate`：en → zh 汉化
  - `battlecon-card-classify`：卡图分类与 OCR（注意部分 rapid 旧脚本待迁至 `_plans/scripts/ocr_paddle.py`）
  - `_shared/current-schema.md`：现行 schema 摘要

## 2. 核心红线

- **DEV 封闭**：`DEV` 系列为官方中文实卡转录，只准照卡面转录，不准重译或润色。
- **en / zh 同步**：涉及字段结构或非中文层差异时，先以 `en` 为准对齐到 `zh`，不独立改乱结构。
- **已核验斗士锁定**：`convention/斗士核验状态.json` 内斗士的卡面文本禁止擅自改动；确需修改须先确认并在提交信息写 `[核验授权:<id>]`。
- **不把私人本机配置写入仓库**：本机 GPU/硬件或自动化排班仅放用户全局配置，不写进公开仓库文档。

## 3. 常用校验与交付

```bash
python scripts/validate_json.py          # 全库校验
python scripts/validate_json.py --strict # CI 严格模式
```

- 改库前先备份至 `BattleConDB/backup/`；未获明确指令不执行 `git commit` / `push`。
- 阶段结束更新 `HANDOVER.md` 与 `战链json-db标准化修改表-2026-11-23.md`（若改库）。
