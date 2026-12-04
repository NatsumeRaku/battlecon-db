# -*- coding: utf-8 -*-
"""renumber plan: 13 roles (DEV 11 + DEX 2). 只生成计划，不改文件。"""
import json, os, re, glob, collections

IMG = r"D:/Arkham Horror PSD/BattleConDB/tts_card/cards/sliced_by_code"
JS  = r"D:/Arkham Horror PSD/BattleConDB/battlecon-diy-zh/json-db/en"
DEV = ["0213 Gar","0214 Gaspar Geddon","0215 Gerard Matranga","0217 Iaxus the Shattered",
       "0218 Joal Kalmor","0220 Kaitlyn van Sorrel","0221 Karin Brandtford","0222 Lesandra Machan",
       "0223 Lymn","0224 Malandrax Mecchi","0227 Neuromille Kei"]
DEX = ["0601 Borneo","0602 Juto"]
SER = {"0213":"02","0214":"02","0215":"02","0217":"02","0218":"02","0220":"02","0221":"02",
       "0222":"02","0223":"02","0224":"02","0227":"02","0601":"06","0602":"06"}

def remap(sid, dex=False):
    """sid: 6位(可带b)。返回新 id。"""
    b = sid.endswith("b")
    core = sid[:-1] if b else sid
    pre, n = core[:4], int(core[4:])
    if dex:
        if not b and n == 5: return pre + "04"          # bases face 105 -> 104
        if not b and n == 13: return pre + "05"         # finisher a 113 -> 105
        if not b and n == 14: return pre + "05b"        # finisher b 114 -> 105b
        if b and n in (3, 4): return sid                # 已是 03b/04b
        if not b and n in (3, 4): return pre + f"{n:02d}b"  # 缺 b 的 reference 背 03/04 -> 03b/04b
        return sid
    if b and n == 4: return sid                          # bases back 04b 不动
    if not b and n == 5: return pre + "04"               # bases face 05 -> 04
    if b and n == 6: return pre + "05b"                  # finisher b 06b -> 05b
    if not b and n == 7: return pre + "05"               # finisher a 07 -> 05
    if 8 <= n <= 79: return pre + f"{n-2:02d}" + ("b" if b else "")
    return sid

RX = re.compile(r"^(\d{6}b?)_")
report = {}
for role in DEV + DEX:
    dex = role in DEX
    m = {}
    for p in glob.glob(f"{IMG}/{SER[role[:4]]}*/{role}/**/*", recursive=True):
        if not os.path.isfile(p): continue
        b = os.path.basename(p); mm = RX.match(b)
        if mm: m.setdefault(mm.group(1), set()).add(os.path.relpath(p, IMG))
    for p in glob.glob(f"{JS}/{SER[role[:4]]}*/{role}/**/*.json", recursive=True):
        b = os.path.basename(p); mm = RX.match(b)
        if mm: m.setdefault(mm.group(1), set()).add(os.path.relpath(p, JS))
    mp = {}
    for k in m:
        t = remap(k, dex)
        if t != k: mp[k] = t
    # 校验：双射 + 目标不撞现存未改 id
    tgt = collections.Counter(mp.values())
    dup = [k for k, v in tgt.items() if v > 1]
    clash = [t for t in mp.values() if t in m and t not in mp]
    report[role] = dict(n=len(m), moved=len(mp), map=mp, dup=dup, clash=clash, files=sum(len(v) for v in m.values()))

for r, d in report.items():
    print(f"\n== {r}  ids={d['n']} moved={d['moved']} files={d['files']}")
    print("   ", ", ".join(f"{k}->{v}" for k, v in sorted(d['map'].items(), key=lambda x: (len(x[0]), x[0]))))
    if d['dup']: print("   !! 目标重复", d['dup'])
    if d['clash']: print("   !! 撞未改号", d['clash'])
print("\n总计移动 id:", sum(d['moved'] for d in report.values()), "涉及文件:", sum(d['files'] for d in report.values()))
