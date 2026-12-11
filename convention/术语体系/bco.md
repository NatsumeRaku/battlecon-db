# bco · BattleCON Online 专用术语层

> 生效：2026-12-11（P1 骨架）。
> 适用：`json-db/en/11BCO/**`、`json-db/zh/11BCO/**`。
> 本层不接管 01–07；01–07 仍只按 `core.md` 与全局术语表校验。

## 1. 系列登记

| 项 | 值 |
|---|---|
| 号段 | `11` |
| 目录 | `11BCO` |
| `series` | `BCO` |
| `series_full` | `BattleCON Online` |
| `series_zh` | `战链线上` |
| `series_full_zh` | `战链线上` |
| 站点筛选显示 | `战链线上` |
| 来源 | `BCO Official` |
| 中文翻译来源 | `BCO Project` |

BCO 是线上数字卡，不是实体系列；不得套用 01–07 的实卡来源或中文实卡措辞。

## 2. 角色名与卡名

1. 所有 BCO 角色（原生与旧角色 BCO 版）的 `name` / `full_name` 统一为 **`Cyber <Base>`**。
   - 例：`Cyber Eligor`、`Cyber Seven`。
2. 所有 BCO 角色的 `name_zh` / `full_name_zh` 统一为 **`赛博·<中文名>`**。
   - 例：`赛博·埃力格`、`赛博·负七`（`负七` 为既有考据译名，待 P2 定稿）。
3. 角色卡以外的卡名（风格、独有招式、终结技、状态效果牌等）**不加** `Cyber ` / `赛博·` 前缀，沿用桌面版或 BCO 卡面名。
4. 旧角色 BCO 版必须用 `variant_of` 指回其 01–07 桌面版斗士 id；原生 BCO 角色不写 `variant_of`。
5. 旧角色 BCO 版只允许改数值与角色名前缀；卡文沿用桌面版。若在线 BCO 卡文与桌面版有文本差异，停止该试点，不自行改写。

## 3. 字段

| 字段 | 规则 |
|---|---|
| `bco_id` | BCO 原生标识。必填；同一角色唯一。允许 BCO 客户端的符号 id（如 `CHARACTER_SEVEN`），但不得用 `11` 号段数字 id 冒充原生 id。 |
| `variant_of` | 仅旧角色 BCO 版使用；值必须是已存在的 01–07 四位斗士 id（`^0[1-7]\d{2}$`）。 |
| `translationSource` | en 树写 `BCO Official`；zh 树统一写 `BCO Project`。不得写 `Official Card` 或 `Pending Verification`。 |
| `source` | BCO 条目只用 `BCO Official`。 |
| `component_list` / `linked` | BCO 条目只引用 `11` 号段 id；唯一例外是 `variant_of` 指回 01–07。 |

## 4. BCO 术语表（P1 基线）

> 本表只收 BCO 跨卡复用、且已有仓库先例或在线来源可对照的词。未定稿的 BCO 专有词标 `[BCO待核]`，P2 录入时再定；不得据本表批量改旧文。

| 英文 | 中文 | 说明 |
|---|---|---|
| BattleCON Online | 战链线上 | 系列名 |
| Cyber | 赛博· | 角色名前缀，仅角色卡 |
| Fighter | 斗士 | 角色 |
| Unique Ability | 特技(UA) | 卡类 |
| Style | 风格 | 卡类 |
| Unique Base | 独有招式 | 卡类 |
| Finisher | 终结技 | 卡类 |
| Force | 能量 | 资源 |
| Life | 生命 | 资源 |
| Power | 威力 | 数值 |
| Priority | 速度 | 数值 |
| Guard | 韧性 | 数值 |
| Range | 距离 | 数值 |
| Soak | 吸收 | BCO 旧称 `[BCO待核]`；与 01–07 的 `护甲` 分属两层，不互相替换 |
| Stun Guard | 韧性防护 `[BCO待核]` | BCO 卡面用词；不与 `Guard` 数值混同 |
| Stun | 眩晕 | 状态 |
| Stun Immunity | 眩晕免疫 | 状态 |
| Ignore Stun Guard | 无视韧性 | 关键词 |
| Reveal | 展示 | 时点 |
| Start | 开始 | 时点 |
| Before | 前置 | 时点 |
| Hit | 命中 | 时点 |
| Damage | 伤害 | 时点 |
| After | 后置 | 时点 |
| End | 结束 | 时点 |
| Recycle | 循环 | 时点；BCO 升级触发使用此词 |
| Ante | 投注 | 时点 |
| Limited Ante | 限定投注 | 时点 |
| Advance | 前进 | 移动 |
| Retreat | 后退 | 移动 |
| Push | 推动 | 移动 |
| Pull | 拉动 | 移动 |
| Close | 逼近 | 移动 |
| Move | 移动 | 移动 |
| Switch | 变招 | 卡名/机制名，不作卡类值 |
| Projection | 投影 | Sarafina 机制；沿用现有译名 |
| Empath | 共感 `[BCO待核]` | Seven 的 UA；P2 前不定稿 |
| Upgrade | 升级 | 风格升级 |
| Trigger | 触发 | 规则词 |
| Prevent | 防止 | 规则词 |
| Disable | 无效化 | 规则词 |

机读版本见 `bco/terms.json`；`check_terms.py --profile bco` 只读取该文件，不读本表的说明列。

## 5. P2 状态

P2 未启动，原因记录在 `bco/verify.json`：

- **原生试点**：Seven 的在线卡图与卡文齐全，但 BCO 客户端只给符号 id `CHARACTER_SEVEN`，没有可核验的 `11` 号段原生 id；按用户规则「缺原生 id 即停在 P1」，不占位、不编号。
- **旧角色试点**：Cadenza 的 BCO 套件与桌面版同名同文，符合「卡文沿用桌面版」；但 Battery / Press 的 BCO 数值只有仓库内旧转录，未取得可公开核对的在线 BCO 卡图或数据页，不能记为已核验。
- 其他旧角色候选（Sarafina / Hikaru / Magdelina / Eligor）在线 BCO 卡文与桌面版存在文本差异，按规则排除。

在补齐「原生数字 id」与「旧角色 BCO 数值的在线可核对来源」之前，不加任何 P2 卡文件，不批量。

## 6. 站点与资产

- 站点收录 BCO 时使用系列筛选 `战链线上` 与 `BCO` 徽标。
- 无 PSD 模板时使用 `docs/assets/bco/` 下的 BCO 图或纯文本卡面。
- BCO 资产只进 `docs/assets/bco/`，不得混入 `docs/assets/figures`、`docs/assets/style` 或 01–07 的资源目录。

## 7. 校验

```bash
python scripts/validate_json.py --profile bco
python scripts/check_terms.py --profile bco
python scripts/check_bco_scope.py
```

- `validate_json.py --profile bco`：BCO 结构、字段、前缀、`variant_of`、来源/翻译来源。
- `check_terms.py --profile bco`：BCO 中文禁用词与术语一致性；默认运行不检查 BCO。
- `check_bco_scope.py`：号段、目录、引用、`variant_of`、名前缀、全局术语与 01–07 零改动。
