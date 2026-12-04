# -*- coding: utf-8 -*-
"""执行：13 角色 id 重排（DEV 11 + DEX 2）。备份 → 两阶段改名 → json 引用同步 → 索引重映射。"""
import json, os, re, glob, shutil, collections, datetime

ROOT = r"D:/Arkham Horror PSD/BattleConDB"
IMG  = f"{ROOT}/tts_card/cards/sliced_by_code"
JS   = f"{ROOT}/battlecon-diy-zh/json-db/en"
DEV = ["0213 Gar","0214 Gaspar Geddon","0215 Gerard Matranga","0217 Iaxus the Shattered",
       "0218 Joal Kalmor","0220 Kaitlyn van Sorrel","0221 Karin Brandtford","0222 Lesandra Machan",
       "0223 Lymn","0224 Malandrax Mecchi","0227 Neuromille Kei"]
DEX = ["0601 Borneo","0602 Juto"]
SER = {r[:4]: r[:2] for r in DEV + DEX}

def remap(sid, dex=False):
    b = sid.endswith("b"); core = sid[:-1] if b else sid
    pre, n = core[:4], int(core[4:])
    if dex:
        if b: return sid
        if n == 3: return pre + "03b"
        if n == 4: return pre + "04b"
        if n == 5: return pre + "04"
        if n == 13: return pre + "05"
        if n == 14: return pre + "05b"
        return sid
    if b and n == 4: return sid
    if not b and n == 5: return pre + "04"
    if b and n == 6: return pre + "05b"
    if not b and n == 7: return pre + "05"
    if 8 <= n <= 79: return pre + f"{n-2:02d}" + ("b" if b else "")
    return sid

RX = re.compile(r"^(\d{6}b?)_")
plan, gmap = {}, {}
for role in DEV + DEX:
    dex = role in DEX
    sroot = glob.glob(f"{IMG}/{SER[role[:4]]}*")[0]
    jroot = glob.glob(f"{JS}/{SER[role[:4]]}*")[0]
    sdir = [f"{sroot}/{role}"]
    jdir = [f"{jroot}/{role}"]
    assert len(sdir) == 1 and len(jdir) == 1, (role, sdir, jdir)
    items = []
    for base, kind in ((sdir[0], "img"), (jdir[0], "json")):
        for p in glob.glob(f"{base}/**/*", recursive=True):
            if not os.path.isfile(p): continue
            fn = os.path.basename(p); m = RX.match(fn)
            if not m: continue
            old, new = m.group(1), remap(m.group(1), dex)
            gmap[old] = new
            if new != old:
                items.append((p, os.path.join(os.path.dirname(p), new + fn[len(old):]), kind))
    plan[role] = items

# 唯一性校验：同类内新名不重复；跨类同 id 允许（图与 json 同名不同扩展）
for role, items in plan.items():
    for kind in ("img", "json"):
        tgt = [n for _, n, k in items if k == kind]
        assert len(tgt) == len(set(tgt)), (role, kind)
print("计划文件数:", sum(len(v) for v in plan.values()), "| 受影响 id:", len([k for k, v in gmap.items() if k != v]))

stamp = datetime.datetime.now().strftime("%Y%m%d_%H%M")
bak = f"{ROOT}/backup/renumber_bases_{stamp}"
os.makedirs(bak, exist_ok=True)
shutil.copytree(JS, f"{bak}/en")
for role in DEV + DEX:
    src = f"{glob.glob(f'{IMG}/{SER[role[:4]]}*')[0]}/{role}"
    shutil.copytree(src, f"{bak}/img/{os.path.basename(src)}")
print("备份:", bak)

for role, items in plan.items():
    for o, n, k in items: os.rename(o, o + ".mvtmp")
for role, items in plan.items():
    for o, n, k in items:
        assert not os.path.exists(n), n
        os.rename(o + ".mvtmp", n)
print("改名完成")

pat = re.compile(r'"(\d{6}b?)"')
changed = 0
for role in DEV + DEX:
    jdir = f"{glob.glob(f'{JS}/{SER[role[:4]]}*')[0]}/{role}"
    for p in glob.glob(f"{jdir}/**/*.json", recursive=True):
        s = open(p, encoding="utf-8", newline="").read()
        t = pat.sub(lambda m: '"' + gmap.get(m.group(1), m.group(1)) + '"', s)
        if t != s:
            json.loads(t)
            open(p, "w", encoding="utf-8", newline="").write(t); changed += 1
print("json 引用更新:", changed, "档")
json.dump({k: v for k, v in gmap.items() if k != v}, open(f"{bak}/id_map.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
