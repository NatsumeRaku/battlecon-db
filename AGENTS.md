# 协作约定

- 创建、修改或删除文件前先征求用户同意，按已确认范围执行。
- 使用标准、简洁的中文；起草、修改和审阅文字时遵循 `anti-defensive-writing` 技能。
- Markdown 中的公式使用公式环境，并检查实际渲染。
- 保全卡牌原件、规则转录、原创设计和来源证据。存疑内容记录问题与依据，保留未知状态。
- 卡牌原件位于 `data/cards/`。官方原文、译文、原创设计和程序规则分别维护。
- 数据定义见 `docs/data/数据定义.md`；资料身份、语言和版本见 `docs/data/身份与版本.md`。未经确认不把候选配对视为同一规则实体。
- 变更后运行 `python3 -B scripts/validate.py`。默认模式区分已登记待核与新增错误；`--strict` 要求卡库无已知错误。不得扩大基线来规避失败。
- 索引修改通过 `scripts/catalog.py --write` 显式生成，不手改生成投影。
- 人工核验数据位于 `data/provenance/verification/manifest.json`。涉及已登记目录时先检查；发现差异不自行修复或重置基线。
- 不执行历史补录脚本重建现库，不将旧战绩或评分作为规则依据。
- 不提交密钥和个人环境配置。暂存、提交、推送分别按用户明确指令执行。

`data/provenance/evidence/` 和 `docs/history/` 用于追溯；其中的旧路径、旧 ID 和会话原话不作为当前操作指令。当前入口为 `README.md`、`docs/README.md` 和 `docs/data/README.md`。
