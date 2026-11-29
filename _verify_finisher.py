# -*- coding: utf-8 -*-
"""
双面卡错位检测器：终结技(双面) α/β 面卡名/数值/效果互异 + 待核/待补扫描
只读。用法: python _verify_finisher.py
检测信号：
  α/β卡名相同 / α/β数值相同 / 名称空 / 数值待核/待补 / 效果空
"""
import os, json

def check(path):
    d = json.load(open(path, encoding='utf-8'))
    if d.get('卡类') not in ('终结技(双面)',): return None
    name = d.get('名称', {}); num = d.get('数值', {}); eff = d.get('效果', {})
    if not isinstance(name, dict) or not isinstance(num, dict): return None
    a_n = name.get('α面', ''); b_n = name.get('β面', '')
    a_num = num.get('α面', {}); b_num = num.get('β面', {})
    issues = []
    if a_n and b_n and a_n == b_n: issues.append(f"α/β卡名相同={a_n!r}")
    if not a_n: issues.append("α面名称空")
    if not b_n: issues.append("β面名称空")
    if a_num and b_num and a_num == b_num: issues.append(f"α/β数值相同={a_num}")
    for side, n in (("α", a_num), ("β", b_num)):
        if isinstance(n, dict):
            for k, v in n.items():
                if isinstance(v, str) and ("待核" in v or "待补" in v):
                    issues.append(f"{side}面 {k}={v!r}")
    if not eff.get('α面') and not eff.get('β面'): issues.append("两面效果均空")
    elif not eff.get('α面'): issues.append("α面效果空")
    elif not eff.get('β面'): issues.append("β面效果空")
    return (path, issues) if issues else None

def main():
    for tree in ['en', 'zh']:
        root = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'json-db', tree)
        print(f"===== {tree} 双面卡错位检测 =====")
        n = 0
        for dp, dn, fn in os.walk(root):
            for f in fn:
                if not f.endswith('.json'): continue
                r = check(os.path.join(dp, f))
                if r:
                    n += 1
                    print(f"  {os.path.relpath(r[0], root)}")
                    for iss in r[1]: print(f"      - {iss}")
        if n == 0: print("  无错位")
        print(f"  共 {n} 条疑似错位\n")

if __name__ == "__main__":
    main()
