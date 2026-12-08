#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""导出 APP 读的只读数据包：docs/app-export.json。

设计原则：
- 只读 json-db，不改任何源 JSON；
- 旧字段原样保留，另给 categoryKey / timingKey / crestKey / optional 等机器键；
- 不猜规则值（recommendedInitialDiscards 留 null）；
- 输出带 schemaVersion / sourceHash，APP 可按版本兼容。

用法：
    python scripts/export_app.py
    python scripts/export_app.py --out output/app-export.json
    python scripts/export_app.py --sample      # 写 handover/app-export.sample.json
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
SAMPLE_OUT = os.path.join(ROOT, 'handover', 'app-export.sample.json')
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


def source_hash() -> str:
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
            'effectUid': uid,
            'eid': eid,
            'timing': eff.get('timing', ''),
            'timingKey': key_of(eff.get('timing')),
            'condition': eff.get('condition', ''),
            'optional': bool(eff.get('optional')) if isinstance(eff.get('optional'), bool) else False,
            'optionalExplicit': isinstance(eff.get('optional'), bool),
            'effect': eff.get('effect', ''),
            'text': eff.get('text', ''),
            'background': eff.get('background', ''),
        })
    return rows


def deck_for(doc: dict, by_id: dict[str, dict]):
    deck = {
        'bases': [],
        'commonBases': [],
        'styles': [],
        'finishers': [],
        'forceStyles': [],
        'components': [],
        'tuckbox': [],
        'other': [],
        'recommendedInitialDiscards': None,
        'recommendedInitialDiscardsNote': '未提供：需要规则/策略判断，DB 不猜。',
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
            deck['forceStyles'].append(cid)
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
            deck['commonBases'].append(cid)
            deck['bases'].append(cid)
    if '000401' in by_id and '000401' not in seen:
        deck['forceStyles'].append('000401')
    return deck


def export(out_path: str, check_only: bool = False, sample: bool = False):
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
        'duplicateIds': 0,
        'duplicateEidsInCard': 0,
        'missingComponents': 0,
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
                counts['duplicateIds'] += 1
            seen_ids[tree].add(rid)
            category = doc.get('category', '')
            effects = effect_rows(doc.get('effects'), rid, tree)
            counts['effects'] += len(effects)
            eids = [eff['eid'] for eff in effects if eff.get('eid')]
            counts['duplicateEidsInCard'] += len(eids) - len(set(eids))

            base = {
                'tree': tree,
                'path': rec['path'],
                'id': rid,
                'name': doc.get('name', ''),
                'nameZh': doc.get('name_zh', ''),
                'category': category,
                'categoryKey': key_of(category),
                'series': doc.get('series', ''),
                'seriesFull': doc.get('series_full', ''),
                'seriesFullZh': doc.get('series_full_zh', ''),
                'title': doc.get('title', ''),
                'titleZh': doc.get('title_zh', ''),
                'crest': doc.get('crest', ''),
                'crestKey': crest_key(doc.get('crest')),
                'stats': doc.get('stats'),
                'source': doc.get('source', ''),
                'images': {},
                'keywords': [],
                'keywordsNote': '未提供：关键词需人工/规则登记，不在导出层猜。',
                'effects': effects,
            }

            if category == 'Fighter' or (len(rid) == 4 and not rid.startswith('00')):
                counts['fighters'] += 1
                full_name = doc.get('full_name', '')
                full_name_zh = doc.get('full_name_zh', '')
                alias = aliases.get(rid) or {}
                short = alias.get('short_name') or {}
                en_doc = by_tree_id.get('en', {}).get(rid) or {}
                zh_doc = by_tree_id.get('zh', {}).get(rid) or {}
                canonical_name = en_doc.get('name') or doc.get('name', '')
                canonical_name_zh = zh_doc.get('name_zh') or doc.get('name_zh', '')
                name_aliases = []
                for value in [full_name, full_name_zh] + list(alias.get('en') or []) + list(alias.get('zh') or []):
                    if isinstance(value, str) and value.strip() and value not in name_aliases:
                        name_aliases.append(value)
                figure = os.path.join(ROOT, 'docs', 'assets', 'figures', f'{rid}.webp')
                item = dict(base)
                item.update({
                    'fullName': full_name,
                    'fullNameZh': full_name_zh,
                    'shortName': short.get('en') or canonical_name,
                    'shortNameZh': short.get('zh') or canonical_name_zh,
                    'nameAliases': name_aliases,
                    'level': doc.get('level', ''),
                    'levelZh': doc.get('level_zh', ''),
                    'archetype': doc.get('archetype', ''),
                    'specialMechanic': doc.get('special_mechanic', ''),
                    'specialMechanicZh': doc.get('special_mechanic_zh', ''),
                    'uniqueAbility': doc.get('unique_ability', ''),
                    'uniqueAbilityZh': doc.get('unique_ability_zh', ''),
                    'verified': rid in verified,
                    'images': {'figure': f'assets/figures/{rid}.webp'} if os.path.exists(figure) else {},
                    'componentList': doc.get('component_list') or [],
                    'deck': deck_for(doc, by_tree_id[tree]),
                })
                for cid in item['componentList']:
                    if cid not in by_tree_id[tree]:
                        counts['missingComponents'] += 1
                fighters.append(item)
            else:
                counts['cards'] += 1
                cards.append(base)

    payload = {
        'schemaVersion': SCHEMA_VERSION,
        'generatedAt': datetime.now(timezone.utc).isoformat(),
        'sourceHash': source_hash(),
        'eidNote': 'eid 是 timing|effect 的短哈希，跨卡可重复；请用 effectUid（tree:card_id:eid）作为唯一键。',
        'counts': counts,
        'fighters': fighters,
        'cards': cards,
    }

    if sample:
        payload['sample'] = True
        payload['counts'] = dict(counts)
        keep_fighters = {'0202', '0206'}
        keep_cards = {'00030101', '000401', '020205'}
        payload['fighters'] = [x for x in fighters if x['id'] in keep_fighters and x['tree'] == 'zh']
        payload['cards'] = [x for x in cards if x['id'] in keep_cards and x['tree'] == 'zh']

    if check_only:
        print(json.dumps(payload['counts'], ensure_ascii=False, indent=2))
        return payload

    os.makedirs(os.path.dirname(out_path), exist_ok=True)
    with io.open(out_path, 'w', encoding='utf-8', newline='\n') as fh:
        json.dump(payload, fh, ensure_ascii=False, separators=(',', ':'))
    print('wrote', out_path)
    print(json.dumps(payload['counts'], ensure_ascii=False))
    return payload


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--out', default=None)
    parser.add_argument('--check', action='store_true')
    parser.add_argument('--sample', action='store_true')
    args = parser.parse_args()
    out = args.out or (SAMPLE_OUT if args.sample else DEFAULT_OUT)
    payload = export(out, args.check, args.sample)
    counts = payload['counts']
    if counts['duplicateIds'] or counts['duplicateEidsInCard']:
        print('ERROR duplicate ids/eids:', counts, file=sys.stderr)
        return 1
    return 0


if __name__ == '__main__':
    sys.exit(main())
