# -*- coding: utf-8 -*-
"""zh-diy 试点后修正：full_name 加 Ancient、mechanic_summary 英文化、
special_mechanic 改 Blood Rage、Demon→Daemon、中文标点统一、source 统一 DIY。
范围：仅 json-db/zh-diy。"""
import json, glob, os, io

ROOT = 'json-db/zh-diy'

# ---- 1. full_name 加 Ancient（21sts 四角色，先古=Ancients） ----
for f in glob.glob(f'{ROOT}/21sts/*/*_fighter.json'):
    d = json.load(open(f, encoding='utf-8'))
    fn = d.get('full_name', '')
    if fn.startswith('The ') and 'Ancient' not in fn:
        d['full_name'] = 'The Ancient ' + fn[4:]
        io.open(f, 'w', encoding='utf-8').write(json.dumps(d, ensure_ascii=False, indent=1) + '\n')

# ---- 2. mechanic_summary 英文散文（对齐 en/zh 有指示物角色写法） ----
SUMMARY = {
'2101': "Ironclad has up to 5 Blood Rage counters and starts with 2. He can ante to take Chip 1 and Regain 1 Blood Rage, up to 3 times per beat, or ante to spend 1 Blood Rage for +1 Power.",
'2102': "Silent has up to 6 Poison counters. At End, the Opponent takes Chip X, where X is the number of Poison counters she has, then remove 1 Poison. Her Styles and Unique Base can give her Poison, and some effects scale with the amount of Poison she has.",
'2103': "Defect has 3 Orb slots and a supply zone of 2 Lightning and 2 Frost Orbs, with a discard zone that cannot be recycled. He starts with his full supply zone and generates 1 Lightning and 1 Frost Orb. At Start, he resolves each Orb. Generating puts an Orb into a slot, Evoking first if none are free; Evoking resolves the Orb's effect twice and consumes it. He can Limited Ante to Evoke 1 Orb. Focus, up to 3, makes Lightning Orbs deal Chip X and Frost Orbs give Armor X, where X is his Focus. A Lightning Orb deals Chip 1 and a Frost Orb gives 2 Armor.",
'2104': "Watcher has Nirvana Stance, a two-sided Form card with Calm and Wrath sides, starting Calm face up, and up to 3 Miracle counters, starting with 1. Calm has no effect: at Reveal, if she leaves Calm, she gains 1 Energy, and at End, while in Calm, she Regains 1 Miracle, up to 3. Wrath gives +X Power, where X is her actual Power, but she takes double damage. She can ante 3 Miracle to enter Divinity, with Divinity face up and Nirvana Stance automatically disabled: +2X Power, where X is her actual Power, and at End she returns to Calm, gaining 1 extra Energy if she did not Hit. Her Finisher's alpha side can enter Divinity without consuming Miracle.",
'2201': "Ironclad has up to 2 Vulnerable counters and starts with 0. He can Limited Ante to remove 2 Energy and Regain 1 Vulnerable, buying risk from Vaku. At Hit, he may consume any number of Vulnerable: for each one, +X Power, where X is half his attack's printed Power, rounded down. At Recycle, if he consumed Style cards this beat due to an effect, he Regains 1 Ember, up to 3.",
'2202': "Silent has up to 6 Poison counters. At End, the Opponent takes Chip X, where X is the number of Poison counters she has, then remove 1 Poison. She can Limited Ante to remove 2 Poison: the Opponent's attacks deal 2 less damage to her next beat.",
'2203': "Defect has 3 Orb slots and a supply zone of 2 Lightning, 2 Frost, 2 Dark and 2 Glass Orbs. He starts by generating 1 Lightning and 1 Frost Orb. At Start, he resolves each Orb: Lightning deals Chip 1 to the Opponent, Frost gives 1 Armor, Dark adds 1 Dark counter, and Glass doubles the above effects. He uses the Generate, Evoke and Trigger keywords. He can ante to Evoke 1 Orb, or ante to consume a Style card in hand to gain 1 Energy or return the earliest Style card from the discard pile 1 beat earlier. Focus is up to 3, Dark counters up to 5, and Glass Orbs shatter and are removed.",
'2204': "Regent has up to 3 Sword Rank counters and starts with 1. At 1 rank his attacks gain +1 Power; at 2 ranks +1 Power, Range +0~1, and 1 Armor the first time he takes damage each beat; at 3 ranks +2 Power, Range +0~1, 1 Armor and +0 Priority. He has up to 5 Radiant Stars and starts with 0, Regaining 1 at End. He can Limited Ante to consume 2 Radiant Stars and Regain 1 Sword Rank, or once at rank 3 restore 2 Life instead.",
'2205': "Necrobinder has up to 6 Calamity counters. At End, if her Calamity count is at least the Opponent's current Life, the Opponent loses immediately. Ostin, the necrotic hand officially revealed to be her own left hand, is a follower with up to 4 Life that starts at 4 in her slot. Once per beat, the first time she takes attack damage, the damage is changed to Ostin's Life -1, without triggering her damage-linked effects. At 0 Life Ostin goes dormant, attached to the earliest Style card in the discard pile, and resets to 4 Life when that card returns to hand. At End, Ostin moves 1 slot toward the Opponent, without passing through. Chip does not trigger this damage redirection.",
'2206': "Fool has up to 3 Arrows and starts with 3. At Hit he consumes 1 Arrow, and he cannot Hit with no Arrows. At Recycle he Regains 1 Arrow, plus 1 more if he Hit last beat. His Emotion card is two-sided, Joy and Sorrow; an upright card counts as 1 counter and a sideways card as 2, up to 2 total, and the two sides are mutually exclusive. At Start, if Joy is face up, he gains 1 Energy per Joy counter, then removes them. While Sorrow is face up, 1+ Sorrow reduces his attack's Power by 1 per counter, upright -1 and sideways -2. At End he retreats 0-1 slots.",
}
for f in glob.glob(f'{ROOT}/2[12]sts*/*/*_fighter.json'):
    d = json.load(open(f, encoding='utf-8'))
    if d['id'] in SUMMARY:
        d['mechanic_summary'] = SUMMARY[d['id']]
        io.open(f, 'w', encoding='utf-8').write(json.dumps(d, ensure_ascii=False, indent=1) + '\n')

# ---- 3. special_mechanic = Blood Rage / 血怒（2101） ----
p = f'{ROOT}/21sts/2101 Ironclad/2101_ironclad_fighter.json'
d = json.load(open(p, encoding='utf-8'))
d['special_mechanic'] = 'Blood Rage'
d['special_mechanic_zh'] = '血怒'
io.open(p, 'w', encoding='utf-8').write(json.dumps(d, ensure_ascii=False, indent=1) + '\n')

# ---- 4. Demon Form → Daemon（name + 文件名） ----
old = f'{ROOT}/21sts/2101 Ironclad/210107_ironclad_style3_demon_form.json'
new = f'{ROOT}/21sts/2101 Ironclad/210107_ironclad_style3_daemon.json'
d = json.load(open(old, encoding='utf-8'))
d['name'] = 'Daemon'
io.open(new, 'w', encoding='utf-8').write(json.dumps(d, ensure_ascii=False, indent=1) + '\n')
os.remove(old)

# ---- 5. 中文 text 半角标点统一为全角（仅 text 字段，中文层） ----
PUNC = {';': '；', ',': '，', ':': '：'}
n_punc = 0
for f in glob.glob(f'{ROOT}/21sts/**/*.json', recursive=True) + glob.glob(f'{ROOT}/22sts2/**/*.json', recursive=True):
    d = json.load(open(f, encoding='utf-8'))
    eff = d.get('effects', [])
    changed = False
    for e in eff if isinstance(eff, list) else []:
        if not isinstance(e, dict):
            continue
        t = e.get('text', '')
        nt = ''.join(PUNC.get(c, c) for c in t)
        if nt != t:
            e['text'] = nt
            changed = True
            n_punc += 1
    if changed:
        io.open(f, 'w', encoding='utf-8').write(json.dumps(d, ensure_ascii=False, indent=1) + '\n')

# ---- 6. 全 zh-diy source/来源 统一为 DIY ----
n_src = 0
for f in glob.glob(f'{ROOT}/**/*.json', recursive=True):
    d = json.load(open(f, encoding='utf-8'))
    changed = False
    for k in ('source', '来源'):
        if k in d and d[k] != 'DIY':
            d[k] = 'DIY'
            changed = True
    if changed:
        io.open(f, 'w', encoding='utf-8').write(json.dumps(d, ensure_ascii=False, indent=1) + '\n')
        n_src += 1

print('punctuation fixed effects:', n_punc)
print('source normalized files:', n_src)
