# BattleCON 类别判据

卡面解剖（归一化到 375×525 后按比例描述）：

```
┌──────────────────────────────┐
│ 左上：风格图标 / 角标        右上：八角星、月牙、编号 │
│                              │
│       卡名（艺术字，位置浮动） │
│            插画              │
│        正文 / 数值条          │
│ 左下：角色名(类型)   右下：系列码 │
└──────────────────────────────┘
```

系列码只有 WAR / SLO / DEV / FAT / WAN / TRI 六种，一律白字。

---

## 一、图标类（模板匹配）

固定造型的灰黑图标，用多尺度 `TM_CCOEFF_NORMED`。模板从 3~5 张人工确认的正例卡裁取。

### unique_base（唯一基础卡）

- **位置**：右上，白条右端（x 78%~99%，y 0.5%~8.5%；裁模板取白条右半）
- **形态**：灰黑月牙，凹口朝左上
- **易混**：白色八角星（黑描边星形）出现在很多非唯一卡的同一位置，**必须排除**
- **阈值**：0.80。真阳性 0.94~1.00，八角星与插画阴影假阳性 0.31~0.65
- **每角色数量**：多数为 1，少数多张（实测分布 1:79, 2:2, 4:1, 5:1）

### finisher_a / finisher_b（必杀卡）

- **位置**：左上与右上**同时**各有一颗八角星（x 与 y 都在 0~9% 的角窗内）
- **分型**：靠右下角标区分 —— α 为 a，β 为 b
- **阈值**：双角都要 ≥ 0.72 才算命中；单角命中不算
- **易混**：卡名艺术字可能压住左上角的星，导致该角分数掉到 0.5 左右，**会被漏检**。发现漏检时先看是否被文字遮挡，再单独人工确认
- **数量**：通常 a/b 成对；若某系列只有 a 或只有 b，属图包缺卡，不是漏检

---

## 二、彩色图标类（HSV + 连通域）

### style1 ~ style5（风格招式卡）

- **位置**：左上，取卡体左上 13%×14% 区域（相对卡体宽高）
- **形态**：纯色几何图标，五种固定映射（经视觉 + 全库 OCR 双重验证，465 张 100% 一致）：

| 编号 | 颜色 | 形状 | 存储层标签 |
|---|---|---|---|
| style1 | 红 | 菱形 | `<red-diamond>` |
| style2 | 橙 | 五边形 | `<orange-pentagon>` |
| style3 | 黄（黄绿） | 六边形 | `<yellow-hexagon>` |
| style4 | 绿 | 倒三角 | `<green-tri-down>` |
| style5 | 蓝 | 圆形 | `<blue-circle>` |

- **颜色判定**（OpenCV H×2，取值 0~358°，取连通域内色相中位数）：

| 编号 | 色相区间 |
|---|---|
| 1 红 | ≥330 或 <18 |
| 2 橙 | 18~45 |
| 3 黄 | 45~88 |
| 4 绿 | 88~162 |
| 5 蓝 | 162~358 |

- **筛选条件**：饱和度 > 130，明度 > 70，面积 ≥ 60，**长宽比 0.65~1.45**，填充率 ≥ 0.35
- **⚠️ 长宽比上限必须是 1.45，不能放宽到 1.75**：角标上方常有一条白色横条，长宽比约 2.4；
  若上限过宽或只按面积取最大，横条会胜出，实测 465 张里错 43 张。收紧后 100% 正确。
- **必须排除**：金色徽章、白色六边形、橙色横带（靠长宽比 + 饱和度下限卡掉）
- **判类以颜色为准，形状只作人工核对**：同色不同形状的极少数情况来自导出压缩，颜色更稳

---

## 三、文字角标类（OCR）

角标是黑底白字的小块，位于卡片最底部。裁切 → 放大 8 倍（LANCZOS）→ 直接 OCR，**不二值化**。

### reference_styles / reference_bases / reference_finishers（参考卡）

- **判据**：卡片顶部白条中部偏右有一行页眉文字，内容为 `STYLES` / `BASES` / `FINISHERS`
- **位置**：y 0.4%~6.5%，x 16%~80%
- **注意**：页眉可能是续页，带 `(CONT'D)` 后缀，模板匹配会掉，需低阈值复检
- **实测结构**：STYLES 卡的 face 面印 STYLES、back 面印 FINISHERS，两面是不同参考卡；BASES 则占两个独立格位

### unique_ability（唯一能力卡）

- **判据**：左下角标为 `角色全名 (职业/难度)`，如 `ENDRBYT (TINKERER/ADVANCED)`
- **位置**：y 92.5%~100%，x 0~72%（必须裁到系列码之前）
- **辅助判据**：卡面几乎全是文字，下部有整块色带文字区，无 RANGE/POWER 数值条
- **⚠️ 顶部标题不可作为判据**：实测 0.020~0.060 条带在唯一能力卡与其他卡上都是 21/25 有字，无区分度
- **OCR 抖动**：`TINKERER` 常被读成 `YINKERER`、`ADVANCED` 常被读成 `AOVANGEO`，需纠错映射

### 卡种类卡（trapcard、planecard、formcard …）

- **判据**：左下角标为 `角色短名 (卡种名)`，卡种名**必须以 CARD 或 FORM 结尾**
- **与 unique_ability 的区别**：unique_ability 括号内是「职业/难度」，不含 CARD/FORM
- **命名**：卡种名盖写原样小写并去掉空格（`TRAP CARD` → `trapcard`）
- **状态后缀**要剥离：`SHACKLE CARD-ACTIVE` → `shacklecard`
- **实测 35 种**：mercenarycard、planecard、familiarcard、shacklecard、modulecard、formcard、
  trapcard、weaponcard、deitycard、morphform、levelform、modefinishercard、drinkcard、
  artifactcard、drawcard、suggestioncard、functioncard、pactcard、paradigmform、
  signaturemovecard、traitcard、aspectcard、genrecard、wishcard、dangerlevelform、
  stimcard、decisioncard、humanform、beginningembellishmentcard、endingembellishmentcard、
  clonecard、tacticscard、transgressioncard、facadeform、elementalform、viruscard

### 双面牌判定

同格位 face/back 两面**都是卡种名**才算双面牌，命名 `_a` / `_b`；同种多组写 `_a1` / `_b1`。

**不构成双面牌的情况**：

- 背面是角色立绘卡（只有角色全名 + 职业/难度，无 CARD/FORM）→ 两面各自独立
- 两面卡种名不同（如 `HUMAN FORM` / `ELEMENTAL FORM`）→ 仍算双面牌，各用自身卡种名

---

## 四、其他

### portrait（角色立绘卡）

- 判据：底部有大字角色全名白横幅，左侧有圆形头像
- 每角色通常 1 张
- **用途仅限图包命名**：这类卡只参与「按角标分类重命名」这一步，
  **不录入 json-db**（2026-12-02 用户裁定：卡背与立绘都不建 JSON 条目）。

> **图包命名 ≠ JSON 入库**。本文件（`categories.md`）讲的是图包分类与重命名，
> `portrait` / 各卡种类 / 参考卡等类别在这里都是合法命名值；
> 但真正写入 `json-db` 时，只录**有规则内容**的卡（卡名、数值栏、效果文本、卡类页脚至少其一）。
> 纯插画卡背与立绘卡一律跳过，见 `ocr-scan.md` 第五节。

### 卡名（title）—— 不是类别判据

卡名印在卡面上部，艺术字体，纵向位置逐卡浮动（y 约卡体 4%~13%），且常与插画连成大块暗区。

- **不要用固定条带裁切**：实测多次尝试都会抓到 RANGE 数值条或插画，因为数值条是干净孤立的暗带，而卡名与插画粘连
- **不要用 OCR**：字体连字使 OCR 丢字母
- **正确做法**：模板滑窗自定位，见 `scripts/title_locate.py`

---

## 五、三档导出分辨率

全库 1695 张实测：

| 尺寸 | 数量 | 占比 | 分布 |
|---|---|---|---|
| 375×525 | 1375 | 81.1% | WAR / FAT / SLO / DEV 主体 |
| 360×504 | 164 | 9.7% | TRI 专属 |
| 750×1050 | 156 | 9.2% | WAN 专属，DEV 少量 |

按系列细分：DEV 375×525=641 / 750×1050=16 / 360×504=12；FAT 全部 375×525(158)；
SLO 375×525=292 / 360×504=1；TRI 360×504=151；WAN 750×1050=140 / 375×525=6；
WAR 全部 375×525(278)。

处理：先按内容外接框裁剪，再归一到统一宽度（349），所有比例判据天然兼容三档。

---

## 附：实测分类规模（1695 张图库）

| 类别 | 数量 |
|---|---|
| style1~5 | 各 93（合计 465） |
| reference_bases | 221 |
| unique_ability | 118 |
| reference_finishers | 118 |
| finisher_a / finisher_b | 110 / 95 |
| reference_styles | 109 |
| unique_base | 92 |
| portrait | 80 |
| 各卡种类 | 合计 182 |
| 未归类 | 约 105 |

未归类部分主要是同格位背面为角色卡的普通招式卡，以及 OCR 无法识别角标的边缘情况。