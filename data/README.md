# 数据目录

| 路径 | 数据性质 | 维护方式 |
|---|---|---|
| `cards/en/`、`cards/zh/` | 官方系列的现有录入记录 | 按原始证据与已确认范围编辑，保留 ID |
| `cards/zh-diy/` | 原创扩展的旧格式记录 | 保留作者版本与设计边界，不套用官方字段约束 |
| `provenance/identity-map.json` | 资料条目、内容包与中英候选关系的生成投影 | 由 `scripts/catalog.py --write` 重建 |
| `provenance/content-versions.json` | 人工维护的内容包和版本信息 | 依据证据更新；未知版本保持空缺 |
| `provenance/validation-baseline.json` | 已登记的具体数据错误 | 逐项记录，不用错误总数代替问题身份 |
| `provenance/id_note.json` | 按旧 ID 保存的库外备注 | 通过备注工具维护，旧键仍需核对 |
| `provenance/verification/` | 人工鉴别快照与索引 | 用户确认后才登记或更新 |
| `provenance/evidence/`、`pending/`、`translations/`、`indexes/` | 来源、修订记录、待核资料、候选译文和地址索引 | 保留历史性质与来源定位 |
| `provenance/archives/` | 原有卡库压缩快照 | 历史证据，不参与当前卡牌载入 |

`cards/` 是现有录入原件；生成索引不复制效果正文，不形成第二套人工编辑的卡库。索引中的资料引用不等于已经确认的永久规则实体 ID。

语言、印刷版本、规则版本和译文性质分别记录。索引格式版本只描述索引结构，不代表游戏规则版本。未知信息不根据文件日期或来源标签推定。

`cards/` 当前有 2927 个 JSON：英文 1387、中文 1387、DIY 153。原 `json-db/` 布局已迁入此处，后续上游资料的新增、同步及身份归位见[整合记录](../docs/history/2026-12-04-上游修复整合.md)。建库初期英文说明与旧 ZIP 保存在来源资料中，不参与当前卡牌输入。

中英 ID 覆盖一致不表示翻译完成。DEV 尚有 466 个中文树条目缺少 `name_zh`；未完成汉化条目及新增标记物保留英文，范围见[待核清单](provenance/pending/dev-translation-review.csv)。

具体契约见[当前数据定义](../docs/data/数据定义.md)与[身份和版本](../docs/data/身份与版本.md)。验证入口为 `python3 -B scripts/validate.py`；索引更新是独立、显式的写操作。
