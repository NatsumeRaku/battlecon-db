# 04 · 踩坑清单（现象 → 根因 → 修法 → 防再犯）

> 每条都是本项目真实发生过的；编号供引用。

## P1 CI 一直卡在「Validate json-db against schema」
- **现象**：本地干净 clone 能过，CI 必失败；日志 `FileNotFoundError: .../battlecon-db/battlecon-db/battlecon-diy-zh/convention/schema.json`
- **根因**：`scripts/validate_json.py` 等脚本把仓库目录**写死**成 `battlecon-diy-zh`；仓库改名 `battlecon-db` 后 CI 检出目录对不上。
- **修法**：`REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))`；同时修 `zh_text_audit.py`、`zh_text_fix.py`、`note.py`。
- **防再犯**：`grep -rn "battlecon-diy-zh" scripts/` 应为 0 命中（只允许出现在文档里）。

## P2 push 502 / `schannel: failed to receive handshake`
- **根因**：本机直连 GitHub 不通，必须走代理。
- **修法**：`git -c http.proxy=http://127.0.0.1:7897 -c http.version=HTTP/1.1 push origin main`。
- **2026-12-09 补充**：代理在线（`curl` 200）时 schannel 仍可能握手失败；加 `-c http.sslBackend=openssl` 后稳定成功。
- **反例**：早期文档写「去掉代理」——现在恰恰相反，去掉代理必失败。

## P3 立绘黑框 / 局部放大 / 底部黑带
- **三类现象**：
  1. 四周黑框（0211 等一批）；
  2. 只放大了名条局部（0505 显示成「TEVENSON / RER, SCHOLAR」两行大字）；
  3. 卡面只铺到 ~900，下面接一条黑（0222）。
- **根因**：裁切算法依赖「亮白条/亮边」判断卡片边界，遇到高亮画面（0213 的瀑布）或最外 1px 亮线就判错。
- **修法（定稿算法）**：去最外 1px 亮线 → 按「整行/整列 ≥85% 像素 <45」剥黑框 → 整卡缩放到 650×931 → 底部补 19px 深底 = 650×950。不依赖亮度检测。
- **防再犯**：`_refs/art/final-cards/` 是唯一真源；每次**全量重建**中间 WebP，不要复用旧缓存（曾因缓存未重建导致线上 0211 仍是带框版）。

## P4 中文层混入英文（页面显示「每当, you are stunned」）
- **根因**：`effects[].condition` 未译，前端按 `timing + ', ' + condition` 拼接。
- **修法**：`zh_text_audit.py` 的 A1 规则 + `condition_zh` 映射表；已清零。
- **防再犯**：改中文后跑一次 `zh_text_audit.py`，A1/A2/A3/A5/A6 必须全 0。

## P5 双树漂移（en 改了 zh 没跟）
- **根因**：en/zh 分给不同会话写，或只改一边。
- **修法**：`check_verified_lock.py` + 台账；早期出过「前端提交把数据改动一起带上线」。
- **防再犯**：同一 id 的 en/zh 改动放同一次提交；提交前 `git status` 两次（间隔 5 秒）确认没有别人写同一文件。

## P6 台账行号重复
- **现象**：行 462 被两条占用。
- **根因**：并发追加，且没先读最大行号。
- **修法**：写新行前 `grep -o "行[0-9]\+" | tail -1` 取最大再 +1；`commit` 工具会自动算。

## P7 照片方向随机
- **根因**：手机按陀螺仪写 EXIF `Orientation`（3/6/8），多数工具不读；用户还会事后手调。
- **修法**：`prep_photos.py` 烘焙方向后再识图；**以像素方向为准**，不要只信 EXIF。

## P8 图片压缩/命名流程把大目录吃满盘
- **现象**：`_refs/art/ws*` 一度到 2.8GB。
- **修法**：只用 `steamcmd --target` 下指定 mod，下完拷贝需要的图再删原目录；`_refs/` 不入 git。

## P9 WorkBuddy 结果不能直接入库
- **事实**：它给过 13 条卡盒差异，其中 7 条是误报（「盒面不印系列名」被当成不一致）；也出现过把「报仇/报复」读错。
- **纪律**：所有外部 AI 产出都要人工逐条核，且**只让它写报告文件**，不让它改 `json-db/`。

## P10 emoji 模式把条件里的「3+ 伤害」误判成时点
- **根因**：`emoHtml()` 先占位时点词再做数值替换，顺序错。
- **修法**：先 `EMO_RULES`（数值/术语），再时点占位，最后还原；回归用 2906 条文本对比，只应出现 `受到 N+ 伤害 → N+🩸` 这类预期变化。

## P11 站点「还是旧的」
- **不一定是构建失败**，先看三处：① Actions run 是否 success；② 页面里 `build sha` 是否最新；③ 浏览器缓存（`?v=2` / 下拉刷新）。
- 曾因 `final-webp` 缓存未重建，导致本地图已修但线上图未变——**修图后要确认 `figures/*.webp` 的 sha 变了**。

## P12 核验锁把未锁字段误判为改动（`cat-file -e` 返回值当输出用）
- **现象**：2026-12-08 23:51 的 CI（run `48098620570`，commit `dd456a28`）在「Enforce verified-fighter lock」失败，报 0206/0229/0234 的 `name, name_zh` 被改；实际提交只改了 `intro_zh` / `quote_on_box_zh`。
- **根因**：`scripts/check_verified_lock.py` 用 `if git('cat-file','-e',...)` 判断 base 文件是否存在，但 `git()` 只返回 stdout；`cat-file -e` 成功时 stdout 为空 → 永远走 `old = None`，于是把新文件里的所有锁字段都当成「新增」。反过来，整份删除已核验斗士文件时 `old`/`new` 都为 `None`，**不会报**。
- **修法（2026-12-09）**：直接 `old = show(args.base, path)`（不存在时 `show` 返回 None）；新增「base 有、工作区没有 → `file deleted`」判定。用临时 worktree 删除 0211 的 tuckbox 验证：修复前 exit 0，修复后 exit 1 并报 `file deleted`。
- **防再犯**：锁检查失败先看真实 diff，不要用一个无关的小提交把它顶绿（见 P13）。

## P13 锁检查只看 HEAD~1，补提交可绕过
- **风险**：`check_verified_lock.py --base HEAD~1` 只比较最近一次提交。若数据提交改了锁定文本但没有授权、CI 失败，随后再推一个无关的网页/文档提交，新 run 只比较最后一次提交 → 通过并部署，把上一次的改动一起放行。2026-12-08 的 `dd456a28` 失败、`507ee6ed` 成功就是这种形态（那次实际未改锁定字段，属误报）。
- **修法（2026-12-09 已落地）**：workflow 改用 `--base ${{ github.event.before }}`，checkout 改为 `fetch-depth: 0`；首推/手动运行（before 为空或全 0）回退 `HEAD~1`。本地多提交核查时用 `--base <远端旧 SHA>`。
- **防再犯**：CI 红了修因，不要用「补一个无关提交」顶绿。
