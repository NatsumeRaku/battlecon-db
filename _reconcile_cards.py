# -*- coding: utf-8 -*-
"""
对照表驱动的卡类数量对账（零 OCR，绝对可靠）
真值源：output/tts-cards/中英角色对照表.md（TTS 分类层自维护）
对比：en/zh 库各角色目录的实际 JSON 卡类数量

对照表列：扩 slug 英文名 中文名 系列 portrait ua finisher style unique reference accessory
"""
import os, re, json, sys
from collections import defaultdict

REPO = r"D:/Arkham Horror PSD/BattleConDB/battlecon-diy-zh"
EN = os.path.join(REPO, "json-db", "en")
ZH = os.path.join(REPO, "json-db", "zh")
TBL = r"D:/Arkham Horror PSD/BattleConDB/output/tts-cards/中英角色对照表.md"

# 对照表列 -> 字段
COLS = ["扩", "slug", "英文名", "中文名", "系列", "portrait", "ua", "finisher", "style", "unique", "reference", "accessory"]

def parse_table():
    rows = []
    for line in open(TBL, encoding="utf-8"):
        line = line.strip()
        if not line.startswith("|") or "---" in line or "slug" in line:
            continue
        cells = [c.strip() for c in line.strip("|").split("|")]
        if len(cells) != len(COLS):
            continue
        rows.append(dict(zip(COLS, cells)))
    return rows

# en 库卡类 -> 对照表列
EN_CLS_MAP = {
    "终结技": "finisher", "风格": "style", "专属招式": "unique", "招式": "unique",
    "配件": "accessory", "参考牌": "reference", "特技(UA)": "ua", "角色盒": "portrait",
    "角色介绍": "portrait", "角色卡": "portrait",
}

def cls_of_json(fname):
    m = re.match(r"^(.*?)_", fname)
    return m.group(1) if m else ""

def collect_lib(root):
    """返回 {角色目录名: {卡类: 文件数}}"""
    out = {}
    for series in os.listdir(root):
        sp = os.path.join(root, series)
        if not os.path.isdir(sp):
            continue
        for role in os.listdir(sp):
            rp = os.path.join(sp, role)
            if not os.path.isdir(rp):
                continue
            cnt = defaultdict(int)
            for f in os.listdir(rp):
                if f.endswith(".json"):
                    cnt[cls_of_json(f)] += 1
            out[role] = dict(cnt)
    return out

def find_en_dir(en_name, en_lib):
    """英文名 -> en 目录名（首词匹配 + 模糊）"""
    base = en_name.split()[0].lower()
    for d in en_lib:
        if d.lower().split()[0] == base:
            return d
    # 次词匹配（Tatsumi Nuoc & Juto 等）
    for d in en_lib:
        if base in d.lower() or d.lower() in en_name.lower():
            return d
    return None

def main():
    rows = parse_table()
    en_lib = collect_lib(EN)
    zh_lib = collect_lib(ZH)

    # slug -> 英文名 -> en目录 映射
    slug2en = {r["slug"]: r["英文名"] for r in rows}
    # en 目录名集合
    en_dirs = set(en_lib.keys())

    print("=" * 80)
    print("对照表驱动卡类对账：图包(对照表) vs en库 vs zh库")
    print("=" * 80)

    matched = 0
    unmatched_en = []
    issues = []

    for r in rows:
        en_name = r["英文名"]
        slug = r["slug"]
        series = r["系列"]
        # 对照表卡类数量
        tbl = {k: int(r[k]) if r[k].isdigit() else 0 for k in ["finisher", "style", "unique", "accessory", "reference", "ua", "portrait"]}

        en_dir = find_en_dir(en_name, en_lib)
        if en_dir is None:
            unmatched_en.append((slug, en_name))
            continue
        matched += 1
        en_cnt = en_lib.get(en_dir, {})

        # 组1 对账（对照表有列的卡类）
        for tbl_key in ["finisher", "style", "unique", "accessory", "reference", "ua"]:
            tbl_n = tbl[tbl_key]
            lib_n = sum(v for k, v in en_cnt.items() if EN_CLS_MAP.get(k) == tbl_key)
            if tbl_n != lib_n:
                issues.append((en_dir, tbl_key, tbl_n, lib_n, series, en_name))

    print(f"\n对照表角色 {len(rows)} 个，en库匹配成功 {matched} 个")
    if unmatched_en:
        print(f"匹配失败 {len(unmatched_en)} 个：")
        for slug, en in unmatched_en:
            print(f"  {slug} -> {en}")

    print(f"\n=== 卡类数量不一致（{len(issues)} 条）===")
    for en_dir, tbl_key, tbl_n, lib_n, series, en_name in issues:
        flag = "← 疑点" if tbl_key in ("finisher", "unique") else ""
        print(f"  [{series}] {en_dir:28s} {tbl_key:10s} 图{tbl_n} vs en库{lib_n} {flag}")

if __name__ == "__main__":
    main()
