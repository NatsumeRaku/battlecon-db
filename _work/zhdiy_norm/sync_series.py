# -*- coding: utf-8 -*-
"""zh-diy 同步 zh 新增键：series / series_zh / series_full / series_full_zh
+ Fighter 的 category_zh / level_zh；并把 崩坠(Downfall) 旧结构转成 25std/2501 Hermit。
"""
import json, os, glob, shutil

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
DB = os.path.join(ROOT, 'json-db', 'zh-diy')

SERIES = {
    '21sts':  ('STS',  '杀戮尖塔',  'Slay the Spire',            '杀戮尖塔'),
    '22sts2': ('STS2', '杀戮尖塔2', 'Slay the Spire 2',          '杀戮尖塔2'),
    '23sf6':  ('SF6',  '街霸6',     'Street Fighter 6',          '街头霸王6'),
    '24wuwa': ('WUWA', '鸣潮',      'Wuthering Waves',           '鸣潮'),
    '25std':  ('STD',  '崩坠',      'Slay the Spire: Downfall',  '杀戮尖塔：崩坠'),
}
LEVEL_ZH = {'Novice': '初级', 'Intermediate': '中级', 'Advanced': '高级', '': ''}


def dump(o):
    return json.dumps(o, ensure_ascii=False, indent=1) + '\n'


def insert_after(d, after, pairs):
    """在键 after 之后按顺序插入 pairs"""
    out = {}
    for k, v in d.items():
        out[k] = v
        if k == after:
            for nk, nv in pairs:
                if nk not in d:
                    out[nk] = nv
    # after 不存在则补在最前
    if after not in d:
        tmp = {}
        for nk, nv in pairs:
            tmp[nk] = nv
        tmp.update(out)
        out = tmp
    return out


def patch_file(p, series_key):
    d = json.load(open(p, encoding='utf-8'))
    if 'series' in d:
        return False
    s = SERIES[series_key]
    sp = [('series', s[0]), ('series_zh', s[1]), ('series_full', s[2]), ('series_full_zh', s[3])]
    if d.get('category') == 'Fighter':
        d = insert_after(d, 'category', [('category_zh', '角色')] + sp)
        if 'level' in d and 'level_zh' not in d:
            d = insert_after(d, 'level', [('level_zh', LEVEL_ZH.get(d['level'], ''))])
    else:
        d = insert_after(d, 'category', sp)
    open(p, 'w', encoding='utf-8', newline='\n').write(dump(d))
    return True


# ---------- A. 已有规范化文件补 series 四键 ----------
n = 0
for series_key in ['21sts', '22sts2', '23sf6', '24wuwa']:
    for p in glob.glob(os.path.join(DB, series_key, '**', '*.json'), recursive=True):
        if patch_file(p, series_key):
            n += 1
print('patched existing files:', n)

# ---------- B. 崩坠(Downfall) → 25std/2501 ----------
DOWN = os.path.join(DB, '崩坠(Downfall)', '隐士')
OUT = os.path.join(DB, '25std', '2501 Hermit')
os.makedirs(OUT, exist_ok=True)

S = SERIES['25std']
HDR = [('series', S[0]), ('series_zh', S[1]), ('series_full', S[2]), ('series_full_zh', S[3])]


def base(cid, en, zh, cat, extra_after_category=None):
    d = {'id': cid, 'name': en, 'name_zh': zh, 'category': cat}
    d.update(dict(HDR))
    return d


PUNC = {'：': '：', ';': '；', ',': '，', ':': '：'}


def fix(t):
    return ''.join(PUNC.get(c, c) for c in t)


FILES = []

# --- Fighter ---
f = {'id': '2501', 'name': 'Hermit', 'name_zh': '隐士', 'category': 'Fighter', 'category_zh': '角色'}
f.update(dict(HDR))
f.update({
    'source': 'DIY',
    'unique_ability': 'Cylinder',
    'unique_ability_zh': '弹巢',
    'mechanic_summary': ("The Hermit has a 6-slot Cylinder (slots 1-6, placed openly) and up to 2 live bullets. "
                         "The bullet marker starts in slot 1 (public) and advances 1 slot at End, looping 6 to 1. "
                         "When his attack resolves, if the marker's slot holds a bullet, +3 Power and remove that bullet (fired); "
                         "an empty slot gives no modifier. Load: a card effect places 1 bullet into a slot of your choice "
                         "(max 2 in the Cylinder; cannot load when full)."),
    'special_mechanic': 'Cylinder',
    'special_mechanic_zh': '弹巢',
    'full_name': 'The Hermit',
    'full_name_zh': '隐士',
    'title': 'Undying Gunslinger',
    'title_zh': '不死枪手',
    'fighting_styles': 'Slugger',
    'level': 'Intermediate',
    'level_zh': '中级',
    'component_list': ['250101b', '250104', '250104b', '250105', '250106', '250107', '250108', '250109', '250110'],
})
FILES.append(('2501_hermit_fighter.json', f))

# --- UA 弹巢 ---
u = base('250101b', 'Cylinder', '弹巢', 'Unique Ability')
u['effects'] = [
    {'timing': '', 'condition': '',
     'effect': 'You have a Cylinder (6 slots, 1-6, placed openly) and up to 2 live bullets. The bullet marker starts in slot 1 (public).',
     'text': '你有弹巢轮盘<i>（6 格，1~6 号格，公开放置）</i>与至多 2 枚实体弹。弹头标记开局位于 1 号格<i>（公开）</i>。'},
    {'timing': 'End', 'condition': '',
     'effect': 'Advance the bullet marker 1 slot (6 loops to 1).',
     'text': '弹头前进 1 格<i>（6 到 1 循环）</i>。'},
    {'timing': '', 'condition': '',
     'effect': 'When your attack resolves: if the marker\'s slot has a bullet, +3 Power and remove that bullet (fired); an empty slot gives no modifier.',
     'text': '你的攻击结算时：若弹头所在格有弹：<i-sb>+3 威力</i-sb>，移除该弹<i>（射出）</i>；空弹格：无修正。'},
    {'timing': '', 'condition': '',
     'effect': 'Load: a card effect may place 1 bullet into a slot of your choice (max 2 in the Cylinder; cannot load when full).',
     'text': '装弹：卡面效果可放置 1 弹至你选择的空格<i>（至多 2 枚在巢；巢满则不能装）</i>。'},
]
u['source'] = 'DIY'
FILES.append(('250101b_hermit_unique_ability.json', u))

# --- Finisher α 连发 / β 绝响 ---
fa = base('250104', 'Burst', '连发', 'Finisher')
fa['crest'] = '<star8-alpha>'
fa['stats'] = {'range': '1~3', 'power': 5, 'priority': 5, 'guard': 1}
fa['effects'] = [{'timing': 'Reveal', 'condition': '', 'effect': 'For each bullet: +2 Power; fire all bullets.',
                  'text': '每有 1 弹：<i-sb>+2 威力</i-sb>；射出全部弹。'}]
fa['linked'] = {'side': 'face', 'id': '250104b'}
fa['source'] = 'DIY'
FILES.append(('250104_hermit_finisher_a_burst.json', fa))

fb = base('250104b', 'Requiem', '绝响', 'Finisher')
fb['crest'] = '<star8-beta>'
fb['stats'] = {'range': '1~2', 'power': 'X', 'priority': '6<initiative>', 'guard': 0}
fb['effects'] = [{'timing': 'Start', 'condition': '',
                  'effect': 'Power +X. X = bullets in the Cylinder x3 (max 6); fire all bullets and reset the marker to slot 1.',
                  'text': '威力+X。X=巢内弹数×3<i>（至多 6）</i>；射出全部弹，弹头归零至 1 号格。'}]
fb['linked'] = {'side': 'back', 'id': '250104'}
fb['source'] = 'DIY'
FILES.append(('250104b_hermit_finisher_b_requiem.json', fb))

# --- Styles: red / blue / green / orange / yellow ---
STYLES = [
    ('250105', 'Quickdraw', '快枪', '<red-diamond>', {'range': '+0', 'power': '+1', 'priority': '+1', 'guard': '+0'}, []),
    ('250106', 'Headshot', '爆头', '<blue-circle>', {'range': '+0', 'power': '+2', 'priority': '-2', 'guard': '+0'},
     [{'timing': '', 'condition': "the marker's slot has a bullet", 'effect': 'If the marker\'s slot has a bullet: +2 Power.',
       'text': '若弹头格有弹：<i-sb>+2 威力</i-sb>。'}]),
    ('250107', 'Curse', '诅咒', '<green-tri-down>', {'range': '+0', 'power': '+0', 'priority': '-1', 'guard': '+0'},
     [{'timing': 'End', 'condition': '', 'effect': 'Take Chip 1; Load 1 (buying ammo from the dark side).',
       'text': '受到<b>削命 1</b>，装弹 1<i>（向黑暗面买弹药）</i>。'}]),
    ('250108', 'Snipe', '狙杀', '<orange-pentagon>', {'range': '+0~1', 'power': '+3', 'priority': '-3', 'guard': '+0'}, []),
    ('250109', 'Slide', '滑步', '<yellow-hexagon>', {'range': '+0~2', 'power': '+0', 'priority': '+1', 'guard': '+0'},
     [{'timing': 'Before', 'condition': '', 'effect': 'Advance 1-2.', 'text': '前进 1-2。'}]),
]
for cid, en, zh, crest, st, eff in STYLES:
    d = base(cid, en, zh, 'Style')
    d['crest'] = crest
    d['stats'] = st
    d['effects'] = eff
    d['source'] = 'DIY'
    FILES.append((f'{cid}_hermit_style_{cid[-1]}_{en.lower()}.json', d))

# --- Unique Base 死眼 ---
ub = base('250110', 'Deadeye', '死眼', 'Unique Base')
ub['crest'] = '<gray-moon>'
ub['stats'] = {'range': '1~3', 'power': 4, 'priority': 4, 'guard': 2}
ub['effects'] = [{'timing': 'Reveal', 'condition': '',
                  'effect': 'Spin the Cylinder: move the bullet marker to a slot of your choice (steady aim).',
                  'text': '旋转弹巢：将弹头移至你选择的格<i>（稳枪瞄准）</i>。'}]
ub['source'] = 'DIY'
FILES.append(('250110_hermit_unique_base_deadeye.json', ub))

for fn, obj in FILES:
    open(os.path.join(OUT, fn), 'w', encoding='utf-8', newline='\n').write(dump(obj))
print('written 25std files:', len(FILES))

shutil.rmtree(os.path.join(DB, '崩坠(Downfall)'))
print('removed old Downfall dir')
