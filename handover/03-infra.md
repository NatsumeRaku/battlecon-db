# 03 · 基建与工具链

## 1. 仓库与部署

- GitHub：`NatsumeRaku/battlecon-db`（2026-12-08 从 `battlecon-diy-zh` 改名；本地目录名未改）
- Pages：<https://natsumeraku.github.io/battlecon-db/>（旧路径 `.../battlecon-diy-zh/` 已 404，不重定向）
- 工作流：`.github/workflows/pages.yml`（push main 触发；也可 `workflow_dispatch`）

```
checkout(fetch-depth 0) → validate --strict → check_terms(报告) → check_flavor(报告)
→ check_verified_lock --base github.event.before（全历史 checkout；首推/手动运行回退 HEAD~1）
→ _build_index.py → scripts/export_app.py → upload-pages → deploy
```

- 查 CI 失败要拿日志：`GET /actions/runs/<id>/logs` 会 302 到 Azure blob，需要手动跟随 Location，且**不能带 Authorization**（否则 blob 报错）。

## 2. 网络

- 本机**直连 GitHub 不通**（502 / `schannel: failed to receive handshake`），必须走 Clash：`127.0.0.1:7897`。
- push：`git -c http.proxy=http://127.0.0.1:7897 -c http.version=HTTP/1.1 push origin main`
- **2026-12-09 实测**：Clash 正常、`curl` 走代理 200 时，git 的 schannel 仍可能 `failed to receive handshake`；加 `-c http.sslBackend=openssl` 后稳定成功：
  `git -c http.proxy=http://127.0.0.1:7897 -c http.sslBackend=openssl -c http.version=HTTP/1.1 push origin main`
- GitHub API / Pages 校验同理走代理（脚本里用 `urllib` + `ProxyHandler`）。
- token 在 `C:\Users\Natsume\.git-credentials`（93 字符 fine-grained），改名时验证过 `admin` 权限可用。

## 3. DSH（DeepSeek Harness）环境

- 工作区根：`D:\BattleConProject\BattleConDB`；会话 `lead` 为 root，另有 `data`、`frontend` 两个协作会话（可能已不存在，建议接手后只保留一个写者）。
- 协作文件（早期手写 markdown，后期用插件工具）：`_plans/inbox-*.md`、`notes-*.md`。
- 插件：`dsh-commit`（提交工具）、`dsh-session-note`（inbox/notes 工具）、`qqmail`、`browser-mcp`、`session-peek`、`workbuddy-bridge`。
- 提交工具用法：`commit(kind="data"|"web"|"chore", summary, files, ledger?)`：自动冷静期、`validate --strict`、用语审计、台账行号、只暂存指定文件、HTTP/1.1 重试推送。

## 4. 外部 AI 与识别

- **WorkBuddy**（`workbuddy_ask` 工具）：免费模型 `hy4flash-free`，可读文件/写文件，适合做「读图转录」「批量对照」「清单搜集」这类可核验的活；产出必须人工抽查后再入库（2026-12-08 的 tuckbox 核对就是它出 13 条、采纳 6 条）。
- **OCR**：`mt-venv\Scripts\python.exe _plans\scripts\ocr_batch.py <目录> <输出目录>`（rapidocr + CUDA）。GPU 静默期 14:00–17:30 不要跑。
- **照片方向**：手机按陀螺仪写 EXIF，先 `python _plans/scripts/prep_photos.py <目录>` 烘焙成 `<目录>-rot` 再用；`Orientation=3/6/8` 都出现过。

## 5. 素材与外部来源

- `_refs/`：规则书英文版、fandom 抓取的 110 页 wiki、知乎译文、赤鸮词表 CSV、BGG/Kickstarter 抓取、OCR 输出、立绘源图（`_refs/art/`）。
- Steam Workshop 素材：用 `steamcmd` 下载（`+workshop_download_item 2868840 <id>`），下载后从 `steamapps/workshop/content/...` 拷出；`--target` 目录大小写建议都用小写，避免 steamcmd 在不同壳里解析差异。
- 大型临时目录（`_refs/art/ws*`、`tts_source`）体积可达数 GB，交接时按需保留，**不要入 git**（已在忽略列表外，需手动注意）。

## 6. 脚本清单（`scripts/`，CI 与本地共用）

| 脚本 | 用途 |
|---|---|
| `validate_json.py` | schema 校验（`--strict` 有违规即退非 0） |
| `check_terms.py` | 官方用语审计（禁用词/搭配），报告模式 |
| `check_flavor.py` | 风味文本审计，报告模式 |
| `check_verified_lock.py` | 已核验斗士锁 |
| `zh_text_audit.py` / `zh_text_fix.py` / `zh_condition_zh.py` | 中文层审计与修复 |
| `to_webp.py` | 立绘转 WebP（固定 q92） |
| `export_app.py` | 生成 APP 只读数据包 `docs/app-export.json`（CI 构建，不入库） |
| `note.py` | id 备注 |

所有脚本都用 `REPO = dirname(dirname(__file__))` 定位仓库，**不要写死 `battlecon-diy-zh`**（CI 目录名是 `battlecon-db`）。
