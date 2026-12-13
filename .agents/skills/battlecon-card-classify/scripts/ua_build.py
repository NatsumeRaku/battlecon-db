# -*- coding: utf-8 -*-
"""把 ua_props.json 转成 UA 条目的 effects 草案（_work/ua_build.json）。

做四件事：截掉面板后的美术字/页脚、按缩进与行距分段、识别时点词与前缀条件、
给时点前缀套存储层标签；另外从正文抽取配件名与数量。

用法：
    ./mt-venv/Scripts/python.exe -S scripts/ua_build.py
可选输入 `_work/ua_fix.json`（逐卡修正表，见 references/ua-ocr.md §七）：
    {"0110": [["1 2.", "1-2."]], "tag_overrides": {"0110|Reveal": "g-b"}}
"""
import difflib
import glob
import json
import os
import re
import sys

ROOT = os.environ.get("BCDB_ROOT", r"D:\Arkham Horror PSD\BattleConDB")
WORK = os.path.join(ROOT, "_work")
DB = os.path.join(ROOT, "battlecon-diy-zh", "json-db", "en")

KW = [
    (r"^limited\s+ante\b", "Ante (Limited)", {"orange"}),
    (r"^ante\b", "Ante", {"orange"}),
    (r"^on\s+hit\b", "Hit", {"red"}),
    (r"^on\s+damage\b", "Damage", {"red"}),
    (r"^hit\b", "Hit", {"red"}),
    (r"^damage\b", "Damage", {"red"}),
    (r"^setup\b", "Setup", {"black", "gray"}),
    (r"^reveal\b", "Reveal", {"gray", "black"}),
    (r"^start\b", "Start", {"green"}),
    (r"^before\b", "Before", {"blue"}),
    (r"^after\b", "After", {"blue"}),
    (r"^end\b", "End", {"green", "black", "gray"}),
    (r"^recycle\b", "Recycle", {"gray", "black"}),
    (r"^ongoing\b", "Ongoing", {"black", "gray"}),
    (r"^whenever\b", "Whenever", {"purple"}),
    (r"^when\b", "When", {"purple"}),
]
# 规范化标签：按《符号映射表》，不按实拍偏差。实拍偏差进 tag_overrides。
TAGDEF = {"Setup": "b", "Reveal": "gy-b", "Start": "g-b", "End": "g-b",
          "Before": "bl-b", "After": "bl-b", "Hit": "r-b", "Damage": "r-b",
          "Ante": "o-b", "Ante (Limited)": "o-b", "When": "p-b", "Whenever": "p-b"}
BG = {"When": "Gray Bar", "Whenever": "Gray Bar",
      "Ante": "Orange Bar", "Ante (Limited)": "Orange Bar"}

COMMON = set("""the a an of to in on at is are was were be been being if or and but nor so as
you your yours we our ours they their theirs it its this that these those each every any all
some no not none may can could would should will shall must do does did done has have had
with from into onto over under up down out off for per than then when whenever while
one two three four five six seven eight nine ten first second third last next same other
another both either neither more most less least much many few several such only also just
even still yet again once twice here there where which who whom whose what why how
place places placed placing move moves moved moving gain gains gained lose loses lost
take takes taken taking deal deals dealt hit hits hitting attack attacks attacked
opponent opponents player players turn turns round rounds space spaces adjacent
range power priority guard armor chip damage life token tokens counter counters marker markers
card cards style styles base bases finisher finishers ante antes anteing
setup reveal start before after end ending recycle ongoing
you're you'll don't doesn't isn't aren't can't won't wasn't weren't it's that's
""".split())


def load_fixes():
    p = os.path.join(WORK, "ua_fix.json")
    if not os.path.exists(p):
        return {}, {}
    d = json.load(open(p, encoding="utf-8"))
    tg = d.pop("tag_overrides", {})
    return d, tg


FIX, TAGOVR = load_fixes()


def build_vocab():
    v = set(COMMON)
    for p in glob.glob(os.path.join(DB, "**", "*.json"), recursive=True):
        try:
            raw = open(p, encoding="utf-8").read()
        except Exception:
            continue
        v |= set(w.lower() for w in re.findall(r"[A-Za-z][A-Za-z'\-]+", re.sub(r"<[^>]+>", " ", raw)))
    return v


VOCAB = None


def split_token(t):
    """粘连词按词表二分成两个词（OCR 常把两个短词粘成一个），保不住就不动。"""
    global VOCAB
    if VOCAB is None:
        VOCAB = build_vocab()
    low = t.lower()
    if low in VOCAB or not low.isalpha() or len(low) < 5:
        return None
    for i in range(2, len(low) - 1):
        a, b = low[:i], low[i:]
        if a in VOCAB and b in VOCAB:
            return [t[:i], t[i:]]
    return None


def load_old():
    """旧条目仅用于数字纠错与差异对照，不作内容来源。"""
    old = {}
    for p in glob.glob(os.path.join(DB, "*", "*", "unique_ability*.json")):
        m = re.match(r"(\d{4})", os.path.basename(os.path.dirname(p)))
        if not m:
            continue
        old.setdefault(m.group(1), []).append(json.load(open(p, encoding="utf-8")))
    return old


def cut_panel(lines):
    """面板结束判据：行距突增（> max(0.075, 3×中位行距)）即截断；全大写行（美术字/页脚）丢弃。"""
    if not lines:
        return lines
    ys = [l["y_rel"] for l in lines]
    gaps = [ys[i] - ys[i - 1] for i in range(1, len(ys))]
    med = sorted(gaps)[len(gaps) // 2] if gaps else 0.04
    thr = max(0.075, 3.0 * med)
    end = len(lines)
    for i in range(1, len(lines)):
        if ys[i] - ys[i - 1] > thr:
            end = i
            break
    kept = []
    for l in lines[:end]:
        t = l["text"].strip()
        if len(t) > 2 and t.upper() == t and not re.match(r"^(WHEN|SETUP)", t):
            continue
        kept.append(l)
    return kept


def style_body(text):
    """内联标签：伤害类数值加粗；±修正值斜体小型大写。"""
    t = re.sub(r"\b(Armor|Chip|Stun Guard|Ignore Guard|Ignore Armor)\s*(\d+)?",
               lambda m: "<b>%s</b>" % m.group(0).strip(), text)
    t = re.sub(r"([+\-]\s?\d+)\s*(Power|Priority|Range|Guard)\b",
               lambda m: "<i-sb>%s %s</i-sb>" % (m.group(1).replace(" ", ""), m.group(2)), t)
    return t


def prefix_split(text, timing):
    """拆「时点前缀 + 条件 + 正文」。When/Whenever 的条件在逗号前，其余在冒号前。"""
    low = text.lower()
    if timing in ("When", "Whenever"):
        m = re.match(r"^(whenever|when)\b", low)
        start = m.end() if m else 0
        i = text.find(",", start)
        if i > 0:
            return text[:i + 1], text[start:i].strip(), text[i + 1:].strip()
        return text, "", ""
    i = text.find(":")
    if i > 0:
        m = re.match(r"^(limited\s+ante|ante|setup|reveal|start|before|after|on\s+hit|on\s+damage|end|recycle|ongoing)\b", low)
        cond = text[m.end():i].strip(" ,") if m else ""
        return text[:i + 1], cond, text[i + 1:].strip()
    return text, "", ""


def detect(txt, tokens):
    """时点行判据：首词命中词表 + 首字母大写 + 后接冒号/逗号。三条缺一不可，否则正文里的 When 会被误判。"""
    low = txt.lower()
    for pat, timing, ok in KW:
        m = re.match(pat, low)
        if not m:
            continue
        c0 = tokens[0]["c"] if tokens else "?"
        rest = txt[m.end():]
        if timing in ("When", "Whenever"):
            ok2 = txt[:1].isupper() and rest.lstrip()[:1].isalpha()
        else:
            ok2 = rest.lstrip()[:1] in (":", ",") and txt[:1].isupper()
        return (timing, c0, (c0 not in ok), rest.lstrip()[:1]) if ok2 else None
    return None


def repair_numbers(tokens, old_text):
    """与旧库对齐修数字：S/5、I/1、O/0、B/8 形近误识。仅当同位置词数相等才修。"""
    fixes = []
    conf = {"S": "5", "s": "5", "I": "1", "l": "1", "O": "0", "o": "0", "B": "8"}
    new_words = [t["t"] for t in tokens]
    old_words = re.findall(r"[A-Za-z0-9'+\-*.]+", re.sub(r"<[^>]+>", " ", old_text))
    for tag, i1, i2, j1, j2 in difflib.SequenceMatcher(None, old_words, new_words).get_opcodes():
        if tag != "replace" or (i2 - i1) != (j2 - j1):
            continue
        for k in range(i2 - i1):
            ow, nw = old_words[i1 + k], new_words[j1 + k]
            if ow.isdigit() and len(nw) <= 2 and nw[:1] in conf and not nw[1:].isdigit():
                cand = conf[nw[:1]] + nw[1:]
                if cand == ow:
                    tokens[j1 + k]["t"] = cand
                    fixes.append({"from": nw, "to": cand})
    return fixes


def build(rec, old_entries):
    cid = rec.get("id", "")
    tl = sorted([l for l in rec["lines"] if l["y_rel"] < 0.13], key=lambda z: z["y_rel"])
    title = tl[0]["text"].strip() if tl else ""
    if tl:
        t0 = tl[0]["y_rel"]
        extra = [l for l in tl[1:] if l["y_rel"] - t0 < 0.03 and l["text"].isupper()]
        title = " ".join([title] + [l["text"].strip() for l in extra])
    lines = [l for l in rec["lines"] if 0.10 <= l["y_rel"] <= 0.82 and l.get("score", 1) >= 0.55]
    lines = cut_panel(lines)
    if not lines:
        return {"rows": [], "flags": ["no_lines"]}
    body = [l for l in lines if l["y_rel"] >= 0.115]
    gaps = [body[i]["y_rel"] - body[i - 1]["y_rel"] for i in range(1, len(body))]
    med_gap = sorted(gaps)[len(gaps) // 2] if gaps else 0.035
    para_break = max(0.055, 1.45 * med_gap)
    xs = sorted(l["x0"] for l in body)
    margin = xs[len(xs) // 2] if xs else 0
    ind = max(6, int(0.018 * rec["size"][0]))

    rows, cur, desc, flags = [], None, [], []
    prev_y, prev_txt = None, ""
    for l in body:
        # 只在上一行以句末符号收尾时允许分段，否则会把句中换行拆成新段落
        closed = prev_txt.strip().endswith((".", "!", "?", ":", ")", "。"))
        new_para = prev_y is not None and (l["y_rel"] - prev_y) > para_break and closed
        if l["x0"] > margin + ind and closed:
            new_para = True
        prev_txt, prev_y = l["text"], l["y_rel"]
        if new_para and cur and not detect(l["text"].strip(), l["tokens"]):
            cur = None
        txt = l["text"].strip()
        tk = l["tokens"]
        if len(tk) > 1 and re.match(r"^[A-Z]$", tk[0]["t"]) and tk[1]["t"][:1].isupper() and len(tk[1]["t"]) > 2:
            l["tokens"] = tk[1:]
            txt = " ".join(t["t"] for t in l["tokens"])
        if l["tokens"] and len(l["tokens"]) > 1 and re.match(r"^[A-Z]$", l["tokens"][-1]["t"]) \
                and len(l["tokens"][-2]["t"]) > 2:
            l["tokens"] = l["tokens"][:-1]
            txt = " ".join(t["t"] for t in l["tokens"])
        hit = detect(txt, l["tokens"])
        if hit:
            timing, c0, mismatch, _ = hit
            if mismatch:
                flags.append("color_mismatch:%s(%s)" % (timing, c0))
            cur = {"timing": timing, "color": c0, "raw": [txt], "tokens": l["tokens"]}
            rows.append(cur)
        elif cur:
            cur["raw"].append(txt)
            cur["tokens"] += l["tokens"]
        elif not rows:
            desc.append(txt)
        else:
            # 既非时点行也无归属：视为持续效果段，独立成条
            cur = {"timing": "持续", "color": "black", "raw": [txt], "tokens": l["tokens"]}
            rows.append(cur)

    old_text = " ".join(e.get("text", "") for e in (old_entries[0].get("effects", []) if old_entries else []))
    out = []
    for r in rows:
        fixes = repair_numbers(r["tokens"], old_text) if old_text else []
        if fixes:
            flags.append("numfix:%d" % len(fixes))
        raw = []
        for tk in r["tokens"]:
            sp = split_token(tk["t"])
            raw.extend(sp if sp else [tk["t"]])
        full, prev, pending = "", None, ""
        for t in raw:
            if prev is not None and t == prev and re.match(r"^[A-Za-z]+$", t):
                continue
            prev = t
            if t == "-":
                if full and re.match(r".*\d$", full):
                    full += "-"
                else:
                    pending = "-"
                continue
            t, pending = pending + t, ""
            if not full:
                full = t
            elif re.match(r"^[.,;:!?)\]]+$", t) or full.endswith("("):
                full += t
            else:
                full += " " + t
        for a, b in FIX.get(cid, []):
            full = full.replace(a, b)
        if r["timing"] == "持续":
            out.append({"timing": "持续", "color": "black", "condition": "",
                        "text": re.sub(r"\s+", " ", style_body(full)).strip()})
            continue
        px, cond, rest = prefix_split(full, r["timing"])
        tag = TAGOVR.get("%s|%s" % (cid, r["timing"])) or TAGDEF.get(r["timing"], "b")
        body_txt = style_body(rest)
        text = ("<%s>%s</%s> %s" % (tag, px, tag, body_txt)) if rest else ("<%s>%s</%s>" % (tag, px, tag))
        item = {"timing": r["timing"], "color": r["color"], "condition": cond,
                "text": re.sub(r"\s+", " ", text).strip()}
        if r["timing"] in BG:
            item["background"] = BG[r["timing"]]
        out.append(item)
    return {"title": title, "desc": " ".join(desc), "rows": out, "flags": flags}


def components(text_all):
    """配件抽取：「has/have N X (Tokens|Counters|Markers|Cards)」。返回候选，人工过滤后才建条目。"""
    w2n = {"a": 1, "an": 1, "one": 1, "two": 2, "three": 3, "four": 4,
           "five": 5, "six": 6, "seven": 7, "eight": 8, "nine": 9, "ten": 10}
    pats = [
        r"(?:has|have)\s+(\d+|an?)\s+([A-Z][A-Za-z'\-]*?(?:\s[A-Z][A-Za-z'\-]*?)?)\s+(Tokens?|Counters?|Markers?|Cards?)\b",
        r"(?:has|have)\s+(\d+|an?)\s+([A-Z][A-Za-z'\-]+)\b(?=[.,\s])",
    ]
    for p in pats:
        cands = []
        for m in re.finditer(p, text_all):
            n = m.group(1)
            cnt = w2n.get(n.lower())
            if cnt is None and n.isdigit():
                cnt = int(n)
            if cnt is None:
                continue
            cands.append({"name": m.group(2).strip(), "count": cnt,
                          "kind_word": m.group(3) if (m.lastindex or 0) >= 3 else "",
                          "phrase": m.group(0)})
        if cands:
            return cands
    return []


def main():
    recs = json.load(open(os.path.join(WORK, "ua_props.json"), encoding="utf-8"))
    old = load_old()
    res = []
    for r in recs:
        b = build(r, old.get(r["id"]))
        all_txt = b.get("desc", "") + " " + " ".join(x["text"] for x in b["rows"])
        b.update({"id": r["id"], "name": r["name"], "series": r["series"], "file": r.get("file", ""),
                  "components": components(all_txt), "has_old": r["id"] in old})
        res.append(b)
    json.dump(res, open(os.path.join(WORK, "ua_build.json"), "w", encoding="utf-8"),
              ensure_ascii=False, indent=1)
    print("built", len(res), "rows", sum(len(x["rows"]) for x in res),
          "no_rows", sum(1 for x in res if not x["rows"]),
          "flagged", sum(1 for x in res if x["flags"]))


if __name__ == "__main__":
    main()
