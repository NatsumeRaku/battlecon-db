#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""官方用语核查（报告模式，默认不阻断构建）。

数据源：convention/官方搭配表.json
  - terms[术语] = 允许出现在术语前的动词
  - forbid[术语] = 硬禁搭配（优先级最高）
  - specialHeads = 允许以「X：」开头但不是时点词的小标题

检查项：
  R1 术语搭配：术语前是已知动词但不在允许集合，或命中 forbid
  R2 时点前缀：effects[].text 以「X：」开头时，X 必须是时点词或 specialHeads

用法：
  python scripts/check_terms.py            # 报告，exit 0
  python scripts/check_terms.py --strict   # 有 forbid 违规时 exit 1
"""
import glob
import io
import json
import os
import re
import sys
from collections import Counter, defaultdict

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
TABLE = os.path.join(REPO, 'convention', '官方搭配表.json')
DB = os.path.join(REPO, 'json-db', 'zh')

TIMING = {'命中', '前置', '开始', '展示', '结束', '后置', '伤害', '循环', '投注',
          '翻面', '被实现', '变身', '触发', '急涌', '维持', '移除', '击破', '持续',
          '限定投注', '初始设置', '每当', '当', '常驻'}
GAP = re.compile(r'^(?:\d+|[一二两三四五六七八九十]+)?(?:次|点|个|张|名|枚|回合|格|层)?的?了?$')


def norm(text):
    return re.sub(r'<[^>]+>', '', text or '')


def load_texts():
    for path in sorted(glob.glob(os.path.join(DB, '**', '*.json'), recursive=True)):
        try:
            doc = json.load(io.open(path, encoding='utf-8-sig'))
        except Exception:
            continue
        rid = str(doc.get('id') or '')
        for key in ('unique_ability_zh', 'special_mechanic_zh', 'flavor'):
            val = doc.get(key)
            if isinstance(val, str) and val.strip():
                yield rid, key, norm(val), False
        for n, eff in enumerate(doc.get('effects') or []):
            if isinstance(eff, dict) and isinstance(eff.get('text'), str):
                yield rid, 'effects.%d.text' % n, norm(eff['text']), True


def main():
    table = json.load(io.open(TABLE, encoding='utf-8-sig'))
    terms = table.get('terms') or {}
    forbid = table.get('forbid') or {}
    special = set(table.get('specialHeads') or [])
    verbs = set()
    for allowed in terms.values():
        verbs.update(allowed)
    for forb in forbid.values():
        verbs.update(forb)
    verbs = sorted(verbs, key=len, reverse=True)

    issues = defaultdict(list)
    counts = Counter()
    for rid, field, text, is_effect in load_texts():
        dup = re.match(r'\s*([\u4e00-\u9fff])\1', text)
        if dup:
            issues['R3 重复字'].append((rid, field, dup.group(0), text[:40]))
            counts['R3'] += 1
        if is_effect:
            m = re.match(r'\s*[（(]?\s*([^：:，,。]{1,8})[：:]', text)
            if m:
                head = m.group(1).replace('【','').replace('】','').strip('（(「·* ')
                numeric = re.match(r'^[0-9０-９]+\+?\s*(威胁|点|层|格)?$', head)
                if head and not numeric and head not in TIMING and head not in special:
                    issues['R2 时点前缀'].append((rid, field, head, text[:50]))
                    counts['R2'] += 1
        body = re.sub(r'^\s*[（(]?\s*[^：:，,。]{1,8}[：:]\s*', '', text) if is_effect else text
        for term, allowed in terms.items():
            pos = 0
            while True:
                pos = body.find(term, pos)
                if pos < 0:
                    break
                head = body[max(0, pos - 12):pos]
                found = ''
                for v in verbs:
                    idx = head.rfind(v)
                    while idx >= 0:
                        if GAP.match(head[idx + len(v):]):
                            found = v
                            break
                        idx = head.rfind(v, 0, idx)
                    if found:
                        break
                if found:
                    bad = found in (forbid.get(term) or [])
                    if bad or found not in allowed:
                        sev = 'forbid' if bad else 'not_allowed'
                        issues['R1 术语搭配'].append((rid, field, '%s+%s' % (found, term), sev, text[:60]))
                        counts[sev] += 1
                pos += len(term)

    print('官方用语核查：R1 术语搭配 %d 条（其中 forbid %d）、R2 时点前缀 %d、R3 重复字 %d'
          % (len(issues['R1 术语搭配']), counts['forbid'], counts['R2'], counts['R3']))
    for tag, items in issues.items():
        if not items:
            continue
        print('\n## %s（%d）' % (tag, len(items)))
        agg = Counter((i[2], i[3]) if len(i) > 3 else (i[2], '') for i in items)
        for (what, sev), n in agg.most_common(15):
            print('  %-24s %-12s ×%d' % (what, sev, n))
    if '--strict' in sys.argv and counts['forbid']:
        return 1
    return 0


if __name__ == '__main__':
    sys.exit(main())
