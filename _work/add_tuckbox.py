import os, re, json, glob, collections

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
EN = os.path.join(ROOT, 'json-db', 'en')
ZH = os.path.join(ROOT, 'json-db', 'zh')
TB = os.path.join(os.path.dirname(ROOT), '_wb_tuckbox', 'tuckbox_text.json')
SRC = '官方实卡(TTS图包)'

def norm(s):
    return re.sub(r'[^a-z0-9]', '', str(s or '').lower())

MARKERS = ['_unique_ability', '_finisher_a_', '_finisher_b_', '_finisher_',
           '_style1_', '_style2_', '_style3_', '_style4_', '_style5_',
           '_unique_base_', '_statuseffect_', '_noncard_component_',
           '_base_', '_graft_', '_weapon_']

def card_slug(d):
    c = collections.Counter()
    for x in os.listdir(d):
        if not x.endswith('.json') or x.endswith('_tuckbox.json'):
            continue
        if re.fullmatch(r'\d{4}_.*_fighter\.json', x):
            continue
        m = re.match(r'^\d{6}b?_(.+)\.json$', x)
        if not m:
            continue
        rest = m.group(1)
        for mk in MARKERS:
            i = rest.find(mk)
            if i > 0:
                c[rest[:i]] += 1
                break
    assert c, d
    return c.most_common(1)[0][0]

def load(p):
    with open(p, encoding='utf-8') as f:
        return json.load(f)

def dump(p, d):
    with open(p, 'w', encoding='utf-8', newline='\n') as f:
        f.write(json.dumps(d, ensure_ascii=False, indent=1) + '\n')

# 1. index fighters
en_fighters = {}
dup = []
for p in glob.glob(os.path.join(EN, '**', '*_fighter.json'), recursive=True):
    d = load(p)
    fid = str(d.get('id') or '')
    if len(fid) != 4:
        continue
    for key in (d.get('full_name'), d.get('name')):
        k = norm(key)
        if not k:
            continue
        if k in en_fighters and en_fighters[k]['id'] != fid:
            dup.append((k, en_fighters[k]['id'], fid))
        en_fighters.setdefault(k, {'id': fid, 'path': p, 'j': d})

zh_by_id = {}
for p in glob.glob(os.path.join(ZH, '**', '*_fighter.json'), recursive=True):
    d = load(p)
    fid = str(d.get('id') or '')
    if len(fid) == 4:
        zh_by_id.setdefault(fid, {'path': p, 'j': d})

# 2. existing tuckbox ids
existing = set()
for tree in (EN, ZH):
    for p in glob.glob(os.path.join(tree, '**', '*_tuckbox.json'), recursive=True):
        existing.add(str(load(p).get('id') or ''))

# 3. match OCR -> fighter
tb = load(TB)
matched, unmatched = [], []
for rec in tb:
    k = norm(rec.get('full_name'))
    hit = en_fighters.get(k)
    if not hit:
        unmatched.append(rec.get('full_name'))
        continue
    fid = hit['id']
    if fid not in zh_by_id:
        unmatched.append(rec.get('full_name') + ' (zh fighter missing)')
        continue
    matched.append((rec, hit, zh_by_id[fid]))

# 4. write
made = []
for rec, hit, zhit in matched:
    ej, zj = hit['j'], zhit['j']
    fid = str(ej['id'])
    tid = fid + '00'
    if tid in existing:
        raise SystemExit('duplicate tuckbox id: ' + tid)
    existing.add(tid)

    en_name = ej.get('full_name') or ej.get('name') or ''
    series, series_full = ej.get('series'), ej.get('series_full')
    assert series and series_full, fid
    assert zj.get('series') == series and zj.get('series_full') == series_full, fid

    body = rec.get('body') or []
    assert isinstance(body, list), rec.get('full_name')
    quote = rec.get('quote') or ''

    en_obj = {
        'id': tid,
        'name': en_name,
        'category': 'Tuckbox',
        'fighter': en_name,
        'series': series,
        'series_full': series_full,
        'title': rec.get('title') or '',
        'archetype': rec.get('class') or '',
        'level': rec.get('difficulty') or '',
        'age': '',
        'gender': '',
        'race': '',
        'intro': body,
        'quote_on_box': quote,
        'kit_content': [],
        'source': SRC,
    }
    zh_obj = {
        'id': tid,
        'name': en_name,
        'name_zh': '',
        'category': 'Tuckbox',
        'fighter': en_name,
        'series': series,
        'series_zh': zj.get('series_zh', ''),
        'series_full': series_full,
        'series_full_zh': zj.get('series_full_zh', ''),
        'title': rec.get('title') or '',
        'title_zh': '',
        'archetype': rec.get('class') or '',
        'level': rec.get('difficulty') or '',
        'age': '',
        'gender': '',
        'race': '',
        'intro': body,
        'intro_zh': [],
        'quote_on_box': quote,
        'quote_on_box_zh': '',
        'kit_content': [],
        'source': SRC,
    }

    slug = card_slug(os.path.dirname(hit['path']))
    name = tid + '_' + slug + '_tuckbox.json'
    en_path = os.path.join(os.path.dirname(hit['path']), name)
    zh_path = os.path.join(os.path.dirname(zhit['path']), name)

    dump(en_path, en_obj)
    dump(zh_path, zh_obj)
    made.append((tid, en_name, en_path, zh_path))

out = os.path.join(ROOT, '_work', 'tuckbox_unmatched.json')
dump(out, unmatched)
print('matched', len(matched), 'written', len(made), 'unmatched', len(unmatched))
print('duplicate name keys', len(dup))
for u in unmatched:
    print('UNMATCHED', u)
