#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""官方用语核查（报告模式，默认不阻断构建）。

默认覆盖 en 侧不查，只查 zh 与 zh-diy 两棵树，并**全局排除 BCO**：
  - zh      官方/半官方文本，用 convention/官方搭配表.json
  - zh-diy  DIY 文本，额外用 convention/DIY机制登记.json 的小标题白名单

BCO 模式（--profile bco）：
  - 只查 json-db/zh/11BCO/**；
  - 只读 convention/术语体系/bco/terms.json，不套全局搭配表；
  - 检查 BCO 禁用词、重复字、禁用词、符号间距。

检查项（默认）：
  R1 术语搭配：术语前是已知动词但不在允许集合，或命中 forbid
  R2 时点/机制标题：effect 文本以「X：」开头时，X 须是时点词或已登记标题
  R3 重复字：文本开头出现叠字（如「当当」）
  R4 禁用词：立刻/马上 → 应立即（官方只用「立即」）
  R5 符号间距：<initiative> 后未留空格（官方 022901b：+10<initiative> 速度）

用法：
  python scripts/check_terms.py [--strict]
  python scripts/check_terms.py --profile bco [--strict]
"""
import glob
import io
import json
import os
import re
import sys
from collections import Counter, defaultdict

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
TREES = [('zh', os.path.join(REPO, 'json-db', 'zh')),
         ('zh-diy', os.path.join(REPO, 'json-db', 'zh-diy'))]
TABLE = os.path.join(REPO, 'convention', '官方搭配表.json')
DIY_HEADS = os.path.join(REPO, 'convention', 'DIY机制登记.json')
BCO_TERMS = os.path.join(REPO, 'convention', '术语体系', 'bco', 'terms.json')

TIMING = {'命中', '前置', '开始', '展示', '结束', '后置', '伤害', '循环', '投注',
          '翻面', '被实现', '变身', '触发', '急涌', '维持', '移除', '击破', '持续',
          '限定投注', '初始设置', '每当', '当', '常驻'}
BANNED = {'立刻': '立即', '马上': '立即'}
SYM_SPACE = re.compile(r'<initiative>(?![\s>])')
GAP = re.compile(r'^(?:\d+|[一二两三四五六七八九十]+)?(?:次|点|个|张|名|枚|回合|格|层)?的?了?$')


def norm(text):
    return re.sub(r'<[^>]+>', '', text or '')


def is_bco_path(path, doc):
    rel = os.path.relpath(path, os.path.join(REPO, 'json-db')).replace('\\', '/')
    return (doc.get('series') == 'BCO'
            or rel.startswith('zh/11BCO/')
            or rel.startswith('en/11BCO/'))


def load_texts(profile='core'):
    for tree, db in TREES:
        for path in sorted(glob.glob(os.path.join(db, '**', '*.json'), recursive=True)):
            try:
                doc = json.load(io.open(path, encoding='utf-8-sig'))
            except Exception:
                continue
            if profile == 'bco':
                rel = os.path.relpath(path, os.path.join(REPO, 'json-db')).replace('\\', '/')
                if not rel.startswith('zh/11BCO/'):
                    continue
            else:
                if is_bco_path(path, doc):
                    continue
            rid = str(doc.get('id') or '')
            for key in ('unique_ability_zh', 'special_mechanic_zh', 'flavor'):
                val = doc.get(key)
                if isinstance(val, str) and val.strip():
                    yield tree, rid, key, norm(val), False
            for n, eff in enumerate(doc.get('effects') or []):
                if isinstance(eff, dict) and isinstance(eff.get('text'), str):
                    yield tree, rid, 'effects.%d.text' % n, norm(eff['text']), True


def overlaps(occurrences):
    """取最长匹配，丢弃被覆盖的短术语（避免「攻击伤害」里再报「攻击」）。"""
    occ = sorted(occurrences, key=lambda x: (x[0], -len(x[1])))
    kept, end = [], -1
    for pos, term in occ:
        if pos >= end:
            kept.append((pos, term))
            end = pos + len(term)
    return kept


def run_bco(strict):
    try:
        data = json.load(io.open(BCO_TERMS, encoding='utf-8-sig'))
    except Exception as exc:
        print('BCO 用语核查：无法读取 %s: %s' % (os.path.relpath(BCO_TERMS, REPO), exc))
        return 2 if strict else 0
    banned = data.get('banned') or {}
    pending = set(data.get('pending') or [])
    issues = defaultdict(list)
    counts = Counter()
    for tree, rid, field, text, is_effect in load_texts('bco'):
        dup = re.match(r'\s*([\u4e00-\u9fff])\1', text)
        if dup:
            issues['R3 重复字'].append((tree, rid, field, dup.group(0), text[:40]))
            counts['R3'] += 1
        for bad, good in banned.items():
            if bad in text:
                issues['R1 BCO 禁用词'].append((tree, rid, field, '%s→%s' % (bad, good), text[:40]))
                counts['R1'] += 1
        if is_effect:
            for bad, good in BANNED.items():
                if bad in text:
                    issues['R4 禁用词'].append((tree, rid, field, '%s→%s' % (bad, good), text[:40]))
                    counts['R4'] += 1
            for m in SYM_SPACE.finditer(text):
                issues['R5 符号间距'].append((tree, rid, field, '<initiative>后缺空格', text[max(0, m.start()-10):m.start()+20]))
                counts['R5'] += 1
    print('BCO 用语核查：R1 %d、R3 %d、R4 %d、R5 %d（待核词 %d）'
          % (counts['R1'], counts['R3'], counts['R4'], counts['R5'], len(pending)))
    for tag in ('R1 BCO 禁用词', 'R3 重复字', 'R4 禁用词', 'R5 符号间距'):
        items = issues.get(tag) or []
        if not items:
            continue
        print('\n## %s（%d）' % (tag, len(items)))
        agg = Counter((i[3], i[4] if len(i) > 4 else '') for i in items)
        for (what, sample), n in agg.most_common(12):
            print('  %-22s ×%d  %s' % (what, n, sample))
    total = counts['R1'] + counts['R3'] + counts['R4'] + counts['R5']
    if strict and total:
        return 1
    return 0


def main():
    profile = 'core'
    if '--profile' in sys.argv:
        profile = sys.argv[sys.argv.index('--profile') + 1]
    strict = '--strict' in sys.argv
    if profile == 'bco':
        return run_bco(strict)

    table = json.load(io.open(TABLE, encoding='utf-8-sig'))
    terms = table.get('terms') or {}
    forbid = table.get('forbid') or {}
    special = set(table.get('specialHeads') or [])
    diy_special = set()
    if os.path.exists(DIY_HEADS):
        diy_special = set((json.load(io.open(DIY_HEADS, encoding='utf-8-sig')).get('heads') or {}).keys())

    verbs = set()
    for allowed in terms.values():
        verbs.update(allowed)
    for forb in forbid.values():
        verbs.update(forb)
    verbs = sorted(verbs, key=len, reverse=True)

    issues = defaultdict(list)
    counts = Counter()
    for tree, rid, field, text, is_effect in load_texts('core'):
        dup = re.match(r'\s*([\u4e00-\u9fff])\1', text)
        if dup:
            issues['R3 重复字'].append((tree, rid, field, dup.group(0), text[:40]))
            counts['R3'] += 1
        for bad, good in (BANNED.items() if is_effect else ()):
            if bad in text:
                issues['R4 禁用词'].append((tree, rid, field, '%s→%s' % (bad, good), text[:40]))
                counts['R4'] += 1
        for m in (SYM_SPACE.finditer(text) if is_effect else ()):
            issues['R5 符号间距'].append((tree, rid, field, '<initiative>后缺空格', text[max(0, m.start()-10):m.start()+20]))
            counts['R5'] += 1
        if is_effect:
            m = re.match(r'\s*[（(]?\s*([^：:，,。]{1,8})[：:]', text)
            if m:
                head = m.group(1).replace('【', '').replace('】', '').strip('（(「·* ')
                numeric = re.match(r'^[0-9０-９]+\+?\s*(威胁|点|层|格)?$', head)
                allowed_heads = special | (diy_special if tree == 'zh-diy' else set())
                if head and not numeric and head not in TIMING and head not in allowed_heads:
                    tag = 'R2b DIY未登记机制' if tree == 'zh-diy' else 'R2 时点前缀'
                    issues[tag].append((tree, rid, field, head, text[:50]))
                    counts[tag] += 1
        body = re.sub(r'^\s*[（(]?\s*[^：:，,。]{1,8}[：:]\s*', '', text) if is_effect else text
        occ = [(m.start(), t) for t in terms for m in re.finditer(re.escape(t), body)]
        termset = set(terms)
        for pos, term in overlaps(occ):
            # 复合词后接另一术语（如「攻击伤害」）时，动词属于后者，跳过前者
            if body[pos + len(term):pos + len(term) + 2] in termset:
                continue
            allowed = terms.get(term) or []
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
            if found and (found in (forbid.get(term) or []) or found not in allowed):
                sev = 'forbid' if found in (forbid.get(term) or []) else 'not_allowed'
                issues['R1 术语搭配'].append((tree, rid, field, '%s+%s' % (found, term), sev))
                counts[sev] += 1

    r1 = len(issues['R1 术语搭配'])
    print('用语核查：R1 %d（forbid %d）、R2 %d、R2b DIY未登记 %d、R3 %d、R4 %d、R5 %d'
          % (r1, counts['forbid'], counts['R2 时点前缀'], counts['R2b DIY未登记机制'],
             counts['R3'], counts['R4'], counts['R5']))
    for tag in ('R1 术语搭配', 'R2b DIY未登记机制', 'R2 时点前缀', 'R3 重复字',
                'R4 禁用词', 'R5 符号间距'):
        items = issues.get(tag) or []
        if not items:
            continue
        print('\n## %s（%d）' % (tag, len(items)))
        agg = Counter((i[3], i[4]) if len(i) > 4 else (i[3], '') for i in items)
        for (what, sev), n in agg.most_common(12):
            print('  %-22s %-10s ×%d' % (what, sev, n))
    if '--strict' in sys.argv and counts['forbid']:
        return 1
    return 0


if __name__ == '__main__':
    sys.exit(main())
