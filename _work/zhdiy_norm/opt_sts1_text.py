# -*- coding: utf-8 -*-
"""21STS 文本层规范化：按 zh 官方模板补时点前缀、可选、条件标签、background，并重写措辞。"""
import json, glob, os, io

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
BASE = os.path.join(ROOT, 'json-db', 'zh-diy', '21STS')

TAG = {'Setup': 'b', 'Ante': 'o-b', 'Ante (Limited)': 'o-b', 'Reveal': 'gy-b',
       'Start': 'g-b', 'Before': 'bl-b', 'Hit': 'r-b', 'Damage': 'r-b',
       'After': 'bl-b', 'End': 'g-b', 'Recycle': 'gy-b'}
LABEL = {'Setup': '初始设置', 'Ante': '投注', 'Ante (Limited)': '限定投注',
         'Reveal': '展示', 'Start': '开始', 'Before': '前置', 'Hit': '命中',
         'Damage': '伤害', 'After': '后置', 'End': '结束', 'Recycle': '循环'}
COND_ZH = {'you are in Calm': '处于平静', 'you are in Wrath': '处于愤怒',
           'you left Calm': '离开平静', 'you did not Hit': '未命中',
           'you took damage this beat': '本回合受到伤害',
           'your Armor was not fully consumed': '护甲未被完全消耗',
           '3+ Poison': '3+ 毒素'}
BG = {'Ante': 'Orange Bar', 'Ante (Limited)': 'Orange Bar',
      'When': 'Gray Bar', 'Whenever': 'Gray Bar'}


def prefix(timing, cond, optional):
    if timing not in TAG:
        return ''
    parts = [LABEL[timing]]
    cz = COND_ZH.get(cond, '')
    if cz:
        parts.append(cz)
    if optional:
        parts.append('可选')
    return '<%s>%s：</%s>' % (TAG[timing], '，'.join(parts), TAG[timing])


# (id, index) -> (timing, condition, optional, zh_body, en)
OV = {}

def add(cid, idx, timing, cond, opt, zh, en):
    OV[(cid, idx)] = (timing, cond, opt, zh, en)

# ---------------- 2101 Ironclad ----------------
add('210101b', 0, 'Setup', '', False,
    '你拥有 <i-sb>2 血怒</i-sb>，消耗其余。',
    'You have 2 Blood Rage; consume the rest.')
add('210101b', 1, 'Ante', '', False,
    '承受 <b>削命 1</b> 来回收 <i-sb>1 血怒</i-sb>（每回合最多 3 次）。',
    'Suffer Chip 1 to Regain 1 Blood Rage (max 3 per beat).')
add('210101b', 2, 'Ante', '', False,
    '支付 <i-sb>1 血怒</i-sb> 来 <i-sb>+1 威力</i-sb>。',
    'Spend 1 Blood Rage: +1 Power.')
add('210104', 0, 'Damage', '', False,
    '回复等于本次攻击造成伤害的生命（不超过你的初始生命）。',
    'Restore Life equal to the damage dealt by this attack, not above your starting Life.')
add('210104b', 0, 'Ongoing', '', False,
    '<b>护甲 4</b>（全身浇筑）',
    'Armor 4 (Full Body Cast)')
add('210104b', 1, 'Start', '', False,
    '<i-sb>+2X 威力</i-sb>，X 是你当前的护甲值（不足 2 则改为 2）。',
    '+2X Power; X = your current Armor (min 2).')
add('210105', 0, 'Before', '', False, '前进 1-2。', 'Advance 1-2.')
add('210105', 1, 'Ongoing', '', False,
    '本攻击每消耗 <i-sb>1 血怒</i-sb>，就 <i-sb>+1 威力</i-sb>。',
    'For each Blood Rage spent on this attack: +1 Power.')
add('210106', 0, 'Ongoing', '', False, '<b>护甲 2</b>', 'Armor 2')
add('210106', 1, 'Before', '', False, '后退 1-3。', 'Retreat 1-3.')
add('210106', 2, 'End', 'your Armor was not fully consumed', False,
    '下回合，你拥有 <b>护甲 X</b>，X 是你本回合的护甲值（至多 2）。',
    'Next beat, you have Armor X; X = your Armor this beat (max 2).')
add('210107', 0, 'End', 'you took damage this beat', False,
    '回收 <i-sb>1 血怒</i-sb>（每回合限 1 次）。',
    'Regain 1 Blood Rage (once per beat).')
add('210108', 0, 'Reveal', '', False,
    '承受 <b>削命 1</b>，<i-sb>+2 速度</i-sb>。',
    'Suffer Chip 1; +2 Priority.')
add('210109', 0, 'Hit', '', False,
    '下回合，对手拥有 <i-sb>-2 威力</i-sb> 与 <i-sb>-1 速度</i-sb>。',
    'Next beat, the Opponent has -2 Power and -1 Priority.')
add('210110', 0, 'Reveal', '', False,
    '你可以消耗手牌中任意数量的风格牌（至多 2 张），每消耗 1 张就 <i-sb>+2 威力</i-sb>。被消耗的风格置于一边。',
    'You may consume any number of Style cards from your hand (max 2); +2 Power for each. Place consumed Styles aside.')
add('210110', 1, 'Recycle', '', False,
    '弃置所有被置于一边的风格。',
    'Discard all Styles placed aside.')

# ---------------- 2102 Silent ----------------
add('210201b', 0, 'Ongoing', '', False,
    '你至多拥有 <i-sb>6 毒素</i-sb>。',
    'You may have at most 6 Poison.')
add('210201b', 1, 'End', '', False,
    '对手承受 <b>削命 X</b>，X 是你的<i-sb>毒素</i-sb>数；然后消耗 <i-sb>1 毒素</i-sb>。',
    'The Opponent suffers Chip X; X = your Poison; then consume 1 Poison.')
add('210204', 0, 'Start', '', False,
    '<i-sb>+X 威力</i-sb>，X 是你<i-sb>毒素</i-sb>数的两倍。',
    '+X Power; X = twice your Poison.')
add('210204', 1, 'Hit', '', False,
    '消耗你所有的<i-sb>毒素</i-sb>。',
    'Consume all your Poison.')
add('210204b', 0, 'Ongoing', '', False,
    '本回合你无法被命中，且不受到伤害。',
    'This beat, you cannot be Hit and take no damage.')
add('210204b', 1, 'End', '', False,
    '下回合，你拥有 <i-sb>-2 速度</i-sb>。',
    'Next beat, you have -2 Priority.')
add('210204b', 2, 'End', '', False,
    '获得 1 能量。',
    'Gain 1 Energy.')
add('210205', 0, 'Hit', '', False,
    '你获得 <i-sb>2 毒素</i-sb>。前进 1-2。',
    'Gain 2 Poison. Advance 1-2.')
add('210206', 0, 'Hit', '', False,
    '下回合，对手攻击对你造成的伤害 -2。',
    'Next beat, the Opponent\'s attacks deal 2 less damage to you.')
add('210206', 1, 'Hit', '3+ Poison', False,
    '对手拥有 <i-sb>-1 速度</i-sb>。',
    'The Opponent has -1 Priority.')
add('210207', 0, 'End', '', False,
    '你获得 <i-sb>1 毒素</i-sb>；若你拥有 <i-sb>3+ 毒素</i-sb>，改为获得 <i-sb>2 毒素</i-sb>。',
    'Gain 1 Poison; if you have 3+ Poison, gain 2 Poison instead.')
add('210207', 1, 'Reveal', '', False,
    '对手可以承受 <b>削命 X</b>，X 是你<i-sb>毒素</i-sb>数的一半（向上取整）。若对手如此做，你消耗所有的<i-sb>毒素</i-sb>。',
    'The Opponent may suffer Chip X, X = half your Poison (round up). If they do, you consume all your Poison.')
add('210207', 2, 'After', '', False,
    '前进或后退 1-2。',
    'Advance or Retreat 1-2.')
add('210208', 0, 'Reveal', '', False,
    '你的<i-sb>毒素</i-sb>翻倍（至多 6）。',
    'Double your Poison (max 6).')
add('210208', 1, 'Before', '', True,
    '弃置 1 张手牌中的风格牌，获得 1 能量。',
    'Discard 1 Style from your hand; gain 1 Energy.')
add('210209', 0, 'End', '', False, '后退 1-2。', 'Retreat 1-2.')
add('210210', 0, 'Reveal', '', False,
    '消耗任意数量<i-sb>毒素</i-sb>：每消耗 <i-sb>2 毒素</i-sb> 就 <i-sb>+1 威力</i-sb>（向上取整）。',
    'Consume any number of Poison: +1 Power per 2 Poison (round up).')

# ---------------- 2103 Defect ----------------
add('210301b', 0, 'Setup', '', False,
    '将所有充能球置于你的供应区。生成 <i-sb>1 闪电球</i-sb> 与 <i-sb>1 冰霜球</i-sb>。',
    'Place all Orbs in your supply; generate 1 Lightning Orb and 1 Frost Orb.')
add('210301b', 1, 'Ongoing', '', False,
    '你拥有 3 个充能球槽，以及充能球供应区：<i-sb>2 闪电球</i-sb>、<i-sb>2 冰霜球</i-sb>。消耗区中的充能球不能回收。',
    'You have 3 Orb Slots and an Orb supply: 2 Lightning Orbs, 2 Frost Orbs. Orbs in the discard zone cannot be regained.')
add('210301b', 2, 'Start', '', False,
    '结算每个充能球槽中充能球的效果。',
    'Resolve the effect of each Orb in each Orb Slot.')
add('210301b', 3, 'Ongoing', '', False,
    '生成：将供应区的 <i-sb>1 充能球</i-sb> 放入充能球槽。若无法做到，先激发 <i-sb>1 充能球</i-sb>。',
    'Generate: place 1 Orb from your supply into an Orb Slot. If you cannot, Evoke 1 Orb first.')
add('210301b', 4, 'Ongoing', '', False,
    '激发：结算该充能球的效果两次，然后消耗它。',
    'Evoke: resolve that Orb\'s effect twice, then consume it.')
add('210301b', 5, 'Ante', '', False,
    '激发 <i-sb>1 充能球</i-sb>。',
    'Evoke 1 Orb.')
add('210301b', 6, 'Ongoing', '', False,
    '集中（至多 3，初始 0）：你的闪电球获得 <b>削命 X</b>，冰霜球获得 <b>护甲 X</b>，X 是你的集中数。',
    'Focus (max 3, starting 0): your Lightning Orbs gain Chip X and your Frost Orbs gain Armor X; X = your Focus.')
add('210301b', 7, 'Ongoing', '', False,
    '闪电球：<b>削命 1</b>。冰霜球：<b>护甲 2</b>。',
    'Lightning Orb: Chip 1. Frost Orb: Armor 2.')
add('210304', 0, 'Start', '', False,
    '<i-sb>+X 威力</i-sb>，X 是本场对决中被激发过的闪电球数的两倍。',
    '+X Power; X = twice the number of Lightning Orbs Evoked this duel.')
add('210304b', 0, 'End', '', False, '获得 2 能量。', 'Gain 2 Energy.')
add('210304b', 1, 'Reveal', '', False,
    '本回合，对手不能投注。',
    'This beat, the Opponent cannot Ante.')
add('210305', 0, 'Hit', '', False,
    '推动或拉动 1。激发 <i-sb>1 闪电球</i-sb>。',
    'Push or Pull 1. Evoke 1 Lightning Orb.')
add('210306', 0, 'Reveal', '', False,
    '生成 <i-sb>1 冰霜球</i-sb>。', 'Generate 1 Frost Orb.')
add('210306', 1, 'Before', '', False, '后退 1-2。', 'Retreat 1-2.')
add('210307', 0, 'Reveal', '', False,
    '生成 <i-sb>1 闪电球</i-sb>。', 'Generate 1 Lightning Orb.')
add('210308', 0, 'Reveal', '', False,
    '回收 <i-sb>1 集中</i-sb>。', 'Regain 1 Focus.')
add('210309', 0, 'End', 'you did not Hit', False,
    '将弃牌堆中的所有风格加入你的手牌。',
    'Take all Styles from the discard pile into your hand.')
add('210310', 0, 'Start', '', False,
    '<i-sb>+X 威力</i-sb>，X 是本场对决中你使用爪击的次数。',
    '+X Power; X = the number of times you have used Claw this duel.')

# ---------------- 2104 Watcher ----------------
add('210401b', 0, 'Setup', '', False,
    '你拥有 <i-sb>1 奇迹</i-sb>，消耗其余。将<i-sb>无极姿态</i-sb>的<i-sb>平静</i-sb>面朝上。',
    'You have 1 Miracle; consume the rest. Nirvana Stance begins Calm side up.')
add('210401b', 1, 'Reveal', 'you left Calm', False,
    '获得 1 能量。', 'Gain 1 Energy.')
add('210401b', 2, 'End', 'you are in Calm', False,
    '回收 <i-sb>1 奇迹</i-sb>（至多 3）。', 'Regain 1 Miracle (max 3).')
add('210401b', 3, 'Ante', '', False,
    '支付 <i-sb>3 奇迹</i-sb> 来变为<i-sb>神格</i-sb>。',
    'Spend 3 Miracles: become Divinity.')
add('210404', 0, 'Reveal', '', False,
    '变为<i-sb>神格</i-sb>（不支付奇迹）。',
    'Become Divinity (without spending Miracles).')
add('210404b', 0, 'Hit', '', False,
    '下回合，对手不能后退。',
    'Next beat, the Opponent cannot Retreat.')
add('210405', 0, 'Reveal', '', False,
    '变为<i-sb>愤怒</i-sb>。', 'Become Wrath.')
add('210405', 1, 'Before', '', False, '前进 1-3。', 'Advance 1-3.')
add('210406', 0, 'Reveal', '', False,
    '变为<i-sb>平静</i-sb>。', 'Become Calm.')
add('210406', 1, 'Start', '', False, '后退 1-2。', 'Retreat 1-2.')
add('210406', 2, 'Ongoing', '', False, '<b>护甲 1</b>', 'Armor 1')
add('210407', 0, 'Reveal', 'you are in Calm', False,
    '获得 1 能量。', 'Gain 1 Energy.')
add('210408', 0, 'Ongoing', 'you are in Wrath', False,
    '<i-sb>+1 威力</i-sb>。', '+1 Power.')
add('210408', 1, 'Hit', '', False, '前进 1-2。', 'Advance 1-2.')
add('210409', 0, 'Ongoing', '', False, '<b>护甲 1</b>', 'Armor 1')
add('210410', 0, 'End', '', False,
    '变为<i-sb>平静</i-sb>。', 'Become Calm.')
add('210411', 0, 'Ongoing', '', False, '（无效果）', '(No effect)')
add('210411b', 0, 'Ongoing', '', False,
    '<i-sb>+X 威力</i-sb>，X 是你在应用本效果前的威力；你受到的伤害翻倍。',
    '+X Power; X = your Power before applying this effect; damage you take is doubled.')
add('210412', 0, 'Ongoing', '', False,
    '<i-sb>+2X 威力</i-sb>，X 是你在应用本效果前的威力。',
    '+2X Power; X = your Power before applying this effect.')
add('210412', 1, 'End', '', False,
    '变为<i-sb>平静</i-sb>。', 'Become Calm.')
add('210412', 2, 'End', 'you did not Hit', False,
    '获得 1 能量。', 'Gain 1 Energy.')
add('210412b', 0, 'Ongoing', '', False, '（无效果）', '(No effect)')

NAME_FIX = {
    '210201b': ('Deadly Poison', '致命毒素'),
    '210401b': ('Nirvana Stance', '无极姿态'),
    '210411': ('Nirvana Stance: Calm', '无极姿态·平静'),
    '210411b': ('Nirvana Stance: Wrath', '无极姿态·愤怒'),
    '210412': ('Divinity', '神格'),
    '210412b': ('Blank', '空白'),
}
FIGHTER_FIX = {
    '2102': {'unique_ability': 'Deadly Poison', 'unique_ability_zh': '致命毒素',
             'special_mechanic': 'Deadly Poison', 'special_mechanic_zh': '致命毒素',
             'title_zh': '致命毒素'},
    '2104': {'unique_ability': 'Nirvana Stance', 'unique_ability_zh': '无极姿态',
             'special_mechanic': 'Nirvana Stance', 'special_mechanic_zh': '无极姿态'},
}


def reorder(d):
    order = ['id', 'name', 'name_zh', 'category', 'category_zh', 'series', 'series_zh',
             'series_full', 'series_full_zh', 'crest', 'stats', 'flavor', 'effects',
             'linked', 'source', 'unique_ability', 'unique_ability_zh', 'mechanic_summary',
             'special_mechanic', 'special_mechanic_zh', 'full_name', 'full_name_zh',
             'title', 'title_zh', 'fighting_styles', 'level', 'level_zh',
             'kind', 'shape', 'count', 'component_list']
    return {k: d[k] for k in order if k in d} | {k: v for k, v in d.items() if k not in order}


def dump(o):
    return json.dumps(o, ensure_ascii=False, indent=1) + '\n'


files = glob.glob(os.path.join(BASE, '*', '*.json'))
missing = []
for f in files:
    d = json.load(io.open(f, encoding='utf-8'))
    cid = d['id']
    if d['category'] == 'Fighter':
        fix = FIGHTER_FIX.get(cid[:4])
        if fix:
            d.update(fix)
    if cid in NAME_FIX:
        d['name'], d['name_zh'] = NAME_FIX[cid]
    keys = sorted([k for k in OV if k[0] == cid], key=lambda x: x[1])
    if len(keys) != len(d.get('effects', [])):
        print('  rebuild', cid, len(d.get('effects', [])), '->', len(keys))
    new_effects = []
    for key in keys:
        timing, cond, opt, zh, en = OV[key]
        row = {'timing': timing, 'condition': cond, 'effect': en,
               'text': prefix(timing, cond, opt) + zh}
        if opt:
            row['optional'] = True
        if timing in BG:
            row['background'] = BG[timing]
        new_effects.append(row)
    if keys:
        d['effects'] = new_effects
    open(f, 'w', encoding='utf-8', newline='\n').write(dump(reorder(d)))

print('files', len(files))
print('missing override', len(missing))
for m in missing:
    print('  MISSING', m)
