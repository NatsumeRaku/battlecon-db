#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""导出 APP 读的只读数据包：docs/app-export.json。

设计原则：
- 只读 json-db，不改任何源 JSON；
- 旧字段原样保留，另给 category_key / timing_key / crest_key / optional 等机器键；
- 不猜规则值（recommended_initial_discards 留空）；
- 输出带 schema_version / source_commit，APP 可按版本兼容。

用法：
    python scripts/export_app.py
    python scripts/export_app.py --out output/app-export.json
"""
from __future__ import annotations

import argparse
import glob
import io
import json
import os
import re
import subprocess
import sys
from datetime import datetime, timezone

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DB = os.path.join(ROOT, 'json-db')
TREES = ('en', 'zh', 'zh-diy')
STATUS = os.path.join(ROOT, 'convention', '斗士核验状态.json')
ALIASES = os.path.join(ROOT, 'convention', 'app_aliases.json')
DEFAULT_OUT = os.path.join(ROOT, 'docs', 'app-export.json')
COMMON_BASES = ['00030101', '00030102', '00030103', '00030104', '00030105', '00030106']
SCHEMA_VERSION = 1


def load_json(path: str):
    with io.open(path, encoding='utf-8-sig') as fh:
        return json.load(fh)


def snake(text: str) -> str:
    return re.sub(r'[^a-z0-9]+', '_', (text or '').lower()).strip('_')


def key_of(value):
    if not isinstance(value, str) or not value.strip():
        return ''
    return snake(value)


def crest_key(value):
    if not isinstance(value, str) or not value.strip():
        return ''
    return value.strip().strip('<>').strip()


def load_verified() -> set[str]:
    if not os.path.exists(STATUS):
        return set()
    data = load_json(STATUS)
    if 'verified' in data:
        return {str(k).zfill(4) for k in data['verified']}
    return {str(k).zfill(4) for k in (data.get('zh') or {})}


def load_aliases() -> dict:
    if not os.path.exists(ALIASES):
        return {}
    data = load_json(ALIASES)
    return data.get('aliases') or {}


def source_commit() -> str:
    try:
        out = subprocess.run(['git', 'rev-parse', '--short', 'HEAD'], cwd=ROOT,
                             capture_output=True, text=True, encoding='utf-8')
        return out.stdout.strip() if out.returncode == 0 else ''
    except Exception:
        return ''


def load_tree(tree: str):
    records = []
    for path in sorted(glob.glob(os.path.join(DB, tree, '**', '*.json'), recursive=True)):
        try:
            doc = load_json(path)
        except Exception as exc:
            print('SKIP', path, exc, file=sys.stderr)
            continue
        rel = os.path.relpath(path, DB).replace('\\', '/')
        records.append({'tree': tree, 'path': rel, 'doc': doc})
    return records


def effect_rows(effects, card_id='', tree=''):
    rows = []
    seen = set()
    for index, eff in enumerate(effects or []):
        if not isinstance(eff, dict):
            continue
        eid = eff.get('eid', '')
        uid = f'{tree}:{card_id}:{eid}' if eid else f'{tree}:{card_id}:#{index}'
        if uid in seen:
            uid = f'{uid}#{index}'
        seen.add(uid)
        rows.append({
            'effect_uid': uid,
            'eid': eid,
            'timing': eff.get('timing', ''),
            'timing_key': key_of(eff.get('timing')),
            'condition': eff.get('condition', ''),
            'optional': bool(eff.get('optional')) if isinstance(eff.get('optional'), bool) else False,
            'optional_explicit': isinstance(eff.get('optional'), bool),
            'effect': eff.get('effect', ''),
            'text': eff.get('text', ''),
            'background': eff.get('background', ''),
        })
    return rows


def deck_for(doc: dict, by_id: dict[str, dict]):
    deck = {
        'bases': [],
        'common_bases': [],
        'styles': [],
        'finishers': [],
        'force_styles': [],
        'components': [],
        'tuckbox': [],
        'other': [],
    }
    seen = set()
    for cid in doc.get('component_list') or []:
        if not isinstance(cid, str) or cid in seen:
            continue
        seen.add(cid)
        comp = by_id.get(cid) or {}
        category = comp.get('category', '')
        if category == 'Style':
            deck['styles'].append(cid)
        elif category == 'Finisher':
            deck['finishers'].append(cid)
        elif category == 'Force Style':
            deck['force_styles'].append(cid)
        elif category == 'Noncard Component':
            deck['components'].append(cid)
        elif category == 'Tuckbox':
            deck['tuckbox'].append(cid)
        elif category in ('Base', 'Unique Base'):
            deck['bases'].append(cid)
        else:
            deck['other'].append(cid)
    for cid in COMMON_BASES:
        if cid in by_id and cid not in seen:
            deck['common_bases'].append(cid)
            deck['bases'].append(cid)
    if '000401' in by_id and '000401' not in seen:
        deck['force_styles'].append('000401')
    return deck


def export(out_path: str, check_only: bool = False):
    verified = load_verified()
    aliases = load_aliases()
    trees = {tree: load_tree(tree) for tree in TREES}
    by_tree_id = {tree: {} for tree in TREES}
    for tree, records in trees.items():
        for rec in records:
            rid = str(rec['doc'].get('id') or '')
            if rid:
                by_tree_id[tree][rid] = rec['doc']

    fighters = []
    cards = []
    counts = {
        'files': {},
        'fighters': 0,
        'cards': 0,
        'effects': 0,
        'duplicate_ids': 0,
        'duplicate_eids_in_card': 0,
        'missing_components': 0,
    }
    seen_ids = {tree: set() for tree in TREES}

    for tree, records in trees.items():
        counts['files'][tree] = len(records)
        for rec in records:
            doc = rec['doc']
            rid = str(doc.get('id') or '')
            if not rid:
                continue
            if rid in seen_ids[tree]:
                counts['duplicate_ids'] += 1
            seen_ids[tree].add(rid)
            category = doc.get('category', '')
            effects = effect_rows(doc.get('effects'), rid, tree)
            counts['effects'] += len(effects)
            eids = [eff['eid'] for eff in effects if eff.get('eid')]
            counts['duplicate_eids_in_card'] += len(eids) - len(set(eids))

            base = {
                'tree': tree,
                'path': rec['path'],
                'id': rid,
                'name': doc.get('name', ''),
                'name_zh': doc.get('name_zh', ''),
                'category': category,
                'category_key': key_of(category),
                'series': doc.get('series', ''),
                'series_full': doc.get('series_full', ''),
                'series_full_zh': doc.get('series_full_zh', ''),
                'title': doc.get('title', ''),
                'title_zh': doc.get('title_zh', ''),
                'crest': doc.get('crest', ''),
                'crest_key': crest_key(doc.get('crest')),
                'stats': doc.get('stats'),
                'source': doc.get('source', ''),
                'effects': effects,
            }

            if category == 'Fighter' or (len(rid) == 4 and not rid.startswith('00')):
                counts['fighters'] += 1
                full_name = doc.get('full_name', '')
                full_name_zh = doc.get('full_name_zh', '')
                alias = aliases.get(rid) or {}
                short = alias.get('short_name') or {}
                name_aliases = []
                for value in [full_name, full_name_zh] + list(alias.get('en') or []) + list(alias.get('zh') or []):
                    if isinstance(value, str) and value.strip() and value not in name_aliases:
                        name_aliases.append(value)
                figure = os.path.join(ROOT, 'docs', 'assets', 'figures', f'{rid}.webp')
                item = dict(base)
                item.update({
                    'full_name': full_name,
                    'full_name_zh': full_name_zh,
                    'short_name': short.get('en') or doc.get('name', ''),
                    'short_name_zh': short.get('zh') or doc.get('name_zh', ''),
                    'name_aliases': name_aliases,
                    'level': doc.get('level', ''),
                    'level_zh': doc.get('level_zh', ''),
                    'archetype': doc.get('archetype', ''),
                    'special_mechanic': doc.get('special_mechanic', ''),
                    'special_mechanic_zh': doc.get('special_mechanic_zh', ''),
                    'unique_ability': doc.get('unique_ability', ''),
                    'unique_ability_zh': doc.get('unique_ability_zh', ''),
                    'verified': rid in verified,
                    'figure': f'assets/figures/{rid}.webp' if os.path.exists(figure) else '',
                    'component_list': doc.get('component_list') or [],
                    'deck': deck_for(doc, by_tree_id[tree]),
                })
                for cid in item['component_list']:
                    if cid not in by_tree_id[tree]:
                        counts['missing_components'] += 1
                fighters.append(item)
            else:
                counts['cards'] += 1
                base['optional_note'] = 'effect.optional 缺省为 false，optional_explicit 表示源数据是否显式写过'
                cards.append(base)

    payload = {
        'schema_version': SCHEMA_VERSION,
        'generated_at': datetime.now(timezone.utc).isoformat(),
        'source_commit': source_commit(),
        'eid_note': 'eid 是 timing|effect 的短哈希，跨卡可重复；请用 effect_uid（tree:card_id:eid）作为唯一键。',
        'counts': counts,
        'fighters': fighters,
        'cards': cards,
    }

    if check_only:
        print(json.dumps(counts, ensure_ascii=False, indent=2))
        return payload

    os.makedirs(os.path.dirname(out_path), exist_ok=True)
    with io.open(out_path, 'w', encoding='utf-8', newline='\n') as fh:
        json.dump(payload, fh, ensure_ascii=False, separators=(',', ':'))
    print('wrote', out_path)
    print(json.dumps(counts, ensure_ascii=False))
    return payload


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--out', default=DEFAULT_OUT)
    parser.add_argument('--check', action='store_true')
    args = parser.parse_args()
    payload = export(args.out, args.check)
    counts = payload['counts']
    if counts['duplicate_ids'] or counts['duplicate_eids_in_card']:
        print('ERROR duplicate ids/eids:', counts, file=sys.stderr)
        return 1
    return 0


if __name__ == '__main__':
    sys.exit(main())
