# 01 · 数据层交接

## 1. 目录与 id

```
json-db/{en,zh,zh-diy}/<系列>/<4位斗士> <英文名>/<6位卡id>_<slug>_<category>_<name>.json
```

id 规则（硬约束，`convention/schema.json` 之外由校验器兜底）：

| 长度 | 含义 | 例 |
|---|---|---|
| 4 位 | 斗士 | `0211` |
| 6 位 | 卡 | `021104` |
| 6 位 + `b` | 同一张卡的另一面 / 同名两版 | `021104b` |
| `xxxx95~99` | 非卡配件、立像 | `021198`、`021199` |
| 公共牌 | `00PUBLIC` 下 `0003`（Base）/`0004`（Style）/`0005`（Multiplayer Reference） | `00030406` |

BOSS 套牌（2026-12 定名，`convention/` 与 schema 已收录 category）：`Platform`（架势）、`Foundation`（套路）、`Setup`（设置）。EN 里 `Break` 是独立时点，已加入 `enums.timing`。

## 2. 一份卡 JSON 的骨架

```json
{
 "id": "021104",
 "name": "...", "name_zh": "...",
 "category": "Finisher",
 "series": "DEV", "series_full": "Devastation of Indines", "series_full_zh": "因甸斯的毁灭",
 "stats": {"range": "1~2", "power": 0, "priority": "0<initiative>", "guard": 3},
 "flavor": "...", "flavor_zh": "...",
 "effects": [{"eid": "e12ab34", "timing": "Hit", "condition": "", "effect": "…", "text": "<r-b>命中：</r-b>…"}],
 "source": "Official Card (TTS Mod)"
}
```

- 键顺序由 `schema.json` 的 `keyOrder` 决定，改数据时**保持原顺序**（脚本用 `keyOrder` 重排）。
- `effects[].eid` = `e` + sha1(`timing|effect`)[:6]，**改 effect 必须重算 eid**（`_plans/scripts/add_effect_ids.py`）。
- `stats.priority` 里的 `<initiative>` 表示卡面「▲」标记，不要删。
- `source` 枚举：`Official Card (TTS Mod)` / `Official Card (Scan)` / `DIY`（`convention/值域表.md`）。

## 3. 校验器与审计

| 脚本 | 作用 | 何时跑 |
|---|---|---|
| `scripts/validate_json.py [--strict]` | schema 校验（结构/枚举/键序/空串） | 每次改库，CI 必跑 |
| `scripts/check_terms.py` | 官方用语审计（禁用词、搭配） | CI 报告 |
| `scripts/check_flavor.py` | 风味文本审计（长度/残留英文） | CI 报告 |
| `scripts/check_verified_lock.py --base HEAD~1` | 已核验斗士锁 | CI 必跑 |
| `scripts/zh_text_audit.py` | 中文层审计（A1 condition 未译、A3 effect 含中文、A5 标签不平衡…） | 改中文后自查 |
| `scripts/note.py` | 给 id 加人工备注（`convention/id_note.json`） | 需要时 |

历史数字：全库 3358 档、0 违规；中文层审计 **A1–A6 已清零（2026-12-09：010405 的 A3、0235 的 12 处 A1 condition 均已修；0235 经用户授权 `[核验授权:0235]`）**。

## 4. 汉化口径（最容易做错的地方）

- **DEV 不重做**：DEV=官方中文实卡，中文文本是官方译文，**只准照卡面转录**，禁止重译、润色、英文回译。缺 → `[待核]`。
- 非 DEV 可汉化：按 `convention/中英译名对照表.md`、`官方搭配表.json`、`时点词表.md` 的硬表用词（威力/速度/距离/韧性/护甲/削命/激斗/招式/终结技/特技）。
- 标签只用存储层闭合标签：`<i>` `<b>` `<i-sb>` `<r-b>` `<g-b>` `<bl-b>` `<o-b>` `<p-b>` …；**禁图形字符**（▲🛡👥），显示层由 `符号映射表.md` 决定。
- `condition` 必须是中文（英文残留就是页面上「每当, you are stunned」那种 bug 的来源）。
- 括号说明一律斜体 `<i>（…）</i>`。

## 5. 核验体系（本项目最独特的部分）

`convention/斗士核验状态.json`：

```json
{"zh": {"0211": {"verified": true, "basis": "用户实拍全套…", "notes": "…", "date": "2026-12-06"}}}
```

- 页面 `__VERIFIED__` 与总览页绿色「核验」徽章都读这个文件；`check_verified_lock.py` 也读它。
- 当前已核验 8 位：0202、0206、0211、0214、0229、0230、0234、0235。
- 流程：用户拍卡 → `_plans/scripts/prep_photos.py` 烘焙 EXIF → 逐张读图/OCR → 改 zh 文本（照卡面）→ 登记 basis → 提交。

## 6. 台账与来源

- `战链json-db标准化修改表-2026-11-23.md`：每批改动一行，行号连续不复用。
- `convention/译名来源.json`：译名溯源（官方/赤鸮/社区/拟定），前端小圆点读它；**只有明确来源才登记**，别拿推测填。
- `convention/对照表/*.csv`：三张人读表（官方/赤鸮/社区），由 `_plans/scripts/name_tables.py` 生成。

## 7. 已知数据缺口

- `0216`/`0236` 两张 Boss 的 44 张卡**在 zh 树里没有文件**（en 有），需要实卡照片后照卡面补，**不要翻译**。
- `0206` zh 树 `name` 仍是 `Cairngort`，en 树已是 `Rexan`（行 600 只改了 en）；属已核验锁定文本，未授权不改。APP 侧用 `convention/app_aliases.json` 的 `short_name=Rexan/雷克森` 与旧名别名读取。
- `0208`/`0209` 的 DEV flavor 仍是英文（`I can't stop here.` / `I can fix that!`），需官方中文实卡或规则书源，禁止英文回译；`check_flavor` 只剩这 2 条。
- DIY 树（`zh-diy`）已汉化完成，但没有 `en` 对照树。
- 7 张 Style/UB/Finisher 的 `effects` 为空是正常的（卡面本身无效果，如 021801、021022）。
