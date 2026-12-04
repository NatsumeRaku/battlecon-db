# 验证与维护

## 统一入口

资料验证工具使用 Python 3.9 及以上版本的标准库；规则核心检查使用 Node.js 22.12 及以上版本及项目锁定的开发依赖。首次使用先在仓库根目录执行 `npm ci`，常规变更执行：

```bash
python3 -B scripts/validate.py
```

入口依次检查维护工具回归测试、TypeScript 类型及 Vitest 场景、卡库结构与跨语言关系、已登记错误、资料索引、人工鉴别基线和现行文档链接。不更新仓库中的原件、索引或基线。TypeScript 检查调用一次 `npm run check:engine`，覆盖裁判、内容包、联机协议及服务端；该脚本不回调 Python 统一入口。

缺少 Node.js、npm 或本地开发依赖时，该阶段失败并提示 `npm ci`。验证不自动安装软件，也不会把缺少依赖解释为跳过。`run_validation(run_tests=False)` 仅供 Python 内存测试跳过子测试，命令行入口始终运行全套检查。

默认模式允许精确登记的未决数据错误继续存在，并将它们明确列出。本次整合已解决 `010611` 的名称、数值与双面关联差异，当前卡库结构及跨语言共享字段审计错误为零。

严格检查执行：

```bash
python3 -B scripts/validate.py --strict
```

严格模式遇到任何已知或新增卡库错误均返回非零，并运行与默认模式相同的 TypeScript 检查。原 `010611` 冲突不再作为放行项；翻译待核和来源性质待核仍应单独报告。

## 规则核心检查

```bash
npm run typecheck
npm test
npm run check:engine
```

前两项分别检查 TypeScript 类型和 Vitest 场景；第三项顺序执行两者。场景测试覆盖少量明确绑定的规则机制，验收范围见[对战软件架构](design/BattleCON_对战软件架构.md)。卡库结构检查、翻译审校和对局规则测试各自验证不同对象。

## 浏览器原型检查

```bash
npm run build
npm start
```

构建检查服务端编译和网页打包；启动后在两个新标签页分别加入不同座位，按[本地双浏览器检查](design/浏览器联机原型.md)验证隐藏选牌、状态同步、刷新重连及终局。自动化测试与真实浏览器检查分别报告，单元测试通过不替代网页操作验证。

## 错误基线

`data/provenance/validation-baseline.json` 逐项记录错误代码、文件路径和具体内容。新增错误即使与原错误数量相同，也不能通过。已解决项单列提醒，基线不自动刷新。

发现新问题后先查证原因。只有明确决定暂时保留某项问题时，才依据授权更新对应条目和说明；不得用通配类别或错误总数扩大放行范围。修复卡牌后同步复核身份索引及已解决的基线项。

语言覆盖不完整、占位条目、名称排版差异和 DIY 旧字段单列待核。它们不被等同于转录错误，也不因此升级为已核验或已实现内容。

## 翻译语义审校

JSON 解析、ID、共享字段及引用检查通过，不证明中文正文保留了原文的条件、数量、对象、可选性和否定。当前 DEV 中 466 个中文树条目尚缺 `name_zh`，未完成汉化资料及新增标记物印字保留英文待核；范围见[DEV 翻译清单](../data/provenance/pending/dev-translation-review.csv)。清单是待审入口，不是逐句通过记录。

本次采纳与保留范围见[整合记录](history/2026-12-04-上游修复整合.md)。后续翻译修订应分别记录语义复核与结构检查结果，不能以一种检查替代另一种。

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
