# -*- coding: utf-8 -*-
"""zh-diy 中文卡面一致性检查（中文优先模式，报告模式；--strict 有硬问题即失败）。

检查：
  C1 空 text / 空 effect
  C2 时点前缀与 timing 不符（Ongoing 允许已登记机制标题）
  C3 condition 未出现在 text
  C4 optional 与「可选/可以」不一致
  C5 effect 中的数字未在 text 中出现（防漏译/漏改）
  C6 stats 空值 / 非法值
  C7 投注类缺 Orange Bar；当/每当缺 Gray Bar
  C8 name_zh 等名称字段含标签
  C9 component_list / linked.id 指向不存在的 id
"""
import glob
import io
import json
import os
import re
import sys
from collections import Counter, defaultdict

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DIY = os.path.join(REPO, 'json-db', 'zh-diy')
SCHEMA = os.path.join(REPO, 'convention', 'schema.json')
REGISTRY = os.path.join(REPO, 'convention', 'DIY机制登记.json')

TAG_RE = re.compile(r'<[^>]+>')
NUM_RE = re.compile(r'\d+(?:\s*[-~]\s*\d+)?')
STAT_RE = re.compile(r'^[+-]?\d+(?:~\s*[+-]?\d+)?(?:<[^>]+>)?\*?$|^X$|^2X$|^N/A$|^护甲\d+$|^<stun-shield>$')

TIMING_PREFIX = {
    'Setup': '<b>初始设置',
    'Reveal': '<gy-b>展示',
    'Start': '<g-b>开始',
    'Before': '<bl-b>前置',
    'Hit': '<r-b>命中',
    'Damage': '<r-b>伤害',
    'After': '<bl-b>后置',
    'End': '<g-b>结束',
    'Recycle': '<b>循环',
    'Ante': '<o-b>投注',
    'Ante (Limited)': '<o-b>限定投注',
    'When': '<p-b>当',
    'Whenever': '<p-b>每当',
}

def norm(s):
    s = TAG_RE.sub('', s or '')
    s = re.sub(r'[\s，。；：、,.;:!?！？（）()「」“”"\'·]', '', s)
    return s

def ints(s):
    return [re.sub(r'\s+', '', x) for x in NUM_RE.findall(TAG_RE.sub('', s or ''))]

def main():
    schema = json.load(io.open(SCHEMA, encoding='utf-8-sig'))
    timing_enum = set(schema['enums']['timing'])
    registry = json.load(io.open(REGISTRY, encoding='utf-8-sig'))
    heads = set((registry.get('heads') or {}).keys())

    docs = {}
    for p in glob.glob(os.path.join(DIY, '**', '*.json'), recursive=True):
        d = json.load(io.open(p, encoding='utf-8'))
        docs[str(d.get('id') or '')] = d

    issues = defaultdict(list)
    counts = Counter()

    for rid, d in docs.items():
        # C8 名称标签
        for k in ('name_zh', 'full_name_zh', 'title_zh', 'special_mechanic_zh', 'unique_ability_zh'):
            v = d.get(k)
            if isinstance(v, str) and TAG_RE.search(v):
                issues['C8 名称含标签'].append((rid, k, v))
                counts['C8'] += 1

        # C6 数值栏
        st = d.get('stats')
        if isinstance(st, dict):
            for k, v in st.items():
                if v in ('', None):
                    issues['C6 stats 空值'].append((rid, k, repr(v)))
                    counts['C6'] += 1
                elif isinstance(v, str) and not STAT_RE.match(v.strip()):
                    issues['C6 stats 非法值'].append((rid, k, repr(v)))
                    counts['C6'] += 1
        elif d.get('category') in ('Style', 'Finisher', 'Unique Base', 'Form', 'Status Effect'):
            issues['C6 stats 缺失'].append((rid, d.get('category')))
            counts['C6'] += 1

        # C9 引用
        for cid in d.get('component_list') or []:
            if str(cid) not in docs:
                issues['C9 引用缺失'].append((rid, 'component_list', cid))
                counts['C9'] += 1
        linked = d.get('linked') or {}
        if isinstance(linked, dict) and linked.get('id') and str(linked['id']) not in docs:
            issues['C9 引用缺失'].append((rid, 'linked', linked['id']))
            counts['C9'] += 1

        for i, e in enumerate(d.get('effects') or []):
            if not isinstance(e, dict):
                continue
            text = e.get('text') or ''
            effect = e.get('effect') or ''
            timing = str(e.get('timing') or '')
            cond = str(e.get('condition') or '')
            if not text.strip():
                issues['C1 空 text'].append((rid, i))
                counts['C1'] += 1
            if not effect.strip():
                issues['C1 空 effect'].append((rid, i))
                counts['C1'] += 1
            if timing and timing not in timing_enum:
                issues['C2 时点值非法'].append((rid, i, timing))
                counts['C2'] += 1

            # Status Effect 的整段括注不套时点前缀
            if d.get('category') == 'Status Effect':
                pass
            elif timing in TIMING_PREFIX:
                if not text.lstrip().startswith(TIMING_PREFIX[timing]):
                    issues['C2 时点前缀'].append((rid, i, timing, text[:60]))
                    counts['C2'] += 1
            elif timing in ('Ongoing', ''):
                if timing == '' and effect.strip():
                    issues['C2 空时点'].append((rid, i, effect[:50]))
                    counts['C2'] += 1
                plain = TAG_RE.sub('', text)
                m = re.match(r'^([^：:<]{1,10})：', plain)
                if m:
                    head = m.group(1).strip()
                    if head not in heads and head not in timing_enum:
                        issues['C2 未登记机制标题'].append((rid, i, head))
                        counts['C2'] += 1
            else:
                issues['C2 时点值非法'].append((rid, i, timing))
                counts['C2'] += 1

            # C3 condition 出现在 text
            if cond:
                c = norm(cond)
                t = norm(text)
                if c and c not in t:
                    # 允许去掉「你/本回合/当前」后比对
                    c2 = c.replace('你', '').replace('本回合', '').replace('当前', '')
                    if c2 and c2 not in t:
                        issues['C3 condition 未入文'].append((rid, i, cond, text[:60]))
                        counts['C3'] += 1

            # C4 optional
            opt = e.get('optional')
            has_opt_word = ('可选' in text) or ('可以' in text)
            if '可选' in text and opt is not True:
                issues['C4 optional 未标'].append((rid, i, text[:60]))
                counts['C4'] += 1
            if opt is True and not has_opt_word:
                issues['C4 optional 无提示'].append((rid, i, text[:60]))
                counts['C4'] += 1

            # C5 effect 数字必须在 text 中
            ei = set(ints(effect))
            ti = set(ints(text))
            missing = sorted(ei - ti)
            if missing:
                issues['C5 数字缺失'].append((rid, i, missing, effect[:80], text[:80]))
                counts['C5'] += 1

            # C7 background
            if timing.startswith('Ante') and e.get('background') != 'Orange Bar':
                issues['C7 投注底色'].append((rid, i, timing, e.get('background')))
                counts['C7'] += 1
            if timing in ('When', 'Whenever') and e.get('background') != 'Gray Bar':
                issues['C7 当底色'].append((rid, i, timing, e.get('background')))
                counts['C7'] += 1

    print('zh-diy 中文卡面检查：%d 文件，%d 问题' % (len(docs), sum(counts.values())))
    if counts:
        print(dict(counts))
    for tag in sorted(issues):
        items = issues[tag]
        print('\n## %s（%d）' % (tag, len(items)))
        for it in items[:20]:
            print('  ', it)
        if len(items) > 20:
            print('  ... 另有 %d 条' % (len(items) - 20))
    return 1 if ('--strict' in sys.argv and counts) else 0


if __name__ == '__main__':
    sys.stdout.reconfigure(encoding='utf-8')
    sys.exit(main())
