# -*- coding: utf-8 -*-
"""只读扫描：json-db/en 全库文本语法/排版异常（不改文件）。
类别：
 T1 标点后缺空格   T2 空格误置(标点前/括号内)
 T3 字母数字粘连   T4 单词粘连(可切分为两个词典词)
 T5 单词重复       T6 句首小写/句末缺标点
 T7 标签边界缺空格  T8 括号/引号不配对
 T9 词典外词（仅报告，供人工判定）
"""
import json, re, os, sys, collections

ROOT = r"D:/Arkham Horror PSD/BattleConDB/battlecon-diy-zh/json-db/en"
from english_words import get_english_words_set
WORDS = set(w.lower() for w in get_english_words_set(['web2'], lower=True))
# 词形/专有补充
for suf in ('s','es','ed','d','ing','er','ers','est','ly','al','ic','ous','ive','ity','ies','ied','n\'t'):
    pass
EXTRA = set("""battlecon fighter fighters arena bases base style styles finisher finishers
unique ability abilities token tokens counter counters marker markers stance stances
ante anteing antes range power priority stun stuns stunned soak soaked soakable
discard discards discarded reshuffle reshuffled initiative opponent opponents
adjacent straight diagonal same different nearest farthest closest furthest
countered countering ignored ignoring reveal revealed reveals swap swapped
onwards onward matchup setup reposition repositioned retreat retreating
advance advancing close closing pull pulling push pushing pass passing
discardpile noncard noncards component components effect effects
armor armor1 armor2 armor3 armor4 toughness life lives hp
multiplayer solo coop cooperative
kyoryu khirg kadath cadenza cindra dareios demitras eligor endrbyt eretria
hephzibah iaxus karsten kehrolyn lesandra luc lymn magdelina marmelee mikhail
oriana ottavia pendros rez rukyuk seth shekhtur tanis triasdyn vanna vekyl
welsie zaamassal arec burman brynn byron cherri clive gaspar gerrard gizelda
hayden hector jager joal kaden kallistar kehrolyn khadath larimore lesandra
magdelina marmelee mikhail neurolin oriana ottavia pendros reno rez rukyuk
sagas sarafina seth shekhtur tanis taso thessaly torian triasdyn vanna vekyl
welsie zaamassal zohar alexian andrus azure balendin belisarius bors cadenza
cesar chevio clive cornelius d'janette demitras eli eligor endrbyt eretria
eustace eva garr hakon hephzibah hikaru iaxus iyan jaggar juto karsten karin
kehrolyn khirg kimi luc lymn mikhail mysandra nako nia oriana ottavia
pendros reno rez roxanne rukyuk sarafina seth shekhtur tanis taso thessaly
torian triasdyn vanna vekyl welsie zaamassal zohar
""".split())
WORDS |= EXTRA

TAG = re.compile(r"<[^<>]{1,24}>")
CJK = re.compile(r"[\u4e00-\u9fff]")

def texts(o, path=""):
    if isinstance(o, str):
        yield path, o
    elif isinstance(o, dict):
        for k, v in o.items():
            yield from texts(v, f"{path}.{k}" if path else k)
    elif isinstance(o, list):
        for i, v in enumerate(o):
            yield from texts(v, f"{path}[{i}]")

def strip_tags(s):
    return TAG.sub(lambda m: m.group(0), s)  # 保留标签，后续按段处理

def segs(s):
    """按标签切成纯文本段，返回 (段文本, 是否句首可判)"""
    out, buf = [], []
    for part in re.split(r"(<[^<>]{1,24}>)", s):
        if part.startswith("<") and part.endswith(">"):
            if buf:
                out.append("".join(buf)); buf = []
        else:
            buf.append(part)
    if buf: out.append("".join(buf))
    return out

findings = collections.defaultdict(list)
files = 0
for dp, _, fns in os.walk(ROOT):
    for fn in fns:
        if not fn.endswith(".json"): continue
        p = os.path.join(dp, fn)
        files += 1
        rel = os.path.relpath(p, ROOT).replace("\\", "/")
        try:
            d = json.load(open(p, encoding="utf-8"))
        except Exception as e:
            findings["PARSE"].append((rel, str(e))); continue
        for key, val in texts(d):
            if not val or CJK.search(val): continue
            # 结构类
            plain = TAG.sub("\x00", val)
            for m in re.finditer(r"\s+[,.;:!?)]", plain):
                findings["T2_space_before_punct"].append((rel, key, val))
            for m in re.finditer(r"\(\s+|\s+\)", plain):
                findings["T2_space_in_paren"].append((rel, key, val))
            for m in re.finditer(r"  +", plain):
                findings["T2_double_space"].append((rel, key, val))
            for m in re.finditer(r"(?<=[a-z0-9])(?=[A-Z][a-z])", plain):
                # 小写紧跟大写，前一段无空格
                findings["T4_camel"].append((rel, key, val))
            for m in re.finditer(r"(?<=[A-Za-z])[,.;:!?](?=[A-Za-z])", plain):
                frag = plain[max(0, m.start()-25):m.end()+25]
                findings["T1_punct_nospace"].append((rel, key, frag))
            for m in re.finditer(r"(?<=[a-z]{2})(?=[0-9])|(?<=[0-9])(?=[a-z]{2})", plain):
                frag = plain[max(0, m.start()-20):m.end()+20]
                findings["T3_letterdigit"].append((rel, key, frag))
            for m in re.finditer(r"\b(\w+)\s+\1\b", plain, re.I):
                findings["T5_dup"].append((rel, key, plain[max(0,m.start()-25):m.end()+25]))
            if re.search(r"(?<![.!?:;\x00])\s*$", plain) and re.search(r"[a-z]\s*$", plain):
                if len(plain.strip()) > 12:
                    findings["T6_no_end_punct"].append((rel, key, val))
            # 标签边界
            for m in re.finditer(r"</[a-z\-]+>[A-Za-z]", val):
                findings["T7_tag_no_space"].append((rel, key, val[max(0,m.start()-25):m.end()+25]))
            for m in re.finditer(r"[A-Za-z]<[a-z\-]+>", val):
                findings["T7_word_tag_nospace"].append((rel, key, val[max(0,m.start()-25):m.end()+25]))
            # 括号配对
            if plain.count("(") != plain.count(")"):
                findings["T8_paren"].append((rel, key, val))
            # 词典外词 / 粘连
            for s in segs(val):
                for w in re.findall(r"[A-Za-z][A-Za-z'-]*", s):
                    lw = w.lower().strip("'-")
                    if not lw or lw in WORDS: continue
                    if lw.endswith("'s") and lw[:-2] in WORDS: continue
                    if re.fullmatch(r"[A-Z]{2,4}s?", w): continue  # 缩写
                    split = None
                    for i in range(2, len(lw)-1):
                        a, b = lw[:i], lw[i:]
                        if len(a) >= 2 and len(b) >= 2 and a in WORDS and b in WORDS:
                            split = (a, b); break
                    if split:
                        findings["T4_glue"].append((rel, key, w, f"{split[0]} {split[1]}"))
                    else:
                        findings["T9_unknown"].append((rel, key, w))

for k in sorted(findings):
    v = findings[k]
    print(f"\n=== {k}: {len(v)}")
    seen = set()
    for item in v:
        s = " | ".join(map(str, item))
        if s in seen: continue
        seen.add(s)
        print("  ", s)
        if len(seen) >= 60: print("   ... (truncated)"); break
print(f"\nfiles={files}")
