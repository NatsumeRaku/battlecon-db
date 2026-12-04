# BattleCON 数字化系统

项目目标是由程序执行合法性检查、效果结算、流程推进和对局统计，让玩家专注策略选择，并支持扩展内容和卡牌语言替换。

当前实现包含 TypeScript 独立规则核心和本地浏览器双人联机原型，以 v4.2 双人规则裁定首批 Cadenza、Hikaru Sorayama 角色包。React 网页与 Node.js 房间服务由同一进程托管，房间暂存于内存；PostgreSQL 存档按后续阶段接入。启动与双人检查见[浏览器联机原型](docs/design/浏览器联机原型.md)，总体设计见[对战软件架构](docs/design/BattleCON_对战软件架构.md)。

## 目录

| 路径 | 职责 |
|---|---|
| `data/cards/` | 卡牌录入原件；保留 en、zh、zh-diy 三树及现有 ID |
| `data/provenance/` | 出处、核验、身份映射、内容包版本记录及历史资料 |
| `packages/content/` | 资料读取、来源定位及可执行定义的显式绑定 |
| `packages/engine/` | 无界面规则裁判、玩家视图、选择请求及场景测试 |
| `packages/rulesets/` | 基础招式、变招及首批角色的规则定义与来源绑定 |
| `packages/protocol/` | 房间、座位、选择请求及公开展示资料的共享协议 |
| `apps/server/` | 本地房间、认证连接、裁判调用及网页托管 |
| `apps/web/` | React 对战网页与中文卡牌展示 |
| `docs/rules/` | 规则书、公共招式、实卡转录 |
| `docs/data/` | 当前数据定义、录入约定及语言与展示资料 |
| `docs/design/` | 软件架构、原创卡牌设计、背景资料与研究笔记 |
| `docs/history/` | 整理和迁移记录 |
| `assets/` | 原始图片、字体与随附说明 |
| `scripts/` | 只读验证、索引生成及资料维护工具 |
| `tests/` | 资料工具和验证行为的回归测试 |

核心裁定、具体卡效和资料装配分别承担职责。测试牌用于隔离验证规则机制；角色包另以卡文、来源摘要和完整对局场景验收。卡库能够读取的资料与已经实现的内容分别统计。

## 开发与测试

构建并启动本地联机原型：

```bash
npm ci
npm run build
npm start
```

浏览器打开 `http://localhost:3000`，在两个新标签页分别创建和加入房间。刷新和短暂断线可以恢复当前服务进程中的对局；服务重启后需重新建房。开发模式及具体操作见[浏览器联机原型](docs/design/浏览器联机原型.md)。

使用 Node.js 22.12 及以上版本，在仓库根目录安装锁定的开发依赖，然后执行检查：

```bash
npm ci
npm run check:engine
```

`npm run check:engine` 运行 TypeScript 类型检查及 Vitest 场景测试；也可分别运行 `npm run typecheck` 和 `npm test`。引擎以玩家命令为输入，推进至下一次选择或终局，不依赖网页或数据库。接口和接入顺序见[架构文档](docs/design/BattleCON_对战软件架构.md)。

## 资料与数据

卡库共有 2927 个 JSON：英文 1387、中文 1387、DIY 153。中英条目的 ID 覆盖和共享结构已对齐，原 `010611` 身份冲突已归位；整合范围见[上游修复整合记录](docs/history/2026-12-04-上游修复整合.md)。

DEV 中有 466 个中文树条目尚缺 `name_zh`，未完成汉化的资料保留英文待核；新增标记物的英文正文也待译。待核范围见[DEV 翻译清单](data/provenance/pending/dev-translation-review.csv)。

- [资料导航](docs/README.md)：规则、设计和来源的入口。
- [当前数据定义](docs/data/数据定义.md)：实际字段、类型、关系和未知状态。
- [身份与版本](docs/data/身份与版本.md)：资料索引、语言记录、候选对应和未决版本。
- [人工核验](docs/data/人工核验.md)：登记册与基线的使用。

原文、译文、结构化短句和可执行规则分别管理。中文条目的来源性质需逐项确认；自然语言 `effect` 不表示该卡效已实现。

## 统一验证

资料验证使用 Python 标准库，规则核心验证使用已安装的 Node.js 开发依赖。在仓库根目录运行：

```bash
python3 -B scripts/validate.py
```

默认模式运行维护工具测试、TypeScript 类型检查、规则场景测试及资料检查，阻止新增错误，并单独报告登记在基线中的未决问题。缺少开发依赖时明确失败并提示 `npm ci`，验证命令不会自动安装软件。当前卡库审计未报告结构或跨语言共享字段错误；译文语义和来源性质仍需分别核对。

要求卡库不存在任何已知结构或身份错误时运行：

```bash
python3 -B scripts/validate.py --strict
```

严格模式遇到任何已知或新增卡库错误均返回非零，并运行相同的核心检查。两个入口均不重置核验基线或修复卡牌；结构检查通过不表示翻译或全部卡效实现已经验收。

## 更新资料索引

`data/provenance/identity-map.json` 是从原件生成的投影，不是手工维护的第二套卡库。修改卡牌或目录后，显式重建索引，再运行统一验证：

```bash
python3 -B scripts/catalog.py --write
python3 -B scripts/validate.py
```

内容包版本、人工核验和错误基线的更新分别需要事实依据；不得通过刷新文件掩盖新的身份冲突。维护命令和退出状态见[验证说明](docs/validation.md)。

旧实现和历史布局保存在 Git 中，清理记录见 [2026-12-04 清理记录](docs/history/2026-12-04-清理记录.md)，本轮目录调整见[工程准备记录](docs/history/2026-12-04-工程准备.md)。
