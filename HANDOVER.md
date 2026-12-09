# BattleCON 卡库 · 交接说明

> 交接时间：2026-12-09　|　代码仓库：`battlecon-db`（本地目录名仍是 `battlecon-diy-zh`）
> 线上：<https://natsumeraku.github.io/battlecon-db/>
> 详细分册见 `handover/`（已入库）：`01-data.md`（数据）、`02-web.md`（网页）、`03-infra.md`（基建）、`04-pitfalls.md`（踩坑）、`05-todo.md`（未完成）、`06-history.md`（大事记）、`07-env.md`（本机环境）、`08-verify.md`（2026-12-09 验收记录）、`09-app-plan.md`（APP 接入与结构整理计划）、`10-photo-list.md`（0216/0236 待补拍卡表）、`11-card-audit-plan.md`（bold/UA/疑点/_back 核验计划）。

---

## 1. 这是什么

BattleCON（桌游）的**中英双语卡牌数据库 + 查询站**。数据在 `json-db/`，站点由 GitHub Actions 从模板构建后发布到 GitHub Pages。

三棵树，同一套 schema：

| 树 | 内容 | 说明 |
|---|---|---|
| `json-db/en` | 英文卡（官方英文实卡 / TTS 图转录） | 事实基准 |
| `json-db/zh` | 中文卡（官方中文实卡转录 + 非 DEV 汉化） | 与 en 同构、同 id |
| `json-db/zh-diy` | 玩家自制（STS / 街霸 / 杀戮尖塔等） | 非官方，单独标注 |

规模（2026-12-09）：`en` 1626 个 JSON、`zh` 1560 个、`zh-diy` 172 个（均含斗士/塔盒/立像）；站点 3034 条 id、101 位斗士；立绘 105 张（101 位斗士 + 4 张 DIY），均为 650×950 WebP。

> App 接入建议见仓库根 `APP接入建议-2026-12-09.md`；实际契约以 `D:\BattleConProject\_shared\battlecon\app-export.schema.json` 为准（camelCase、id 对象、`{zh,en}` 本地化）。DB 侧生成 `_shared\battlecon\app-export.json`（`python scripts/export_app.py --shared`，默认全量；`--pilot` 只导 0202/0206 试点），App 读它跑 `npm run import`；样例在 `handover/app-export.sample.json`，线上包在 `app-export.json`。卡图路径由顶层 `assetRoot` + `cards[].images.art/thumb` 提供。0206 的 zh `name` 仍是 `Cairngort`（锁定未改），en 已是 `Rexan`；导出层用 `shortName={zh:雷克森,en:Rexan}` 覆盖显示。

## 2. 五分钟跑起来

```bash
cd battlecon-diy-zh                # 仓库目录（名字是历史原因，未改）
python scripts/validate_json.py     # 全库校验，应输出「违规 0 条」
python scripts/validate_json.py --strict   # CI 用的严格模式
python -m http.server 8790 --directory docs  # 只预览旧构建产物
```

真正改网页要改 **模板**（`docs/_index_template.html` 等），构建由 CI 做（见 §4），**不要在本地跑 `_build_index.py` 当交付**（本地跑只用于自己看效果）。

## 3. 三条铁律（违反会直接污染数据）

1. **DEV = 官方中文实卡，只准照卡面转录，不准重译/润色**。缺文本时留空并标 `[待核]`，不要自己译。
2. **en 与 zh 必须同一写者**（同一批次里同步），否则两棵树会漂移。
3. **已核验斗士锁定**：`convention/斗士核验状态.json` 里登记过的斗士（当前 0202/0206/0211/0214/0229/0230/0234/0235），其卡面文本（`name`/`name_zh`/`flavor`/`flavor_zh`/`effects[].text|effect|condition`）**禁止改动**；即使用户口头要求，也要先单独确认并写进提交信息 `[核验授权:<id>]`，CI 的 `check_verified_lock.py` 才会放行。

完整规范以 `AGENTS.md`（会话须知）+ `convention/` 为准；本文件只负责「交接视角的现状与坑」。

## 4. 提交与发布

- 提交用 `commit` 工具（DSH 插件 `dsh-commit`）：自动跑校验/用语审计/台账行号，只暂存指定文件，push 带 HTTP/1.1 重试。
- push 必须走本机代理（直连 GitHub 会 502 / schannel 握手失败）：
  `git -c http.proxy=http://127.0.0.1:7897 -c http.version=HTTP/1.1 push origin main`
  若 schannel 仍握手失败，加 `-c http.sslBackend=openssl`（2026-12-09 实测有效）。
- 台账 `战链json-db标准化修改表-2026-11-23.md`：每次改库追加一行，**行号 = 当前最大 + 1，不复用**（当前到行 605）。
- CI（`.github/workflows/pages.yml`）在 push 到 main 时：schema 严格校验 → 用语审计（报告）→ 风味审计（报告）→ 锁检查 → `_build_index.py` → `scripts/export_app.py`（生成 `docs/app-export.json`）→ 发布 Pages。

## 5. 交接时必须知道的三件事

1. **本地目录名 ≠ 仓库名**（`battlecon-diy-zh` vs `battlecon-db`）。所有脚本已改为「以自身位置推导仓库根」，不要再写死目录名——CI 曾因此连续失败（见 `handover/04-pitfalls.md` P1）。
2. **立绘系统是独立的**：`docs/assets/figures/` 放 650×950 WebP，`manifest.json` 登记 kind（`art`/`card`），另有 `artpos.json` 是按旧图拟合的定位参数，重切过图之后对不上（见 `handover/02-web.md` §5）。
3. **前台/数据分工已弱化**：早期约定「前端不提交」，现在实际由 lead/数据会话统一提交；接手后建议沿用「一个写者 + 提交前 `git status` 冷静期」。

## 6. 当前未完成（详见 `handover/05-todo.md`）

- `0216 Havoc` / `0236 Udstad` 两位 Boss 的 **44 张卡在 zh 树里还不存在**（只有 fighter + 立像），需要实卡照片转录，**不要用翻译填**。
- 立绘：101 张已入库，但 `artpos.json` 与新图不匹配；browse 卡框是否裁掉英文名条，前端仍未落地。
- DIY 其余三系列（22ST2/23SF6/24WWA/25STD）尚无立绘。
