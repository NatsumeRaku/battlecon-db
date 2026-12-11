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
- **主题**：17 名上线斗士 TTS 核验收尾；PSD 卡面渲染（时点字重、灰底全宽、Arno Pro）；赤鸮译名统一。

## 当前数据状态

- **main HEAD（本断点提交前）**：`f1bb7cfc`（`整理: 补 DIY 导出回退与 zh-diy 卡面检查`）
- **本轮已提交**：
  - `97d8b818`（行647）：0702 en 嵌套「命中」标签对齐；Fool 220604/220610、Zangief UA 元数据同步。
  - `f1bb7cfc`：`export_app.py` 的 DIY effects 回退；新增 `scripts/check_zh_face.py`。
- **未提交改动**：**20 个文件**，仅 `json-db/zh/05WAN/0501–0510` 的 20 个终结技：

| 组 | 数量 | 说明 |
|---|---:|---|
| `json-db/zh/05WAN` | 20 | 仅加 `mode: α/β` 并重排缩进；en 无对应字段、schema 未登记 `mode`、代码未消费，属半成品，暂不提交 |

  指针：`_plans/notes-data.md`、`_plans/inbox-data.md`。

- **导出状态**：
  - `_shared/battlecon/app-export.json`：sourceHash `08eaa2d7`，2026-12-09T21:27Z，117 斗士 / 1697 卡 / 2527 effects。
  - `docs/card-kit.json`：sourceHash `08eaa2d7`。
  - `BattleConApp/src/content/catalog.generated.json`：generatedAt 2026-12-09T21:27Z，25 斗士 / 457 卡（未记录 sourceHash）。

## 进行中 / 挂账

- **17 名上线斗士核验**：en 逐张对照 221 张已完成；29 条 REVIEW 已复核并修正 15 张（台账 640–644）。剩余 169 条 CHECK 未逐张目视；zh 树尚未对照用户实拍。指针：`_ocr_out/verify_online/report.md`、`convention/斗士核验状态.json`、`convention/en核验状态.json`。
- **指示物译名**：0117 Divinity=神圣、0702 Demonclaw=狱爪 / Rimehazard=霜灾，已按赤鸮统一；全库 token 与机制表抽查无冲突。指针：`convention/机制名对照表.json`、`convention/中英译名对照表.md`。
- **卡面渲染**：PSD 时点标签字重与 `<b>` 一致；当/每当灰底已全宽并压在卡框下；Arno Pro 字库已补。020606 本地验证通过，待手机端强刷确认。指针：`docs/_index_template.html`、`docs/fonts/`。
- **021201b / 021109**：errata「You do not have Switch.」与 021109 condition 已完成（台账 642）；021201b 的 TTS 卡面仍是旧版，DB 已按 errata 补句。
- **zh-diy**：约 153 个缺失文件，提交时避开。

## BCO 分支（2026-12-11）

- **分支/worktree**：`bco` @ `D:\BattleConProject\_worktrees\battlecon-bco`，基于 main `26e9ecc2`；main 现有未提交改动未移动、未提交。
- **P1 完成**：`json-db/{en,zh}/11BCO/` 骨架；`convention/术语体系/`（profiles / core / bco / bco/id_map / bco/verify）；schema 增加 `bco_id` / `translationSource` 与来源 `BCO Official`；`validate_json.py --profile bco`、`check_terms.py --profile bco`、`check_bco_scope.py`；站点 BCO 纯文本卡面 / `战链线上` 筛选 / BCO 徽标；`export_app.py` 排除 BCO。
- **P2 试点**：`Ø Seven` / `赛博·Ø·七`（1101，目录/文件名仍 `1101 Cyber Seven`，`CHARACTER_SEVEN`，14 卡）、`Cyber Hikaru`（1102，`CHARACTER_HIKARU`，9 卡）、`Cyber Eligor`（1103，`CHARACTER_ELIGOR`，9 卡）、`Cyber Sarafina`（1104，`CHARACTER_SARAFINA`，9 卡）、`Cyber Luc`（1105，`CHARACTER_LUC`，9 卡）、`Cyber Magdelina`（1106，`CHARACTER_MAGDELINA`，9 卡）、`Cyber Riflam`（1107，`CHARACTER_RIFLAM`，9 卡）。七人都按全新 BCO 角色录入，不写 `variant_of`；桌面版只记 `counterparts`。Magdelina 的 Blessing、Riflam 的 UA 无在线卡图，按旧 BCO 转录补录并在 `verify.json` 标明；Cadenza 未录入（无完整在线卡图）。
- **校验**：`validate_json.py --strict` 3433 / 0；`check_terms.py --strict` 全 0；`check_bco_scope.py --base main` 0；`export_app.py --check` 117 斗士 / 1697 卡 / 2274 effects（与 HEAD 基线一致）。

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
