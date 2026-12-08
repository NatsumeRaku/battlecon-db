# 08 · 交接验收记录（2026-12-09）

> 接手后按 `HANDOVER.md` §2 跑的第一轮验收。命令都在仓库根执行；结果用来校正 01–07 里过时的数字。

## 1. 版本基线

- 仓库 HEAD：`7518470c`（`main`，2026-12-09 00:53；验收基线为 `dff29696`）。
- `origin/main` 与本机同步；`git status` 只剩本轮改动 + 未跟踪的 `_work/`（历史证据，已忽略）。
- 运行时：Python 3.12.1、Node v24.14.0、git 2.56.0.windows.4；细节见 `07-env.md`。

## 2. 校验与审计

| 命令 | 2026-12-09 结果 |
|---|---|
| `python scripts/validate_json.py --strict` | **3358 个文件，违规 0** |
| `python scripts/zh_text_audit.py` | **A1–A6 全 0**（0235 的 12 处 A1 经 `[核验授权:0235]` 修复；010405 的 A3 已修） |
| `python scripts/check_terms.py` | **R1 1**（022601b「展示的架势」，疑似误报）；R2/R2b/R3/R4/R5 0 |
| `python scripts/check_flavor.py` | 325 条 flavor 审计，**10 条**（DEV 只记录 2 / 可执行 8） |

规模（JSON 文件数，含斗士/塔盒/立像）：`en` 1626、`zh` 1560、`zh-diy` 172；立绘 105 张 WebP（101 位斗士 + 4 张 DIY）；台账最后一行 603。

## 3. CI 与线上

- 交接前的最新成功 run：`48099611208`（commit `507ee6ed`，2026-12-08T15:56Z），页面 `buildSha=507ee6e`、`builtAt=2026-12-08T15:56:12Z`，与线上一致。
- 交接提交 `7518470` 的 run `48111592322`：**success**；线上 `buildSha=7518470`、`builtAt=2026-12-08T16:53:59Z`，锁检查修复已过 CI。
- 交接文档的三个 commit（`f059a2f2`/`5a370813`/`dff29696`）只动 `HANDOVER.md` 与 `handover/`，**不触发** Pages workflow（路径过滤：`json-db/**`、`docs/**`、`scripts/**`、`convention/**`、`_build_index.py`、workflow 自身）。
- 失败 run `48098620570`（commit `dd456a28`）：锁检查误报（P12），实际 diff 只有 `intro_zh` / `quote_on_box_zh`，没有锁定字段变更。随后 `507ee6ed` 是网页提交，`--base HEAD~1` 只比较最后一次提交，所以放行了上一提交并部署——这正是 P13 的绕过口子，已记入待办。

## 4. 锁检查回归

- `python scripts/check_verified_lock.py --base 2668db19` → exit 0（修复前会误报 0206/0229/0234 的 `name, name_zh`）。
- 临时 worktree 删除 0211 的 tuckbox → 修复后 exit 1，报 `0211 ... :: file deleted`；测试 worktree 已删除。
- 本提交改了 `scripts/check_verified_lock.py`，触发 build-index `48111592322` 并已 success（见 §3）。

## 5. 工作区整理

- `docs/assets/style2/` 的 5 张未跟踪 PNG 与已跟踪文件字节相同（`panel-blue`=`tb-blue`、`panel-orange`=`tb-orange`、`panel-red`=`tb-red`、`panel-yellow`=`tb-yellow`、`panel-gray`=`panel2`），已删除；`stat-l-val-power.png` 无引用，移入归档。
- 根目录 44 个预览 HTML、33 张截图、3 份旧模板、`_files.json`/`_loc.txt`/`_joblog.zip` 移入 `_retired/2026-12-09-scratch/`；根 `_plans/handover` 旧草稿移入 `_retired/2026-12-09-handover-draft/`，原路径留 README 指向本目录。
- `nohup.out`（12-07 本地预览日志）已删；`_work/` 是台账多行引用的历史证据，保留本地并加入 `.gitignore`，不入库。

## 6. 结论

环境通，数据 0 违规，中文层 A1–A6 全 0；可以直接从 `05-todo.md` A1（0216/0236 补拍转录）开始。0235 的 12 处英文 `condition` 已按用户授权修复（`[核验授权:0235]`，台账行 604），不再是阻塞项。
