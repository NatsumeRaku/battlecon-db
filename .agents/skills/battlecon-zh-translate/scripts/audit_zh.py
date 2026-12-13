#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""BattleCON zh 汉化审计：字段白名单 / 键序 / 标签保真 / 数字保真 / 英文残留 / 时点合法。

用法:
  python audit_zh.py --zh "json-db/zh/01WAR/0102 X" --en "json-db/en/01WAR/0102 X"
退出码: 有 ERROR 返回 1，否则 0。
"""
import argparse
import json
import os
import re
import sys

if hasattr(sys.stdout, 'reconfigure'):
    sys.stdout.reconfigure(encoding='utf-8')

TIMINGS = {
    '', 'Reveal', 'Start', 'Before', 'Hit', 'After', 'End', 'Ongoing',
    'Setup', 'Ante', 'Limited Ante', 'Whenever', 'On Hit', 'On Damage',
    'Before, Optional', 'Hit, Optional', 'End, Optional',
    'Ante (Limited)', 'When', 'Reveal, Optional', 'Damage', 'Damage, Optional', 'Recycle',
}
ALLOWED_TOP_CHANGE = {'name_zh', 'flavor', 'level', 'fighting_styles'}
ALLOWED_EFFECT_CHANGE = {'text'}


def norm_tags(s):
    for a, b in (('</i-sb>', '<i-sb>'), ('</i>', '<i>'), ('</b>', '<b>'), ('</g-b>', '<g-b>'),
                 ('</bl-b>', '<bl-b>'), ('</r-b>', '<r-b>'), ('</o-b>', '<o-b>'), ('</p-b>', '<p-b>')):
        s = s.replace(a, b)
    return re.findall(r'<[^>]+>', s)


def plain(s):
    return re.sub(r'<[^>]+>', '', s)


def nums(s):
    return re.findall(r'[+-]?\d+(?:[~-]\d+)?', plain(s))


def load(path):
    with open(path, encoding='utf-8') as f:
        return json.load(f)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--zh', required=True)
    ap.add_argument('--en', required=True)
    args = ap.parse_args()

    errors, warns = [], []
    files = sorted(f for f in os.listdir(args.zh) if f.endswith('.json') and not f.startswith('_'))
    if not files:
        print('ERROR: zh 目录无 json')
        return 1

    for fn in files:
        zp = os.path.join(args.zh, fn)
        ep = os.path.join(args.en, fn)
        if not os.path.exists(ep):
            errors.append(f'{fn}: en 无同名文件')
            continue
        try:
            z, e = load(zp), load(ep)
        except Exception as ex:
            errors.append(f'{fn}: JSON 非法 {ex}')
            continue

        # 键序
        expect = []
        for k in e:
            expect.append(k)
            if k == 'name':
                expect.append('name_zh')
            if k == 'full_name':
                expect.append('full_name_zh')
            if k == 'special_mechanic':
                expect.append('special_mechanic_zh')
            if k == 'unique_ability':
                expect.append('unique_ability_zh')
            if k == 'title':
                expect.append('title_zh')
        if [k for k in expect if k in z] != list(z):
            errors.append(f'{fn}: 键序 {list(z)} != 期望 {expect}')

        # 顶层白名单
        for k in set(e) | set(z):
            if k in ('name_zh', 'full_name_zh', 'special_mechanic_zh', 'unique_ability_zh', 'title_zh'):
                if k == 'name_zh' and 'name' in e and not z.get('name_zh'):
                    warns.append(f'{fn}: name_zh 为空')
                if k == 'full_name_zh' and 'full_name' in e and not z.get('full_name_zh'):
                    warns.append(f'{fn}: full_name_zh 为空')
                if k == 'special_mechanic_zh' and 'special_mechanic' in e and not z.get('special_mechanic_zh'):
                    warns.append(f'{fn}: special_mechanic_zh 为空')
                if k == 'unique_ability_zh' and 'unique_ability' in e and not z.get('unique_ability_zh'):
                    warns.append(f'{fn}: unique_ability_zh 为空')
                if k == 'title_zh' and e.get('title') and not z.get('title_zh'):
                    warns.append(f'{fn}: title_zh 为空')
                continue
            if k not in z or k not in e:
                errors.append(f'{fn}: 键 {k} 单侧缺失')
                continue
            if k == 'effects':
                ze, ee = z[k] or [], e[k] or []
                if len(ze) != len(ee):
                    errors.append(f'{fn}: effects 条数 {len(ze)} != {len(ee)}')
                for i, (a, b) in enumerate(zip(ze, ee)):
                    if not isinstance(a, dict) or not isinstance(b, dict):
                        if a != b:
                            errors.append(f'{fn}: effects[{i}] 非字典且不等')
                        continue
                    for kk in set(a) | set(b):
                        if kk in ALLOWED_EFFECT_CHANGE:
                            continue
                        if a.get(kk) != b.get(kk):
                            errors.append(f'{fn}: effects[{i}].{kk} 被改')
                    if b.get('timing') not in TIMINGS:
                        warns.append(f'{fn}: effects[{i}].timing 非封闭集 {b.get("timing")!r}')
                    et, zt = b.get('text', ''), a.get('text', '')
                    te, tz = norm_tags(et), norm_tags(zt)
                    if te != tz:
                        if sorted(te) == sorted(tz):
                            warns.append(f'{fn}: effects[{i}] 标签次序随语序调整（计数相等）')
                        else:
                            errors.append(f'{fn}: effects[{i}] 标签序列 {tz} != {te}')
                    miss = [n for n in nums(et) if n not in nums(zt)]
                    if miss:
                        errors.append(f'{fn}: effects[{i}] 缺数字 {miss}')
                    extra = [n for n in nums(zt) if n not in nums(et)]
                    if extra:
                        warns.append(f'{fn}: effects[{i}] 多数字 {extra}（量词数字化预期）')
                    eng = re.findall(r'[A-Za-z]{2,}', plain(zt))
                    if eng:
                        errors.append(f'{fn}: effects[{i}] 英文残留 {eng}')
            elif k in ALLOWED_TOP_CHANGE:
                continue
            elif z[k] != e[k]:
                errors.append(f'{fn}: 字段 {k} 被改（白名单外）')

        # flavor 英文残留
        if isinstance(z.get('flavor'), str):
            eng = re.findall(r'[A-Za-z]{2,}', plain(z['flavor']))
            if eng:
                errors.append(f'{fn}: flavor 英文残留 {eng}')

    print(f'文件 {len(files)} | ERROR {len(errors)} | WARN {len(warns)}')
    for x in errors:
        print('  E', x)
    for x in warns:
        print('  W', x)
    return 1 if errors else 0


if __name__ == '__main__':
    sys.exit(main())
