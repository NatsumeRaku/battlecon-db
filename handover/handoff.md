# 最新断点 / Handoff

> **长期规则（2026-12-11 起）**
> 1. 每次会话结束前更新本文件并**单独提交**（提交信息 `整理: 更新断点`）。
> 2. 未提交改动超过一个工作日，必须在本文件写明原因与所属会话。
> 3. 本文件只写**状态与指针**；细节归 `convention/`、`handover/` 专题文档、台账，不复制正文。
> 4. 本文件是唯一断点；`handover/01-11` 是专题文档，不另建 handoff。
>
> 位置：仓库根 `handover/handoff.md`。

## 状态

- **日期**：2026-12-11
- **主题**：17 名上线斗士 TTS 核验收尾；PSD 卡面渲染（时点字重、灰底全宽、Arno Pro）；赤鸮译名统一；**OCR 引擎收敛为 PaddleOCR GPU 单一引擎**。

## 当前数据状态

- **main HEAD（本断点提交前）**：`a65d5bd8`（`Merge remote-tracking branch 'origin/main' into bco`）
- **本轮已提交**：
  - `97d8b818`（行647）：0702 en 嵌套「命中」标签对齐；Fool 220604/220610、Zangief UA 元数据同步。
  - `f1bb7cfc`：`export_app.py` 的 DIY effects 回退；新增 `scripts/check_zh_face.py`。
  - `602f6ce5`：PR #2 合并 `bco` → `main`（BCO 系列、术语层、站点、校验全套）。
  - `7bf25661` / `a6f4948e`：OCR 引擎收敛为 PaddleOCR GPU；`--batch` 改为按尺寸自动。
  - `a65d5bd8`：BCO P3 合入 `main`（1103–1107 五名斗士 + `Ø Seven` 改名 + `displayNameExceptions`）。
- **未提交改动**：0。`json-db/zh/05WAN` 那 20 个仅含 `mode: α/β` 的半成品已还原丢弃（en 无对应字段、schema 未登记、代码未消费）。

  指针：`_plans/notes-data.md`、`_plans/inbox-data.md`。

- **BCO 上线验收（2026-12-12）**：`build-index` on `a65d5bd8` = success；线上总览「战链线上」7 人
  （1101 赛博·Ø·七、1102 赛博·空山光、1103 赛博·埃力格、1104 赛博·萨拉菲娜、1105 赛博·吕克、1106 赛博·玛格德莉娜、1107 赛博·瑞弗利姆）；
  深链 `browse.html?tree=zh&id=1105` 正常出 BCO 角色卡与卡名。

- **OCR 引擎收敛（2026-12-12）**：唯一引擎＝PaddleOCR 3.7 + PP-OCRv6（`mt-venv`，GPU），入口 `_plans/scripts/ocr_paddle.py`。
  - 实测：大照片 30 张 2250×3054 → 0.33 s/张、显存 2.5 GB（batch 4 已打满）；小卡 120 张 360×504 → batch 16 最优，13.5 s（batch 4 是 16.9 s）。
  - `--batch` 默认按图片长边自动选（≤1000→16 / ≤1500→8 / 大照片→4），不写死在文档里；多进程实测更慢，不用。
  - 与 rapidocr 对拍：Paddle 18 胜 / rapid 3 胜 / 9 平；相似度均值 0.663 vs 0.645、中位 0.813 vs 0.750。
  - 已删：`rapidocr-onnxruntime` + `onnxruntime-gpu`（mt-venv）、`D:\BattleConProject\paddle-ocr-venv`、`_plans/scripts/ocr_batch.py`、skill 的 `ocr_gpu.py`/`ocr_batch.py`/`gpu_guard.py`。
  - 旧结论「Paddle 本机不可用」已更正：那是 CPU 版 oneDNN 的 PIR bug，`enable_mkldnn=False` 可绕过，GPU 版不触发。
  - 待办：`scripts/ua_ocr.py`、`scripts/title_gpu.py` 仍是 rapid 版，需移植到新引擎输出。

- **导出状态**（2026-12-11T12:04Z 重新导出，`--shared`）：
  - `_shared/battlecon/app-export.json`：sourceHash `602f6ce5`，117 斗士 / 1697 卡 / 2527 effects（BCO 已排除）。
  - `docs/card-kit.json`：sourceHash `602f6ce5`。
  - `BattleConApp/src/content/catalog.generated.json`：generatedAt 2026-12-09T21:27Z，25 斗士 / 457 卡；导出计数未变，内容等价，未重建。

## 进行中 / 挂账

- **17 名上线斗士核验**：en 逐张对照 221 张已完成；29 条 REVIEW 已复核并修正 15 张（台账 640–644）。剩余 169 条 CHECK 未逐张目视；zh 树尚未对照用户实拍。指针：`_ocr_out/verify_online/report.md`、`convention/斗士核验状态.json`、`convention/en核验状态.json`。
- **指示物译名**：0117 Divinity=神圣、0702 Demonclaw=狱爪 / Rimehazard=霜灾，已按赤鸮统一；全库 token 与机制表抽查无冲突。指针：`convention/机制名对照表.json`、`convention/中英译名对照表.md`。
- **卡面渲染**：PSD 时点标签字重与 `<b>` 一致；当/每当灰底已全宽并压在卡框下；Arno Pro 字库已补。020606 本地验证通过，待手机端强刷确认。指针：`docs/_index_template.html`、`docs/fonts/`。
- **021201b / 021109**：errata「You do not have Switch.」与 021109 condition 已完成（台账 642）；021201b 的 TTS 卡面仍是旧版，DB 已按 errata 补句。
- **zh-diy**：约 153 个缺失文件，提交时避开。

## BCO 分支（2026-12-11）

- **状态**：已合并入 `main`（PR #2，`602f6ce5`）；`bco` 分支保留（P3 继续用），worktree `D:\BattleConProject\_worktrees\battlecon-bco`。
- **P1 完成**：`json-db/{en,zh}/11BCO/` 骨架；`convention/术语体系/`（profiles / core / bco / bco/id_map / bco/verify）；schema 增加 `bco_id` / `translationSource` 与来源 `BCO Official`；`validate_json.py --profile bco`、`check_terms.py --profile bco`、`check_bco_scope.py`；站点 BCO 纯文本卡面 / `战链线上` 筛选 / BCO 徽标；`export_app.py` 排除 BCO。
- **P2 试点**：`Ø Seven` / `赛博·Ø·七`（1101，目录/文件名仍 `1101 Cyber Seven`，`CHARACTER_SEVEN`，14 卡）、`Cyber Hikaru`（1102，`CHARACTER_HIKARU`，9 卡）、`Cyber Eligor`（1103，`CHARACTER_ELIGOR`，9 卡）、`Cyber Sarafina`（1104，`CHARACTER_SARAFINA`，9 卡）、`Cyber Luc`（1105，`CHARACTER_LUC`，9 卡）、`Cyber Magdelina`（1106，`CHARACTER_MAGDELINA`，9 卡）、`Cyber Riflam`（1107，`CHARACTER_RIFLAM`，9 卡）。七人都按全新 BCO 角色录入，不写 `variant_of`；桌面版只记 `counterparts`。Magdelina 的 Blessing、Riflam 的 UA 无在线卡图，按旧 BCO 转录补录并在 `verify.json` 标明；Cadenza 未录入（无完整在线卡图）。
- **线上验收（2026-12-11）**：`build-index` on `main` = success；线上总览页第 8 个系列块「战链线上」，含 `1101`、`1102`（Seven 当时显示为「赛博·负七」，后按赤鸮改为 `Ø Seven` / `赛博·Ø·七`）。
- **校验**：`validate_json.py --strict` 3533 / 0；`check_terms.py --strict` 全 0；`check_terms.py --profile bco` 0（待核词 1）；`check_bco_scope.py --base origin/main` 0（BCO 条目 150）；`check_zh_face.py` 0；`export_app.py --check` 无错误（117 斗士 / 1697 卡 / 2527 effects）。

## 下一步第一条命令

```powershell
cd D:\BattleConProject\BattleConDB\battlecon-diy-zh
python scripts\validate_json.py --strict
```

预期：`共 3383 个文件，违规 0 条`（exit 0）。

随后：`python scripts\check_terms.py`，预期 R1–R5 全 0。

## 对接状态

- App 当前消费 **`08eaa2d7`**（2026-12-09T21:27Z）；库内 HEAD **`41f4d01d`** → **不一致，需要重新导出**。
- 重新导出：`python scripts\export_app.py --shared` → App `npm run import` → `npm run validate:export`。
