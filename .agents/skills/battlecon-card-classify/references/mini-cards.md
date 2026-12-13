# 小卡（mini_cards）切分 · 卡名 OCR · 立绘归类

## 0. 铁律：批量 OCR 一律 GPU + 多进程并行

- **单进程只吃 10–25% GPU**（瓶颈在逐词 rec，不是显存）。**4 进程实测 90–100%、显存 5.2 G**。
- 实测：67 张小卡（卡名带 8x + 正文 5x，每张两次识别）4 分片 **7 秒**跑完。
- 判"跑了 GPU"的唯一标准是 `active_providers()` 里 det/cls/rec 三个子模型都是 `CUDAExecutionProvider`；
  只看"没报错"不算——RapidOCR 会静默回落 CPU。
- 分片约定：`--shard i --n 4`，各自写 `*_<shard>.json`，最后合并；采样 `nvidia-smi` 确认利用率上得去。

## 1. 图集切分（10 列 × 7 行）

- TTS mini deck 是 **10×7 等分网格**，每格一张卡；编号 `YY = r*10 + c + 1`（从左到右、从上到下，01~70）。
- **face 与 back 的填充格必须完全一致**；不一致就是空白判定错了，先修判据再切。
- 空白格判据：`mean>240 且 std<8`（白底）或 `mean<8`（黑底）。
  ⚠ 只用 `mean` 判会误收 `253.9/16.4` 的空白格——那是格子边缘扫到邻卡的一条黑边，std 被拉高。命中后一律目视复核。
- 默认**保留格子原尺寸、不裁黑边**：切片的 `deckXX_YY` 坐标要与 `sliced_by_code` 的 `XX_YY` 体系对齐。
- 两阶段改名 + dry-run 查冲突，是重命名的固定动作（同目录内互相覆盖极难回滚）。

## 2. 卡名 OCR（艺术字）

- 区域：先按非边框内容裁卡体，再取 **y 0–13%**（卡名条）与 **y 55–99%**（正文）。
- 放大：**卡名 8x、正文 5x，INTER_CUBIC，彩色不转灰度**。
- 卡名是 AngryBlue 手写体，OCR 可靠度低：67 张里原始串可直接用的只有约 8 张
  （HERO / DARING GAMBLE / WATCHED / PACT SEALED / HOUNDED / HOPE / MANIPULATED / SHADOW）。
- **必须走「库内同类目 name 候选 + difflib 纠错」**：ratio ≥0.6 可判，<0.5 一律目视；不要直接写 OCR 原文。
- 词序要按框中心 **先 y 后 x** 重排，否则整行会乱（`MIP DOMNATED`、`UNENDNGT VGIL`、`POWER LIMTABLE L`）。
- 卡背无文字，**只 OCR face**，back 与 face 同名只换后缀。

## 3. 立绘归类（拿 portrait 卡当模板）

- 小卡卡面**没有页脚角色名/系列码**，归属只能靠 back 立绘；**portrait 卡是唯一同源参照**（同一张插画）。
- ORB：`nfeatures 1500`、灰度、**宽归一 320**、`BFMatcher(NORM_HAMMING)` + Lowe `0.75` 筛选，按 good 数排序。
- 实测 67 张：正确角色 **90–320 inliers**，第二名仅 **11–24**，分离度极大；
  只在 `inliers<60` 或 `<3×第二名` 时目视复核（本轮 5 张）。
- ⚠ **没有 portrait 卡的 7 个角色会被错配**：Dragon Burman / Havoc / Twilight Magdelina / Udstad /
  Borneo / Juto / Himel Nine。遇这几只必须改参考图（其 scan/style 卡）或人工指定，
  否则会安静地把 Borneo 的卡判给 Lesandra。
- 交叉校验：ORB 结果 vs「OCR 名 → 库内同类目条目的 fighter」；两者不一致一律目视。

## 4. 编号

- 小卡（状态效果牌）的 **ID 后两位从 80 起按角色内部顺序编**（80、81、82…），
  与配件 9x 段（98/97…）不冲突，也与 99=立绘的约定相容。
- 文件名沿用图包规则：`<id>_<角色>_<卡类>_<卡名slug>_<XX>_<YY>_<face|back>.<ext>`，
  `XX` 取 deck 号、`YY` 取格位号，保证与图集坐标可回溯。

## 5. 落地规则（2026-12-02 实跑 67 张 / 134 文件）

- 文件名：`<id>_<角色slug>_statuseffect_<卡名slug>_<XX>_<YY>_<face|back>.<ext>`
  （`statuseffect` 沿用卡种名连续拼写的惯例；`XX`=deck 号、`YY`=格位号，可回溯图集坐标）。
- **立绘优先于库内 `fighter` 字段**（用户裁定）：立绘与库冲突时一律按立绘。
  本轮据此改判 6 张：Mirror Image / Manipulated / Dominated Mind → Arec；Ritherwyte Rush → Clinhyde；
  Dispelling Error → Endrbyt；Mazzaroth Comes… → Lesandra。
  说明库内 `fighter` 是旧记录，遇到冲突先报给用户，再按裁定落盘，不要两边各写一份。
- 移动用脚本 + 逐条写日志（`_work/mini_move_log.json`），任何一步都能原路回滚。
- 收尾校验：`*statuseffect*` 文件数 = 卡数 × 2，且每个 stem 的 face/back 必须成对（`unpaired=0`）。
- 空 `sliced/` 目录保留到确认无误再删，别在移动的同一个事务里清空。
