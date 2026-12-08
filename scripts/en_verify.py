#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""en 卡图目视核验台账工具（convention/en核验状态.json）。

用法：
  python scripts/en_verify.py coverage
  python scripts/en_verify.py pending [--limit 80]
  python scripts/en_verify.py get 010307
  python scripts/en_verify.py check
  python scripts/en_verify.py mark 010307 --bold --needs-fix --zh-status needs-bold --notes "..."

只登记 6 位卡 id（含 b 面）；不看 Fighter/Tuckbox/立像。
"""
from __future__ import annotations

import argparse
import glob
import io
import json
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
WORKSPACE = os.path.dirname(ROOT)
DB = os.path.join(ROOT, 'json-db', 'en')
TABLE = os.path.join(ROOT, 'convention', 'en核验状态.json')
TTS = os.path.join(WORKSPACE, 'tts_card', 'cards', 'sliced_by_code')
ALLOWED_ZH = {'ok', 'needs-bold', 'locked', 'missing-file', 'n/a'}


def load_table():
    with io.open(TABLE, encoding='utf-8-sig') as fh:
        return json.load(fh)


def save_table(data):
    data['updatedAt'] = date_today()
    with io.open(TABLE, 'w', encoding='utf-8', newline='\n') as fh:
        fh.write(json.dumps(data, ensure_ascii=False, indent=1) + '\n')


def date_today():
    from datetime import date
    return date.today().isoformat()


def load_en():
    cards = {}
    for path in glob.glob(os.path.join(DB, '**', '*.json'), recursive=True):
        try:
            with io.open(path, encoding='utf-8-sig') as fh:
                doc = json.load(fh)
        except Exception:
            continue
        rid = str(doc.get('id') or '')
        if rid:
            cards[rid] = doc
    return cards


def is_card(doc):
    return str(doc.get('id') or '').startswith(('0', '1', '2', '3', '4', '5', '6', '7')) and len(str(doc.get('id') or '')) >= 6


def has_effects(doc):
    return bool(doc.get('effects'))


def find_image(rid):
    for ext in ('jpg', 'png', 'webp'):
        hits = glob.glob(os.path.join(TTS, '**', f'{rid}_*.{ext}'), recursive=True)
        if hits:
            return os.path.relpath(hits[0], WORKSPACE).replace('\\', '/')
    return ''


def cmd_coverage(args):
    table = load_table().get('cards') or {}
    en = load_en()
    cards = {rid: doc for rid, doc in en.items() if is_card(doc)}
    with_effects = {rid: doc for rid, doc in cards.items() if has_effects(doc)}
    missing = sorted(set(with_effects) - set(table))
    print('en cards (6+): %d' % len(cards))
    print('en cards with effects: %d' % len(with_effects))
    print('registered in en核验状态: %d' % len(table))
    print('pending: %d' % len(missing))
    print('coverage: %.1f%%' % (100.0 * len(table) / max(1, len(with_effects))))
    by_status = {}
    for row in table.values():
        by_status[row.get('zhStatus', '?')] = by_status.get(row.get('zhStatus', '?'), 0) + 1
    print('zhStatus:', dict(sorted(by_status.items())))
    return 0


def cmd_pending(args):
    table = load_table().get('cards') or {}
    en = load_en()
    rows = []
    for rid, doc in en.items():
        if not is_card(doc) or not has_effects(doc) or rid in table:
            continue
        rows.append((rid, doc.get('category', ''), doc.get('name', ''), find_image(rid)))
    rows.sort()
    print('pending %d' % len(rows))
    for rid, cat, name, image in rows[:args.limit]:
        print(f'{rid}  {cat:20s}  {name:30s}  {image}')
    return 0


def cmd_get(args):
    table = load_table().get('cards') or {}
    print(json.dumps(table.get(args.id, '（未登记）'), ensure_ascii=False, indent=1))
    return 0


def cmd_check(args):
    table = load_table().get('cards') or {}
    en = load_en()
    errors = []
    for rid, row in sorted(table.items()):
        if rid not in en:
            errors.append(f'{rid}: 不在 en 树')
        if not isinstance(row.get('bold'), bool):
            errors.append(f'{rid}: bold 非布尔')
        if not isinstance(row.get('enNeedsFix'), bool):
            errors.append(f'{rid}: enNeedsFix 非布尔')
        if row.get('zhStatus') not in ALLOWED_ZH:
            errors.append(f'{rid}: zhStatus 非法 {row.get("zhStatus")}')
        image = row.get('image')
        if image and not os.path.exists(os.path.join(WORKSPACE, image)):
            errors.append(f'{rid}: image 不存在 {image}')
        if not image:
            errors.append(f'{rid}: 缺 image')
    if errors:
        print('CHECK FAILED %d' % len(errors))
        for e in errors:
            print(' -', e)
        return 1
    print('CHECK OK %d cards' % len(table))
    return 0


def cmd_mark(args):
    table = load_table()
    cards = table.setdefault('cards', {})
    row = cards.get(args.id) or {}
    if args.bold:
        row['bold'] = True
    if args.no_bold:
        row['bold'] = False
    if args.needs_fix:
        row['enNeedsFix'] = True
    if args.no_fix:
        row['enNeedsFix'] = False
    if args.zh_status:
        if args.zh_status not in ALLOWED_ZH:
            print('zhStatus 必须是', sorted(ALLOWED_ZH), file=sys.stderr)
            return 2
        row['zhStatus'] = args.zh_status
    if args.notes is not None:
        row['notes'] = args.notes
    if args.image:
        row['image'] = args.image
    elif not row.get('image'):
        row['image'] = find_image(args.id)
    row['date'] = date_today()
    row['checked'] = row.get('checked') or ['effects[].text']
    cards[args.id] = row
    save_table(table)
    print('marked', args.id, json.dumps(row, ensure_ascii=False))
    return 0


def main():
    parser = argparse.ArgumentParser()
    sub = parser.add_subparsers(dest='cmd', required=True)
    p = sub.add_parser('coverage'); p.set_defaults(func=cmd_coverage)
    p = sub.add_parser('pending'); p.add_argument('--limit', type=int, default=80); p.set_defaults(func=cmd_pending)
    p = sub.add_parser('get'); p.add_argument('id'); p.set_defaults(func=cmd_get)
    p = sub.add_parser('check'); p.set_defaults(func=cmd_check)
    p = sub.add_parser('mark')
    p.add_argument('id')
    p.add_argument('--bold', action='store_true')
    p.add_argument('--no-bold', action='store_true')
    p.add_argument('--needs-fix', action='store_true')
    p.add_argument('--no-fix', action='store_true')
    p.add_argument('--zh-status')
    p.add_argument('--notes')
    p.add_argument('--image')
    p.set_defaults(func=cmd_mark)
    args = parser.parse_args()
    return args.func(args)


if __name__ == '__main__':
    sys.exit(main())
