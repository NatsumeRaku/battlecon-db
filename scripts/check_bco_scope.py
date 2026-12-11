#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""BCO 范围与隔离检查。

检查：
  S1 目录/系列：BCO 条目只能在 json-db/{en,zh}/11BCO/，series 必须 BCO；
     非 BCO 条目不得带 BCO series 或 11 号段 id/引用。
  S2 号段：BCO 文件 id 必须 11 开头；component_list / linked 只准引用 11 号段。
  说明：BCO 不再用 variant_of 建立依赖；旧角色 BCO 版按全新角色录入，
     桌面版对照只记在 bco/id_map.json 的 counterparts，脚本不据此推断卡文/数值。
  S4 名称：BCO Fighter 的 name/full_name 必须 Cyber 开头，zh 必须 赛博· 开头；
     profiles.json 的 displayNameExceptions 可按 bco_id 覆盖为精确显示名；
     非 Fighter 卡名不得带 Cyber / 赛博· 前缀。
  S5 bco_id：仅 BCO Fighter 必须有 bco_id，同树唯一；卡牌不要求。
  S6 全局术语与 01–07 零改动：按 git 基线检查非 BCO JSON 与全局术语表未被改动。

用法：
  python scripts/check_bco_scope.py
  python scripts/check_bco_scope.py --base main
  python scripts/check_bco_scope.py --base none   # 跳过 git 零改动检查
"""
import glob
import io
import json
import os
import re
import subprocess
import sys
from collections import defaultdict

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DB = os.path.join(REPO, 'json-db')
PROFILES = os.path.join(REPO, 'convention', '术语体系', 'profiles.json')


def load_json(path):
    return json.load(io.open(path, encoding='utf-8-sig'))


def rel_db(path):
    return os.path.relpath(path, DB).replace('\\', '/')


def is_bco_rel(rel):
    return rel.startswith('en/11BCO/') or rel.startswith('zh/11BCO/')


def is_bco_doc(doc):
    return doc.get('series') == 'BCO'


def refs(doc):
    out = []
    for key in ('component_list', 'linked'):
        v = doc.get(key)
        if isinstance(v, str):
            out.append((key, v))
        elif isinstance(v, list):
            for x in v:
                if isinstance(x, str):
                    out.append((key, x))
                elif isinstance(x, dict):
                    for k2 in ('id', 'card', 'target'):
                        if isinstance(x.get(k2), str):
                            out.append((key, x[k2]))
    return out


def git_changed(base, paths):
    """返回 base..worktree 中改动的路径（相对仓库根）。"""
    if not base or base == 'none':
        return []
    p = subprocess.run(['git', 'diff', '--name-only', '-z', base, '--'] + paths,
                       cwd=REPO, capture_output=True)
    if p.returncode != 0:
        msg = p.stderr.decode('utf-8', 'replace').strip()
        raise RuntimeError('git diff %s 失败: %s' % (base, msg))
    return [x for x in p.stdout.decode('utf-8', 'replace').split('\0') if x]


def main():
    base = 'HEAD'
    if '--base' in sys.argv:
        base = sys.argv[sys.argv.index('--base') + 1]
    profiles = load_json(PROFILES)
    bco = (profiles.get('profiles') or {}).get('bco') or {}
    id_prefix = str(bco.get('idPrefix') or '11')
    id_pattern = re.compile(bco.get('idPattern') or r'^11(?:\d{2}|\d{4,})b?$')
    name_en = (bco.get('namePrefix') or {}).get('en') or 'Cyber '
    name_zh = (bco.get('namePrefix') or {}).get('zh') or '赛博·'
    display_ex = bco.get('displayNameExceptions') or {}
    card_bad_en = (bco.get('cardNamePrefix') or {}).get('forbiddenEn') or 'Cyber '
    card_bad_zh = (bco.get('cardNamePrefix') or {}).get('forbiddenZh') or '赛博·'

    errors = defaultdict(list)
    bco_files = []
    seen_bco_id = {'en': {}, 'zh': {}}
    scanned = 0

    for tree in ('en', 'zh', 'zh-diy'):
        for path in sorted(glob.glob(os.path.join(DB, tree, '**', '*.json'), recursive=True)):
            try:
                doc = load_json(path)
            except Exception as exc:
                errors['S0 JSON 解析失败'].append('%s: %s' % (rel_db(path), exc))
                continue
            scanned += 1
            rel = rel_db(path)
            rid = str(doc.get('id') or '')
            bco_entry = is_bco_rel(rel) or is_bco_doc(doc)

            if bco_entry:
                if not is_bco_rel(rel):
                    errors['S1 目录'].append('%s: BCO 条目不在 11BCO 目录' % rel)
                if tree not in ('en', 'zh'):
                    errors['S1 目录'].append('%s: BCO 不得进入 %s 树' % (rel, tree))
                if not is_bco_doc(doc):
                    errors['S1 系列'].append('%s: series=%r（应为 BCO）' % (rel, doc.get('series')))
                if not id_pattern.match(rid):
                    errors['S2 号段'].append('%s: id=%r（应为 %s 号段）' % (rel, rid, id_prefix))
                bco_files.append((tree, rel, doc))
                cat = doc.get('category')
                if cat == 'Fighter':
                    bid = str(doc.get('bco_id') or '')
                    if not bid:
                        errors['S5 bco_id'].append('%s: Fighter 缺 bco_id' % rel)
                    elif bid in seen_bco_id[tree]:
                        errors['S5 bco_id'].append('%s: bco_id=%r 与 %s 重复' % (
                            rel, bid, seen_bco_id[tree][bid]))
                    else:
                        seen_bco_id[tree][bid] = rel

                # S2 引用：BCO 只准引用 11 号段
                for key, ref in refs(doc):
                    if not id_pattern.match(str(ref)):
                        errors['S2 号段引用'].append('%s: %s=%r（BCO 只准引用 11 号段）' % (rel, key, ref))

                # S4 名称
                if cat == 'Fighter':
                    ex = display_ex.get(str(doc.get('bco_id') or '')) or {}
                    if ex:
                        expected_en = ex.get('en')
                        expected_zh = ex.get('zh')
                        if expected_en:
                            if str(doc.get('name') or '') != expected_en:
                                errors['S4 名前缀'].append('%s: name 应为 %r' % (rel, expected_en))
                            if doc.get('full_name') and str(doc.get('full_name')) != expected_en:
                                errors['S4 名前缀'].append('%s: full_name 应为 %r' % (rel, expected_en))
                        if tree == 'zh' and expected_zh:
                            if str(doc.get('name_zh') or '') != expected_zh:
                                errors['S4 名前缀'].append('%s: name_zh 应为 %r' % (rel, expected_zh))
                            if doc.get('full_name_zh') and str(doc.get('full_name_zh')) != expected_zh:
                                errors['S4 名前缀'].append('%s: full_name_zh 应为 %r' % (rel, expected_zh))
                    else:
                        if not str(doc.get('name') or '').startswith(name_en):
                            errors['S4 名前缀'].append('%s: name 应以 %r 开头' % (rel, name_en))
                        if doc.get('full_name') and not str(doc.get('full_name')).startswith(name_en):
                            errors['S4 名前缀'].append('%s: full_name 应以 %r 开头' % (rel, name_en))
                        if tree == 'zh':
                            if not str(doc.get('name_zh') or '').startswith(name_zh):
                                errors['S4 名前缀'].append('%s: name_zh 应以 %r 开头' % (rel, name_zh))
                            if doc.get('full_name_zh') and not str(doc.get('full_name_zh')).startswith(name_zh):
                                errors['S4 名前缀'].append('%s: full_name_zh 应以 %r 开头' % (rel, name_zh))
                else:
                    if str(doc.get('name') or '').startswith(card_bad_en):
                        errors['S4 名前缀'].append('%s: 卡名不得以 %r 开头' % (rel, card_bad_en))
                    if tree == 'zh' and str(doc.get('name_zh') or '').startswith(card_bad_zh):
                        errors['S4 名前缀'].append('%s: 卡名 name_zh 不得以 %r 开头' % (rel, card_bad_zh))

            else:
                # 非 BCO 条目不得带 BCO series / 11 号段
                if is_bco_doc(doc):
                    errors['S1 系列'].append('%s: 非 11BCO 目录却 series=BCO' % rel)
                if id_pattern.match(rid):
                    errors['S2 号段'].append('%s: 非 BCO 条目 id=%r 占用 11 号段' % (rel, rid))
                for key, ref in refs(doc):
                    if id_pattern.match(str(ref)):
                        errors['S2 号段引用'].append('%s: 非 BCO 条目 %s=%r 引用了 11 号段' % (rel, key, ref))

    # S6 零改动
    try:
        changed = git_changed(base, ['json-db/en', 'json-db/zh'])
        non_bco_changed = [
            p for p in changed
            if p.lower().endswith('.json')
            and '/11BCO/' not in ('/' + p.replace('\\', '/') + '/')
        ]
        for p in non_bco_changed:
            errors['S6 01–07 零改动'].append('%s: 非 BCO JSON 被改动' % p)
        global_terms = bco.get('globalTermFiles') or []
        for p in git_changed(base, global_terms):
            errors['S6 全局术语零改动'].append('%s: 全局术语表被改动' % p)
    except Exception as exc:
        errors['S6 git 检查'].append(str(exc))

    total = sum(len(v) for v in errors.values())
    print('BCO 范围检查：扫描 %d 个 JSON，BCO 条目 %d 个，违规 %d 条（base=%s）\n'
          % (scanned, len(bco_files), total, base))
    for rule in sorted(errors):
        rows = errors[rule]
        if not rows:
            continue
        print('%-24s %5d' % (rule, len(rows)))
        for row in rows[:12]:
            print('    ', row)
        if len(rows) > 12:
            print('     … 另有 %d 条' % (len(rows) - 12))
        print()
    if total == 0:
        print('OK：BCO 仅限 11BCO；11 号段引用、名前缀、全局术语与 01–07 均无违规；桌面版对照不建立依赖。')
    return 1 if total else 0


if __name__ == '__main__':
    sys.exit(main())
