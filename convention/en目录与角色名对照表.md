# en 树目录名 · 角色名对照表

> 用途：`json-db/en/` 与 `json-db/zh/` 的系列与角色目录**同构**（2 位系列码 + 4 位角色 id 前缀 + 英文 slug）。中文只在字段（`name_zh`／`full_name_zh`／`title`）与卡文中，不在路径上。本表是 id、en 目录、中文译名的唯一对应依据，改名须同步本表。
> **本次修订（2026-12-03）**：补 id 列、补 `00-public`／`06DEX`／`07SLO` 系列行、补 `0235 Twilight Magdelina`／`0236 Udstad`／`0707 Himel Nine`／`0508 Rin`，`King Alexian XXXVII` 更正为 `Alexian XXXVII`。目录数以当日 `json-db/en` 实存为准。
> 来源优先级：官方实卡/TTS 卡面页脚 > 官方 Wiki > 考据拟译。

## 一、系列目录

| 目录名 | 中文篇名 | 英文全名 | 页脚码 | 角色数 |
|---|---|---|---|---|
| `00-public` | 公共牌池 | Public / Common | — | 非系列（`01common bases`／`02multiplayer`／`03overload`／`04switch`） |
| `01*` | 战争篇-WAR | War of Indines | WAR | 18 |
| `03*` | 命运篇-FAT | Fate of Indines | FAT | 10 |
| `02*` | 毁灭篇-DEV | Devastation of Indines | DEV | 36 |
| `05*` | 流浪者篇-WAN | Wanderers of Indines | WAN | 10 |
| `04*` | 试炼篇-TRI | Trials of Indines | TRI | 10 |
| `07*` | 独立篇-SLO | Solo / Standalone | SLO | 15 |

## 二、战争篇-WAR（18 角色）

| id | en 目录 | 中文名 | 卡面短名 |
|---|---|---|---|
| `0101` | Cadenza | 凯莉星 | CADENZA |
| `0102` | Cherri Seneca | 切莉·塞内卡 | CHERRI |
| `0103` | Demitras Denigrande | 德米特拉斯·德尼格朗德 | DEMITRAS |
| `0104` | Hepzibah Culotre | 赫普兹巴·库洛特 | HEPZIBAH |
| `0105` | Hikaru Sorayama | 空山光 | HIKARU |
| `0106` | Kallistar Flarechild | 华彩骑士 | KALLISTAR |
| `0107` | Kehrolyn Ross | 卡罗琳·萝丝 | KEHROLYN |
| `0108` | Khadath Ahemusei | 科达斯·阿赫缪赛 | KHADATH |
| `0109` | Lixis Ran Kanda | 莉克希丝·澜·坎达 | LIXIS |
| `0110` | Luc von Gott | 吕克·冯·戈特 | LUC |
| `0111` | Magdelina Larington | 玛格德莉娜·拉灵顿 | MAGDELINA |
| `0112` | Regicide Heketch | 赫凯奇 | HEKETCH |
| `0113` | Rukyuk Amberdeen | 鲁奇优客·安布尔迪恩 | RUKYUK |
| `0114` | Sagas Seities | 萨加斯·塞提斯 | SAGAS |
| `0115` | Seth Cremmul | 塞斯·克雷穆尔 | SETH |
| `0116` | Tatsumi Nuoc Juto | 塔丝蜜·诺克与朱托 | TATSUMI |
| `0117` | Vanaah Kalmor | 瓦娜·卡尔莫 | VANAAH |
| `0118` | Zaamassal Kett | 扎马萨尔·凯特 | ZAAMASSAL |

> 注：卡面页脚曾见 `Vanaah Kalmour` 拼写变体，统一按库内 `Vanaah Kalmor`。

## 三、命运篇-FAT（10 角色）

| id | en 目录 | 中文名 | 卡面短名 |
|---|---|---|---|
| `0301` | Alumis | 阿露弥斯 | ALUMIS |
| `0302` | Baenvier Marlgrove | 班维尔·马格罗夫 | BAENVIER |
| `0303` | Baron Eustace Kherdoza | 尤斯提斯勋爵 | EUSTACE |
| `0304` | Irilandra Dayamorella | *（zh 树缺目录）* | IRIALANDRA |
| `0305` | Jager Brandtford | 雅格·布兰德福德 | JAGER |
| `0306` | Larimore Burman | 拉里莫尔·伯曼 | LARIMORE |
| `0307` | Sarafina Vanedran | 萨拉菲娜·范纳德兰 | SARAFINA |
| `0308` | Thessala Three | 塞萨莉亚·三 | THESSALA |
| `0309` | Welsie Acktern | 薇尔茜·阿克特恩 | WELSIE |
| `0310` | Xenitia Zook | 克塞妮蒂亚·祖克 | XENITIA |

> 注 1：`Irilandra Dayamorella` 为 TTS 实卡确认的 FAT 角色（形态牌带 `(FACADE FORM)` 页脚），en 已建 `0304`，中文名待定。
> 注 2：`Triallandra`、`Rin` 曾见 zh 旧 FAT 目录，现分别归 TRI 与 WAN。

## 四、毁灭篇-DEV（36 角色）

| id | en 目录 | 中文名 | 卡面短名 |
|---|---|---|---|
| `0201` | Adjenna Callista | 阿德婕娜·卡莉丝塔 | ADJENNA |
| `0202` | Alexian XXXVII | 亚历克希安三十七世 | ALEXIAN |
| `0203` | Arec Russel Zane | 艾瑞克 | AREC |
| `0204` | Aria | *（zh 树缺目录）* | ARIA |
| `0205` | Byron Krane | 拜伦·克兰 | BYRON |
| `0206` | Cairngort Rexan | 凯恩戈特·雷克森 | REXAN |
| `0207` | Cesar Grist | 塞萨尔·格里斯特 | CESAR |
| `0208` | Clinhyde Eight | 克林海德·八 | CLINHYDE |
| `0209` | Clive Melmont | 克莱夫·梅尔蒙特 | CLIVE |
| `0210` | Dragon Burman | 巨龙伯尔曼 | BURMAN |
| `0211` | Eligor Larington | 埃力格·拉灵顿 | ELIGOR |
| `0212` | Endrbyt | 安德伯特 | ENDRBYT |
| `0213` | Gar | 伽尔 | GAR |
| `0214` | Gaspar Geddon | 加斯帕·戈顿 | GASPAR |
| `0215` | Gerard Matranga | 杰拉德·马特兰加 | GERARD |
| `0216` | Havoc | 咏叹 | HAVOC |
| `0217` | Iaxus the Shattered | 亚克萨斯 | IAXUS |
| `0218` | Joal Kalmor | 乔尔·卡尔莫 | JOAL |
| `0219` | Kaija Septie Salix | 卡迦·塞蒂·柳 | KAIJA |
| `0220` | Kaitlyn van Sorrel | 凯特琳·韦佛 | KAITLYN |
| `0221` | Karin Brandtford | 卡琳·布兰德福德 | KARIN |
| `0222` | Lesandra Machan | 莱姗德拉·玛楚 | LESANDRA |
| `0223` | Lymn | 灵牧 | LYMN |
| `0224` | Malandrax Mecchi | 马兰德拉克斯 | MALANDRAX |
| `0225` | Marmelee Greyheart | 玛玫莉·朽心 | MARMELEE |
| `0226` | Mikhail Isen | 米哈伊尔·艾森 | MIKHAIL |
| `0227` | Neuromille Kei | 神经算脑·楷 | NEUROMILLE |
| `0228` | Oriana Vellopholetta | 奥莉安娜=瓦伦法拉妲 | ORIANA |
| `0229` | Ottavia Six | 奥塔维亚·六 | OTTAVIA |
| `0230` | Pendros Schalla | 潘卓罗斯·斯卡拉 | PENDROS |
| `0232` | Runika Zenanen | 茹妮卡·泽纳宁 | RUNIKA |
| `0233` | Shekhtur Lenmorre | 谢珂图尔·伦莫雷 | SHEKHTUR |
| `0234` | Tanis Trilives | 塔妮丝·崔弗斯 | TANIS |
| `0235` | Twilight Magdelina | 暮色之玛格莉娜 | TWILIGHT |
| `0236` | Udstad | — | UDSTAD |
| `0237` | Voco Astrum | 沃客·巨星 | VOCO |

> 注 1：`Rin` 于 2026-12-03 移出 DEV（原 `0231`），现单归 WAN `0508`。
> 注 2：`Lesandra Vance` 与 `0222 Lesandra Machan` 是两个不同角色；en 无 Vance 独立目录，待补。

## 五、流浪者篇-WAN（10 角色）

| id | en 目录 | 中文名 | 卡面短名 |
|---|---|---|---|
| `0501` | Anya Southwind | 安雅·南风 | ANYA |
| `0502` | Cionaodh O'Ciaominh | 希尔纳奥 | CIONAODH |
| `0503` | Dajiin Nidala | 达奎 | DAJIIN |
| `0504` | Feylana Chorgitz | 菲拉娜 | FEYLANA |
| `0505` | John Strong Stevenson | 约翰 | JOHN |
| `0506` | Kai Omekai | 凯 | KAI |
| `0507` | Kora Sev Traxae | 科拉 | KORA |
| `0508` | Rin | 凛·寒水 | RIN |
| `0509` | Ser Vekyl Vordos | 维凯尔 | VEKYL |
| `0510` | Wendy Thrystle | 温蒂 | WENDY |

> 注：`0508 Rin` 现存 12 档（UA 为背面 `050801b`）。

## 六、试炼篇-TRI（10 角色）

| id | en 目录 | 中文名 | 卡面短名 |
|---|---|---|---|
| `0401` | Amon Elcela | 阿蒙·埃尔塞拉 | AMON |
| `0402` | Burgundy XIII | 勃艮第十二世 | BURGUNDY |
| `0403` | Cindra Flama | 辛德拉·弗拉马 | CINDRA |
| `0404` | Dareios Kuel | 达雷俄斯·库尔 | DAREIOS |
| `0405` | Dravil Coldwater | 德拉维尔·寒水 | DRAVIL |
| `0406` | Hayden Morgan | 海登·摩根 | HAYDEN |
| `0407` | Lucida Malephaise | 露西达·玛勒菲斯 | LUCIDA |
| `0408` | Trias Blackwind | 特里亚斯·黑风 | TRIAS |
| `0409` | Uleyle Kimbhe | 金碧 | KIMBHE |
| `0410` | Wardlaw O'Brien | 沃德劳·奥布莱恩 | WARDLAW |

## 七、独立篇-SLO（15 角色）

| id | en 目录 | 中文名 | 卡面短名 |
|---|---|---|---|
| `0701` | Anath Adrasteia | 阿娜思·阿德拉斯特亚 | ANATH |
| `0702` | Andrus Dochartaigh | 安德鲁斯·多尔卡泰 | ANDRUS |
| `0703` | Claus Wyndhal | 克劳斯与温德尔 | CLAUS |
| `0704` | Dolores Malephaise | 多洛蕾丝·玛勒菲斯 | DOLORES |
| `0705` | Eliza | 伊丽莎 | ELIZA |
| `0706` | Evil Hikaru | 邪恶的光 | EVILHIKARU |
| `0707` | Himel Nine | 海梅尔九号 | HIMEL |
| `0708` | Jin | 金 | JIN |
| `0709` | Lucius | 卢修斯 | LUCIUS |
| `0710` | Merjoram Alexian | 梅乔拉姆·亚历克希安 | MERJORAM |
| `0711` | Oriax Two | 奥瑞亚克斯二世 | ORIAX |
| `0712` | Raritti Sikhar | 拉丽蒂·西卡尔 | RARITTI |
| `0713` | Rheye Cal | 瑞伊·卡尔 | RHEYE |
| `0714` | Takeshi Kamikaze | 神风武[待核] | TAKESHI |
| `0715` | Victor | 维克托 | VICTOR |

> 注：`0707 Himel Nine` 已建目录（原记录误作待考）。

## 八、公共招式（非角色卡）

TTS 分拣中读作 `public` 的为公共招式卡（卡面 `BASES` 页脚 + 系列角标），非角色卡。现位于 `sliced_by_code/00 PUBLIC/0002 Base/000201 Basic/<系列>/`（2026-12-05 由 `_public/_公共招式/` 迁入并编号），不建角色目录。

## 九、维护规则

1. 新增角色：先在本表登记 en 名与 4 位 id，再建 en 目录；en 目录名 = `id + 空格 + 英文 slug`。
2. 名称冲突以库内 `fighter.json` 的 `name`／`full_name` 为准（如 `Vanaah Kalmor` / `Kaitlyn van Sorrel` / `Lesandra Machan`）。
3. 卡面页脚与库内拼写不一致时，以库内为准并在本表注记页脚变体，供 OCR 别名表引用。
4. 中文名在此仅作索引；正式译文在 `zh` 树 `name_zh`／`full_name_zh`／`title`，冲突时以字段值为准。
