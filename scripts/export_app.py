#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""导出 APP 读的只读数据包（BattleCON App Export）。

契约来源：D:\\BattleConProject\\_shared\\battlecon\\app-export.schema.json
- fighters / cards 是以 id 为键的对象（不是数组）；
- shortName / nameAliases / text / effect 是 {zh, en} 本地化对象；
- 不猜规则值：recommendedInitialDiscards 缺省不写，App 自己回退。

用法：
    python scripts/export_app.py
    python scripts/export_app.py --out output/app-export.json
    python scripts/export_app.py --out "D:\\BattleConProject\\_shared\\battlecon\\app-export.json"
    python scripts/export_app.py --sample
"""
from __future__ import annotations

import argparse
import glob
import hashlib
import io
import json
import os
import re
import subprocess
import sys
from datetime import datetime, timezone

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
WORKSPACE = os.path.dirname(ROOT)
DB = os.path.join(ROOT, 'json-db')
TTS = os.path.join(WORKSPACE, 'tts_card', 'cards', 'sliced_by_code')
TREES = ('en', 'zh', 'zh-diy')
BCO_SERIES = 'BCO'
BCO_DIR = '11BCO'
PUBLIC_DIR = os.path.join(TTS, '00PUBLIC')
PUBLIC_IMAGES = {
    '000101': os.path.join(PUBLIC_DIR, '0001 Active_Reactive Cards', 'Card_deck31_01_face.jpg'),
    '000102': os.path.join(PUBLIC_DIR, '0001 Active_Reactive Cards', 'Card_deck31_02_face.jpg'),
    '000103': os.path.join(PUBLIC_DIR, '0001 Active_Reactive Cards', 'Card_deck31_03_face.jpg'),
    '000104': os.path.join(PUBLIC_DIR, '0001 Active_Reactive Cards', 'Card_deck31_04_face.jpg'),
    '000201': os.path.join(PUBLIC_DIR, '0002 Overload', 'Card_deck31_05_face.jpg'),
    '000202': os.path.join(PUBLIC_DIR, '0002 Overload', 'Card_deck31_06_face.jpg'),
    '000203': os.path.join(PUBLIC_DIR, '0002 Overload', 'Card_deck31_07_face.jpg'),
    '000401': os.path.join(PUBLIC_DIR, '0004 Styles', 'Sw__deck29_face_01.jpg'),
}
PUBLIC_BACKS = {
    '000101': os.path.join(PUBLIC_DIR, '0001 Active_Reactive Cards', 'Card_deck31_01_back.jpg'),
    '000102': os.path.join(PUBLIC_DIR, '0001 Active_Reactive Cards', 'Card_deck31_02_back.jpg'),
    '000103': os.path.join(PUBLIC_DIR, '0001 Active_Reactive Cards', 'Card_deck31_03_back.jpg'),
    '000104': os.path.join(PUBLIC_DIR, '0001 Active_Reactive Cards', 'Card_deck31_04_back.jpg'),
    '000201': os.path.join(PUBLIC_DIR, '0002 Overload', 'Card_deck31_05_back.jpg'),
    '000202': os.path.join(PUBLIC_DIR, '0002 Overload', 'Card_deck31_06_back.jpg'),
    '000203': os.path.join(PUBLIC_DIR, '0002 Overload', 'Card_deck31_07_back.jpg'),
}
STATUS = os.path.join(ROOT, 'convention', '斗士核验状态.json')
ALIASES = os.path.join(ROOT, 'convention', 'app_aliases.json')
DEFAULT_OUT = os.path.join(ROOT, 'docs', 'app-export.json')
SAMPLE_OUT = os.path.join(ROOT, 'handover', 'app-export.sample.json')
SHARED_OUT = r'D:\BattleConProject\_shared\battlecon\app-export.json'
COMMON_BASES = ['00030101', '00030102', '00030103', '00030104', '00030105', '00030106']
BASE_COLOR_ORDER = ['red', 'orange', 'yellow', 'green', 'blue', 'purple']
# Gar's six non-Path Unique Bases are the only coloured Unique Bases.
GAR_UNIQUE_BASE_COLORS = {
    '021311': 'red',
    '021312': 'orange',
    '021313': 'yellow',
    '021314': 'green',
    '021315': 'blue',
    '021316': 'purple',
}
FIGHTER_RULE_OVERRIDES = {
    '0213': {'baseNameAsColor': True, 'pathBaseId': '021310'},
}
# 规则书/UA 明确的套牌例外（DB 不猜，按卡面声明）：
# - 0213 Gar：UA 写明没有 Standard Bases，export 不再补共享 Base。
# - 0214 Gaspar：UA 写明套件不含 Dodge Base（00030103），其余共享 Base 仍补。
# - 0212 Endrbyt / 0506 Kai：有自己的 Switch（021220 / 050612），
#   归入 forceStyles，且不再补共享 000401。
NO_COMMON_BASES = {'0213'}
OMIT_COMMON_BASES = {'0214': {'00030103'}}
OWN_FORCE_STYLES = {
    '0212': {'021220'},
    '0506': {'050612'},
}
TOKEN_POOLS = os.path.join(ROOT, 'convention', 'token_pools.json')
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


def base_color_of(rid: str, category: str):
    """Base / Unique Base colour.

    Unique Bases are gray by default. Gar's six non-Path bases are coloured;
    her Path (021310) stays null because her UA explicitly exempts it.
    """
    if category == 'Base':
        # All shared base sets are six cards in red→purple order (0003xx01..06).
        try:
            index = int(rid[-2:]) - 1
        except ValueError:
            return None
        if 0 <= index < len(BASE_COLOR_ORDER):
            return BASE_COLOR_ORDER[index]
        return None
    if category == 'Unique Base':
        if rid in GAR_UNIQUE_BASE_COLORS:
            return GAR_UNIQUE_BASE_COLORS[rid]
        if rid == '021310':
            # Path is exempt from Gar's "compare colour instead" UA.
            return None
        return 'gray'
    return None


def loc(zh, en):
    return {'zh': zh or '', 'en': en or ''}


def find_card_image(rid: str) -> str:
    """返回相对工作区根（assetRoot）的 TTS 卡图路径。"""
    public = PUBLIC_IMAGES.get(rid)
    if public and os.path.exists(public):
        return os.path.relpath(public, WORKSPACE).replace('\\', '/')
    for ext in ('jpg', 'png', 'webp'):
        hits = glob.glob(os.path.join(TTS, '**', f'{rid}_*.{ext}'), recursive=True)
        if hits:
            return os.path.relpath(sorted(hits)[0], WORKSPACE).replace('\\', '/')
    return ''


def find_card_back(rid: str) -> str:
    public = PUBLIC_BACKS.get(rid)
    if public and os.path.exists(public):
        return os.path.relpath(public, WORKSPACE).replace('\\', '/')
    return ''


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


def load_token_pools() -> dict:
    if not os.path.exists(TOKEN_POOLS):
        return {}
    data = load_json(TOKEN_POOLS)
    return data.get('pools') or {}


def source_hash() -> str:
    try:
        out = subprocess.run(['git', 'rev-parse', '--short', 'HEAD'], cwd=ROOT,
                             capture_output=True, text=True, encoding='utf-8')
        return out.stdout.strip() if out.returncode == 0 else ''
    except Exception:
        return ''


DOCS = os.path.join(ROOT, 'docs')
STYLE_DIR = os.path.join(DOCS, 'assets', 'style2')
FONT_DIR = os.path.join(DOCS, 'fonts')
FIG_DIR = os.path.join(DOCS, 'assets', 'figures')
ARTPOS = os.path.join(FIG_DIR, 'artpos.json')
ART_EXT = ('.webp',)


def list_files(folder: str, exts=None):
    out = []
    for name in sorted(os.listdir(folder)):
        path = os.path.join(folder, name)
        if not os.path.isfile(path):
            continue
        if exts and not name.lower().endswith(exts):
            continue
        out.append(path)
    return out


def asset_hash(paths):
    h = hashlib.sha1()
    for path in sorted(paths):
        rel = os.path.relpath(path, ROOT).replace('\\', '/')
        h.update(rel.encode('utf-8'))
        h.update(b'\0')
        with open(path, 'rb') as fh:
            for chunk in iter(lambda: fh.read(1024 * 1024), b''):
                h.update(chunk)
        h.update(b'\0')
    return h.hexdigest()


def card_kit(fighter_ids, diy_fighter_ids=()) -> dict:
    """App 卡面资源清单：版本、目录契约、覆盖情况。"""
    style = list_files(STYLE_DIR)
    fonts = list_files(FONT_DIR)
    figures = list_files(FIG_DIR, ART_EXT)
    paths = style + fonts + figures + [ARTPOS]
    digest = asset_hash(paths)
    fig_ids = sorted(os.path.splitext(os.path.basename(p))[0] for p in figures)
    artpos = load_json(ARTPOS) if os.path.exists(ARTPOS) else {}
    missing = sorted(set(fighter_ids) - set(fig_ids))
    artpos_missing = sorted(set(fig_ids) - set(artpos))
    diy_figures = sorted(set(fig_ids) & set(diy_fighter_ids))
    return {
        'version': digest[:12],
        'generatedAt': datetime.now(timezone.utc).isoformat(),
        'styleRoot': 'docs/assets/style2',
        'fontRoot': 'docs/fonts',
        'figureRoot': 'docs/assets/figures',
        'artpos': 'docs/assets/figures/artpos.json',
        'sourceHash': source_hash(),
        'assetHash': digest,
        'styleFiles': [os.path.basename(p) for p in style],
        'fontFiles': [os.path.basename(p) for p in fonts],
        'figures': fig_ids,
        'figureCount': len(fig_ids),
        'artposCount': len(artpos),
        'missingFigures': missing,
        'artposMissing': artpos_missing,
        'diyFigures': diy_figures,
        'diyArtNotAdapted': True,
    }


def is_bco_record(rel: str, doc: dict) -> bool:
    """BCO 不进入 App 导出：按 series 与 11BCO 目录双重排除。"""
    return doc.get('series') == BCO_SERIES or ('/' + rel.replace('\\', '/') + '/').find('/' + BCO_DIR + '/') >= 0


def load_tree(tree: str):
    records = []
    for path in sorted(glob.glob(os.path.join(DB, tree, '**', '*.json'), recursive=True)):
        try:
            doc = load_json(path)
        except Exception as exc:
            print('SKIP', path, exc, file=sys.stderr)
            continue
        rel = os.path.relpath(path, DB).replace('\\', '/')
        if is_bco_record(rel, doc):
            continue
        records.append({'tree': tree, 'path': rel, 'doc': doc})
    return records


def merge_effects(card_id: str, en_effects, zh_effects):
    """把 en/zh 的 effects 按 eid 合并成本地化条目；缺一侧时另一侧留空。"""
    def by_eid(effects):
        out = {}
        order = []
        for eff in effects or []:
            if not isinstance(eff, dict):
                continue
            eid = eff.get('eid') or ''
            key = eid or f'#{len(order)}'
            if key not in out:
                order.append(key)
            out[key] = eff
        return out, order

    en_map, en_order = by_eid(en_effects)
    zh_map, zh_order = by_eid(zh_effects)
    order = en_order + [key for key in zh_order if key not in en_map]
    rows = []
    seen_uids = set()
    for index, key in enumerate(order):
        en_eff = en_map.get(key) or {}
        zh_eff = zh_map.get(key) or {}
        eid = en_eff.get('eid') or zh_eff.get('eid') or ''
        timing = en_eff.get('timing') or zh_eff.get('timing') or ''
        condition = zh_eff.get('condition') or en_eff.get('condition') or ''
        condition_en = en_eff.get('condition') or ''
        condition_key = en_eff.get('conditionKey') or key_of(
            re.sub(r'<[^>]+>', '', condition_en) if condition_en else condition
        )
        uid = f'{card_id}:{eid}' if eid else f'{card_id}:#{index}'
        if uid in seen_uids:
            uid = f'{uid}#{index}'
        seen_uids.add(uid)
        optional_zh = zh_eff.get('optional')
        optional_en = en_eff.get('optional')
        optional_explicit = isinstance(optional_zh, bool) or isinstance(optional_en, bool)
        optional = optional_zh if isinstance(optional_zh, bool) else (
            optional_en if isinstance(optional_en, bool) else False)
        rows.append({
            'effectUid': uid,
            'eid': eid,
            'timing': timing,
            'timingKey': key_of(timing),
            'duration': en_eff.get('duration') or zh_eff.get('duration') or '',
            'condition': condition,
            'conditionKey': condition_key,
            'conditionData': en_eff.get('conditionData') if en_eff.get('conditionData') is not None else zh_eff.get('conditionData'),
            'optional': optional,
            'optionalExplicit': optional_explicit,
            'text': loc(zh_eff.get('text'), en_eff.get('text')),
            'effect': loc(zh_eff.get('effect'), en_eff.get('effect')),
            'background': en_eff.get('background') or zh_eff.get('background') or '',
        })
    return rows


def deck_for(fighter_id: str, component_list, category_of):
    deck = {
        'bases': [],
        'commonBases': [],
        'styles': [],
        'finishers': [],
        'forceStyles': [],
        'components': [],
        'tuckbox': [],
        'other': [],
        'recommendedInitialDiscardsNote': '未提供：DB 不猜策略值，App 可回退到自己的默认。',
    }
    seen = set()
    own_force = OWN_FORCE_STYLES.get(fighter_id, set())
    for cid in component_list or []:
        if not isinstance(cid, str) or cid in seen:
            continue
        seen.add(cid)
        if cid in own_force:
            deck['forceStyles'].append(cid)
            continue
        category = category_of.get(cid, '')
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
    if fighter_id not in NO_COMMON_BASES:
        omit = OMIT_COMMON_BASES.get(fighter_id, set())
        for cid in COMMON_BASES:
            if cid in omit:
                continue
            if cid in category_of and cid not in seen:
                deck['commonBases'].append(cid)
                deck['bases'].append(cid)
    if not deck['forceStyles'] and '000401' in category_of and '000401' not in seen:
        deck['forceStyles'].append('000401')
    return deck


def alias_pairs(fighter_id: str, zh_doc: dict, en_doc: dict, aliases: dict):
    info = aliases.get(fighter_id) or {}
    short = info.get('short_name') or {}
    short_en = short.get('en') or en_doc.get('name') or zh_doc.get('name') or ''
    short_zh = short.get('zh') or zh_doc.get('name_zh') or en_doc.get('name_zh') or ''

    pairs = []
    full_en = en_doc.get('full_name') or ''
    full_zh = zh_doc.get('full_name_zh') or ''
    if full_en or full_zh:
        if (full_en, full_zh) != (short_en, short_zh):
            pairs.append(loc(full_zh, full_en))
    en_aliases = list(info.get('en') or [])
    zh_aliases = list(info.get('zh') or [])
    for i in range(max(len(en_aliases), len(zh_aliases))):
        en = en_aliases[i] if i < len(en_aliases) else ''
        zh = zh_aliases[i] if i < len(zh_aliases) else ''
        pair = loc(zh, en)
        if pair not in pairs and pair != loc(short_zh, short_en):
            pairs.append(pair)
    return loc(short_zh, short_en), pairs


def boss_enemy_count(raw):
    """DB 的 opponent_count（"4" / "3-4"；缺键=未印）→ app-export 的 bossEnemyCount（{min,max} 或 null）。"""
    if raw is None or raw == '':
        return None
    s = str(raw).strip()
    m = re.match(r'^(\d)\s*[-~\u2013]\s*(\d)$', s)
    if m:
        a, b = int(m.group(1)), int(m.group(2))
        return {'min': min(a, b), 'max': max(a, b)}
    if re.match(r'^\d$', s):
        n = int(s)
        return {'min': n, 'max': n}
    return None


def validate(payload):
    errors = []
    if payload.get('schemaVersion') != SCHEMA_VERSION:
        errors.append('schemaVersion != %s' % SCHEMA_VERSION)
    for key in ('generatedAt', 'sourceHash', 'fighters', 'cards'):
        if key not in payload:
            errors.append('missing top-level %s' % key)
    if not isinstance(payload.get('fighters'), dict):
        errors.append('fighters must be an object')
    if not isinstance(payload.get('cards'), dict):
        errors.append('cards must be an object')
    for fid, fighter in (payload.get('fighters') or {}).items():
        if fighter.get('id') != fid:
            errors.append('fighter key/id mismatch %s' % fid)
        sn = fighter.get('shortName')
        if not isinstance(sn, dict) or not isinstance(sn.get('zh'), str) or not isinstance(sn.get('en'), str):
            errors.append('fighter %s shortName must be {zh,en}' % fid)
        for alias in fighter.get('nameAliases') or []:
            if not isinstance(alias, dict) or not isinstance(alias.get('zh'), str) or not isinstance(alias.get('en'), str):
                errors.append('fighter %s alias not localized' % fid)
    for cid, card in (payload.get('cards') or {}).items():
        if card.get('id') != cid:
            errors.append('card key/id mismatch %s' % cid)
        category = card.get('category')
        if category in ('Base', 'Unique Base'):
            if 'baseColor' not in card:
                errors.append('card %s missing baseColor' % cid)
            elif card.get('baseColor') not in (None, 'gray', *BASE_COLOR_ORDER):
                errors.append('card %s baseColor=%r' % (cid, card.get('baseColor')))
            if category == 'Base' and card.get('baseColor') not in BASE_COLOR_ORDER:
                errors.append('card %s Base baseColor must be one of six' % cid)
            if category == 'Unique Base':
                expected = GAR_UNIQUE_BASE_COLORS.get(cid)
                if cid == '021310':
                    if card.get('baseColor') is not None:
                        errors.append('card %s Path Unique Base must be null' % cid)
                elif expected is not None:
                    if card.get('baseColor') != expected:
                        errors.append('card %s Gar Unique Base baseColor must be %s' % (cid, expected))
                elif card.get('baseColor') != 'gray':
                    errors.append('card %s gray-moon Unique Base must be gray' % cid)
        if category in ('Platform', 'Foundation'):
            if 'bossEnemyCount' not in card:
                errors.append('card %s missing bossEnemyCount' % cid)
            else:
                bec = card.get('bossEnemyCount')
                if bec is not None:
                    ok = (isinstance(bec, dict) and set(bec.keys()) == {'min', 'max'}
                          and all(isinstance(bec.get(k), int) and not isinstance(bec.get(k), bool) for k in ('min', 'max'))
                          and 1 <= bec['min'] <= bec['max'] <= 4)
                    if not ok:
                        errors.append('card %s bossEnemyCount=%r' % (cid, bec))
        for eff in card.get('effects') or []:
            if not isinstance(eff.get('optional'), bool):
                errors.append('card %s effect optional not bool' % cid)
            for field in ('text', 'effect'):
                val = eff.get(field)
                if not isinstance(val, dict) or not isinstance(val.get('zh'), str) or not isinstance(val.get('en'), str):
                    errors.append('card %s effect %s not localized' % (cid, field))
    return errors


def export(out_path: str, check_only: bool = False, sample: bool = False, pilot: bool = False):
    verified = load_verified()
    aliases = load_aliases()
    token_pools = load_token_pools()
    trees = {tree: load_tree(tree) for tree in TREES}

    # id -> {tree: doc}；同树重复 id 只保留第一条（validate 会报 duplicate）
    recs = {}
    counts = {
        'files': {},
        'fighters': 0,
        'cards': 0,
        'effects': 0,
        'duplicateIds': 0,
        'duplicateEidsInCard': 0,
        'missingEffects': 0,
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
            recs.setdefault(rid, {})[tree] = doc

    category_of = {}
    for rid, docs in recs.items():
        base = docs.get('zh') or docs.get('en') or docs.get('zh-diy') or {}
        category_of[rid] = base.get('category', '')

    fighters = {}
    cards = {}
    for rid in sorted(recs):
        docs = recs[rid]
        zh_doc = docs.get('zh') or {}
        en_doc = docs.get('en') or {}
        diy_doc = docs.get('zh-diy') or {}
        base = zh_doc or en_doc or diy_doc
        category = base.get('category', '')
        is_fighter = category == 'Fighter' or (len(rid) == 4 and not rid.startswith('00'))

        if is_fighter:
            short_name, name_aliases = alias_pairs(rid, zh_doc, en_doc, aliases)
            figure = os.path.join(ROOT, 'docs', 'assets', 'figures', f'{rid}.webp')
            fighter = {
                'id': rid,
                'name': loc(base.get('name_zh'), base.get('name')),
                'fullName': loc(zh_doc.get('full_name_zh'), en_doc.get('full_name') or base.get('full_name')),
                'shortName': short_name,
                'nameAliases': name_aliases,
                'title': loc(base.get('title_zh'), base.get('title')),
                'level': loc(base.get('level_zh'), base.get('level')),
                'levelZh': base.get('level_zh', ''),
                'archetype': base.get('archetype', ''),
                'specialMechanic': loc(base.get('special_mechanic_zh'), base.get('special_mechanic')),
                'uniqueAbility': loc(base.get('unique_ability_zh'), base.get('unique_ability')),
                'verified': rid in verified,
                'images': ({'figure': f'assets/figures/{rid}.webp'} if os.path.exists(figure) else {}),
                'keywords': [],
                'componentList': base.get('component_list') or [],
                'deck': deck_for(rid, base.get('component_list') or [], category_of),
                'tokenPools': token_pools.get(rid, []),
                'effects': [],
                'trees': sorted(docs),
                **FIGHTER_RULE_OVERRIDES.get(rid, {}),
            }
            fighters[rid] = fighter
            counts['fighters'] += 1
            continue

        en_effects = en_doc.get('effects') or diy_doc.get('effects') or []
        zh_effects = zh_doc.get('effects') or diy_doc.get('effects') or []
        effects = merge_effects(rid, en_effects, zh_effects)
        counts['effects'] += len(effects)
        eids = [e['eid'] for e in effects if e.get('eid')]
        counts['duplicateEidsInCard'] += len(eids) - len(set(eids))
        art = find_card_image(rid)
        back = find_card_back(rid)
        card = {
            'id': rid,
            'name': loc(base.get('name_zh'), base.get('name')),
            'flavor': loc(
                zh_doc.get('flavor_zh') or zh_doc.get('flavor') or diy_doc.get('flavor_zh') or diy_doc.get('flavor') or en_doc.get('flavor'),
                en_doc.get('flavor') or base.get('flavor'),
            ),
            'category': base.get('category', ''),
            'categoryKey': key_of(base.get('category')),
            'series': base.get('series', ''),
            'seriesFull': base.get('series_full', ''),
            'seriesFullZh': base.get('series_full_zh', ''),
            'crest': base.get('crest', ''),
            'crestKey': crest_key(base.get('crest')),
            'stats': base.get('stats'),
            'source': base.get('source', ''),
            'images': ({'art': art, 'thumb': art, **({'back': back} if back else {})} if art else {}),
            'keywords': [],
            'effects': effects,
            'trees': sorted(docs),
        }
        if category in ('Base', 'Unique Base'):
            card['baseColor'] = base_color_of(rid, category)
        if category in ('Platform', 'Foundation'):
            card['bossEnemyCount'] = boss_enemy_count(base.get('opponent_count'))
        cards[rid] = card
        counts['cards'] += 1

    diy_fighters = {
        rid for rid, docs in recs.items()
        if 'zh-diy' in docs and 'en' not in docs and 'zh' not in docs
    }
    payload = {
        'schemaVersion': SCHEMA_VERSION,
        'generatedAt': datetime.now(timezone.utc).isoformat(),
        'source': 'json-db',
        'sourceHash': source_hash(),
        'assetRoot': WORKSPACE.replace('\\', '/'),
        'eidNote': 'eid 是 timing|effect 的短哈希，跨卡可重复；effectUid 为 card_id:eid 唯一键。',
        'cardKit': card_kit(list(fighters), diy_fighters),
        'counts': counts,
        'fighters': fighters,
        'cards': cards,
    }
    errors = validate(payload)
    if errors:
        print('VALIDATION ERRORS:', file=sys.stderr)
        for err in errors[:20]:
            print(' -', err, file=sys.stderr)
        payload['_errors'] = errors

    if sample or pilot:
        payload['pilot'] = True
        if sample:
            payload['sample'] = True
        keep_fighters = {'0202', '0206'}
        keep_cards = {'000401', '020204', '020204b', '020604', '020604b'}
        payload['fighters'] = {k: v for k, v in payload['fighters'].items() if k in keep_fighters}
        payload['cards'] = {k: v for k, v in payload['cards'].items() if k in keep_cards}

    if check_only:
        print(json.dumps({'counts': payload['counts'], 'errors': errors}, ensure_ascii=False, indent=2))
        return payload

    # 卡面资源清单（单独的小文件，App 同步前先比 version/assetHash）
    with io.open(os.path.join(DOCS, 'card-kit.json'), 'w', encoding='utf-8', newline='\n') as fh:
        json.dump(payload['cardKit'], fh, ensure_ascii=False, indent=1)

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
    parser.add_argument('--shared', action='store_true', help='写到 _shared/battlecon/app-export.json（默认全量）')
    parser.add_argument('--pilot', action='store_true', help='只导出 0202/0206 试点')
    parser.add_argument('--full', action='store_true', help='兼容旧参数；--shared 现在默认全量')
    args = parser.parse_args()
    if args.out:
        out = args.out
    elif args.shared:
        out = SHARED_OUT
    else:
        out = SAMPLE_OUT if args.sample else DEFAULT_OUT
    pilot = args.pilot or args.sample
    payload = export(out, args.check, args.sample, pilot)
    counts = payload['counts']
    errors = payload.get('_errors') or []
    if errors or counts['duplicateIds'] or counts['duplicateEidsInCard']:
        return 1
    return 0


if __name__ == '__main__':
    sys.exit(main())
