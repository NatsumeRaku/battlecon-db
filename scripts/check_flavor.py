#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""风味文本检查（报告模式，默认不阻断构建）。

依据 `convention/风味文本风格指南.md`。检查分桶：
  - 可执行：非 DEV，可直接改
  - DEV待核：DEV 系列暂未逐条核对（用户 2026-12-06 口径），只记录不改

检查项：
  F1 英文残留：中文 flavor 里出现 ≥3 连续英文字母
  F2 长度异常：中文字数 / 英文字符数 < 0.15（疑漏译）或 > 0.70（疑加戏）
     —— 中文以字计、英文以字符计，实测 210 条非 DEV 译文比值 p5=0.22 / p50=0.31 / p95=0.44，故按字符比定带
  F3 解释性括号：中文括号内含 ≥4 汉字且无英文
  F4 引号不统一：用 ""/“” 且没有「」
  F5 省略号：出现 "..." 或单个「…」
  F6 未译：英文有 flavor、中文为空

用法：python scripts/check_flavor.py [--strict]
输出：stdout 汇总 + `_plans/flavor-issues.csv`（仓库外）
"""
import csv
import glob
import io
import json
import os
import re
import sys
import tempfile
from collections import Counter

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DB = os.path.join(REPO, 'json-db')
OUT = os.path.join(os.path.dirname(REPO), '_plans', 'flavor-issues.csv')

CJK = re.compile(r'[\u4e00-\u9fff]')
EN_WORD = re.compile(r'[A-Za-z]+')
EN_LEFT = re.compile(r'[A-Za-z]{3,}')
PAREN = re.compile(r'[（(]([^）)]{4,})[）)]')
QUOTES = re.compile(r'"[^"]{2,}"|“[^”]{2,}”')
LEN_MIN, LEN_MAX = 0.15, 0.70


def pairs():
    """遍历 zh 卡，返回 (rid, series, zh_flavor, en_flavor)。"""
    for path in sorted(glob.glob(os.path.join(DB, 'zh', '**', '*.json'), recursive=True)):
        try:
            doc = json.load(io.open(path, encoding='utf-8-sig'))
        except Exception:
            continue
        rid = str(doc.get('id') or '')
        series = str(doc.get('series') or '')
        zh = doc.get('flavor')
        zh = zh if isinstance(zh, str) else ''
        en_path = path.replace(os.sep + 'zh' + os.sep, os.sep + 'en' + os.sep, 1)
        try:
            en_doc = json.load(io.open(en_path, encoding='utf-8-sig'))
        except Exception:
            continue
        en = en_doc.get('flavor')
        en = en if isinstance(en, str) else ''
        if not zh.strip() and not en.strip():
            continue
        yield rid, series, zh, en


def check(zh, en, series=''):
    problems = []
    if not zh.strip():
        if en.strip():
            problems.append(('F6 未译', en[:40]))
        return problems
    m = EN_LEFT.search(zh)
    if m:
        problems.append(('F1 英文残留', m.group(0)))
    # DEV 是官方中文实卡：中文由官方译文直接录入，不是我们翻的。
    # 长度比（F2）、解释性括号（F3）、引号（F4）、省略号（F5）都是“我们译得对不对”的指标，
    # 对官方译文没有意义，且会把官方合法用法误判成问题 —— 一律不查。
    if series == 'DEV':
        return problems
    zw, ec = len(CJK.findall(zh)), len(re.sub(r'\s', '', en))
    if en.strip() and ec >= 12:
        ratio = zw / float(ec)
        if ratio < LEN_MIN:
            problems.append(('F2 疑似漏译', '%.2f (%d字/%d字符)' % (ratio, zw, ec)))
        elif ratio > LEN_MAX:
            problems.append(('F2 疑似加戏', '%.2f (%d字/%d字符)' % (ratio, zw, ec)))
    for p in PAREN.finditer(zh):
        inner = p.group(1)
        if len(CJK.findall(inner)) >= 4 and not re.search(r'[A-Za-z]', inner):
            problems.append(('F3 解释性括号', inner[:20]))
            break
    if QUOTES.search(zh) and '「' not in zh:
        problems.append(('F4 引号不统一', zh[:20]))
    if '...' in zh or zh.count('…') == 1:
        problems.append(('F5 省略号', zh[:20]))
    return problems


def main():
    rows = []
    total = 0
    for rid, series, zh, en in pairs():
        total += 1
        bucket = 'DEV只查录入' if series == 'DEV' else '可执行'
        for kind, detail in check(zh, en, series):
            rows.append({'id': rid, 'series': series, 'bucket': bucket,
                         'kind': kind, 'detail': detail, 'zh': zh[:80], 'en': en[:80]})

    rows.sort(key=lambda r: (r['bucket'] != '可执行', r['kind'], r['id']))
    if rows:
        # CI 里仓库外没有 _plans/，写不进去就退回临时目录（报告模式不得因此阻断构建）
        out = OUT
        try:
            d = os.path.dirname(out)
            if d and not os.path.isdir(d):
                os.makedirs(d, exist_ok=True)
            with io.open(out, 'w', encoding='utf-8-sig', newline='') as fh:
                w = csv.DictWriter(fh, fieldnames=['id', 'series', 'bucket', 'kind', 'detail', 'zh', 'en'])
                w.writeheader()
                w.writerows(rows)
        except OSError:
            out = os.path.join(tempfile.gettempdir(), 'flavor-issues.csv')
            with io.open(out, 'w', encoding='utf-8-sig', newline='') as fh:
                w = csv.DictWriter(fh, fieldnames=['id', 'series', 'bucket', 'kind', 'detail', 'zh', 'en'])
                w.writeheader()
                w.writerows(rows)
            print('（仓库外不可写，清单写到 %s）' % out)

    dev = sum(1 for r in rows if r['bucket'] == 'DEV只查录入')
    todo = len(rows) - dev
    print('风味检查：%d 条（含未译）flavor，问题 %d 条（DEV只查录入 %d / 可执行 %d）'
          % (total, len(rows), dev, todo))
    bc = Counter((r['bucket'], r['kind']) for r in rows)
    for (b, kind), n in sorted(bc.items()):
        print('  %-8s %-8s %d' % (b, kind, n))
    hard = sum(1 for r in rows if r['bucket'] == '可执行' and r['kind'].startswith('F1'))
    if '--strict' in sys.argv and hard:
        return 1
    return 0


if __name__ == '__main__':
    sys.exit(main())
