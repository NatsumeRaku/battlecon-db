#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""疑点卡启发式扫描（报告模式，不改数据）。

用法：
  python scripts/audit_suspicious.py

输出：
  _plans/card-audit-suspects.csv
"""
from __future__ import annotations

import csv
import glob
import io
import json
import os
import re
from collections import Counter, defaultdict

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DB = os.path.join(ROOT, "json-db")
OUT = os.path.join(os.path.dirname(ROOT), "_plans", "card-audit-suspects.csv")
TIMINGS = {
    "Setup", "Ante", "Ante (Limited)", "Reveal", "Start", "Before", "Hit",
    "Damage", "After", "End", "Recycle", "When", "Whenever", "Ongoing",
    "Break", "Rush", "Sustain",
}
TIMING_TAG = re.compile(r"<(r-b|g-b|gy-b|o-b|bl-b|p-b)>(.+?)</\1>", re.S)
LATIN = re.compile(r"[A-Za-z]{3,}")
CJK = re.compile(r"[\u4e00-\u9fff]")


def load(tree):
    out = {}
    for path in glob.glob(os.path.join(DB, tree, "**", "*.json"), recursive=True):
        try:
            with io.open(path, encoding="utf-8-sig") as fh:
                doc = json.load(fh)
        except Exception:
            continue
        rid = str(doc.get("id") or "")
        if rid:
            out[rid] = doc
    return out


def num(value):
    if isinstance(value, int):
        return value
    if isinstance(value, str):
        m = re.search(r"-?\d+", value)
        if m:
            return int(m.group(0))
    return None


def flag_record(tree, rid, doc):
    flags = []
    text_fields = []
    for eff in doc.get("effects") or []:
        if not isinstance(eff, dict):
            continue
        text = eff.get("text") or ""
        text_fields.append(text)
        if re.search(r"<i-sb>\s*</i-sb>|<b>\s*</b>", text):
            flags.append("empty-tag")
        if re.search(r"<b>(?:(?!</b>).)*<b>", text, re.S):
            flags.append("nested-b")
        if re.search(r"<i>(?:(?!</i>).)*<i>", text, re.S):
            flags.append("nested-i")
        tags = [m.group(1) for m in TIMING_TAG.finditer(text)]
        if len(tags) >= 2:
            flags.append("multi-timing-tag")
        if "[待核]" in text or "TODO" in text:
            flags.append("todo")
        if tree == "zh":
            plain = re.sub(r"<[^>]+>", "", text)
            words = LATIN.findall(plain)
            if len(words) >= 3 and not CJK.search(plain):
                flags.append("zh-english-residue")
        timing = eff.get("timing") or ""
        if timing and timing not in TIMINGS:
            flags.append("timing-enum")
    all_text = " ".join(text_fields)
    if "[待核]" in all_text or "TODO" in all_text:
        flags.append("todo")
    stats = doc.get("stats") or {}
    if isinstance(stats, dict):
        r = num(stats.get("range"))
        p = num(stats.get("power"))
        pr = num(stats.get("priority"))
        g = num(stats.get("guard"))
        if r is not None and r > 8:
            flags.append("range>8")
        if p is not None and p > 12:
            flags.append("power>12")
        if pr is not None and pr > 9:
            flags.append("priority>9")
        if g is not None and g > 10:
            flags.append("guard>10")
    return sorted(set(flags))


def main():
    trees = {tree: load(tree) for tree in ("en", "zh", "zh-diy")}
    # linked symmetry
    linked_bad = defaultdict(set)
    for tree, docs in trees.items():
        for rid, doc in docs.items():
            link = doc.get("linked") or {}
            if isinstance(link, dict) and link.get("id"):
                other = docs.get(str(link["id"]))
                back = (other or {}).get("linked") or {}
                if back.get("id") != rid:
                    linked_bad[tree].add(rid)
    rows = []
    counts = Counter()
    for tree, docs in trees.items():
        for rid, doc in docs.items():
            flags = flag_record(tree, rid, doc)
            if rid in linked_bad[tree]:
                flags.append("linked-asymmetry")
            if flags:
                rows.append({
                    "tree": tree,
                    "id": rid,
                    "category": doc.get("category", ""),
                    "series": doc.get("series", ""),
                    "name": doc.get("name", ""),
                    "flags": " ".join(sorted(set(flags))),
                    "path": "",
                })
                counts.update(sorted(set(flags)))
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    with io.open(OUT, "w", encoding="utf-8-sig", newline="") as fh:
        writer = csv.DictWriter(fh, fieldnames=["tree", "id", "category", "series", "name", "flags", "path"])
        writer.writeheader()
        writer.writerows(rows)
    print("suspect rows", len(rows), "->", OUT)
    for k, v in counts.most_common():
        print(f"  {k}: {v}")


if __name__ == "__main__":
    main()
