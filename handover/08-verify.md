# 08 · 交接验收记录（2026-12-09）

> 接手后按 `HANDOVER.md` §2 跑的第一轮验收。命令都在仓库根执行；结果用来校正 01–07 里过时的数字。

## 1. 版本基线

- 验收时 HEAD：`7f382c28`（`main`，2026-12-09 01:17；之后仅文档提交，页面 build sha 仍 `7f382c2`；验收基线为 `dff29696`）。
- `origin/main` 与本机同步；`git status` 只剩本轮改动 + 未跟踪的 `_work/`（历史证据，已忽略）。
- 运行时：Python 3.12.1、Node v24.14.0、git 2.56.0.windows.4；细节见 `07-env.md`。

## 2. 校验与审计

| 命令 | 2026-12-09 结果 |
|---|---|
| `python scripts/validate_json.py --strict` | **3358 个文件，违规 0** |
| `python scripts/zh_text_audit.py` | **A1–A6 全 0**（0235 的 12 处 A1 经 `[核验授权:0235]` 修复；010405 的 A3 已修） |
| `python scripts/check_terms.py` | **R1–R5 全 0**（022601b「展示的架势」已把「展示」登记为「架势」允许动词） |
| `python scripts/check_flavor.py` | 325 条 flavor 审计，**2 条**（均为 DEV 只记录：0208/0209 英文残留，待官方中文源；可执行 0） |

规模（JSON 文件数，含斗士/塔盒/立像）：`en` 1626、`zh` 1560、`zh-diy` 172；立绘 105 张 WebP（101 位斗士 + 4 张 DIY）；台账最后一行 605。

## 3. CI 与线上

- 交接前的最新成功 run：`48099611208`（commit `507ee6ed`，2026-12-08T15:56Z），页面 `buildSha=507ee6e`、`builtAt=2026-12-08T15:56:12Z`，与线上一致。
- 交接提交 `7518470` 的 run `48111592322`：**success**；线上 `buildSha=7518470`、`builtAt=2026-12-08T16:53:59Z`，锁检查修复已过 CI。
- 0235 提交 `99516381` 的 run `48114545835`：**success**；线上 `buildSha=9951638`、`builtAt=2026-12-08T17:08:19Z`，`[核验授权:0235]` 锁检查通过。
- APP 导出层提交 `7f382c28` 的 run `48116431923`：**success**；线上 `buildSha=7f382c2`，`app-export.json` 已发布。
- 交接文档的三个 commit（`f059a2f2`/`5a370813`/`dff29696`）只动 `HANDOVER.md` 与 `handover/`，**不触发** Pages workflow（路径过滤：`json-db/**`、`docs/**`、`scripts/**`、`convention/**`、`_build_index.py`、workflow 自身）。
- 失败 run `48098620570`（commit `dd456a28`）：锁检查误报（P12），实际 diff 只有 `intro_zh` / `quote_on_box_zh`，没有锁定字段变更。随后 `507ee6ed` 是网页提交，`--base HEAD~1` 只比较最后一次提交，所以放行了上一提交并部署——这正是 P13 的绕过口子，已记入待办。

## 4. 锁检查回归

- `python scripts/check_verified_lock.py --base 2668db19` → exit 0（修复前会误报 0206/0229/0234 的 `name, name_zh`）。
- 临时 worktree 删除 0211 的 tuckbox → 修复后 exit 1，报 `0211 ... :: file deleted`；测试 worktree 已删除。
- 本提交改了 `scripts/check_verified_lock.py`，触发 build-index `48111592322` 并已 success（见 §3）。
- 2026-12-09 进一步把 workflow 的 base 改为 `github.event.before`（覆盖整段推送），checkout 改为全历史；首推/手动运行回退 `HEAD~1`。

## 5. 工作区整理

- `docs/assets/style2/` 的 5 张未跟踪 PNG 与已跟踪文件字节相同（`panel-blue`=`tb-blue`、`panel-orange`=`tb-orange`、`panel-red`=`tb-red`、`panel-yellow`=`tb-yellow`、`panel-gray`=`panel2`），已删除；`stat-l-val-power.png` 无引用，移入归档。
- 根目录 44 个预览 HTML、33 张截图、3 份旧模板、`_files.json`/`_loc.txt`/`_joblog.zip` 移入 `_retired/2026-12-09-scratch/`；根 `_plans/handover` 旧草稿移入 `_retired/2026-12-09-handover-draft/`，原路径留 README 指向本目录。
- `nohup.out`（12-07 本地预览日志）已删；`_work/` 是台账多行引用的历史证据，保留本地并加入 `.gitignore`，不入库。

## 6. APP 导出层（阶段 B）

- `python scripts/export_app.py --check` → exit 0；全量按 id 合并 en/zh 后：**117 位斗士、1681 张卡、2266 条 effect，约 1.73 MB**（写入 `docs/app-export.json`）。
- 共享文件 `D:\BattleConProject\_shared\battlecon\app-export.json` 已切 **全量**：117 斗士、1681 卡；App `npm run import` 实测 merged 33 条、5 条 base-effect 警告（全量扩展中）。
- 卡图路径：顶层 `assetRoot` + `cards[].images.art/thumb`（相对 `assetRoot` 的 `tts_card/cards/sliced_by_code/...`）；无图卡为空对象。
- 2026-12-09 追加 App 契约：`cards[].flavor = {zh,en}`；顶层 `cardKit` + `docs/card-kit.json`（`version`/`assetHash`/资源根/`missingFigures`/`artposMissing`/`diyFigures`）。artpos 101/105，2101–2104 DIY 图未适配；12 个 DIY 斗士无立绘（`missingFigures`），不做补图。
- 线上地址：<https://natsumeraku.github.io/battlecon-db/app-export.json>（`schemaVersion=1`，CI 的 `docs/app-export.json` 为全量）。
- 契约已按 `_shared/battlecon/app-export.schema.json`：`fighters`/`cards` 是 **以 id 为键的对象**；`shortName` / `nameAliases` / `text` / `effect` 是 `{zh,en}`；`effects.optional` 恒为布尔。
- 适配器样例：`handover/app-export.sample.json`（与共享试点相同：0202/0206 + 000401/020204/020204b/020604/020604b）。
- `effectUid`（`card_id:eid`）全导出唯一；同卡内 `eid` 冲突 0，`id` 同树冲突 0，`componentList` 断链 0。
- **eid 不是全局唯一**：它是 `timing|effect` 的短哈希，相同效果跨卡共号；APP 必须用 `effectUid`。此条已写进 `APP接入建议-2026-12-09.md` 勘误与 `09-app-plan.md`。
- 0206 的 zh 树 `name` 仍是 `Cairngort`（en 已 `Rexan`）；因属已核验锁定文本未改，导出层用 `convention/app_aliases.json` 给出 `shortName={zh:雷克森,en:Rexan}` 与旧名别名。`shortName` 的 en 取 en 的 `name`、zh 取 zh 的 `name_zh`，0202 因此得到 `Alexian`。
- CI 的 `Export app data` 仍生成 `docs/app-export.json`（随 Pages 发布，不入 git）；`handover/app-export.sample.json` 入库作契约样例。

## 7. 结论

环境通，数据 0 违规；中文层 A1–A6 全 0，用语 R1–R5 全 0，flavor 可执行 0（剩 2 条 DEV F1 待官方中文源）。可以直接从 `05-todo.md` A1（0216/0236 补拍转录）开始。0235 的 12 处英文 `condition` 已按用户授权修复（`[核验授权:0235]`，台账行 604），不再是阻塞项；非 DEV flavor 引号已统一（台账行 605）。APP 侧已实测 `npm run import` 读 `_shared/battlecon/app-export.json`：Merged 7 entries、0 warnings；确认字段后再决定是否把 `shortName` / `deck` 落源库（阶段 C）。
