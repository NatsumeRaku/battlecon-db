# 译名对照表（按来源维护）

> 生成：2026-12-07 01:14 · 脚本 `_plans/scripts/name_tables.py` · 权威顺序：台账 `译名来源.json` > `_plans/translation-source-coverage-refined.csv`

| 表 | 文件 | 行数 | 含义 |
|---|---|---|---|
| 官方 | [官方.csv](官方.csv) | 612 | 官方实卡 / 官方规则书译文，唯一标准 |
| 赤鸮 | [仅赤鸮.csv](仅赤鸮.csv) | 116 | 差集：仅赤鸮有译文、尚无官方来源 |
| 社区 | [社区.csv](社区.csv) | 83 | 社区译文（非赤鸮、非官方）；目前为空，待补 |

## 维护规则

1. 新增/改名先写 `convention/译名来源.json` 台账（key=`zh:<id>:<field>`，source ∈ 官方/赤鸮/社区/拟定，附 note 依据）；
2. 再跑 `python _plans/scripts/name_tables.py` 重生成三张表，不手改 CSV；
3. **拟定（1120 行）不进这三张表**：它表示我们自己拟的译名、默认状态，只作为差集以外的存量；
4. 社区表当前 0 行：库内还没有「非赤鸮的社区译文」被采纳；一旦引入，来源写 `社区` 并补 note。


## 相关对照表（其他用途，不在本目录）

| 文件 | 用途 |
|---|---|
| `convention/中英译名对照表.md` | 存储层键名/封闭值域的中英对照（schema 层） |
| `convention/en目录与角色名对照表.md` | en 目录名 ↔ 角色中英文名 |
| `convention/机制名对照表.csv/.json` | 机制/关键词的中英对照 |
| `convention/载体卡类对照表.md` | 卡类（载体）中英对照 |
| `convention/规则书条款对照.md` | 规则书条款中英逐条对照 |
| `rulebook/待核拟译卡名表.csv` | 拟定译名的原始记录（本三表的输入之一） |

字段：`id / 系列 / 字段 / 英文 / 中文 / 来源 / 状态 / 依据`；en 列取自 `json-db/en` 同名 id 的 `name|title|full_name`。
本次生成中英文缺失 0 行（仅影响 en 列，rows 仍保留）。
