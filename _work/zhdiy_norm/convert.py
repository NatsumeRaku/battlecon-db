# -*- coding: utf-8 -*-
"""zh-diy structural normalizer (pilot: 21sts + 22sts2).
Chinese-key DIY JSON -> en/zh-style English-key JSON with numeric id as primary key.
Writes to _work/zhdiy_norm/stage/<series>/<fighter>/ ... ; does NOT touch source.
"""
import json, os, re, sys, io, shutil

BASE = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
SRC = os.path.join(BASE, 'json-db', 'zh-diy')
WORK = os.path.dirname(os.path.abspath(__file__))
STAGE = os.path.join(WORK, 'stage')

# ---------- series / fighters ----------
# (new series dir, new series code, old dir, [(old fighter dir, new fighter id, en name, en full_name, slug)])
SERIES = [
    ('21sts', 'sts', '杀戮尖塔1', [
        ('先古·铁甲战士', '2101', 'Ironclad', 'The Ironclad', 'ironclad'),
        ('先古·静默猎手', '2102', 'Silent', 'The Silent', 'silent'),
        ('先古·故障机器人', '2103', 'Defect', 'The Defect', 'defect'),
        ('先古·观者', '2104', 'Watcher', 'The Watcher', 'watcher'),
    ]),
    ('22sts2', 'sts2', '杀戮尖塔2', [
        ('铁甲战士', '2201', 'Ironclad', 'The Ironclad', 'ironclad'),
        ('静默猎手', '2202', 'Silent', 'The Silent', 'silent'),
        ('机煲', '2203', 'Defect', 'The Defect', 'defect'),
        ('储君', '2204', 'Regent', 'The Regent', 'regent'),
        ('亡灵契约师', '2205', 'Necrobinder', 'The Necrobinder', 'necrobinder'),
        ('愚者', '2206', 'Fool', 'The Fool', 'fool'),
    ]),
]

# crest -> style index
CREST_STYLE = {
    '<red-diamond>': 1, '<blue-circle>': 2, '<green-tri-down>': 3,
    '<orange-pentagon>': 4, '<yellow-hexagon>': 5,
}

# card-type -> (id suffix, key pattern)
# UA=01b, finisher a/b=04/04b, styles=05..09, unique base=10, forms=11.., component=98
TYPE_MAP = {
    '特技(UA)': 'Unique Ability',
    '终结技(双面)': 'Finisher',
    '风格': 'Style',
    '独有招式': 'Unique Base',
    '形态牌': 'Form',
    '非卡配件': 'Noncard Component',
    '状态效果牌': 'Status Effect',
    '角色': 'Fighter',
}

TIMING = {
    '': 'Ongoing', '初始设置': 'Setup', '投注': 'Ante', '展示': 'Reveal',
    '开始': 'Start', '前置': 'Before', '命中': 'Hit', '伤害': 'Damage',
    '后置': 'After', '结束': 'End', '循环': 'Recycle', '当': 'When',
    '每当': 'Whenever', '持续': 'Ongoing', '限定投注': 'Ante (Limited)',
}

COND = {
    '限定': '',
    '若你处于平静': 'you are in Calm',
    '若你处于<i-sb>平静</i-sb>': 'you are in <i-sb>Calm</i-sb>',
    '若你离开<i-sb>平静</i-sb>': 'you left <i-sb>Calm</i-sb>',
    '若你处于<i-sb>愤怒</i-sb>': 'you are in <i-sb>Wrath</i-sb>',
    '本回合未命中': 'you did not Hit this beat',
    '未命中': 'you did not Hit',
    '若你离开平静': 'you left Calm',
    '若你处于愤怒': 'you are in Wrath',
    '你的护甲未被全部消耗': 'your Armor was not fully consumed',
    '本回合你受过伤害': 'you took damage this beat',
    '3+毒素': '3+ Poison',
    '3+<i-sb>毒素</i-sb>': '3+ <i-sb>Poison</i-sb>',
    '你 3+灾厄': 'you have 3+ Calamity',
    '你 3+<i-sb>灾厄</i-sb>': 'you have 3+ <i-sb>Calamity</i-sb>',
    '你每有 1 灾厄': 'for each Calamity you have',
    '你每有 <i-sb>1 灾厄</i-sb>': 'for each <i-sb>1 Calamity</i-sb> you have',
    '限定,移除 <i-sb>2 毒素</i-sb>': 'Remove <i-sb>2 Poison</i-sb>',
    '3+剑级': '3+ Sword Rank',
    '每消耗 1 辉星': 'for each Starlight spent',
    '对手上回合没有移动过': 'the Opponent did not move last beat',
    '若你仅有 1 箭矢': 'you have only 1 Arrow',
    '本回合没有消耗过风格牌': 'you did not spend a Style this beat',
    '本回合因效果消耗过风格牌': 'you spent a Style due to an effect this beat',
    '限定,移除 2 毒素': 'Remove 2 Poison',
}

# English display names (display layer only; [待核] where uncertain)
EN_NAMES = {
    # --- 21sts : Ironclad ---
    ('2101', '燃血之躯'): 'Burning Blood', ('2101', '恶魔之焰'): 'Infernal Flame',
    ('2101', '死神'): 'Reaper', ('2101', '全身撞击'): 'Body Slam',
    ('2101', '重刃'): 'Heavy Blade', ('2101', '壁垒'): 'Barricade',
    ('2101', '恶魔'): 'Demon Form', ('2101', '献祭'): 'Offering', ('2101', '勾拳'): 'Hook',
    # --- 21sts : Silent ---
    ('2102', '致命毒素'): 'Deadly Poison', ('2102', '死亡绽放'): 'Death Bloom',
    ('2102', '毒爆'): 'Poison Burst', ('2102', '幽魂'): 'Wraith',
    ('2102', '涂刃'): 'Poisoned Blade', ('2102', '弱化'): 'Weaken',
    ('2102', '淬毒'): 'Envenom', ('2102', '催化'): 'Catalyst', ('2102', '残影'): 'After Image',
    ('2102', '毒素'): 'Poison',
    # --- 21sts : Defect ---
    ('2103', '充能球槽'): 'Orb Slot', ('2103', '爪击'): 'Claw',
    ('2103', '雷雨'): 'Thunderstorm', ('2103', '流星撞击'): 'Meteor Strike',
    ('2103', '电涌'): 'Surge', ('2103', '冰川'): 'Glacier', ('2103', '递归'): 'Recursion',
    ('2103', '增幅'): 'Amplify', ('2103', '充能'): 'Charge',
    # --- 21sts : Watcher ---
    ('2104', '无极姿态'): 'Nirvana Stance', ('2104', '终式'): 'Finale',
    ('2104', '神格'): 'Divinity', ('2104', '天陨'): 'Meteor',
    ('2104', '暴怒'): 'Wrath', ('2104', '凝神'): 'Concentration',
    ('2104', '洞见'): 'Insight', ('2104', '怒击'): 'Wrath Strike', ('2104', '坚忍'): 'Perseverance',
    ('2104', '<i-sb>无极姿态</i-sb>·<i-sb>平静</i-sb>'): 'Nirvana Stance: Calm',
    ('2104', '<i-sb>无极姿态</i-sb>·<i-sb>愤怒</i-sb>'): 'Nirvana Stance: Wrath',
    ('2104', '<i-sb>神格</i-sb>'): 'Divinity', ('2104', '空白'): 'Blank',
    # --- 22sts2 : Ironclad ---
    ('2201', '瓦库之契'): "Vaku's Pact", ('2201', '破灭'): 'Annihilation',
    ('2201', '熔融之拳'): 'Molten Fist', ('2201', '午夜'): 'Midnight',
    ('2201', '主宰'): 'Dominion', ('2201', '扯碎'): 'Rend', ('2201', '挑衅'): 'Taunt',
    ('2201', '欺凌'): 'Bully', ('2201', '痛击'): 'Brutal Strike',
    # --- 22sts2 : Silent ---
    ('2202', '蜃毒'): 'Mirage Poison', ('2202', '谋杀'): 'Murder',
    ('2202', '毒性爆发'): 'Toxic Outbreak', ('2202', '无实体'): 'Incorporeal',
    ('2202', '扫腿'): 'Leg Sweep', ('2202', '涂毒'): 'Poison Coat', ('2202', '蛇咬'): 'Snake Bite',
    ('2202', '蜃景'): 'Mirage', ('2202', '触媒'): 'Catalyst', ('2202', '毒素'): 'Poison',
    # --- 22sts2 : Defect ---
    ('2203', '燃料核心'): 'Fuel Core', ('2203', '爪击'): 'Claw',
    ('2203', '四重释放'): 'Quad Release', ('2203', '碎裂'): 'Shatter',
    ('2203', '回收'): 'Recycle', ('2203', '散射'): 'Scatter', ('2203', '线圈'): 'Coil',
    ('2203', '超频'): 'Overclock', ('2203', '透镜'): 'Lens', ('2203', '黑暗'): 'Darkness',
    # --- 22sts2 : Regent ---
    ('2204', '君王之剑'): "King's Sword", ('2204', '重放'): 'Replay',
    ('2204', '裁决'): 'Judgment', ('2204', '陨星'): 'Meteor',
    ('2204', '剑舞'): 'Sword Dance', ('2204', '号令'): 'Command', ('2204', '宝匣'): 'Treasure',
    ('2204', '星坠'): 'Starfall', ('2204', '淬火'): 'Quench',
    # --- 22sts2 : Necrobinder ---
    ('2205', '殁境契约'): 'Nether Pact', ('2205', '死亡魔咒'): 'Death Hex',
    ('2205', '灾变之咒'): 'Cataclysm Curse', ('2205', '殁境'): 'Netherworld',
    ('2205', '亡墙'): 'Bone Wall', ('2205', '咒缚'): 'Curse Bind', ('2205', '攫握'): 'Grasp',
    ('2205', '死咒'): 'Death Curse', ('2205', '衰朽'): 'Decay', ('2205', '灾厄'): 'Calamity',
    # --- 22sts2 : Fool ---
    ('2206', '余音箭袋'): 'Echo Quiver', ('2206', '民谣'): 'Ballad',
    ('2206', '高音'): 'Treble', ('2206', '终曲'): 'Finale',
    ('2206', '佯攻'): 'Feint', ('2206', '回响'): 'Echo', ('2206', '曲射'): 'Arc Shot',
    ('2206', '跳射'): 'Leap Shot', ('2206', '速射'): 'Rapid Fire',
}

# fighter-level display names
FIGHTER_EN = {
    '2101': ('Burning Attack', 'Slugger', 'Intermediate', 'Burning Blood'),
    '2102': ('Deadly Poison', 'Disruptor', 'Intermediate', 'Deadly Poison'),
    '2103': ('Biased Cognition', 'Mage', 'Intermediate', 'Orb Slot'),
    '2104': ('Flowing Cloud Sleeves', 'Brawler', 'Advanced', 'Nirvana Stance'),
    '2201': ('Demon Form', 'Slugger', 'Advanced', "Vaku's Pact"),
    '2202': ('Wraith Form', 'Disruptor', 'Advanced', 'Mirage Poison'),
    '2203': ('Echo Form', 'Mage', 'Advanced', 'Fuel Core'),
    '2204': ('Void Form', 'Mage', 'Advanced', "King's Sword"),
    '2205': ('Death Form', 'Disruptor', 'Advanced', 'Nether Pact'),
    '2206': ('Myth Form', 'Disruptor', 'Advanced', 'Echo Quiver'),
}

# effect-text -> short English derivation (best effort)
EFFECT_EN = {
    '将所有充能球放在供应区。生成 1 闪电球,1 冰霜球。': 'Place all Orbs in the supply; generate 1 Lightning Orb and 1 Frost Orb.',
    '你有 3 个充能球槽与充能球供应区:闪电×2、冰霜×2(每型 2 枚=该型终身供给,消耗区不可回收)。': 'You have 3 Orb Slots and an Orb supply: Lightning x2, Frost x2.',
    '结算每个充能球槽中充能球的效果。': 'Resolve the effect of each Orb in each Orb Slot.',
    '生成:将供应区 1 充能球放入充能球槽。若无法做到,先激发 1 充能球。': 'Generate: place 1 Orb from the supply into a Slot; if you cannot, Evoke 1 Orb first.',
    '激发:结算对应效果两次,消耗该充能球。': 'Evoke: resolve the corresponding effect twice and consume the Orb.',
    '激发 1 个球。': 'Evoke 1 Orb.',
    '集中(至多 3,开局 0):你的闪电球效果获得削命 X,冰霜球效果获得护甲 X,X=你的集中数。': 'Focus (max 3, start 0): Lightning Orbs gain Chip X, Frost Orbs gain Armor X; X = your Focus.',
    '闪电球效果:削命 1。冰霜球效果:护甲 2。': 'Lightning Orb: Chip 1. Frost Orb: Armor 2.',
    '威力+X,X=本局你使用爪击的次数。': 'Power +X; X = the number of times you have used Claw this game.',
    '威力+X。X=本局被激发过的闪电球数×2。': 'Power +X; X = twice the number of Lightning Orbs Evoked this game.',
    '你获得 2 能量。': 'Gain 2 Energy.', '对手跳过投注阶段。': 'The Opponent skips the Ante step.',
    '生成 1 闪电球。': 'Generate 1 Lightning Orb.', '生成 1 冰霜球。': 'Generate 1 Frost Orb.',
    '后退 1-2。': 'Retreat 1-2.', '回收 1 集中。': 'Regain 1 Focus.',
    '推动或拉动 1;激发 1 闪电球。': 'Push or Pull 1; Evoke 1 Lightning Orb.',
    '拿起弃牌堆中的所有风格。': 'Take all Styles from the discard pile.',
    '无效果。': 'No effect.',
    '+X 威力,X 是你实际的威力;你受到的伤害翻倍。': '+X Power; X is your actual Power; damage you take is doubled.',
    '+2X 威力,X 是你实际的威力。': '+2X Power; X is your actual Power.',
    '变为平静。本回合未命中:获得 1 能量。': 'Become Calm. If you did not Hit this beat: gain 1 Energy.',
    '你拥有 1 奇迹;消耗其余奇迹;无极姿态平静面朝上。': 'You have 1 Miracle; consume the rest; Nirvana Stance is Calm-side up.',
    '获得 1 能量。': 'Gain 1 Energy.', '回收 1 奇迹(至多 3)。': 'Regain 1 Miracle (max 3).',
    '支付 3 奇迹,变为神格。': 'Spend 3 Miracles and become Divinity.',
    '进入平静。': 'Enter Calm.', '变为神格(不消耗奇迹)。': 'Become Divinity (without consuming Miracles).',
    '对手下回合无法后退。': 'The Opponent cannot Retreat next beat.',
    '护甲 1': 'Armor 1', '+1 威力。': '+1 Power.', '前进 1-2。': 'Advance 1-2.',
    '进入愤怒。': 'Enter Wrath.', '前进 1-3。': 'Advance 1-3.',
    '你拥有 2 血怒;消耗其余血怒。': 'You have 2 Blood Rage; consume the rest.',
    '受到削命 1 回收 1 血怒(每回合最多 3 次)': 'Take Chip 1 to Regain 1 Blood Rage (max 3 times per beat).',
    '支付 1 血怒:+1 威力。': 'Spend 1 Blood Rage: +1 Power.',
    '你可以消耗任意张手牌中的风格牌(至多 2 张),每张 +2 威力。被消耗的风格置于一边。下回合循环:将一边的风格弃置。': 'You may consume any number of Style cards in hand (max 2), +2 Power each. Set consumed Styles aside; Recycle: discard them.',
    '你恢复等于本次攻击造成伤害的生命(不超过初始生命)': 'Restore Life equal to the damage dealt by this attack (not above starting Life).',
    '护甲 4(全身浇筑)': 'Armor 4 (Full Body Cast)',
    '+2X 威力,X=你当前护甲值(不足 2 则改为 2;含本卡护甲+壁垒结转)': '+2X Power; X = your current Armor (min 2; including this card and Barricade carryover).',
    '对手下回合 -2 威力、-1 速度。': 'The Opponent has -2 Power and -1 Priority next beat.',
    '护甲 2': 'Armor 2', '后退 1-3。': 'Retreat 1-3.',
    '下回合开始:护甲 X,X=你本回合护甲值(X 至多为 2)': 'Start next beat: Armor X; X = your Armor this beat (max 2).',
    '回收 1 血怒[每回合限 1]。': 'Regain 1 Blood Rage (once per beat).',
    '受到削命 1,+2 速度。': 'Take Chip 1; +2 Priority.',
    '本攻击每消耗 1 血怒:+1 威力。': 'For each Blood Rage spent on this attack: +1 Power.',
    '你至多6毒素计数物。': 'You may have at most 6 Poison counters.',
    '对手受到削命 X,X=你毒素数;然后移除 1 毒素。': 'The Opponent takes Chip X; X = your Poison; then remove 1 Poison.',
    '移除任意数量毒素:每有 2 毒素 +1 威力(向上取整)。': 'Remove any number of Poison: +1 Power per 2 Poison (round up).',
    '威力+X,X=你毒素数×2。': 'Power +X; X = twice your Poison.',
    '移除你的全部毒素。': 'Remove all your Poison.',
    '本回合你无法被命中或受到伤害。': 'This beat you cannot be Hit or take damage.',
    '你下回合 -2 速度;获得 1 能量。': '-2 Priority next beat; gain 1 Energy.',
    '你的毒素翻倍(至多 6)': 'Double your Poison (max 6).',
    '弃 1 张手牌中的风格牌,获得 1 能量。': 'Discard 1 Style from hand; gain 1 Energy.',
    '对手下回合攻击对你造成的伤害 -2。': "The Opponent's attacks deal 2 less damage to you next beat.",
    '对手 -1 速度。': 'The Opponent has -1 Priority.',
    '你获得 2 毒素;前进 1-2。': 'Gain 2 Poison; Advance 1-2.',
    '你获得 1 毒素;你 3+毒素:改为 2。': 'Gain 1 Poison; if you have 3+ Poison, become 2.',
    '对手可以选择受到削命 X,X 是你毒素数一半(向上取整)。若对手如此做,你移除全部毒素。': 'The Opponent may take Chip X; X = half your Poison (round up). If so, remove all your Poison.',
    '前进或后退 1-2。': 'Advance or Retreat 1-2.',
}

# term glossary for best-effort derivation of remaining effect texts
GLOSS = [
    ('集中', 'Focus'), ('充能球', 'Orb'), ('球槽', 'Orb Slot'), ('闪电', 'Lightning'),
    ('冰霜', 'Frost'), ('黑暗', 'Dark'), ('玻璃', 'Glass'), ('激发', 'Evoke'),
    ('生成', 'Generate'), ('触发', 'Trigger'), ('血怒', 'Blood Rage'), ('削命', 'Chip'),
    ('护甲', 'Armor'), ('韧性', 'Guard'), ('威力', 'Power'), ('速度', 'Priority'),
    ('距离', 'Range'), ('能量', 'Energy'), ('奇迹', 'Miracle'), ('毒素', 'Poison'),
    ('灾厄', 'Calamity'), ('箭矢', 'Arrow'), ('辉星', 'Starlight'), ('剑级', 'Sword Rank'),
    ('易伤', 'Vulnerable'), ('余烬', 'Ember'), ('血怒', 'Blood Rage'), ('回收', 'Regain'),
    ('支付', 'Spend'), ('消耗', 'Consume'), ('移除', 'Remove'), ('前进', 'Advance'),
    ('后退', 'Retreat'), ('推动', 'Push'), ('拉动', 'Pull'), ('逼近', 'Close'),
    ('眩晕', 'Stun'), ('对手', 'the Opponent'), ('本回合', 'this beat'),
    ('下回合', 'next beat'), ('生命', 'Life'), ('手牌', 'hand'), ('风格', 'Style'),
    ('弃牌堆', 'discard pile'), ('攻击', 'attack'), ('恢复', 'restore'),
    ('翻倍', 'double'), ('至多', 'max'), ('每', 'per'), ('获得', 'gain'),
    ('变为', 'become'), ('进入', 'enter'), ('无法', 'cannot'), ('受到', 'take'),
    ('造成', 'deal'), ('伤害', 'damage'), ('卡', 'card'), ('计数物', 'counter'),
]


def en_effect(text):
    """Derived 'effect' layer: faithful tag-stripped text.
    DIY cards have no official English face, so fabricating a half-translated
    derived layer would be worse than keeping the Chinese source phrase.
    Curated English is used only where an exact mapping exists.
    """
    t = re.sub(r'<[^>]+>', '', text).strip()
    if not t:
        return ''
    return EFFECT_EN.get(t, t)


def slug(s):
    s = re.sub(r'<[^>]+>', '', s)
    s = re.sub(r'[^A-Za-z0-9]+', '_', s).strip('_').lower()
    return s or 'unnamed'


def clean_zh(s):
    return s


def convert_condition(c):
    c = c.strip()
    if not c:
        return ''
    if c in COND:
        return COND[c]
    out = c
    for zh, en in GLOSS:
        out = out.replace(zh, en)
    return out + (' [待核]' if re.search(r'[\u4e00-\u9fff]', out) else '')


def conv_effects(eff, fid):
    """Return list of en-style effect dicts."""
    if isinstance(eff, str):
        return [eff] if eff else []
    if isinstance(eff, dict):
        # two-sided within single file (form) -> handled by caller
        return eff
    out = []
    if not isinstance(eff, list):
        return out
    for e in eff:
        if not isinstance(e, dict):
            out.append(str(e)); continue
        timing = TIMING.get(e.get('时点', ''), e.get('时点', ''))
        cond_raw = e.get('条件', '').strip()
        cond = convert_condition(cond_raw)
        # en convention: Limited Ante is a timing, not a condition
        if cond_raw == '限定' and timing == 'Ante':
            timing, cond = 'Ante (Limited)', ''
        elif cond_raw == '限定,移除 2 毒素' and timing == 'Ante':
            timing, cond = 'Ante (Limited)', 'Remove 2 Poison'
        text = e.get('效果', '')
        d = {
            'timing': timing,
            'condition': cond,
            'effect': en_effect(text),
            'text': text,
        }
        if e.get('可选'):
            d['optional'] = True
        out.append(d)
    return out


SIDES = {'α面', 'β面', '正面', '背面', '平静面', '愤怒面'}


def conv_stats(st):
    if st is None:
        return {}
    if isinstance(st, str):
        if st == 'N/A':
            return {'range': 'N/A', 'power': 'N/A', 'priority': 'N/A', 'guard': 'N/A'}
        return {}
    if isinstance(st, dict) and set(st) & SIDES:
        return {k: conv_stats(v) for k, v in st.items()}
    m = {'距离': 'range', '威力': 'power', '速度': 'priority', '韧性': 'guard'}
    return {m[k]: v for k, v in st.items() if k in m}


def dump(obj):
    return json.dumps(obj, ensure_ascii=False, indent=1) + '\n'


def main():
    if os.path.exists(STAGE):
        shutil.rmtree(STAGE)
    os.makedirs(STAGE)
    report = []
    for series_dir, series_code, old_series, fighters in SERIES:
        for old_fighter, fid, en_name, en_full, fslug in fighters:
            srcdir = os.path.join(SRC, old_series, old_fighter)
            if not os.path.isdir(srcdir):
                print('MISSING', srcdir); continue
            outdir = os.path.join(STAGE, series_dir, f'{fid} {en_name}')
            os.makedirs(outdir)
            ch = json.load(open(os.path.join(srcdir, 'character.json'), encoding='utf-8'))
            comp = []
            # ---- fighter ----
            title_en, style_en, level_en, mech_en = FIGHTER_EN[fid]
            ua_zh = ch.get('机制名', '')
            ua_en = EN_NAMES.get((fid, ua_zh), ua_zh + ' [待核]')
            fighter = {
                'id': fid,
                'name': en_name,
                'name_zh': ch.get('名称', ''),
                'category': 'Fighter',
                'source': ch.get('来源', ''),
                'unique_ability': ua_en,
                'unique_ability_zh': ua_zh,
                'mechanic_summary': ch.get('机制概述', ''),
                'special_mechanic': mech_en,
                'special_mechanic_zh': ua_zh,
                'full_name': en_full,
                'full_name_zh': ch.get('名称', ''),
                'title': title_en,
                'title_zh': ch.get('称号', ''),
                'fighting_styles': style_en,
                'level': level_en,
                'component_list': [],
            }
            open(os.path.join(outdir, f'{fid}_{fslug}_fighter.json'), 'w', encoding='utf-8').write(dump(fighter))

            # ---- cards ----
            files = [f for f in os.listdir(srcdir) if f.endswith('.json') and f != 'character.json']
            # sort: UA, finisher, styles by crest, unique base, forms, component
            def key(fn):
                d = json.load(open(os.path.join(srcdir, fn), encoding='utf-8'))
                cat = TYPE_MAP.get(d.get('卡类', ''), 'zz')
                rank = {'Unique Ability': 0, 'Finisher': 1, 'Style': 2,
                        'Unique Base': 3, 'Form': 4, 'Noncard Component': 5,
                        'Status Effect': 6}.get(cat, 9)
                if cat == 'Style':
                    sub = CREST_STYLE.get(d.get('角标', ''), 9)
                elif cat == 'Form':
                    sub = 1 if '无极' in str(d.get('名称', '')) else 2
                else:
                    sub = 0
                return (rank, sub, fn)
            files.sort(key=key)

            style_n = 0
            form_n = 0
            for fn in files:
                d = json.load(open(os.path.join(srcdir, fn), encoding='utf-8'))
                cat = TYPE_MAP.get(d.get('卡类', ''), '')
                if cat == 'Style':
                    style_n += 1
                    cid = fid + f'{4 + style_n:02d}'
                elif cat == 'Unique Ability':
                    cid = fid + '01b'
                elif cat == 'Finisher':
                    cid = fid + '04'
                elif cat == 'Unique Base':
                    cid = fid + '10'
                elif cat == 'Form':
                    form_n += 1
                    cid = fid + f'{10 + form_n:02d}'
                elif cat == 'Noncard Component':
                    cid = fid + '98'
                elif cat == 'Status Effect':
                    cid = fid + '80'
                else:
                    cid = fid + '99'
                    report.append(('UNKNOWN_CAT', fn, d.get('卡类')))

                zh_name = d.get('名称', '')
                name_pair = zh_name if isinstance(zh_name, dict) else {'face': zh_name}
                en_pair = {}
                for side, nv in name_pair.items():
                    en_pair[side] = EN_NAMES.get((fid, nv), nv + ' [待核]')
                en_name_card = en_pair.get('face') or next(iter(en_pair.values()))
                crest = d.get('角标', '')
                src = d.get('来源', '')
                stat = conv_stats(d.get('数值'))
                eff = d.get('效果', [])

                base = {
                    'id': cid,
                    'name': en_name_card,
                    'name_zh': zh_name,
                    'category': cat,
                }
                if cat in ('Style', 'Finisher', 'Unique Base', 'Form', 'Status Effect'):
                    base['crest'] = crest if isinstance(crest, str) else ''
                if cat == 'Noncard Component':
                    kind = {'计数物': 'Counter', '指示物': 'Token', '标记物': 'Marker'}.get(d.get('类别', ''), 'Counter')
                    shape = {'五边形': 'Pentagon', '圆形': 'Round', '方形': 'Square'}.get(d.get('形状', ''), 'Pentagon')
                    base['kind'] = kind
                    base['shape'] = shape
                    base['count'] = d.get('数量', 0)
                    ce = d.get('效果', '')
                    base['effects'] = [ce] if ce else []
                    base['source'] = src
                    comp.append(cid)
                    open(os.path.join(outdir, f'{cid}_{fslug}_noncard_component_{slug(en_name_card)}.json'), 'w', encoding='utf-8').write(dump(base))
                    continue

                # effects + stats, handle two-sided
                if isinstance(eff, dict) and set(eff) & SIDES:
                    sides = list(eff.keys())
                    for i, side in enumerate(sides):
                        sid = cid if i == 0 else cid + 'b'
                        side_eff = eff.get(side, [])
                        obj = dict(base)
                        obj['id'] = sid
                        obj['name'] = en_pair.get(side, en_name_card)
                        obj['name_zh'] = name_pair.get(side, zh_name)
                        obj['crest'] = (crest.get(side, '') if isinstance(crest, dict)
                                        else ('<white-star8>' if i == 0 else '<gray-star8>')) if cat == 'Finisher' else ''
                        obj['stats'] = stat.get(side, {}) if (isinstance(stat, dict) and set(stat) & SIDES) else stat
                        obj['effects'] = conv_effects(side_eff, fid)
                        obj['linked'] = {'side': 'face' if i == 0 else 'back',
                                         'id': (cid + 'b') if i == 0 else cid}
                        order = ['id', 'name', 'name_zh', 'category', 'crest', 'stats', 'effects', 'linked', 'source']
                        obj['source'] = src
                        obj = {k: obj[k] for k in order if k in obj}
                        fnout = f'{sid}_{fslug}_' + (('finisher' if cat == 'Finisher' else 'formcard') + ('_a_' if i == 0 else '_b_')) + slug(en_pair.get(side, '')) + '.json'
                        open(os.path.join(outdir, fnout), 'w', encoding='utf-8').write(dump(obj))
                        comp.append(sid)
                    continue

                if cat == 'Unique Ability':
                    obj = dict(base)
                    obj['flavor'] = ''
                    obj['effects'] = conv_effects(eff, fid)
                    obj['source'] = src
                    obj['mechanic_summary'] = ch.get('机制概述', '')
                    order = ['id', 'name', 'name_zh', 'category', 'flavor', 'effects', 'source', 'mechanic_summary']
                    obj = {k: obj[k] for k in order if k in obj}
                    fnout = f'{cid}_{fslug}_unique_ability.json'
                elif cat == 'Form':
                    obj = dict(base)
                    obj['stats'] = stat
                    obj['effects'] = conv_effects(eff, fid)
                    obj['source'] = src
                    order = ['id', 'name', 'name_zh', 'category', 'crest', 'stats', 'effects', 'source']
                    obj = {k: obj[k] for k in order if k in obj}
                    fnout = f'{cid}_{fslug}_formcard_{slug(en_name_card)}.json'
                else:
                    obj = dict(base)
                    obj['stats'] = stat
                    obj['effects'] = conv_effects(eff, fid)
                    obj['source'] = src
                    order = ['id', 'name', 'name_zh', 'category', 'crest', 'stats', 'effects', 'source']
                    obj = {k: obj[k] for k in order if k in obj}
                    if cat == 'Style':
                        fnout = f'{cid}_{fslug}_style{style_n}_{slug(en_name_card)}.json'
                    elif cat == 'Unique Base':
                        fnout = f'{cid}_{fslug}_unique_base_{slug(en_name_card)}.json'
                    elif cat == 'Finisher':
                        fnout = f'{cid}_{fslug}_finisher_a_{slug(en_name_card)}.json'
                    else:
                        fnout = f'{cid}_{fslug}_{slug(en_name_card)}.json'
                open(os.path.join(outdir, fnout), 'w', encoding='utf-8').write(dump(obj))
                comp.append(cid)

            fighter['component_list'] = sorted(set(comp))
            open(os.path.join(outdir, f'{fid}_{fslug}_fighter.json'), 'w', encoding='utf-8').write(dump(fighter))
            report.append((series_dir, fid, en_name, len(comp)))

    print('=== REPORT ===')
    for r in report:
        print(r)

if __name__ == '__main__':
    main()
