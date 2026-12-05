# -*- coding: utf-8 -*-
"""0714 Takeshi 编号顺延（11 起 → 参考牌 02/03/04 起，终结技 05）。
两阶段改名：先全部加 TMPR_ 前缀，再落目标名，目标已存在即断言。
"""
import os, re, json, shutil, datetime

ROOT = os.path.dirname(os.path.abspath(__file__))
JDIR = os.path.join(ROOT, 'json-db/en/07SLO/0714 Takeshi Kamikaze')
IDIR = os.path.join(os.path.dirname(ROOT), 'tts_card/cards/sliced_by_code/07SLO/0714 Takeshi Kamikaze')
AMON = os.path.join(os.path.dirname(ROOT), 'tts_card/cards/sliced_by_code/04TRI/0401 Amon Elcela')
AMON_TARGET = '040102b_amon_elcela_reference_finishers.jpg'

# ---------- json ----------
JNUM = {15: 5, 16: 6, 17: 7, 18: 8, 19: 9, 20: 10, 21: 11,
        22: 12, 23: 13, 24: 14, 25: 15, 26: 16, 27: 17, 28: 18, 29: 19}
UA_OLD = '071422b_takeshi_unique_ability1_27_22_back.json'
UA_NEW = '071401b_takeshi_unique_ability1_27_18_back.json'

jmoves = []  # (old_base, new_base, old_id, new_id)
for f in sorted(os.listdir(JDIR)):
    if not f.endswith('.json'):
        continue
    m = re.match(r'^(\d{6})(b?)_(.*)$', f)
    if not m:
        continue
    num, b, rest = int(m.group(1)[4:]), m.group(2), m.group(3)
    if f == UA_OLD:
        jmoves.append((f, UA_NEW, '071422b', '071401b'))
        continue
    if num in JNUM:
        nn = JNUM[num]
        jmoves.append((f, f'{m.group(1)[:4]}{nn:02d}{b}_{rest}', m.group(1) + b, f'{m.group(1)[:4]}{nn:02d}{b}'))

idmap = {o: n for _, _, o, n in jmoves}

# ---------- images ----------
imoves = []  # (old_base, new_base_or_None, note)
INUM = {15: 5, 16: 6, 17: 7, 18: 8, 19: 9, 20: 10, 21: 11,
        22: 12, 23: 13, 24: 14, 25: 15, 26: 16, 27: 17, 28: 18, 29: 19}
BACKNAME = {}
for i in range(1, 9):
    BACKNAME[f'0714{21 + i}b'] = (f'0714{11 + i}b', f'0714{11 + i}b_takeshi_weaponcard{i}_back.jpg')
REFEXACT = {
    '071411_takeshi_reference_styles.jpg': '071402_takeshi_reference_styles.jpg',
    '071413b_takeshi_reference_finishers.jpg': '071402b_takeshi_reference_finishers.jpg',
    '071414_takeshi_reference_bases.jpg': '071403_takeshi_reference_bases.jpg',
    '071414b_takeshi_reference_bases.jpg': '071403b_takeshi_reference_bases.jpg',
}
for f in sorted(os.listdir(IDIR)):
    stem, ext = os.path.splitext(f)
    m = re.match(r'^(\d{6})(b?)_(.*)$', stem)
    if not m:
        continue
    full = m.group(1) + m.group(2)
    num, b, rest = int(m.group(1)[4:]), m.group(2), m.group(3)
    if f == '071412b_takeshi_reference_finishers.jpg':
        imoves.append((f, None, 'Amon 参考牌背面，移出'))
        continue
    if f in ('071480_takeshi_statuseffect_hot_hot_hot.jpg',
             '071480b_takeshi_statuseffect_hot_hot_hot.jpg',
             '071401_takeshi_portrait.jpg',
             '071401b_takeshi_unique_ability_armed_teeth.jpg'):
        continue
    if full in BACKNAME:
        nn, newname = BACKNAME[full]
        imoves.append((f, newname, f'武器牌背 {num - 21}'))
        continue
    if f in REFEXACT:
        imoves.append((f, REFEXACT[f], '参考牌'))
        continue
    if f == '071402_takeshi_unique_ability_weapons.jpg':
        imoves.append((f, '071404_takeshi_reference_weapons.jpg', 'WEAPONS 参考牌正面'))
        continue
    if f == '071402b_takeshi_unique_ability_weapons.jpg':
        imoves.append((f, '071404b_takeshi_reference_weapons.jpg', 'WEAPONS 参考牌背面'))
        continue
    if num in INUM:
        imoves.append((f, f'{m.group(1)[:4]}{INUM[num]:02d}{b}_{rest}{ext}', ''))

if __name__ == '__main__':
    print('== json', len(jmoves))
    for a, b, oi, ni in jmoves:
        print(f'  {a}  ->  {b}')
    print('== images', len(imoves))
    for a, b, note in imoves:
        print(f'  {a}  ->  {b}   {note}')
    import sys
    if '--apply' not in sys.argv:
        raise SystemExit('dry-run only, pass --apply')

    ts = datetime.datetime.now().strftime('%Y%m%d_%H%M')
    bdir = os.path.join(os.path.dirname(ROOT), 'backup', f'renumber_0714_{ts}')
    os.makedirs(bdir, exist_ok=True)
    shutil.copytree(JDIR, os.path.join(bdir, 'json0714'))
    shutil.copytree(IDIR, os.path.join(bdir, 'img0714'))
    print('backup:', bdir)

    # ---- phase 1: json ----
    T = 'TMPR_'
    for a, b, oi, ni in jmoves:
        os.rename(os.path.join(JDIR, a), os.path.join(JDIR, T + a))
    for a, b, oi, ni in jmoves:
        dst = os.path.join(JDIR, b)
        assert not os.path.exists(dst), dst
        os.rename(os.path.join(JDIR, T + a), dst)
        p = dst
        s = open(p, encoding='utf-8').read()
        s2, c = re.subn(r'"id": "[0-9]{6}b?"', f'"id": "{ni}"', s, count=1)
        assert c == 1, p
        if ni == '071401b':
            s2, c2 = re.subn(r'"name": "[^"]*"', '"name": "ARMED TO THE TEETH"', s2, count=1)
            assert c2 == 1
        open(p, 'w', encoding='utf-8', newline='').write(s2)
    # linked 互指
    for a, b, oi, ni in jmoves:
        if oi in ('071415', '071415b'):
            p = os.path.join(JDIR, b)
            s = open(p, encoding='utf-8').read()
            o = '071415b' if oi == '071415' else '071415'
            n = '071405b' if oi == '071415' else '071405'
            s2, c = re.subn(r'"id": "%s"' % o, f'"id": "{n}"', s, count=1)
            assert c == 1, (p, o)
            open(p, 'w', encoding='utf-8', newline='').write(s2)

    # ---- phase 1: images ----
    for a, b, note in imoves:
        os.rename(os.path.join(IDIR, a), os.path.join(IDIR, T + a))
    for a, b, note in imoves:
        src = os.path.join(IDIR, T + a)
        if b is None:
            dst = os.path.join(AMON, AMON_TARGET)
            assert not os.path.exists(dst), dst
            os.rename(src, dst)
            print('moved out:', dst)
            continue
        dst = os.path.join(IDIR, b)
        assert not os.path.exists(dst), dst
        os.rename(src, dst)
    print('done')
