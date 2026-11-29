# -*- coding: utf-8 -*-
"""
A类内部一致性检测（零图源，机械穷尽）——交叉字段校验
检测项：系列≠目录 / 角色≠目录(全名vs简称提示) / 卡类≠文件名前缀 / zh英文残留 / 禁用术语
用法: python _verify_consistency.py
"""
import os, json, re

# 禁用术语（铁律7）
BANNED_TERMS = ["先攻", "攻击力", "防御力"]
# zh 英文残留需排除的术语缩写/机制名（中文实卡可印英文）
ZH_ALLOWED_EN = ["UA", "N/A", "OK", "Power", "Chip", "Armor", "Guard", "Life",
                 "Stun", "Start", "Hit", "After", "Before", "End", "Advance",
                 "Retreat", "Push", "Pull", "Optional", "When", "Whenever"]

def cls_prefix(fn):
    if fn == "character.json": return "character"
    m = re.match(r"^(.*?)_", fn)
    return m.group(1) if m else ""

def scan():
    rep = {"系列≠目录": [], "角色≠目录": [], "卡类≠文件名前缀": [], "zh英文残留": [], "禁用术语": []}
    for tree in ['en', 'zh']:
        root = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'json-db', tree)
        for dp, dn, fn in os.walk(root):
            rel = os.path.relpath(dp, root)
            series = rel.split(os.sep)[0] if rel != '.' else ''
            for f in fn:
                if not f.endswith('.json'): continue
                p = os.path.join(dp, f)
                try: d = json.load(open(p, encoding='utf-8'))
                except: continue
                # 系列 vs 目录
                sf = d.get('系列', '')
                if sf and series and sf != series and series not in ('待核验', '多人模式'):
                    rep["系列≠目录"].append(f"{tree}: {rel}/{f} 系列={sf!r} 目录={series!r}")
                # 角色 vs 目录（全名vs简称需人工甄别，仅列出）
                role_dir = os.path.basename(dp)
                rf = d.get('角色', '')
                if rf and role_dir not in ('', '.', 'en', 'zh') and rf != role_dir:
                    # 只列非"通用"且目录非系列名的
                    if rf not in ('通用', '多人模式') and role_dir not in EN_SETS_HINT:
                        rep["角色≠目录"].append(f"{tree}: {rel}/{f} 角色={rf!r} 目录={role_dir!r}")
                # 卡类 vs 文件名前缀
                cp = cls_prefix(f)
                cf = d.get('卡类', '')
                if cf and cp and cp not in ('character',) and cp != cf:
                    rep["卡类≠文件名前缀"].append(f"{tree}: {rel}/{f} 卡类={cf!r} 前缀={cp!r}")
                # zh 英文残留
                if tree == 'zh':
                    def has_en(t):
                        if not isinstance(t, str): return False
                        t2 = re.sub(r'<[a-z0-9-]+>', '', t)
                        t2 = re.sub(r'</[a-z0-9-]+>', '', t2)
                        words = re.findall(r'[A-Za-z]{2,}', t2)
                        return [w for w in words if w not in ZH_ALLOWED_EN]
                    def scan_eff(e, where):
                        if isinstance(e, list):
                            for it in e:
                                if isinstance(it, dict):
                                    for k, v in it.items():
                                        if k in ('效果', '条件'):
                                            w = has_en(v)
                                            if w: rep["zh英文残留"].append(f"{rel}/{f} [{k}] {w} :: {v[:35]!r}")
                        elif isinstance(e, dict):
                            for s, sub in e.items(): scan_eff(sub, where)
                    scan_eff(d.get('效果'), rel)
                    # 禁用术语
                    s = json.dumps(d, ensure_ascii=False)
                    for t in BANNED_TERMS:
                        if t in s: rep["禁用术语"].append(f"{rel}/{f} 含{t!r}")
    return rep

EN_SETS_HINT = {"命运篇-FAT","多人模式","战争篇-WAR","毁灭篇-DEV","毁灭篇扩展-DEX","流浪者篇-WAN","独立-SLO","试炼篇-TRI","超载板块-Overload"}

def main():
    r = scan()
    for k, v in r.items():
        print(f"===== {k} ({len(v)}条) =====")
        for x in v[:20]: print(f"  {x}")
        if len(v) > 20: print(f"  ... 共{len(v)}条")
        print()

if __name__ == "__main__":
    main()
