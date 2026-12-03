# 验证与维护

## 统一入口

验证工具使用 Python 3.9 及以上版本的标准库。常规变更执行：

```bash
python3 -B scripts/validate.py
```

入口依次检查工具回归测试、卡库结构与跨语言关系、已登记错误、资料索引、人工鉴别基线和现行文档链接。不更新仓库中的原件、索引或基线；回归测试只在临时目录中创建夹具。

默认模式允许精确登记的未决数据错误继续存在，并将它们明确列出。当前登记的是 `010611` 的名称、数值、双面关联三项差异。它们仍是错误，不代表相关内容可直接装配到引擎。

严格检查执行：

```bash
python3 -B scripts/validate.py --strict
```

严格模式遇到任何已知或新增卡库错误均返回非零。当前默认模式可通过，严格模式会因上述三项冲突失败。

## 错误基线

`data/provenance/validation-baseline.json` 逐项记录错误代码、文件路径和具体内容。新增错误即使与原错误数量相同，也不能通过。已解决项单列提醒，基线不自动刷新。

发现新问题后先查证原因。只有明确决定暂时保留某项问题时，才依据授权更新对应条目和说明；不得用通配类别或错误总数扩大放行范围。修复卡牌后同步复核身份索引及已解决的基线项。

语言覆盖不完整、占位条目、名称排版差异和 DIY 旧字段单列待核。它们不被等同于转录错误，也不因此升级为已核验或已实现内容。

## 身份与版本索引

只读检查：

```bash
python3 -B scripts/catalog.py
```

修改卡牌原件或路径后，显式重建生成投影：

```bash
python3 -B scripts/catalog.py --write
```

该命令只重建 `identity-map.json`，不覆盖人工维护的 `content-versions.json`，也不修改卡牌原件。未知版本保持空缺；中英同号只建立候选关系，不自动合并实体。

## 单项检查

```bash
python3 -B -m unittest discover -s tests -v
python3 -B scripts/check_db.py
python3 -B scripts/note.py audit
python3 -B scripts/verify_dir.py check
```

`check_db.py --json` 可输出完整审计清单。检查器不负责判断卡面语义、原始出处真实性或卡效实现正确性。

`note.py get/set/del/list/find/where` 维护库外备注；仅 `set/del` 写入台账。鉴别登记的 `mark/unmark/index` 是显式写操作，具体约定见[人工核验](data/人工核验.md)。

## 自动化边界

退出码 `0` 表示对应检查满足其声明条件，`1` 表示检查失败，命令行参数错误返回 `2`。默认验证通过与卡库没有未决问题是不同的结果，报告应同时保留两者。

当前提供本地统一入口，尚未建立或运行远端持续集成。将来接入 CI 时应调用同一入口，避免维护另一套规则。
