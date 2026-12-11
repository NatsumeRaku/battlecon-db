# 术语体系（profiles）

> 2026-12-11 建立。目的：把「全库公共规则」与「BCO 专用规则」分开，避免 BCO 术语污染 01–07，也避免全局搭配表误判 BCO 卡文。

## 文件

| 文件 | 作用 |
|---|---|
| `profiles.json` | 机读 profile 定义：树、号段、目录、来源、翻译来源、名前缀、Fighter 的 `bco_id`、零改动 glob。 |
| `core.md` | 全库公共术语层（除 BCO）。 |
| `bco.md` | BCO 专用术语层与 P1/P2 规则。 |
| `bco/terms.json` | BCO 机读术语；只供 `check_terms.py --profile bco`。 |
| `bco/id_map.json` | BCO 原生 id → 仓库 11 号段 id 的已核验映射；无核验不占位。 |
| `bco/verify.json` | P2 逐卡核验来源、字段、日期、缺失项。当前状态：`blocked_at_p1`。 |

## 用法

```bash
# 全库（BCO 按 bco profile 校验）
python scripts/validate_json.py --strict

# 只查 BCO
python scripts/validate_json.py --profile bco

# 全局用语（默认已排除 BCO）
python scripts/check_terms.py

# BCO 专用用语
python scripts/check_terms.py --profile bco

# BCO 范围/号段/名前缀/零改动
python scripts/check_bco_scope.py
```

## 边界

1. **BCO 不参与全局术语检查**：`check_terms.py` 默认跳过 `11BCO`；只有 `--profile bco` 才读 `bco/terms.json`。
2. **BCO 不参与全局术语表**：BCO 专有词不进 `convention/官方搭配表.json`、`convention/机制名对照表.json`。
3. **01–07 零改动**：BCO 工作不得改写 `json-db/{en,zh}/0[1-7]*`；`check_bco_scope.py` 会按 git 基线检查。
4. **BCO 资产只进** `docs/assets/bco/`。
5. **旧角色 BCO 版按全新角色录入**：卡文/数值只取 BCO 自己的资料；桌面版只记 `bco/id_map.json` 的 `counterparts` 对照，不建立依赖，不互转录。
6. **P2 试点**：`Ø Seven`（1101）、`Cyber Hikaru`（1102）、`Cyber Eligor`（1103）、`Cyber Sarafina`（1104）、`Cyber Luc`（1105）、`Cyber Magdelina`（1106）、`Cyber Riflam`（1107）；逐卡来源与字段见 `bco/verify.json`。
