# -*- coding: utf-8 -*-
"""
三向清单对账脚本：图包(TTS) <-> en库 <-> zh库
只读，不写库。产出差异报告。
用法: python _reconcile.py [系列]   # 系列省略则跑全部官方系列
"""
import os, re, json, sys

ROOT = os.path.dirname(os.path.abspath(__file__))
IMG_OLD = r"D:/Arkham Horror PSD/BattleConDB/output/tts-cards_old_1795870473"
IMG_CUR = r"D:/Arkham Horror PSD/BattleConDB/output/tts-cards"
EN = os.path.join(ROOT, "json-db", "en")
ZH = os.path.join(ROOT, "json-db", "zh")

# 系列: 图包目录名 -> (en系列目录名, zh系列目录名)
SERIES = {
    "war": ("战争篇-WAR", "战争篇-WAR"),
    "dev": ("毁灭篇-DEV", "毁灭篇-DEV"),
    "dex": ("毁灭篇扩展-DEX", "毁灭篇扩展-DEX"),
    "fat": ("命运篇-FAT", "命运篇-FAT"),
    "wan": ("流浪者篇-WAN", "流浪者篇-WAN"),
    "slo": ("独立-SLO", "独立-SLO"),
    "tri": ("试炼篇-TRI", "试炼篇-TRI"),
    "misc": (None, None),  # 图包 misc 是杂项，需特殊处理
    "_通用": ("多人模式", "多人模式"),
    "_多人模式": ("多人模式", "多人模式"),
    "_超载板块": ("超载板块-Overload", "超载板块-Overload"),
}

# 拼写差异映射：en库角色名首词 -> 图包目录名
SPELL = {
    "endrbyt": "enderbyt",
    "kajia": "kaija",
    "triallandra": "irilandradayamorella",
}

def img_roles_all():
    """全量扫描 old + current 两个目录(含misc)的角色目录名并集 -> {小写目录名: 图数}"""
    roles = {}
    for base in (IMG_OLD, IMG_CUR):
        for series in os.listdir(base):
            sp = os.path.join(base, series)
            if not os.path.isdir(sp): continue
            for role in os.listdir(sp):
                rp = os.path.join(sp, role)
                if not os.path.isdir(rp) or role.startswith("_"): continue
                n = len([f for f in os.listdir(rp) if f.lower().endswith((".png", ".jpg"))])
                roles.setdefault(role.lower(), []).append((os.path.basename(base), series, n))
    return roles

def find_img_dir(en_name):
    """en角色名 -> 图包目录名（首词+拼写映射）"""
    base = en_name.split()[0].lower()
    if base in SPELL:
        base = SPELL[base]
    roles = img_roles_all()
    for k in roles:
        if k == base or k.startswith(base) or base.startswith(k):
            return k
    return None

# 图包文件名 -> 卡类
CARD_PATTERNS = [
    ("终结技", r"finisher"), ("风格", r"style_"), ("专属招式", r"unique_"),
    ("特技(UA)", r"_ua_"), ("状态效果牌", r"statecard"), ("面向牌", r"aspectcard"),
    ("配件", r"accessory"), ("镣铐牌", r"shackle"), ("神格牌", r"deitycard"),
    ("仙灵牌", r"faecard"), ("武器牌", r"weaponcard"), ("建议牌", r"suggestioncard"),
    ("违抗牌", r"transgressioncard"), ("流派牌", r"genrecard"), ("战术牌", r"tacticscard"),
    ("命运牌", r"faecard"), ("灵铐牌", r"shackle"), ("参考牌", r"reference"),
    ("越界牌", r"transgression"), ("嵌板", r"function"), ("愿望牌", r"wish"),
    ("陷阱牌", r"trap"), ("形态牌", r"form"), ("刺激剂牌", r"serum"),
    ("位面牌", r"plane"), ("激活/响应卡", r"active"), ("角色盒", r"portrait"),
]

def cls_of_img(fn):
    n = fn.lower()
    if "_back" in n or n.startswith("_卡背") or n.startswith("_check"): return None
    for k, pat in CARD_PATTERNS:
        if re.search(pat, n): return k
    return "未知"

def cls_of_json(fn):
    if fn == "character.json": return "character"
    m = re.match(r"^(.*?)_", fn)
    return m.group(1) if m else fn[:-5]

def load_en_zh_names(en_series, zh_series):
    """读 en character.json 建立 英文名->中文名 映射"""
    mapping = {}
    ep = os.path.join(EN, en_series)
    if not os.path.isdir(ep): return mapping
    for role in os.listdir(ep):
        cf = os.path.join(ep, role, "character.json")
        if os.path.isfile(cf):
            try:
                d = json.load(open(cf, encoding="utf-8"))
                en_name = d.get("角色") or d.get("名称") or role
                cn_name = d.get("中文名") or ""
                mapping[en_name] = {"zh": cn_name, "en_dir": role}
            except Exception:
                pass
    return mapping

# en库残留的幽灵中文目录（实际对应英文角色已有图，或已删）
GHOST = {"咏唱", "杰拉德·马洛", "灵牧", "通用", "巨龙伯尔曼", "暮色之玛格莉娜", "Lesandra Vance"}

def stats_series(img_name, en_series, zh_series):
    """对单个系列做三向对账，返回报告行列表（图包用全量索引 old+current 并集）"""
    out = []
    en_dir = os.path.join(EN, en_series) if en_series else None
    zh_dir = os.path.join(ZH, zh_series) if zh_series else None

    en_roles = set(os.listdir(en_dir)) if en_dir and os.path.isdir(en_dir) else set()
    en_roles = {r for r in en_roles if os.path.isdir(os.path.join(en_dir, r)) and not r.startswith("_")}
    zh_roles = set(os.listdir(zh_dir)) if zh_dir and os.path.isdir(zh_dir) else set()
    zh_roles = {r for r in zh_roles if os.path.isdir(os.path.join(zh_dir, r))}

    # en -> zh 映射
    en2zh = load_en_zh_names(en_series, zh_series)

    out.append(f"### 系列 {img_name} (en={en_series} zh={zh_series})")
    out.append(f"en角色 {len(en_roles)} / zh角色 {len(zh_roles)}")

    # en 有但图包无（全量索引 + 拼写映射 + 排除幽灵）
    en_only_img = [en for en in sorted(en_roles) if en not in GHOST and find_img_dir(en) is None]
    if en_only_img: out.append(f"  [en有/图包无] {en_only_img}")

    # en 有但 zh 无（按中文名）
    zh_dir_names = zh_roles
    en_only_zh = []
    for en_name, info in en2zh.items():
        cn = info["zh"]
        if cn and cn not in zh_dir_names:
            en_only_zh.append(f"{en_name}->{cn}")
    if en_only_zh: out.append(f"  [en有/zh缺目录] {en_only_zh}")

    # zh 有但 en 无
    zh_only = []
    all_cn = {info["zh"] for info in en2zh.values()}
    for zr in zh_roles:
        if zr not in all_cn:
            zh_only.append(zr)
    if zh_only: out.append(f"  [zh有/en缺] {zh_only}")

    # 每角色卡数对比
    out.append("  卡数对比(图/en/zh):")
    all_img = img_roles_all()
    for en_name in sorted(en_roles):
        info = en2zh.get(en_name, {})
        zh_name = info.get("zh", "")
        # 图包卡数（全量索引 + 拼写映射）
        base = en_name.split()[0].lower()
        if base in SPELL:
            base = SPELL[base]
        k = None
        for key in all_img:
            if key == base or key.startswith(base) or base.startswith(key):
                k = key; break
        ic = sum(n for _, _, n in all_img[k]) if k else 0
        # en 卡数
        en_role_dir = os.path.join(en_dir, en_name) if en_dir else None
        en_c = len([f for f in os.listdir(en_role_dir) if f.endswith(".json")]) if en_role_dir and os.path.isdir(en_role_dir) else 0
        # zh 卡数
        zh_role_dir = os.path.join(zh_dir, zh_name) if zh_name and zh_dir else None
        zh_c = len([f for f in os.listdir(zh_role_dir) if f.endswith(".json")]) if zh_role_dir and os.path.isdir(zh_role_dir) else 0
        if ic == 0 and en_c == 0 and zh_c == 0: continue
        out.append(f"    {en_name} (图{ic}/en{en_c}/zh{zh_c})")
    return out

def main():
    args = sys.argv[1:]
    series_list = list(SERIES.keys()) if not args else args
    for s in series_list:
        if s not in SERIES:
            print(f"未知系列 {s}"); continue
        en_s, zh_s = SERIES[s]
        for line in stats_series(s, en_s, zh_s):
            print(line)
        print()

if __name__ == "__main__":
    main()
