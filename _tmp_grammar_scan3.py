# -*- coding: utf-8 -*-
"""只读扫描 v3：收紧假阳性，输出可修清单。"""
import json, re, os, collections

ROOT = r"D:/Arkham Horror PSD/BattleConDB/battlecon-diy-zh/json-db/en"
from english_words import get_english_words_set
WORDS = set(w.lower() for w in get_english_words_set(['web2'], lower=True))
EXTRA = set("""ante antes anteing priority stun stuns stunned soak soaked discard
discards discarded reshuffle reshuffled initiative opponent opponents adjacent
nearest counter counters token tokens marker markers component components
reposition repositioned retreat retreating matchup setup noncard hp
shield shields teleport teleports teleported dreamscape darkside bloodlight
pactbound palmstrike spellbolt shapeshifting nightmarish crescendo crescendos
insight pacts force talisman marker environment environments holoprojection
thaumatic visor t.o. stun immunity guard chip
""".split())

def stems(w):
    c = set()
    for suf, rep in (("s",""),("es",""),("ies","y"),("ed",""),("ed","e"),("ied","y"),
                     ("ing",""),("ing","e"),("er",""),("er","e"),("ers",""),("est",""),
                     ("ly",""),("'s",""),("d",""),("n't","")):
        if w.endswith(suf) and len(w) > len(suf)+1: c.add(w[:-len(suf)]+rep)
    for x in list(c):
        if len(x) > 2 and x[-1] == x[-2]: c.add(x[:-1])
    return c

def known(w):
    if w in WORDS or w in EXTRA: return True
    return any(c in WORDS or c in EXTRA for c in stems(w))

def texts(o, path=""):
    if isinstance(o, str): yield path, o
    elif isinstance(o, dict):
        for k, v in o.items(): yield from texts(v, f"{path}.{k}" if path else k)
    elif isinstance(o, list):
        for i, v in enumerate(o): yield from texts(v, f"{path}[{i}]")

TAGRE = re.compile(r"<[^<>]{1,24}>")
CJK = re.compile(r"[\u4e00-\u9fff]")
findings = collections.defaultdict(list)

for dp, _, fns in os.walk(ROOT):
    for fn in sorted(fns):
        if not fn.endswith(".json"): continue
        p = os.path.join(dp, fn)
        rel = os.path.relpath(p, ROOT).replace("\\", "/")
        try: d = json.load(open(p, encoding="utf-8"))
        except Exception as e: findings["PARSE"].append((rel, str(e))); continue
        for key, val in texts(d):
            if not val or CJK.search(val): continue
            plain = TAGRE.sub("\x00", val)
            # 1 标点后缺空格（紧邻）
            for m in re.finditer(r"(?<=[a-z0-9])[,.;:!?](?=[A-Za-z])", plain):
                findings["A_标点后缺空格"].append((rel, key, plain[max(0,m.start()-35):m.end()+35]))
            # 2 重复标点 / 空标点
            for m in re.finditer(r"[,;:]{2}|\.\.(?!\.)|\.\s*,|\s+[,;:!?]", plain):
                findings["B_标点错乱"].append((rel, key, plain[max(0,m.start()-30):m.end()+30]))
            # 3 驼峰
            for m in re.finditer(r"(?<=[a-z])(?=[A-Z][a-z])", plain):
                findings["C_驼峰"].append((rel, key, plain[max(0,m.start()-30):m.end()+30]))
            # 4 重复词（排除拟声/强调：连续同词>=2 且都是语气词不列）
            for m in re.finditer(r"\b([A-Za-z]{3,})\s+\1\b", plain, re.I):
                findings["E_重复词"].append((rel, key, plain[max(0,m.start()-30):m.end()+30]))
            # 5 引号内外不一致
            if plain.count("\u201c") != plain.count("\u201d") or plain.count('"') % 2:
                findings["G_引号不配对"].append((rel, key, val))
            # 6 悬空连字符（空格插在连字符后）
            for m in re.finditer(r"\w+-\s+\w+", plain):
                findings["H_连字符断词"].append((rel, key, plain[max(0,m.start()-25):m.end()+25]))
            # 7 单词粘连：小写词，词典无，可切为两个词
            for s in TAGRE.split(val):
                for w in re.findall(r"\b[a-z][a-z']{3,}\b", s):
                    if known(w): continue
                    for i in range(2, len(w)-1):
                        a, b = w[:i], w[i:]
                        if known(a) and known(b):
                            findings["I_单词粘连"].append((rel, key, w, f"{a}|{b}")); break
            # 8 生词（供人工）
            for s in TAGRE.split(val):
                for w in re.findall(r"\b[A-Za-z][A-Za-z']{3,}\b", s):
                    if not known(w.lower().strip("'")):
                        findings["J_词典外生词"].append((rel, key, w))

for k in sorted(findings):
    v = findings[k]
    print(f"\n=== {k}: {len(v)}")
    if k == "J_词典外生词":
        cnt = collections.Counter(x[2] for x in v)
        print("  ", ", ".join(f"{w}x{c}" for w, c in cnt.most_common(200))); continue
    seen = set()
    for item in v:
        s = " | ".join(map(str, item))
        if s in seen: continue
        seen.add(s); print("  ", s)
