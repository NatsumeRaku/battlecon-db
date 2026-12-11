# core · 全库公共术语层

> 生效：2026-12-11。适用：除 BCO 外的 `json-db/en`、`json-db/zh`、`json-db/zh-diy`。
> BCO 不在本层内；BCO 条目只看 `bco.md` 与 `bco/terms.json`。

## 1. 存储层与显示层

- JSON 的键名、卡类、时点、背景、来源使用存储层封闭值；中文显示名只放显示层（`convention/显示对照表.json`），不写进存储键。
- 卡类、时点、背景、来源的封闭值以 `convention/值域表.md`、`convention/时点词表.md`、`convention/来源值域.md`、`convention/中英译名对照表.md` 为准。
- 英文文本只录官方英文原文，禁止回译；中文文本按已登记译名与句式规范处理。

## 2. 全局术语

- 全局搭配表：`convention/官方搭配表.json`。
- 机制名对照：`convention/机制名对照表.json`。
- 本层新增术语必须先登记到上述文件与《中英译名对照表》，再改库。

## 3. 与 BCO 的边界

- BCO 有独立的 `BCO Official` 来源、`BCO Project` 中文翻译来源、`Cyber / 赛博·` 角色名前缀和 BCO 专用术语表。
- 全局术语表不收录 BCO 专有词；BCO 专有词只进 `bco.md` 与 `bco/terms.json`。
- `check_terms.py` 默认排除 BCO；需要检查 BCO 时显式使用 `--profile bco`。

## 4. 校验入口

```bash
python scripts/validate_json.py --strict
python scripts/validate_json.py --profile bco
python scripts/check_terms.py
python scripts/check_terms.py --profile bco
python scripts/check_bco_scope.py
```
