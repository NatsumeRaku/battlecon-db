# 07 · 本机运行环境快照

> 交接说明：本机是 Windows 10/11 + MSYS Bash 混合环境。下面这些都是**机器相关**、不入 git 的东西；换机时按此重建，或直接沿用本机。

## 1. 路径

| 用途 | 路径 |
|---|---|
| 工作区根 | `D:\BattleConProject\BattleConDB` |
| 仓库 | `D:\BattleConProject\BattleConDB\battlecon-diy-zh`（仓库名 `battlecon-db`） |
| 工作区脚本/计划 | `D:\BattleConProject\BattleConDB\_plans\`（**不在仓库里**，本地交接需单独拷） |
| 素材与抓取 | `D:\BattleConProject\BattleConDB\_refs\`（fandom/知乎/赤鸮/art/ocr-*） |
| TTS 切图 | `D:\BattleConProject\BattleConDB\tts_card\`、`tts_source\`（体积大，按需保留） |
| DSH 插件工作区 | `_plugins\{qqmail,browser-mcp,session-peek,session-note,commit-tool,workbuddy-bridge}` |
| CodeBuddy CLI | `_tools\codebuddy`、`_tools\cb.cmd` |

## 2. 运行时

| 组件 | 版本 / 位置 | 备注 |
|---|---|---|
| 系统 Python | 3.12.1（`python`） | 跑 `scripts/*.py` |
| OCR venv | `mt-venv\Scripts\python.exe` → 3.12.16 | rapidocr + CUDA；GPU 静默期 14:00–17:30 不要跑 |
| PaddleOCR venv | `D:\BattleConProject\paddle-ocr-venv` | 备用，本项目基本用 rapidocr；2026-12-09 从 `D:\paddle-ocr-venv` 迁入，`pip.exe`/`paddleocr.exe` 已按新路径重建 |
| Node | v24.14.0 | `node --check` 校验前端脚本 |
| git | 2.56.0.windows.4（niugit） | push 必须走代理 |
| Playwright | `_plugins/browser-mcp/node_modules/playwright` | 用本机 Edge（`channel:'msedge'`），持久化 profile 目录在 `%TEMP%\dsh-edge-probe` |

## 3. 网络

- 代理：Clash `http://127.0.0.1:7897`（HTTP/HTTPS 同端口）。
- 直连 GitHub 不通（502 / `schannel: failed to receive handshake`），任何 `git push`、`curl github` 都要带代理。
- GitHub token：`C:\Users\Natsume\.git-credentials`（fine-grained，含 `admin`，改名/开 Pages 用过）。

## 4. Steam 相关

- Slay the Spire 安装：`D:\SteamLibrary\steamapps\common\SlayTheSpire`（取 DIY 素材时看过 `desktop-1.0.jar`，里面只有低分辨率 sprite）。
- Steam Workshop 下载用 `D:\BattleConProject\BattleConDB\_tools\steamcmd`（2026-12-09 从工作区外的 `_tools` 迁入；命令 `+workshop_download_item 2868840 <id>`）。
- 已下载的 Workshop 素材存于 `_refs\art\ws*`（例如 `ws307075212` 立绘 216 张、`ws3703186364` 约 2.8GB）。

## 5. 字体

- `docs/fonts/` 内为项目自带：`BC YouShe`（斗士名）、`BC SourceSerifCN`（正文/卡名）。改字体前先看 `convention/官方字体与色值规范.md`。

## 6. 外部 AI

- WorkBuddy（`workbuddy_ask`）：免费模型 `hy4flash-free`；多账号快照在 `_tools\cb-accounts`、`_tools\cb-acct2`；额度/登录态与机器绑定。
- 用途边界：只让它读文件、写报告；**不要让它直接改 `json-db/`**（见 `04-pitfalls.md` P9）。

## 7. 换机重建清单

1. 装 Python 3.12 + `pip install`（校验器只用标准库，OCR 才需要 rapidocr/torch）。
2. 建 `mt-venv` 并装 rapidocr（要 CUDA 版 torch，否则 GPU 硬闸不过）。
3. 装 Node 24 与 Playwright（`_plugins/browser-mcp` 内 `npm i`）。
4. 配 Clash 代理 7897，写 `.git-credentials`。
5. 拷 `_plans/`、`_refs/`（如果交接包含素材）到同路径，脚本里有少量相对路径依赖工作区结构。
6. 跑 `python scripts/validate_json.py --strict` 确认 0 违规，再开 `python -m http.server 8790 --directory docs` 看页面。

## 8. 2026-12-09 目录迁移

- 旧工作区：`D:\Arkham Horror PSD\BattleConDB` → 新工作区：`D:\BattleConProject\BattleConDB`。
- 依赖收拢：PaddleOCR venv → `D:\BattleConProject\paddle-ocr-venv`；`ws3703186364` → `BattleConDB\_refs\art\`；`steamcmd` → `BattleConDB\_tools\`；顶层空 `_refs`/`_tools` 已删。
- `mt-venv` / PaddleOCR venv 的 `pyvenv.cfg`、`Scripts\activate*` 已按新路径改写；`pip.exe` / `paddleocr.exe` 已重建。
- 全局 WorkBuddy 技能保留在 `C:\Users\Natsume\.workbuddy\skills\`（harness 读取位置），项目内镜像在 `_tools\workbuddy-skills\`。
- 历史台账、`backup/`、旧 `.workbuddy/memory` 里的旧路径按历史记录保留；运行依赖已不再指向旧路径。
