# 卡面字体与配色规范

卡面各位置用哪款字体、什么字号、什么颜色。做模板匹配、OCR 预训练、渲染输出、图鉴排版都要用。

## 一、字体文件

项目内已备 6 款，位于 `battlecon-diy-zh/memory-pending/fonts/`（副本见 `_work/fonts/`、`_work/fonts2/`）：

| 文件 | 内部字体名 | 用途 |
|---|---|---|
| `ANGRYBLU.TTF` | Angryblue Regular | **卡名**（主用） |
| `ANGRC___.TTF` | Angryblue Controlled Regular | 卡名（笔画更规整的变体） |
| `Copperplate.ttf` | Copperplate Regular | 角色名 |
| `Copperplate Light.ttf` | Copperplate Light | 角色副标题、UA 名、参考卡标题 |
| `CharlemagneStd-Bold.otf` | Charlemagne Std Bold | **数值** |
| `TIMESR.ttf` | Times Regular | 正文效果文本 |

同目录还有 `battlecon-fonts.txt`（原始说明）与 `font.zip`。

## 二、位置对照

来自 `_work/fonts/battlecon-fonts.txt`，2026-12-02 语法/字形抽检确认：

| 卡面位置 | 字体 | 字号 | 备注 |
|---|---|---|---|
| **卡名** | AngryBlue | 72pt（通常） | 手绘风，连字严重 → **禁止 OCR**，用模板匹配或拼图实读 |
| **角色名** | Copperplate | 57pt | 立绘卡底部大横幅 |
| **角色副标题** | Copperplate Light | 30pt | 称号/职业，紧随角色名 |
| **UA 名** | Copperplate Light | 36pt | 特技卡标题 |
| **参考卡标题** | Copperplate Light | 64pt | `BASES` / `STYLES` / `FINISHERS` 页眉 |
| **数值**（距/力/速/韧） | Charlemagne Std Bold | 96pt | 衬线装饰体，相邻数值易粘连 |
| **正文效果** | Times | 28pt（通常） | 唯一适合常规 OCR 的位置 |

## 三、时点词配色

时点前缀（`开始：`/`结束：` 等）用固定颜色区分，可从颜色反推时点：

| 色组 | RGB | Hex | 用途 |
|---|---|---|---|
| 绿 | `0,128,0` | `008000` | **Start / End**（开始 / 结束） |
| 蓝 | `0,0,204` | `0000cc` | **Before / After**（前置 / 后置） |
| 红 | `179,0,0` | `b30000` | **On Hit / On Damage**（命中 / 伤害） |
| 黑 | `0,0,0` | `000000` | 其余全部 |

HSV 记法（原文）：SoB/EoB `100-120-50`、BA/AA `240-100-80`、OH/OD `0-100-70`。

对应存储层格式标签：绿=`<g-b>`、蓝=`<bl-b>`、红=`<r-b>`。
**注意**：`展示 Reveal` 用深灰粗 `<gy-b>`，`投注 Ante` 用橙粗 `<o-b>`，这两种不在上述三色表内，需另判。

## 四、用法要点

**模板匹配渲染卡名**：
必须用 `ANGRYBLU.TTF`（或 `ANGRC___.TTF`）渲染候选名，其他字体渲染分数会掉。
不同系列字距有差异，看候选间相对排序，不要用统一绝对阈值。

**OCR 预处理**：
- 卡名区（顶部 4%~13%）：跳过 OCR，走拼图实读
- 数值区：跳过 OCR，相邻数值会粘成 `84`/`54`
- 正文区（42%~88%）：Times 28pt，OCR 表现最好，可放心用
- 页脚区：无衬线体（非上表四款之一，**字体待核**），OCR 准确率约 95%

**重制卡面**：
按上表取字体字号，时点词按三色上色，其余黑色。

## 五、待核项

- **页脚字体**：2026-12-02 抽检发现页脚 `HAVOC (PLATFORM CARD)` 为无衬线体，
  与 `battlecon-fonts.txt` 所记「Pretty Much All The Text: Times」不符。
  可能该 txt 描述的是某位制作者的模板而非官方卡，或页脚另有专用字体。待补证。
- **字号单位**：原文记 pt，但扫描图为位图，实际字号需按卡面换算（375×525 基准）。
- **字距/行距**：原文无记载，模板匹配时需按高度档自适应，不要硬编码。