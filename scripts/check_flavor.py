#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""风味文本检查（报告模式，默认不阻断构建）。

依据 `convention/风味文本风格指南.md`：
  F1 英文残留：中文 flavor 里出现 ≥3 连续英文字母
  F2 长度异常：中文字数 / 英文词数 < 0.5（疑漏译）或 > 2.5（疑加戏）
  F3 解释性括号：中文括号内含 ≥4 汉字且不像专名
  F4 引号不统一：出现 "…" / “…” 但不是「…」
  F5 省略号：出现 "..."（半角三点）或连续两个以上「……」之外的写法

用法：python scripts/check_flavor.py [--strict]
输出：stdout 汇总 + _plans/flavor-issues.csv（在仓库外，不污染库）
"""
import csv
import glob
import io
import json
import os
import re
import sys
from collections import Counter

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DB = os.path.join(REPO, 'json-db')
OUT = os.path.join(os.path.dirname(REPO), '_plans', 'flavor-issues.csv')

CJK = re.compile(r'[\u4e00-\u9fff]')
EN_WORD = re.compile(r'[A-Za-z]+')
EN_LEFT = re.compile(r'[A-Za-z]{3,}')
PAREN = re.compile(r'[（(]([^）)]{4,})[）)]')
LEN_MIN, LEN_MAX = 0.5, 2.5


def zh_cards():
    for path in sorted(glob.glob(os.path.join(DB, 'zh', '**', '*.json'), recursive=True)):
        try:
            doc = json.load(io.open(path, encoding='utf-8-sig'))
        except Exception:
            continue
        rid = str(doc.get('id') or '')
        val = doc.get('flavor')
        if isinstance(val, str) and val.strip():
            yield rid, path, doc, val


def en_flavor(zh_path):
    en_path = zh_path.replace(os.sep + 'zh' + os.sep, os.sep + 'en' + os.sep, 1)
    try:
        doc = json.load(io.open(en_path, encoding='utf-8-sig'))
    except Exception:
        return ''
    val = doc.get('flavor')
    return val if isinstance(val, str) else ''


def main():
    rows = []
    counts = Counter()
    for rid, path, doc, zh in zh_cards():
        en = en_flavor(path)
        problems = []
        if EN_LEFT.search(zh):
            problems.append(('F1 英文残留', EN_LEFT.search(zh).group(0)))
        if en:
            zw = len(CJK.findall(zh))
            ew = len(EN_WORD.findall(en))
            if ew >= 4:
                ratio = zw / float(ew)
                if ratio < LEN_MIN:
                    problems.append(('F2 疑似漏译', '%.2f (%d字/%d词)' % (ratio, zw, ew)))
                elif ratio > LEN_MAX:
                    problems.append(('F2 疑似加戏', '%.2f (%d字/%d词)' % (ratio, zw, ew)))
        for m in PAREN.finditer(zh):
            inner = m.group(1)
            if len(CJK.findall(inner)) >= 4 and not re.search(r'[A-Za-z]', inner):
                problems.append(('F3 解释性括号', inner[:20]))
                break
        if re.search(r'"[^"]{2,}"|“[^”]{2,}”', zh) and '「' not in zh:
            problems.append(('F4 引号不统一', zh[:20]))
        if '...' in zh or (zh.count('…') % 2 != 0):
            problems.append(('F5 省略号', zh[:20]))
        series = str(doc.get('series') or '')
        bucket = 'DEV待核' if series == 'DEV' else '可执行'
        for kind, detail in problems:
            rows.append({'id': rid, 'series': series, 'bucket': bucket,
                         'kind': kind, 'detail': detail, 'zh': zh[:80]})
            counts[kind] += 1

    if rows:
        io.open(OUT, 'w', encoding='utf-8-sig', newline='').write('')
        with io.open(OUT, 'w', encoding='utf-8-sig', newline='') as fh:
            w = csv.DictWriter(fh, fieldnames=['id', 'series', 'bucket', 'kind', 'detail', 'zh'])
            w.writeheader()
            w.writerows(rows)

    total = len(list(zh_cards()))
    dev = sum(1 for r in rows if r['bucket'] == 'DEV待核')
    todo = len(rows) - dev
    print('风味检查：%d 条 flavor，问题 %d 条（DEV待核 %d / 可执行 %d）' % (total, len(rows), dev, todo))
    bc = Counter((r['bucket'], r['kind']) for r in rows)
    for (b, k), n in sorted(bc.items()):
        print('  %-8s %-6s %d' % (b, k, n))
    if total:
        print('覆盖率：%.1f%% 无问题' % (100.0 * (total - len({r['id'] for r in rows})) / total))
    if '--strict' in sys.argv and counts['F1 英文残留']:
        return 1
    return 0


if __name__ == '__main__':
    sys.exit(main())
