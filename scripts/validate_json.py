#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""按 convention/schema.json 校验 json-db（默认只报告，不加 --strict 不会失败）。

用法：
  python _plans/scripts/validate_json.py            # 报告
  python _plans/scripts/validate_json.py --strict   # 有违规即 exit 1（挂 CI 用）
  python _plans/scripts/validate_json.py --tree zh  # 只查一棵树

规则：
  R1 必填键 / zh 必填 name_zh
  R2 枚举（category / source / timing / background / crest / stats 键）
  R3 effects 结构（必填键、未知键、When/Whenever 必带 condition）
  R4 键序（公共键必须按 schema keyOrder 相对有序）
  R5 空字符串（允许列表之外）
  R6 文件名包含 id
  R7 富文本标签是否闭合 / 是否含图形字符
  R8 非卡配件 effects 必须是字符串数组
  R10 en/zh effects 对齐（条数 + eid 序列）
"""
import glob
import io
import json
import os
import re
import sys
from collections import Counter, defaultdict

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DB = os.path.join(REPO, 'json-db')
SCHEMA = os.path.join(REPO, 'convention', 'schema.json')

TAG_RE = re.compile(r'<(/?)([a-z0-9-]+)>')
EMOJI_RE = re.compile(r'[▲🛡👥▶◀⬠⬡⬢❌🩸💔]')


def load_schema():
    return json.load(io.open(SCHEMA, encoding='utf-8-sig'))


def check_tags(text):
    """返回未闭合标签列表；只认已知标签名。"""
    known = {'b', 'sb', 'i', 'i-sb', 'b-i', 's', 'br',
             'gy-b', 'g-b', 'bl-b', 'r-b', 'p-b', 'o-b',
             'simsun', 'song', 'gray-bg'}
    stack, bad = [], []
    for close, name in TAG_RE.findall(text):
        if name == 'br':
            continue
        if name not in known:
            continue  # 其余小写标签按「符号」处理，视为自闭合
        if close:
            if not stack or stack[-1] != name:
                bad.append('/' + name)
            else:
                stack.pop()
        else:
            stack.append(name)
    return bad + stack


def validate_file(path, doc, tree, schema, issues):
    rid = str(doc.get('id') or '')
    name = os.path.basename(path)
    order = schema['keyOrder']
    idx = {k: i for i, k in enumerate(order)}

    # R1
    exempt = str(schema.get('seriesExemptIdPrefix') or '')
    for key in schema['required']:
        if key == 'series' and exempt and rid.startswith(exempt):
            continue        # 公共牌（id 以 00 开头）不带 series
        if doc.get(key) in (None, ''):
            issues['R1 必填键缺失'].append('%s: %s' % (path, key))
    if tree == 'zh':
        for key in schema['zhExtraRequired']:
            if doc.get(key) in (None, ''):
                issues['R1 必填键缺失'].append('%s: %s' % (path, key))
    if exempt and rid.startswith(exempt):
        for k in ('series', 'series_full', 'series_zh', 'series_full_zh'):
            if doc.get(k) not in (None, ''):
                issues['R9 公共牌不得带 series'].append('%s: %s=%r' % (path, k, doc.get(k)))

    # R2
    cat = doc.get('category')
    if cat not in schema['enums']['category']:
        issues['R2 枚举非法'].append('%s: category=%r' % (path, cat))
    src = doc.get('source')
    if src not in schema['enums']['source']:
        issues['R2 枚举非法'].append('%s: source=%r' % (path, src))
    crest = doc.get('crest')
    if isinstance(crest, str) and crest and crest not in schema['enums']['crest']:
        issues['R2 枚举非法'].append('%s: crest=%r' % (path, crest))
    stats = doc.get('stats')
    if isinstance(stats, dict):
        for key in stats:
            if key not in schema['enums']['statsKeys']:
                issues['R2 枚举非法'].append('%s: stats.%s' % (path, key))

    # R3
    effects = doc.get('effects')
    if cat == 'Noncard Component':
        if isinstance(effects, list) and any(not isinstance(x, str) for x in effects):
            issues['R8 非卡配件 effects 非字符串'].append(path)
    elif isinstance(effects, list):
        for i, eff in enumerate(effects):
            if not isinstance(eff, dict):
                issues['R3 effects 结构'].append('%s effects[%d] 不是对象' % (path, i))
                continue
            for key in schema['effects']['requiredKeys']:
                if key not in eff:
                    issues['R3 effects 结构'].append('%s effects[%d] 缺 %s' % (path, i, key))
            for key in eff:
                if key not in schema['effects']['allowedKeys']:
                    issues['R3 effects 结构'].append('%s effects[%d] 未知键 %s' % (path, i, key))
            timing = eff.get('timing')
            if timing not in (None, '') and timing not in schema['enums']['timing']:
                issues['R2 枚举非法'].append('%s effects[%d].timing=%r' % (path, i, timing))
            bg = eff.get('background')
            if bg is not None and bg not in schema['enums']['background']:
                issues['R2 枚举非法'].append('%s effects[%d].background=%r' % (path, i, bg))
            dur = eff.get('duration')
            if dur is not None and dur not in schema['enums']['duration']:
                issues['R2 枚举非法'].append('%s effects[%d].duration=%r' % (path, i, dur))
            if timing in schema['effects']['conditionedTimings'] and not eff.get('condition'):
                issues['R3 effects 结构'].append('%s effects[%d] %s 缺 condition' % (path, i, timing))
            text = eff.get('text') or ''
            bad = check_tags(text)
            if bad:
                issues['R7 标签不闭合'].append('%s effects[%d]: %s' % (path, i, bad))
            if EMOJI_RE.search(text):
                issues['R7 图形字符'].append('%s effects[%d]' % (path, i))

    # R4 键序（只看 schema 里出现的公共键）
    seen = [idx[k] for k in doc.keys() if k in idx]
    if seen != sorted(seen):
        issues['R4 键序'].append(path)

    # R5 空字符串
    allow = set(schema['emptyStringPolicy']['allowAlways'])
    for key, value in doc.items():
        if value == '' and key not in allow and not key.endswith('_zh'):
            issues['R5 空字符串'].append('%s: %s' % (path, key))

    # R6 文件名含 id
    if rid and not name.startswith(rid):
        issues['R6 文件名与 id'].append('%s (id=%s)' % (path, rid))


def main():
    schema = load_schema()
    trees = ['en', 'zh', 'zh-diy']
    if '--tree' in sys.argv:
        trees = [sys.argv[sys.argv.index('--tree') + 1]]
    strict = '--strict' in sys.argv
    issues = defaultdict(list)
    files = 0
    for tree in trees:
        for path in sorted(glob.glob(os.path.join(DB, tree, '**', '*.json'), recursive=True)):
            try:
                doc = json.load(io.open(path, encoding='utf-8'))
            except Exception as exc:
                issues['R0 JSON 解析失败'].append('%s: %s' % (path, exc))
                continue
            files += 1
            validate_file(path, doc, tree, schema, issues)

    # R8 en/zh effects 对齐（条数 + eid 序列）：防脚本整份重写时丢条/多条/换号
    if 'en' in trees and 'zh' in trees:
        for path in sorted(glob.glob(os.path.join(DB, 'zh', '**', '*.json'), recursive=True)):
            rel = os.path.relpath(path, os.path.join(DB, 'zh'))
            enpath = os.path.join(DB, 'en', rel)
            if not os.path.exists(enpath):
                continue
            try:
                z = json.load(io.open(path, encoding='utf-8'))
                e = json.load(io.open(enpath, encoding='utf-8'))
            except Exception:
                continue
            ze, ee = z.get('effects'), e.get('effects')
            if not isinstance(ze, list) or not isinstance(ee, list):
                continue
            ze = [x for x in ze if isinstance(x, dict)]
            ee = [x for x in ee if isinstance(x, dict)]
            if len(ze) != len(ee):
                issues['R10 en/zh effects 对齐'].append('%s 条数 en=%d zh=%d' % (rel, len(ee), len(ze)))
                continue
            for i, (a, b) in enumerate(zip(ee, ze)):
                if a.get('eid') != b.get('eid'):
                    issues['R10 en/zh effects 对齐'].append(
                        '%s effects[%d] eid en=%s zh=%s' % (rel, i, a.get('eid'), b.get('eid')))

    total = sum(len(v) for v in issues.values())
    print('检查 %d 个文件，违规 %d 条\n' % (files, total))
    for rule in sorted(issues):
        rows = issues[rule]
        print('%-28s %5d' % (rule, len(rows)))
        for row in rows[:6]:
            print('    ', row.replace(REPO + os.sep, ''))
        if len(rows) > 6:
            print('     … 另有 %d 条' % (len(rows) - 6))
        print()
    if strict and total:
        return 1
    return 0


if __name__ == '__main__':
    sys.exit(main())
