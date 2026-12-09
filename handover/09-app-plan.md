# 09 · APP 接入与结构整理计划（2026-12-09）

> 用户授权（2026-12-09）：「只要不变动已经核验的卡面文本，可以进行项目完全整理，只要能更好接入 APP 或结构优化。」
> 本计划把「完全整理」拆成可回滚的小步；每一步都跑 `validate --strict` + `zh_text_audit` + 用语审计，并遵守 `HANDOVER.md` §3 三条铁律。

## 0. 边界（先钉死）

1. **不改已核验斗士的卡面文本**：`name` / `name_zh` / `flavor` / `flavor_zh` / `effects[].text|effect|condition`。0235 的 12 处 condition 已按 2026-12-09 的单独授权修完（台账行 604），之后不再动。
2. **只做加法**：新字段不替换旧字段；`id` / `eid` / 文件名不因显示名或结构优化而变。
3. **不猜规则**：`recommendedInitialDiscards`、`optional` 等需要规则判断的值，没有实卡/规则书依据就不填。
4. **每批一个提交**：数据改动写台账；脚本/规范改动跑 `python scripts/validate_json.py --strict`；网页/生成物不本地入库。

## 1. 阶段 A（已完成，2026-12-09）

- 交接文档 01–08、验收记录、核验锁误报修复、010405 A3、0235 A1、工作区归档、push 失败改用 `http.sslBackend=openssl`。

## 2. 阶段 B（已完成，2026-12-09）：只读 APP 导出层

**目标**：APP 不再从 3358 个 JSON 里猜字段，改读一个稳定、带版本号的导出文件。
**状态**：`scripts/export_app.py` 已按共享契约重写；共享文件 `_shared/battlecon/app-export.json` 已切 **全量**（117 位斗士、1681 张卡、2266 条 effect，约 1.7 MB）；App 导入实测 merged 33 条、5 条 base-effect 警告（全量扩展中）。CI 的 `docs/app-export.json` 同量。

- 新增 `scripts/export_app.py`，读 `json-db/{en,zh,zh-diy}`，按 id 合并 en/zh 后输出；`--shared` 写 `D:\BattleConProject\_shared\battlecon\app-export.json`（默认全量），`--pilot` / `--sample` 只导 0202/0206 试点。
- 卡图：顶层 `assetRoot`（工作区绝对路径）+ `cards[].images.art/thumb`（相对 `assetRoot` 的 `tts_card/cards/sliced_by_code/...` 路径）；无图卡 `images={}`。
- 导出契约（**camelCase + id 对象 + 本地化对象**，以 `_shared/battlecon/app-export.schema.json` 为准）：
  - 顶层：`schemaVersion`、`generatedAt`、`source`、`sourceHash`、`counts`、`eidNote`。
  - `fighters`：**对象**，键是 4 位 id；每项有 `id`、`shortName`（`{zh,en}`）、`nameAliases`（`[{zh,en}]`）、`deck`、`name`（`{zh,en}`）、`fullName`、`verified`、`images`、`componentList`。
  - `shortName` 的 `en` 取 en 的 `name`（0202=Alexian、0206=Rexan），`zh` 取 zh 的 `name_zh`；`app_aliases.json` 可覆盖并补旧名。
  - `deck`：`bases`（公共基础招式 + Unique Base）、`commonBases`、`styles`、`finishers`、`forceStyles`、`components`、`tuckbox`、`other`；`recommendedInitialDiscards` 不写，App 回退。
  - `cards`：**对象**，键是 6 位 id；每项有 `id`、`name`（`{zh,en}`）、`category` / `categoryKey`、`crest` / `crestKey`、`stats`、`images`、`keywords`、`effects`。
  - `effects`：`effectUid`（`card_id:eid`）、`eid`、`timing` / `timingKey`、`condition` / `conditionKey`、`optional`（恒为布尔）、`optionalExplicit`、`text`（`{zh,en}`）、`effect`（`{zh,en}`）、`background`。
- **eid 语义**：`eid` 是 `timing|effect` 的短哈希，**跨卡可重复**；唯一键用 `effectUid`，不要假设 eid 全局唯一。
- **不猜的字段**：`recommendedInitialDiscards` 不写；`keywords` 为空数组；`images` 只给已有立绘，卡图路径由 APP 侧资源决定；`optional=false` 且 `optionalExplicit=false` 表示源数据没标记，不代表卡面一定非可选。
- 2026-12-09 App 反馈落地（1 manifest / 2 立绘+artpos / 3 flavor）：
  - 顶层新增 `cardKit`，并生成 `docs/card-kit.json`；字段 `version`（`assetHash` 前 12 位）、`assetHash`（style2 + fonts + figures + artpos 内容 SHA1）、`styleRoot` / `fontRoot` / `figureRoot` / `artpos`、`styleFiles` / `fontFiles` / `figures`、`missingFigures`、`artposMissing`、`diyFigures`、`diyArtNotAdapted`。
  - `cards[].flavor = {zh,en}`：zh 取 `flavor_zh` 或 `flavor`，en 取 `flavor`；`app-export.schema.json` 同步。
  - artpos：101 张官方立绘有裁切参数（补 0237 / 0501–0508 / 0702 的 SIFT 拟合；0501–0508 的 TTS 卡是 750px PNG，按每卡宽度换算）；2101–2104 为 DIY 近景图，`artposMissing` + `diyArtNotAdapted` 标注，不参与 PSD 卡面。
  - 2201–2206 / 2301–2304 / 2401 / 2501 共 12 个 DIY 斗士无源立绘，`missingFigures` 显式列出，App 用占位图；按用户 2026-12-09 裁定，DIY 卡图不做。
  - 验收：`npm run validate:export` OK；`npm run import` 仍只接 0202/0206。
- 验收：JSON 可解析；`id` 同树唯一、同卡内 `eid` 冲突 0；`fighters`/`cards` 为对象；`shortName`/`aliases`/`text`/`effect` 为 `{zh,en}`；APP 能按 `schemaVersion` 读取。
- 回滚：删除脚本与 workflow 一步即可，源 JSON 零改动。

## 3. 阶段 C（按需）：源码里的 Fighter 元数据

APP 若坚持直接读 `json-db`，再落源字段：

- `shortName`：仅当 `name` 不是常用短名时补（当前 0206 en 已是 `Rexan`，zh 仍 `Cairngort`；源库改动需授权）。
- `nameAliases`：旧名/全名/社区名，如 0206 的 `Cairngort`/`凯恩戈特`；只增不删。
- `deck`：与阶段 B 的导出结构一致；先 0202/0206 试点，再 101 位全量。
- 需要改 `convention/schema.json` 的 `keyOrder`/`allowedKeys`，并同步 `validate_json.py`；每批跑全库校验。
- 风险：中风险（动 schema）；收益：APP 不用读导出层。

## 4. 阶段 D（按需）：机器键与 optional

- `categoryKey` / `timingKey` / `crestKey`：纯机械映射，已在导出层提供；若源库也要，按类别分批写，避免 3000+ 文件一次 diff。
- `optional`：现有 4697 个 effect 中 480 个有该字段；全量补 `false` 会把「未标记」误当成「非可选」，**不做全量默认值**。只补有实卡/规则依据的条目，导出层用 `optionalExplicit` 区分。
- 验收：`timingKey`/`categoryKey` 闭集校验 0 越界；`eid` 序列不变（R10）。

## 5. 阶段 E：校验器与 CI 强化

- 唯一 `eid`（跨卡）、`linked` 双向一致、en/zh 缺失键、`category_key`/`timing_key` 闭集、`stats` 可解析、图片文件存在性。
- 全部先做报告模式，稳定后再 `--strict`；每加一条规则先跑全库确认不是历史噪声。
- 锁检查 base 改用 `github.event.before`（P13），覆盖整段 push。

## 6. 阶段 F：结构整理

- `APP接入建议-2026-12-09.md` 保留在仓库根，作为 APP 侧契约；`HANDOVER.md` §1 已指向它。
- `_plans/` 只留协作/证据文件；一次性预览页已归档到 `_retired/2026-12-09-scratch/`。
- 新增文档统一放 `handover/` 或 `convention/`，不再往仓库根堆草稿。
- 每次整理后更新 `handover/08-verify.md` 的数字与 CI run。

## 7. 推荐执行顺序

1. 阶段 B（导出层）——不改源数据，先让 APP 有稳定契约。
2. 让 APP 侧接 `docs/app-export.json`，确认字段够用。
3. 只把 APP 真正缺的字段落源库（阶段 C/D），不要为了「整齐」全量重写。
4. 阶段 E/F 随每次改动顺手做。
