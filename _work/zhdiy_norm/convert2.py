# -*- coding: utf-8 -*-
"""zh-diy 扩展转换器：23sf6 + 24wuwa。
复用 convert.py 的规则，另加：新面名、状态效果牌字段、角标分配、英文展示名。
只写 _work/zhdiy_norm/stage2，不动源目录。
"""
import json, os, re, sys, shutil
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import convert as C

STAGE2 = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'stage2')

# new series: (dir, old dir, [(old fighter, id, name, full_name, slug)])
SERIES = [
    ('23sf6', '街霸6', [
        ('卢克', '2301', 'Luke', 'Luke', 'luke'),
        ('春丽', '2302', 'Chun-Li', 'Chun-Li', 'chun_li'),
        ('杰米', '2303', 'Jamie', 'Jamie', 'jamie'),
        ('桑吉尔夫', '2304', 'Zangief', 'Zangief', 'zangief'),
    ]),
    ('24wuwa', '鸣潮', [
        ('绯雪', '2401', 'Hiyuki', 'Hiyuki', 'hiyuki'),
    ]),
]

# fighter level / style / title / mechanic
FIGHTER = {
    '2301': ('Hot-Blooded Instructor', 'Slugger', 'Intermediate', 'Charge'),
    '2302': ('Peerless Heroine', 'Disruptor', 'Advanced', 'Flowing Form'),
    '2303': ('Drunken Fist Dancer', 'Brawler', 'Advanced', 'Drunk'),
    '2304': ('Red Cyclone', 'Brawler', 'Intermediate', 'Giant Body'),
    '2401': ('Frost Blade Returns to One', 'Mage', 'Advanced', 'Blade Return'),
}

# card English display names (fighter id, source name) -> English
EN = {
    # 2301 Luke
    ('2301', '蓄拳'): 'Charged Fist', ('2301', '火山爆发'): 'Volcano Eruption',
    ('2301', '抹除者'): 'Eraser', ('2301', '苍白骑士'): 'Pale Rider',
    ('2301', '光拳'): 'Flash Knuckle', ('2301', '升龙'): 'Rising Dragon',
    ('2301', '喷砂'): 'Sand Blast', ('2301', '复仇'): 'Revenge',
    ('2301', '蛮力'): 'Brute Force',
    # 2302 Chun-Li
    ('2302', '行云流水'): 'Flowing Cloud Stream',
    ('2302', '行云流水·行云'): 'Flowing Cloud Stream: Cloud',
    ('2302', '行云流水·流水'): 'Flowing Cloud Stream: Water',
    ('2302', '凤翼扇'): 'Phoenix Wing Fan',
    ('2302', '气功掌'): 'Palm Thunder', ('2302', '苍天乱华'): 'Heavenly Rampage',
    ('2302', '天升'): 'Sky Rise', ('2302', '旋蹴'): 'Spinning Kick',
    ('2302', '气功'): 'Ki Blast', ('2302', '百裂'): 'Hundred Cracks',
    ('2302', '空踏'): 'Air Step',
    # 2303 Jamie
    ('2303', '醉意'): 'Drunk', ('2303', '流转'): 'Flowing Turn',
    ('2303', '醉魔之歌'): 'Drunken Demon Song', ('2303', '月牙'): 'Crescent',
    ('2303', '流拳'): 'Flowing Fist', ('2303', '翻踢'): 'Flip Kick',
    ('2303', '肘击'): 'Elbow Strike', ('2303', '醉舞'): 'Drunken Dance',
    ('2303', '阔步'): 'Stride',
    # 2304 Zangief
    ('2304', '赤旋风'): 'Red Cyclone', ('2304', '螺旋打桩机'): 'Spiral Piledriver',
    ('2304', '旋风绕颈'): 'Whirlwind Neck Lock', ('2304', '伏虎击狼'): 'Tiger Wolf Strike',
    ('2304', '冻土'): 'Frozen Ground', ('2304', '快车'): 'Express',
    ('2304', '旋掌'): 'Spinning Palm', ('2304', '碎金'): 'Gold Crush',
    ('2304', '飞弹'): 'Flying Missile',
    # 2401 Hiyuki
    ('2401', '<i-sb>归刃</i-sb>'): 'Blade Return',
    ('2401', '<i-sb>预求</i-sb>'): 'Prayer',
    ('2401', '<i-sb>常世身</i-sb>'): 'Eternal Form',
    ('2401', '<i-sb>预求</i-sb>身'): 'Prayer Form',
    ('2401', '见心'): 'Heart Sight',
    ('2401', '霜冻'): 'Frostbite',
    ('2401', '寒簇'): 'Cold Cluster', ('2401', '居合'): 'Iaido',
    ('2401', '枯霜'): 'Withered Frost', ('2401', '雪刃'): 'Snow Blade',
    ('2401', '霜罚'): 'Frost Punishment',
}

# extra two-sided face keys
SIDES = C.SIDES | {'行云面', '流水面', '常世身面', '预求身面'}

PUNC = {';': '；', ',': '，', ':': '：'}

COND2 = {
    '酒意 0': 'you have 0 Drunk',
    '3+酒意': 'you have 3+ Drunk',
    '2+酒意': 'you have 2+ Drunk',
    '本回合取消过对手的攻击': 'you cancelled the Opponent\'s attack this beat',
    '本回合眩晕过对手': 'you Stunned the Opponent this beat',
    '距离 1': 'at Range 1',
    '若<i-sb>归刃</i-sb>区有 3 枚': 'there are 3 <i-sb>Blade Return</i-sb> in your supply',
    '若<i-sb>归刃</i-sb>区有 3 枚;每回合限 1 次': 'there are 3 <i-sb>Blade Return</i-sb> in your supply (once per beat)',
    '你受到攻击伤害': 'you take attack damage',
}

MECH = {
'2301': "Luke has up to 3 Charge counters and starts with 0. At Reveal, he can gain 1 Charge: his attacks have -2 Priority this beat. At End, he Regains 1 Charge. He can Limited Ante to spend 1 Charge for +2 Power. With 2+ Charge, Sand Blast gains +1 Range.",
'2302': "Chun-Li's Flowing Cloud Stream is a two-sided Form card (Cloud/Water), starting Water-side up. Cloud gives attacks +1 Power; Water gives attacks +1 Priority and Range +0~1. At Reveal, she may switch stance once per beat, gaining <i-sb>1 Flow</i-sb> (up to 6) when she does.",
'2303': "Jamie has up to 4 Drunk counters and starts with 0. He can Limited Ante to remove 1 Energy and Regain 1 Drunk (drinking in public). At Hit, he may optionally Regain 1 Drunk. At Hit with 0 Drunk, -1 Power; at Hit with 3+ Drunk, +1 Power.",
'2304': "Zangief has a Giant Body: he starts with 24 Life, the highest in the game. At Damage at Range 1, the Opponent takes Chip 1 (Giant Strength). He can Limited Ante to retreat 0-1. Spiral Piledriver and Whirlwind Neck Lock automatically Stun the Opponent on Hit. He has up to 5 Throw counters, Regaining 1 at End if he Stunned the Opponent this beat.",
'2401': "Hiyuki has 3 <i-sb>Blade Return</i-sb>, starting with 0 and up to 3: consume all to start, Regain 1 on Hit, and spend <i-sb>3 Blade Return</i-sb> to trigger Frostbite or gain +2 Power. Her Finisher beta spends all <i-sb>Blade Return</i-sb> for a burst. <i-sb>Eternal Form</i-sb>/<i-sb>Prayer Form</i-sb> is a two-sided Form card; <i-sb>Prayer Form</i-sb> gives +1 Power. Her Unique Base <i-sb>Prayer</i-sb> switches stance.",
}

MECH = {
'2301': "Luke has up to 3 Charge counters and starts with 0. At Reveal, he can gain 1 Charge: his attacks have -2 Priority this beat. At End, he Regains 1 Charge. He can Limited Ante to spend 1 Charge for +2 Power. With 2+ Charge, Sand Blast gains +1 Range.",
'2302': "Chun-Li's Flowing Cloud Stream is a two-sided Form card (Cloud/Water), starting Water-side up. Cloud gives attacks +1 Power; Water gives attacks +1 Priority and Range +0~1. At Reveal, she may switch stance once per beat, gaining <i-sb>1 Flow</i-sb> (up to 6) when she does.",
'2303': "Jamie has up to 4 Drunk counters and starts with 0. He can Limited Ante to remove 1 Energy and Regain 1 Drunk (drinking in public). At Hit, he may optionally Regain 1 Drunk. At Hit with 0 Drunk, -1 Power; at Hit with 3+ Drunk, +1 Power.",
'2304': "Zangief has a Giant Body: he starts with 24 Life, the highest in the game. At Damage at Range 1, the Opponent takes Chip 1 (Giant Strength). He can Limited Ante to retreat 0-1. Spiral Piledriver and Whirlwind Neck Lock automatically Stun the Opponent on Hit. He has up to 5 Throw counters, Regaining 1 at End if he Stunned the Opponent this beat.",
'2401': "Hiyuki has 3 <i-sb>Blade Return</i-sb>, starting with 0 and up to 3: consume all to start, Regain 1 on Hit, and spend <i-sb>3 Blade Return</i-sb> to trigger Frostbite or gain +2 Power. Her Finisher beta spends all <i-sb>Blade Return</i-sb> for a burst. <i-sb>Eternal Form</i-sb>/<i-sb>Prayer Form</i-sb> is a two-sided Form card; <i-sb>Prayer Form</i-sb> gives +1 Power. Her Unique Base <i-sb>Prayer</i-sb> switches stance.",
}

C.COND.update(COND2)  # inject source-condition mappings before base converter runs

def conv_effects(eff, fid):
    out = C.conv_effects(eff, fid)
    for e in out:
        if isinstance(e, dict) and 'text' in e:
            e['text'] = ''.join(PUNC.get(c, c) for c in e['text'])
    return out

def main():
    if os.path.exists(STAGE2):
        shutil.rmtree(STAGE2)
    os.makedirs(STAGE2)
    report = []
    for series_dir, old_series, fighters in SERIES:
        for old_fighter, fid, en_name, en_full, fslug in fighters:
            srcdir = os.path.join(C.SRC, old_series, old_fighter)
            outdir = os.path.join(STAGE2, series_dir, f'{fid} {en_name}')
            os.makedirs(outdir)
            ch = json.load(open(os.path.join(srcdir, 'character.json'), encoding='utf-8'))
            comp = []
            title_en, style_en, level_en, mech_en = FIGHTER[fid]
            ua_zh = ch.get('机制名', '')
            ua_en = EN.get((fid, ua_zh), ua_zh + ' [待核]')
            fighter = {
                'id': fid, 'name': en_name, 'name_zh': ch.get('名称', ''),
                'category': 'Fighter', 'source': 'DIY',
                'unique_ability': ua_en, 'unique_ability_zh': ua_zh,
                'mechanic_summary': MECH[fid],
                'special_mechanic': mech_en, 'special_mechanic_zh': ua_zh,
                'full_name': en_full, 'full_name_zh': ch.get('名称', ''),
                'title': title_en, 'title_zh': ch.get('称号', ''),
                'fighting_styles': style_en, 'level': level_en,
                'component_list': [],
            }
            open(os.path.join(outdir, f'{fid}_{fslug}_fighter.json'), 'w', encoding='utf-8').write(C.dump(fighter))

            files = [f for f in os.listdir(srcdir) if f.endswith('.json') and f != 'character.json']
            def key(fn):
                d = json.load(open(os.path.join(srcdir, fn), encoding='utf-8'))
                cat = C.TYPE_MAP.get(d.get('卡类', ''), 'zz')
                rank = {'Unique Ability': 0, 'Finisher': 1, 'Style': 2,
                        'Unique Base': 3, 'Form': 4, 'Status Effect': 5,
                        'Noncard Component': 6}.get(cat, 9)
                if cat == 'Style':
                    sub = C.CREST_STYLE.get(d.get('角标', ''), 9)
                else:
                    sub = 0
                return (rank, sub, fn)
            files.sort(key=key)

            style_n = 0
            for fn in files:
                d = json.load(open(os.path.join(srcdir, fn), encoding='utf-8'))
                cat = C.TYPE_MAP.get(d.get('卡类', ''), '')
                if cat == 'Style':
                    style_n += 1; cid = fid + f'{4 + style_n:02d}'
                elif cat == 'Unique Ability': cid = fid + '01b'
                elif cat == 'Finisher': cid = fid + '04'
                elif cat == 'Unique Base': cid = fid + '10'
                elif cat == 'Form': cid = fid + '11'
                elif cat == 'Status Effect': cid = fid + '80'
                elif cat == 'Noncard Component': cid = fid + '98'
                else:
                    cid = fid + '99'; report.append(('UNKNOWN_CAT', fn, d.get('卡类')))

                zh_name = d.get('名称', '')
                name_pair = zh_name if isinstance(zh_name, dict) else {'face': zh_name}
                en_pair = {}
                for side, nv in name_pair.items():
                    nv_clean = re.sub(r'<[^>]+>', '', nv)
                    en_pair[side] = EN.get((fid, nv), EN.get((fid, nv_clean), nv + ' [待核]'))
                en_name_card = en_pair.get('face') or next(iter(en_pair.values()))
                crest = d.get('角标', '')
                stat = C.conv_stats(d.get('数值'))
                eff = d.get('效果', [])

                base = {'id': cid, 'name': en_name_card, 'name_zh': zh_name, 'category': cat}
                if cat in ('Style', 'Finisher', 'Unique Base', 'Form', 'Status Effect'):
                    base['crest'] = crest if isinstance(crest, str) else ''

                # two-sided (finisher / form with named faces)
                if isinstance(eff, dict) and set(eff) & SIDES:
                    sides = list(eff.keys())
                    for i, side in enumerate(sides):
                        sid = cid if i == 0 else cid + 'b'
                        obj = dict(base)
                        obj['id'] = sid
                        obj['name'] = en_pair.get(side, en_name_card)
                        obj['name_zh'] = name_pair.get(side, zh_name)
                        obj['crest'] = (crest.get(side, '') if isinstance(crest, dict)
                                        else ('<white-star8>' if i == 0 else '<gray-star8>')) if cat == 'Finisher' else ''
                        obj['stats'] = stat.get(side, {}) if (isinstance(stat, dict) and (set(stat) & SIDES)) else stat
                        obj['effects'] = conv_effects(eff.get(side, []), fid)
                        obj['linked'] = {'side': 'face' if i == 0 else 'back',
                                         'id': (cid + 'b') if i == 0 else cid}
                        order = ['id', 'name', 'name_zh', 'category', 'crest', 'stats', 'effects', 'linked', 'source']
                        obj['source'] = 'DIY'
                        obj = {k: obj[k] for k in order if k in obj}
                        prefix = 'finisher' if cat == 'Finisher' else 'formcard'
                        fnout = f'{sid}_{fslug}_{prefix}_{"a" if i == 0 else "b"}_{C.slug(en_pair.get(side, ""))}.json'
                        open(os.path.join(outdir, fnout), 'w', encoding='utf-8').write(C.dump(obj))
                        comp.append(sid)
                    continue

                if cat == 'Status Effect':
                    obj = dict(base)
                    obj['origin_crest'] = ''
                    obj['produced_by'] = '240101b' if '归刃' in str(d.get('生成自', '')) else re.sub(r'<[^>]+>', '', str(d.get('生成自', '')))
                    obj['stats'] = stat
                    obj['effects'] = conv_effects(eff, fid)
                    obj['target'] = {'对手': 'opponent', '自己': 'self', 'self': 'self'}.get(str(d.get('目标', '')), str(d.get('目标', '')))
                    dur = str(d.get('移除条件', ''))
                    obj['duration'] = 'until removed' if dur else ''
                    obj['source'] = 'DIY'
                    order = ['id', 'name', 'name_zh', 'category', 'origin_crest', 'produced_by',
                             'stats', 'effects', 'target', 'duration', 'source']
                    obj = {k: obj[k] for k in order if k in obj}
                    fnout = f'{cid}_{fslug}_statuseffect_{C.slug(en_name_card)}.json'
                    open(os.path.join(outdir, fnout), 'w', encoding='utf-8').write(C.dump(obj))
                    comp.append(cid)
                    continue

                if cat == 'Unique Ability':
                    obj = dict(base)
                    obj['flavor'] = ''
                    obj['effects'] = conv_effects(eff, fid)
                    obj['source'] = 'DIY'
                    obj['mechanic_summary'] = ch.get('机制概述', '')
                    order = ['id', 'name', 'name_zh', 'category', 'flavor', 'effects', 'source', 'mechanic_summary']
                    obj = {k: obj[k] for k in order if k in obj}
                    fnout = f'{cid}_{fslug}_unique_ability.json'
                else:
                    obj = dict(base)
                    obj['stats'] = stat
                    obj['effects'] = conv_effects(eff, fid)
                    obj['source'] = 'DIY'
                    order = ['id', 'name', 'name_zh', 'category', 'crest', 'stats', 'effects', 'source']
                    obj = {k: obj[k] for k in order if k in obj}
                    if cat == 'Style':
                        fnout = f'{cid}_{fslug}_style{style_n}_{C.slug(en_name_card)}.json'
                    elif cat == 'Unique Base':
                        fnout = f'{cid}_{fslug}_unique_base_{C.slug(en_name_card)}.json'
                    elif cat == 'Finisher':
                        fnout = f'{cid}_{fslug}_finisher_a_{C.slug(en_name_card)}.json'
                    elif cat == 'Form':
                        fnout = f'{cid}_{fslug}_formcard_{C.slug(en_name_card)}.json'
                    else:
                        fnout = f'{cid}_{fslug}_{C.slug(en_name_card)}.json'
                open(os.path.join(outdir, fnout), 'w', encoding='utf-8').write(C.dump(obj))
                comp.append(cid)

            fighter['component_list'] = sorted(set(comp))
            open(os.path.join(outdir, f'{fid}_{fslug}_fighter.json'), 'w', encoding='utf-8').write(C.dump(fighter))
            report.append((series_dir, fid, en_name, len(comp)))
    print('=== REPORT ===')
    for r in report: print(r)

if __name__ == '__main__':
    main()
