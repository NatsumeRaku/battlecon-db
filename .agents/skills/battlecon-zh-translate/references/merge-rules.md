# 汉化执行细则

## 译名检索顺序（逐级，取到即止）

0. **风味/背景类词（人名、地点、风格、机制名）专用顺序**（2026-12-03 用户定）：`rulebook/模式指南.md` > `rulebook/赤鸮用词库对照_已覆盖.csv` / `赤鸮覆盖变更清单.csv` / `赤鸮散词需人工清单.csv` > 网络资源（如 Indines Wiki）。规则术语、卡面效果、数值仍以官方规则书为第一准则，不适用本顺序。
1. `_work/双树官方对照.csv` —— 列：英文,中文,卡类,系列,角色,字段
2. `_work/译名裁决清单.csv` —— 列：类型,英文,赤鸮译,现有译,现行分级,裁决,卡类
   - `A-冲突` 已裁决采纳方写在第 6 列
   - `B-仅赤鸮` = 只有赤鸮有译（3.5 级）
   - `C-仅现有` = 考据译（无官方源）
3. `convention/中英译名对照表.md` —— 行尾注明来源等级：`卡背实读`（较高）/`拟译[待核]`（低）/`行NNN定案`
4. 赤鸮 xls（`BattleCon解包/BattleCon群内资料/【赤鸮】官方中文权威内容/`）
   - `BC用词库（及基础与额外模式）v3.xls`：常用术语 / 常用句型 / 故事背景（人名）/ 核心战盒
   - `斗士-浩劫 v2.xls`：DEV 32 角色逐卡表（含 UA/风格/终结技/配件）
   - `斗士-BOSS.xls`：BOSS 4 名
   - 读取：`D:/Arkham Horror PSD/BattleConDB/mt-venv/Scripts/python.exe` + `xlrd`
5. 全无 → 拟译：`name_zh` 写拟译 + `[待核]`（或 `[blank]` 若无法拟），登记台账

## 术语硬表

| en | zh | 备注 |
|---|---|---|
| Power | 威力 | |
| Priority | 速度 | 禁「先攻」（Speed 仅用于卡名） |
| Range | 距离 | |
| Guard | 韧性 | |
| Life | 生命 | |
| Armor | 护甲 | |
| Soak | 吸收 | |
| Stun / Stun Immunity | 眩晕 / 眩晕免疫 | `Stun the Opponent` = 眩晕对手 |
| Advance / Retreat | 前进 / 后退 | |
| Push / Pull | 推动 / 拉动 | 项目现用「推动」，赤鸮用「击退」，未统一前沿用卡面既有译 |
| Close | 逼近 | |
| Base | 招式 | 旧词 Base=基础 全库禁写 |
| Style | 风格 | |
| Finisher | 终结技 | |
| Unique Ability | 特技 | |
| Noncard Component | 非卡组件 | |
| Deplete | 消耗 | |
| Trash | 移除 | |
| Discard | 弃置 | |
| Regain | 回收 | 生命语境→回复 |
| Spend | 支付（计数物/token）/ 消耗（其它） | |
| Beat | 战节 | 项目现用「回合」，待统一 |
| Setup | 初始设置 | |
| Ante / Limited Ante | 投注 / 限定投注 | |
| Reveal | 展示 | |
| Ongoing | 常驻 | |
| Whenever | 每当 | 必带条件 |

## 时点封闭集（timing 值，保持英文）

`""`(常驻) / Reveal / Start / Before / Hit / After / End / Ongoing / Setup / Ante / Limited Ante / Whenever / On Hit / On Damage …

新时点先登记 `convention/时点词表.md`，不得自造。

## 结构约束

- `effects[]` 每项：`timing` / `condition` / `effect`(英文规范短句) / `text`(汉化) / 可选 `background`
- `effect` 是英文原文精简句，**不汉化**；`condition` 不汉化（按 2026-12-02 裁定：只译 text）
- Fighter 条目 `title`(称号) **存 en 英文原值**，中文译名存 `title_zh`（2026-12-03 用户裁定，原 WAR/FAT/DEV 29 档中文 title 已迁入 `title_zh`）；`level`(难度) / `fighting_styles`(类型) **存 en 英文，不汉化**（2026-12-03 用户裁定；旧中译值已作废，Novice=初级 / Slugger=强攻型 等不再回填）
- Fighter 新增 `special_mechanic_zh`：紧跟 en 的 `special_mechanic`，仅 zh 树；值为机制中文风味译名，斜杠复合词逐项译保留 `/`；无该 en 键则不建
- Fighter 新增 `unique_ability_zh`：紧跟 en 的 `unique_ability`，仅 zh 树；取同名卡文件 `name_zh`（`[待核]` 原样保留），`[blank]` 同填 `[blank]`；无该 en 键则不建
- Fighter 新增 `title_zh`：紧跟 en 的 `title`，仅 zh 树；值为称号中文译名，无出处则拟译 + `[待核]`；en `title` 为 `""` 同填 `""`；无该 en 键则不建
- 键序锚点见 `convention/键序表.md`：`name_zh` after `name`、`full_name_zh` after `full_name`、`special_mechanic_zh` after `special_mechanic`、`unique_ability_zh` after `unique_ability`、`title_zh` after `title`

## 写回脚本模板

```python
import json, io, os
D = 'json-db/zh/<系列>/<角色>'
NAME = {'<file>.json': '中文名', ...}
TEXT = {'<file>.json': {0: '中文…', 1: '中文…'}}
FLAVOR = {'<file>.json': '"中文…"'}
for fn, nz in NAME.items():
    p = os.path.join(D, fn)
    d = json.load(io.open(p, encoding='utf-8'))
    out = {}
    for k, v in d.items():
        out[k] = v
        if k == 'name':
            out['name_zh'] = nz
    d = out
    for i, t in TEXT.get(fn, {}).items():
        d['effects'][i]['text'] = t
    if fn in FLAVOR:
        d['flavor'] = FLAVOR[fn]
    io.open(p, 'w', encoding='utf-8').write(
        json.dumps(d, ensure_ascii=False, indent=1) + '\n')
```

写完后删除临时脚本，不留在库内。

## 展示格式（用户 2026-12-02 指定）

每条汉化点三行：

```
文件 | 键
中文值
英文原值
```

表格形式可用三列：`键 / 中文 / 英文`。
