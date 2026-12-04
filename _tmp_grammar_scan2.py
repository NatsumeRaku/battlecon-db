# -*- coding: utf-8 -*-
"""只读扫描 v2：json-db/en 语法/排版异常。带词形还原，减少假阳性。"""
import json, re, os, collections

ROOT = r"D:/Arkham Horror PSD/BattleConDB/battlecon-diy-zh/json-db/en"
from english_words import get_english_words_set
WORDS = set(w.lower() for w in get_english_words_set(['web2'], lower=True))
EXTRA = set("""battlecon arena bases base stance stances finisher finishers ante anteing
priority stun stuns stunned soak soaked soakable discard discards discarded
reshuffle reshuffled initiative opponent opponents adjacent straight diagonal
nearest closest counter counters token tokens marker markers component components
reposition repositioned retreat retreating matchup setup noncard hp
shield shields armor toughness
luc lymn magdelina marmelee mikhail oriana ottavia pendros rez rukyuk seth
shekhtur tanis triasdyn vanna vekyl welsie zaamassal arec burman cadenza
cindra dareios demitras eligor endrbyt eretria hephzibah iaxus karsten
kehrolyn lesandra khadath khirg sarafina taso thessaly torian zohar
kyoryu thalamus indines gravitar thaumatic visor mod t.o.
""".split())

def known(w):
    if w in WORDS or w in EXTRA: return True
    if not w: return False
    cands = set()
    for suf, rep in (("s",""),("es",""),("ies","y"),("ed",""),("ed","e"),("ied","y"),
                     ("ing",""),("ing","e"),("er",""),("er","e"),("ers",""),("est",""),
                     ("ly",""),("'s",""),("d","")):
        if w.endswith(suf) and len(w) > len(suf)+1:
            cands.add(w[:-len(suf)]+rep)
    for c in list(cands):
        if len(c) > 2 and c[-1] == c[-2]:
            cands.add(c[:-1])
    return any(c in WORDS or c in EXTRA for c in cands)

def texts(o, path=""):
    if isinstance(o, str): yield path, o
    elif isinstance(o, dict):
        for k, v in o.items(): yield from texts(v, f"{path}.{k}" if path else k)
    elif isinstance(o, list):
        for i, v in enumerate(o): yield from texts(v, f"{path}[{i}]")

TAGRE = re.compile(r"<[^<>]{1,24}>")
CJK = re.compile(r"[\u4e00-\u9fff]")
SKIP_KEYS = ("source", "category", "kind", "id", "file", "path", "image")

findings = collections.defaultdict(list)
files = 0
for dp, _, fns in os.walk(ROOT):
    for fn in sorted(fns):
        if not fn.endswith(".json"): continue
        p = os.path.join(dp, fn); files += 1
        rel = os.path.relpath(p, ROOT).replace("\\", "/")
        try: d = json.load(open(p, encoding="utf-8"))
        except Exception as e: findings["PARSE"].append((rel, str(e))); continue
        for key, val in texts(d):
            if not val or CJK.search(val): continue
            if key.split(".")[-1].split("[")[0] in SKIP_KEYS: continue
            plain = TAGRE.sub("\x00", val)
            for m in re.finditer(r"(?<=[a-z0-9])[,.;:!?](?= *[A-Za-z])", plain):
                if plain[m.start()-1:m.end()+2].strip() in (", etc",): continue
                frag = plain[max(0,m.start()-40):m.end()+40]
                findings["A_标点后缺空格"].append((rel, key, frag))
            for m in re.finditer(r"\s+[,.;:!?)]", plain):
                findings["B_标点前多空格"].append((rel, key, val))
            for m in re.finditer(r"  +|\t", plain):
                findings["B_连续空格"].append((rel, key, val))
            for m in re.finditer(r"(?<=[a-z])(?=[A-Z][a-z])", plain):
                findings["C_驼峰粘连"].append((rel, key, val[max(0,m.start()-30):m.end()+30]))
            for m in re.finditer(r"(?<=[a-z]{2})(?=[0-9])|(?<=[0-9])(?=[a-z]{2})", plain):
                if re.search(r"(?<=\b[0-9])[a-z]{2}$", plain[max(0,m.start()-3):m.end()]): pass
                findings["D_字母数字粘连"].append((rel, key, plain[max(0,m.start()-25):m.end()+25]))
            for m in re.finditer(r"\b(\w+)\s+\1\b", plain, re.I):
                findings["E_重复词"].append((rel, key, plain[max(0,m.start()-30):m.end()+30]))
            for m in re.finditer(r"</[a-z\-]+>(?=[A-Za-z])", val):
                findings["F_标签后缺空格"].append((rel, key, val[max(0,m.start()-30):m.end()+30]))
            if plain.count("(") != plain.count(")") or plain.count('"') % 2:
                findings["G_括号引号不配对"].append((rel, key, val))
            if re.search(r"[A-Za-z]-$|[A-Za-z]- ", plain):
                findings["H_悬空连字符"].append((rel, key, val))
            for s in TAGRE.split(val):
                for w in re.findall(r"[A-Za-z][A-Za-z']*", s):
                    lw = w.lower().strip("'")
                    if len(lw) < 4 or known(lw): continue
                    if w.isupper(): continue
                    split = None
                    for i in range(2, len(lw)-1):
                        a, b = lw[:i], lw[i:]
                        if known(a) and known(b): split = (a, b); break
                    if split: findings["I_单词粘连"].append((rel, key, w, f"{split[0]}|{split[1]}"))
                    else: findings["J_词典外生词"].append((rel, key, w))

for k in sorted(findings):
    v = findings[k]
    shown, seen = 0, set()
    print(f"\n=== {k}: {len(v)}")
    if k == "J_词典外生词":
        cnt = collections.Counter(x[2].lower() for x in v)
        print("  ", ", ".join(f"{w}x{c}" for w, c in cnt.most_common(80)))
        continue
    for item in v:
        s = " | ".join(map(str, item))
        if s in seen: continue
        seen.add(s); print("  ", s); shown += 1
        if shown >= 40: print(f"   ... 共 {len(v)}"); break
print(f"\nfiles={files}")
