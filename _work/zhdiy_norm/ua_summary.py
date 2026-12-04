# -*- coding: utf-8 -*-
"""UA 层 mechanic_summary 英文化（对齐 zh：英文散文、无标签），并给 250101b 补 flavor/mechanic_summary。"""
import json, glob, os

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
DB = os.path.join(ROOT, 'json-db', 'zh-diy')

M = {
'210101b': "Ironclad has up to 5 Blood Rage counters and starts with 2. He can ante to take Chip 1 and Regain 1 Blood Rage (max 3 times per beat), or ante to spend 1 Blood Rage for +1 Power.",
'210201b': "Silent has up to 6 Poison counters. At End, the Opponent takes Chip X, where X is her Poison, then she removes 1 Poison. Styles and her Unique Base can gain Poison, and some effects scale with her Poison count.",
'210301b': "Defect has 3 orb slots and a supply zone (2 Lightning, 2 Frost; consumed orbs cannot be recovered). He starts with every orb in supply and generates 1 Lightning and 1 Frost. Orbs resolve at Start. Generate places an orb into a slot (evoke first when no slot is free); evoke resolves that orb's effect twice and consumes it. Limited Ante: evoke 1 orb. Focus (max 3): Lightning orbs gain Chip X and Frost orbs gain Armor X, where X is his Focus. Lightning orb: Chip 1; Frost orb: Armor 2.",
'210401b': "Watcher's Deva Form is a two-sided Form card (Calm/Wrath) that starts Calm-side up, with Miracle (max 3, starting at 1). Calm: no effect; at Reveal, leaving Calm gains her 1 Energy; at End, while Calm, she Regains 1 Miracle (max 3). Wrath: +X Power (X is her actual Power) and damage she takes is doubled. Ante: spend 3 Miracle to become Divinity (the Divinity card is turned face up and Deva Form is automatically disabled): +2X Power (X is her actual Power), and at End she returns to Calm (gaining 1 extra Energy if she did not Hit). Her Finisher alpha may become Divinity without spending Miracle.",
'220101b': "Regent has up to 2 Vulnerable counters, starting at 0. Limited Ante: remove 2 Energy to Regain 1 Vulnerable (buying risk from Vaku). At Hit, he may consume any number of Vulnerable: each one gives +X Power, where X is half his attack's printed Power (rounded down). Recycle: if he consumed a Style card by an effect this beat, Regain 1 Ember (max 3).",
'220201b': "Silent has up to 6 Poison counters. At End, the Opponent takes Chip X, where X is her Poison, then she removes 1 Poison. Limited Ante: remove 2 Poison: the Opponent's attacks deal her 2 less damage next beat (Mirage Toxin ward).",
'220301b': "Defect has 3 orb slots and a supply zone (2 Lightning, 2 Frost, 2 Dark, 2 Glass). He starts by generating 1 Lightning and 1 Frost. Orbs resolve at Start (Lightning: the Opponent takes Chip 1; Frost: Armor 1; Dark: +1 counter; Glass: double the above). Generate, evoke and trigger are keywords. Ante to evoke 1 orb plus ante to consume 1 Style card from hand: gain 1 Energy, or return the earliest Style card in the discard pile to hand 1 beat early. Focus max 3; Dark counters max 5; Glass orbs shatter and are removed.",
'220401b': "Regent has up to 3 Sword Rank counters, starting at 1. 1 counter: attacks +1 Power. 2 counters: +1 Power, Range +0~1, and Armor 1 the first time he takes damage each beat. 3 counters: +2 Power, Range +0~1, Armor 1, +0 Priority. Radiant Star max 5, starting at 0: Regain 1 at End. Limited Ante: spend 2 Radiant Star to Regain 1 Sword Rank (once at rank 3, restore 2 Life instead).",
'220501b': "Necrobinder has up to 6 Calamity counters. At End, if her Calamity count is at least the Opponent's current Life, the Opponent loses immediately. Ostin (the necrotic hand, officially confirmed to be her own left hand) is a follower with up to 4 Life that starts at 4 in her slot. Once per beat, the first time she takes attack damage, that damage is changed to Ostin's Life -1, without triggering her damage-linked effects. At 0 Life Ostin goes dormant, attached to the earliest Style card in the discard pile, and resets to 4 Life when that card returns to hand. At End, Ostin moves 1 slot toward the Opponent without passing through. Chip does not trigger this redirection.",
'220601b': "Fool has up to 3 arrows, starting with 3. At Hit, consume 1 arrow (he cannot Hit with no arrows). Recycle: Regain 1 arrow, and 1 more if he Hit last beat. Emotion cards are two-sided (Joy/Sorrow; upright = 1, sideways = 2, max 2, mutually exclusive). At Start, if Joy-side up: gain 1 Energy per Joy, then remove them; if Sorrow-side up: at 1+ Sorrow his attacks have -1 Power (upright -1, sideways -2). At End, retreat 0-1.",
'230101b': "Luke has up to 3 Charge counters, starting at 0. At Reveal, he may charge: his attacks have -2 Priority this beat. At End, Regain 1 Charge. Limited Ante: spend 1 Charge for +2 Power. With 2+ Charge, Sand Blast gains +1 Range.",
'230201b': "Chun-Li's Flowing Cloud Stream is a two-sided Form card (Cloud/Water), starting Water-side up. Cloud: attacks +1 Power. Water: attacks +1 Priority and Range +0~1. At Reveal, she may switch stance (once per beat), gaining 1 Flow (max 6) when she does.",
'230301b': "Jamie has up to 4 Drunk counters, starting at 0. Limited Ante: remove 1 Energy to Regain 1 Drunk (drinking in public). At Hit, he may optionally Regain 1 Drunk. At Hit with 0 Drunk: -1 Power. At Hit with 3+ Drunk: +1 Power.",
'230401b': "Zangief has a Giant Body: 24 starting Life, the highest in the game. At Damage at Range 1, the Opponent takes Chip 1 (Giant Strength). Limited Ante: retreat 0-1. Throws: Spiral Piledriver and Whirlwind Neck Lock automatically Stun the Opponent on Hit. He has up to 5 Throw counters: at End, if he Stunned the Opponent this beat, Regain 1 Throw.",
'240101b': "Hiyuki has 3 Blade Return counters (consuming all Blade Return starts her at 0, max 3; she gains 1 on Hit; spend 3 Blade Return to trigger Frostbite or gain +2 Power; her Finisher beta spends all Blade Return in a burst). Frostbite is a Status Effect card (the Opponent has -1 Priority and takes +1 damage, then it is removed). Eternal Form/Prayer Form is a two-sided Form card; Prayer Form gives attacks +1 Power, and her Unique Base Prayer switches stance.",
'250101b': "The Hermit has a 6-slot Cylinder (slots 1-6, placed openly) and up to 2 live bullets. The bullet marker starts in slot 1 (public) and advances 1 slot at End, looping 6 to 1. When his attack resolves, if the marker's slot holds a bullet, +3 Power and remove that bullet (fired); an empty slot gives no modifier. Load: a card effect places 1 bullet into a slot of your choice (max 2 in the Cylinder; cannot load when full).",
}


def dump(o):
    return json.dumps(o, ensure_ascii=False, indent=1) + '\n'


n = 0
for p in glob.glob(os.path.join(DB, '**', '*unique_ability.json'), recursive=True):
    d = json.load(open(p, encoding='utf-8'))
    cid = d.get('id')
    if cid not in M:
        print('skip', cid); continue
    # 保证键序：series* / flavor / effects / source / mechanic_summary
    out = {}
    for k, v in d.items():
        if k == 'mechanic_summary':
            continue
        out[k] = v
        if k == 'series_full_zh' and 'flavor' not in d:
            out['flavor'] = ''
    out['mechanic_summary'] = M[cid]
    open(p, 'w', encoding='utf-8', newline='\n').write(dump(out))
    n += 1
print('UA mechanic_summary 英文化:', n)
