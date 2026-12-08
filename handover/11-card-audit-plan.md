# 11 · 卡图核验计划（bold / UA / 疑点 / _back）

> 2026-12-09 制定。目标：把「en 卡图 → en 文本 → zh 同步」做成可登记、可算覆盖率的流水线，而不是一次性人工抽查。
> 优先级：bold 修复（已确认）→ UA 全覆盖 → 疑点卡 → `_back` 分类。

## 0. 依赖关系（不要搞反）

1. **en 以 TTS 卡图为准**：卡图上是 bold 才写 `<b>`；卡图没有就不加。
2. **zh 跟随 en**：非 DEV 的中文格式（bold/时点/符号）按 en 镜像；中文文字仍按译名规范。
3. **DEV 例外**：DEV 是官方中文实卡，zh 不按 en 重译；只做录入与实拍纠错。
4. **已核验斗士锁定**：0202/0206/0211/0214/0229/0230/0234/0235 的卡面文本不改；如卡图确认要改，先向用户要 `[核验授权:xxxx]`。
5. **不猜**：卡图看不清/图缺失时登记为 `uncertain`，不凭记忆补。

## 1. 台账

- `convention/en核验状态.json`：按 6 位卡 id 登记；字段：
  - `image`：TTS 卡图相对路径
  - `checked`：已核验字段（`effects[].text` / `stats` / `timing` / `name`）
  - `bold`：卡图限制句是否整句加粗
  - `enNeedsFix` / `zhStatus`（`ok` / `needs-bold` / `locked` / `missing-file` / `n/a`）
  - `notes`：目视结论
- `scripts/en_verify.py`：
  - `coverage`：已登记 / en 有 effect 的卡数
  - `pending --limit N`：未登记清单（含 TTS 图路径）
  - `check`：id/图片/字段校验
  - `mark <id> ...`：登记一张

当前：en 有 effect 的卡 **1262**；已登记 **34**（2.7%）；其中 27 张 `needs-bold`、3 张 zh 缺文件、4 张已正确。

## 2. 阶段 1：bold 修复（已确认 27 张）

- 依据：TTS 卡图目视；清单见 `en核验状态.json` 的 `enNeedsFix=true`。
- 已确认的 27 张：010307/010807/010808/011506/011816、021007/021018/021606、021708/022212/022411/023004b/023204b/023604/023623、030204/030509/030511/030604/030709/030812/030814、040208/040308/040313、050306/050511、070804/070909/071410。
  - 其中 021007/021018/021606/023604/023623 的 zh 卡文件缺失，只补 en。
- 做法：`<b>` 包整句/整行；已有内层 `<b>` 的先拆再外包；`050306`/`071410` 只包限制句，`Armor 1` 保持常规。
- 验收：`validate --strict` 0；`en核验状态` 对应行 `enNeedsFix=false`；台账一行。
- 回滚：单提交，git revert 即可。

## 3. 阶段 2：UA（Unique Ability）全覆盖

- 范围：en `category=Unique Ability` 共 **97** 张（zh 同数）。
- 每张核验：
  1. 卡图名/卡类/时点（是否漏时点、是否多时点）
  2. `effects[].text` 文字、bold、标签
  3. `stats`（UA 一般无 stats；有则核对）
  4. `name` / `name_zh` / `title` 与卡图
- 登记：`en核验状态.json` 的 `ua` 段（按 id 索引）；有疑点写 `verdict=needs-fix`。
- 批量：每批 12 张，报告写 `_plans/ua-audit/batch-NN-report.md`。
- 2026-12-09 进度：**UA 97/97 全覆盖**（ok 64 / needs-fix 23 / uncertain 3 / locked 7）；batch 05–09 共 21 张已修（台账行 609/610/611），加上 01–04 的 11 张，累计 32 张。剩余 needs-fix 多为斜半粗标签/术语项。
- zh 同步：非 DEV 按 en 镜像；DEV 只照实卡；锁定斗士先报告。

## 4. 阶段 3：疑点卡（启发式 + 目视）

先跑脚本出报告，再逐张看图；不直接改。

启发式：
- `effects[].text` 缺时点前缀，但 `timing` 有值（或相反）
- 一条 text 里出现 2 个以上「时点：」标签
- `stats` 异常：range > 8、power > 12、priority > 9、guard > 10
- 空标签 `<i-sb></i-sb>`、嵌套 `<b>`/`<i>`、未闭合标签
- 文本含 `[待核]`、英文残留、重复 effect/eid
- `linked` 单边、`category`/`timing` 枚举外值
- 卡图与 JSON 的卡类/数值明显不符

产出：`_plans/card-audit-suspects.csv` + 逐张目视结论；能确认的修，不能确认的留 `uncertain`。
2026-12-09 首轮：39 行（multi-timing 17 / power>12 14 / priority>9 10 / guard>10 2 / range>8 2 / nested-i 2）；已清理 31 文件同形嵌套 `<i>`（台账行 612），020680 因 0206 锁定未动。
多时点批次 9 张已核：ok 6 / needs-fix 3；030508、040804、071516b 已修（台账行 613）。
数值批次 10 张已核：**stats 10/10 与卡面一致，0 条 stats 需改**；010804/020704b/022806b 的文本/标签已修（台账行 614），071504 为 tts 图片文件名互换、json-db 不改。

## 5. 阶段 4：`ttscard/_back` 按立绘分类

- 现状：`_back` 180 个文件，未分类。
- 方法：先按文件名/尺寸分组；用立绘（`_portrait`/`_refs/art/portraits`）做视觉匹配；能确认的移到对应斗士 `_卡背/`；不能确认的**留在原地**并在清单标 `uncertain`。
- 验收：移动清单 + 剩余 uncertain 清单；不删除任何文件。

## 6. 阶段 5：覆盖率与 CI

- `scripts/en_verify.py coverage` 作为报告步骤（可选加 CI，不阻断）。
- 目标：en 有 effect 的 1262 张全部登记；UA 97 张优先。
- 每批更新 `08-verify` 的数字与 CI run。

## 7. 执行顺序

1. 阶段 1（27 张 bold）——已确认，先落库。
2. 阶段 2（UA 97 张）——按系列分批。
3. 阶段 3（疑点卡）——边跑边修。
4. 阶段 4（_back）——最后做，避免和卡文核验抢时间。
