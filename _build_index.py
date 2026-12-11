# 生成 docs/index.html（斗士主页）+ docs/browse.html（单文件查询器）+ docs/battlecon.db（SQLite 索引）
# 用法: python _build_index.py
import json, os, glob, sqlite3, sys, re, subprocess, hashlib

ROOT = os.path.dirname(os.path.abspath(__file__))
DB = os.path.join(ROOT, 'json-db')
OUT = os.path.join(ROOT, 'docs')
TREES = ('en', 'zh', 'zh-diy')


def eff_texts(j):
    e = j.get('effects')
    out = []
    def take(v):
        if isinstance(v, str):
            if v.strip():
                out.append(v)
        elif isinstance(v, list):
            for x in v:
                take(x)
        elif isinstance(v, dict):
            for k in ('text', 'effect'):
                if isinstance(v.get(k), str) and v[k].strip():
                    out.append(v[k])
    take(e)
    return out


def collect():
    recs = []
    for tree in TREES:
        for f in sorted(glob.glob(os.path.join(DB, tree, '**', '*.json'), recursive=True)):
            try:
                j = json.load(open(f, encoding='utf-8'))
            except Exception as e:
                print('SKIP', f, e, file=sys.stderr)
                continue
            rel = os.path.relpath(f, DB).replace('\\', '/')
            blob = ' '.join(str(x) for x in [
                j.get('id', ''), j.get('name', ''), j.get('name_zh', ''),
                j.get('title', ''), j.get('title_zh', ''), j.get('full_name', ''),
                j.get('full_name_zh', ''), j.get('flavor', '') if isinstance(j.get('flavor'), str) else '',
                j.get('mechanic_summary', ''), j.get('special_mechanic', ''),
                ' '.join(eff_texts(j)),
            ] if x)
            recs.append({
                't': tree, 'p': rel, 'j': j,
                'k': blob.lower(),
            })
    return recs


def build_db(recs):
    os.makedirs(OUT, exist_ok=True)
    path = os.path.join(OUT, 'battlecon.db')
    if os.path.exists(path):
        os.remove(path)
    con = sqlite3.connect(path)
    c = con.cursor()
    c.execute('''CREATE TABLE cards(
        rowid INTEGER PRIMARY KEY, tree TEXT, path TEXT, id TEXT, name TEXT, name_zh TEXT,
        category TEXT, category_zh TEXT, series TEXT, series_zh TEXT, series_full TEXT,
        series_full_zh TEXT, level TEXT, level_zh TEXT, stats TEXT, effects TEXT, body TEXT,
        flavor TEXT, source TEXT, full_name TEXT, title TEXT, json TEXT)''')
    for i, r in enumerate(recs, 1):
        j = r['j']
        c.execute('INSERT INTO cards VALUES(?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)', (
            i, r['t'], r['p'], j.get('id', ''), j.get('name', ''), j.get('name_zh', ''),
            j.get('category', ''), j.get('category_zh', ''), j.get('series', ''),
            j.get('series_zh', ''), j.get('series_full', ''), j.get('series_full_zh', ''),
            j.get('level', ''), j.get('level_zh', ''),
            json.dumps(j.get('stats'), ensure_ascii=False),
            '\n'.join(eff_texts(j)),
            ('\n'.join(eff_texts(j)) + ' ' + (j.get('flavor', '') if isinstance(j.get('flavor'), str) else '')).strip(),
            j.get('flavor', '') if isinstance(j.get('flavor'), str) else '',
            j.get('source', ''), j.get('full_name', ''), j.get('title', ''),
            json.dumps(j, ensure_ascii=False)))
    c.execute('CREATE VIRTUAL TABLE cards_fts USING fts5(name, name_zh, id, body, content=\'cards\', content_rowid=\'rowid\')')
    c.execute('''INSERT INTO cards_fts(rowid, name, name_zh, id, body)
                SELECT rowid, name, name_zh, id, COALESCE(effects,'') || ' ' || COALESCE(flavor,'') FROM cards''')
    con.commit()
    con.close()
    return path


TEMPLATE = os.path.join(OUT, '_index_template.html')
HOME_TEMPLATE = os.path.join(OUT, '_home_template.html')
FIGHTER_TEMPLATE = os.path.join(OUT, '_fighter_template.html')

TB_KEYS = ('id', 'name', 'name_zh', 'title', 'title_zh', 'archetype', 'level', 'level_zh',
           'age', 'gender', 'race', 'intro', 'intro_zh', 'quote_on_box', 'quote_on_box_zh',
           'kit_content', 'series', 'series_zh', 'series_full', 'series_full_zh')
FB_KEYS = ('id', 'name', 'name_zh', 'full_name', 'full_name_zh', 'title', 'title_zh',
           'series', 'series_zh', 'series_full', 'series_full_zh', 'level', 'level_zh',
           'fighting_styles', 'special_mechanic', 'special_mechanic_zh',
           'unique_ability', 'unique_ability_zh')
CB_KEYS = ('id', 'category', 'category_zh', 'name', 'name_zh', 'crest', 'kind', 'shape', 'stats',
           'level', 'level_zh', 'effects', 'flavor', 'flavor_zh')


def slim(j, keys):
    return {k: j[k] for k in keys if j.get(k) not in (None, '', [], {})}


def build_sha():
    """当前提交短 hash；不在 git 环境时返回空串。"""
    try:
        out = subprocess.run(['git', '-C', ROOT, 'rev-parse', '--short', 'HEAD'],
                             capture_output=True, text=True, timeout=15)
        return out.stdout.strip() if out.returncode == 0 else ''
    except Exception:
        return ''


def load_suggestions():
    """读 docs/suggestions.json 并建 target 索引，供页面徽标按 id+field 查。

    状态派生：deployedIn 非空 → deployed；status=accepted 且未部署 → accepted（页面显示「已采纳·待上线」）。
    """
    path = os.path.join(OUT, 'suggestions.json')
    try:
        # utf-8-sig：PowerShell 的 Set-Content -Encoding utf8 会写 BOM，普通 utf-8 读取会直接失败
        doc = json.load(open(path, encoding='utf-8-sig'))
    except FileNotFoundError:
        doc = {'version': 1, 'suggestions': []}
    except Exception as e:
        print('SUGGESTIONS SKIP', e, file=sys.stderr)
        doc = {'version': 1, 'suggestions': []}
    items = []
    by_target = {}
    by_card = {}
    for it in (doc.get('suggestions') or []):
        if not isinstance(it, dict):
            continue
        it = dict(it)
        if it.get('deployedIn'):
            it['derivedStatus'] = 'deployed'
        elif it.get('status') == 'accepted':
            it['derivedStatus'] = 'accepted'
        else:
            it['derivedStatus'] = it.get('status') or 'open'
        items.append(it)
        tgt = it.get('target') or {}
        tree = tgt.get('tree') or 'zh'
        card = str(tgt.get('card') or '')
        field = str(tgt.get('field') or '')
        if card:
            by_card.setdefault(tree + ':' + card, []).append(it.get('sid'))
            if field:
                by_target.setdefault(tree + ':' + card + ':' + field, []).append(it.get('sid'))
    return {
        'version': 1,
        'updatedAt': doc.get('updatedAt') or '',
        'buildSha': build_sha(),
        'builtAt': __import__('datetime').datetime.now().astimezone().isoformat(timespec='seconds'),
        'items': items,
        'byTarget': by_target,
        'byCard': by_card,
    }


def js_literal(value):
    """把 Python 值序列化成可安全嵌入 <script> 的 JS 字面量。

    除了闭合标签，还必须转义 U+2028/U+2029——它们在 JS 字符串里是行终止符，
    ensure_ascii=False 会原样输出，导致整段脚本语法错误、徽标静默失效。
    """
    text = json.dumps(value, ensure_ascii=False, separators=(',', ':'))
    return (text.replace('</', '<\\/')
                .replace('\u2028', '\\u2028')
                .replace('\u2029', '\\u2029'))


def inject_suggestions(html, sug):
    """把台账与构建信息作为 window 全局注入页面末尾（不改模板，静态离线可用）。"""
    script = ('<script>window.__SUG__=' + js_literal(sug)
              + ';window.__BUILD_SHA__=' + js_literal(sug['buildSha'])
              + ';window.__BUILD_TIME__=' + js_literal(sug['builtAt']) + ';</script>')
    idx = html.rfind('</body>')
    if idx < 0:
        return html + script
    return html[:idx] + script + html[idx:]


def load_l10n():
    """读 convention/显示对照表.json：类别/难度/类型 的英文枚举 → 中文显示映射。

    存储层永远是英文枚举，本表只服务 zh 页面显示；缺文件时返回空表，
    前端自动回落到英文原值，不影响构建。
    """
    path = os.path.join(ROOT, 'convention', '显示对照表.json')
    try:
        doc = json.load(open(path, encoding='utf-8-sig'))
    except FileNotFoundError:
        return {}
    except Exception as e:
        print('!! l10n 读取失败:', e)
        return {}
    return {k: doc.get(k, {}) for k in ('category', 'level', 'archetype') if doc.get(k)}


def inject_l10n(html, l10n):
    """把显示对照表注入页面 <head> 里。

    必须早于页面主脚本执行：模板在顶层就 const L10N=window.__L10N__，
    放到 </body> 前会读到 undefined，映射整页失效。
    """
    if not l10n:
        return html
    script = '<script>window.__L10N__=' + js_literal(l10n) + ';</script>'
    marker = '<head>'
    idx = html.find(marker)
    if idx < 0:
        return script + html
    pos = idx + len(marker)
    return html[:pos] + script + html[pos:]


def load_figs():
    """扫描 docs/assets/figures/<4位id>.webp，返回可用立绘的 id 列表。"""
    path = os.path.join(OUT, 'assets', 'figures')
    try:
        names = os.listdir(path)
    except FileNotFoundError:
        return []
    return sorted(f[:-5] for f in names if f.lower().endswith('.webp'))


def inject_figs(html, figs):
    """把可用立绘 id 注入 <head>：前端据此决定斗士卡是否画立绘卡面。"""
    if not figs:
        return html
    script = '<script>window.__FIGS__=' + js_literal(figs) + ';</script>'
    marker = '<head>'
    idx = html.find(marker)
    if idx < 0:
        return script + html
    pos = idx + len(marker)
    return html[:pos] + script + html[pos:]


def load_bco_assets():
    """扫描 docs/assets/bco/ 下的 BCO 卡图，返回 {id: 文件名}。"""
    folder = os.path.join(OUT, 'assets', 'bco')
    out = {}
    try:
        names = sorted(os.listdir(folder))
    except FileNotFoundError:
        return out
    for name in names:
        stem, ext = os.path.splitext(name)
        if ext.lower() in ('.webp', '.png', '.jpg', '.jpeg'):
            out[stem] = name
    return out


def inject_bco_assets(html, assets):
    """把 BCO 卡图索引注入 <head>；无图时前端走纯文本 BCO 卡面。"""
    if not assets:
        return html
    script = '<script>window.__BCO_IMG__=' + js_literal(assets) + ';</script>'
    marker = '<head>'
    idx = html.find(marker)
    if idx < 0:
        return script + html
    pos = idx + len(marker)
    return html[:pos] + script + html[pos:]


def inject_noncard(html):
    """注入非卡配件 id 列表（docs/assets/noncard/ids.json），前端据此走非卡配件模板。"""
    idsf = os.path.join(OUT, 'assets', 'noncard', 'ids.json')
    try:
        with open(idsf, encoding='utf-8') as f:
            ids = json.load(f)
    except Exception:
        return html
    if not ids:
        return html
    script = '<script>window.__NONCARD__=' + js_literal(ids) + ';</script>'
    marker = '<head>'
    idx = html.find(marker)
    if idx < 0:
        return script + html
    pos = idx + len(marker)
    return html[:pos] + script + html[pos:]


def load_verified():
    """读 convention/斗士核验状态.json：按语言树分列「逐字段核验过」的斗士 id。

    结构 {"zh": {...}, "en": {...}}：zh＝对照官方中文实卡，en＝对照 TTS 切片。
    兼容旧版 {"verified": {...}}（视为 zh）。缺文件返回空表。
    """
    path = os.path.join(ROOT, 'convention', '斗士核验状态.json')
    empty = {'zh': [], 'en': []}
    try:
        doc = json.load(open(path, encoding='utf-8-sig'))
    except FileNotFoundError:
        return empty
    except Exception as e:
        print('!! 核验状态读取失败:', e)
        return empty
    out = {'zh': sorted((doc.get('zh') or {}).keys()),
           'en': sorted((doc.get('en') or {}).keys())}
    if not out['zh'] and not out['en'] and doc.get('verified'):
        out['zh'] = sorted(doc['verified'].keys())
    return out


def inject_artpos(html):
    """把立绘→卡面的平移/放大参数注入页面（_plans/artpos.json，SIFT 拟合 TTS 卡图得到）"""
    p = os.path.join(OUT, 'assets', 'figures', 'artpos.json')
    if not os.path.exists(p):
        return html
    data = json.load(open(p, encoding='utf-8'))
    return html.replace('</head>', '<script>window.__ARTPOS__=' + json.dumps(data, ensure_ascii=False) + ';</script>\n</head>', 1)


def inject_verified(html, verified):
    """把分语言的已核验斗士表注入 <head>（页面在 tile 上标深绿）。"""
    if not verified or not (verified.get('zh') or verified.get('en')):
        return html
    script = '<script>window.__VERIFIED__=' + js_literal(verified) + ';</script>'
    marker = '<head>'
    idx = html.find(marker)
    if idx < 0:
        return script + html
    pos = idx + len(marker)
    return html[:pos] + script + html[pos:]


def load_ledger(recs):
    """读 convention/译名来源.json，校验 valueHash，产出页面用的来源索引。

    - hash 匹配 → 条目有效；
    - hash 不匹配 → stale（值改过但台账没跟），仍返回但标注，页面可显示「待复核」；
    - 库内无此 id/field → orphan，不进索引，只计数。
    """
    path = os.path.join(ROOT, 'convention', '译名来源.json')
    entries, by_key = [], {}
    stale = orphan = 0
    try:
        doc = json.load(open(path, encoding='utf-8-sig'))
    except FileNotFoundError:
        doc = {'entries': []}
    except Exception as e:
        print('NSRC SKIP', e, file=sys.stderr)
        doc = {'entries': []}

    zh_by_id = {str(r['j'].get('id')): r['j'] for r in recs if r['t'] == 'zh'}
    ents = doc.get('entries') or []
    # v3：entries 为 {key: {value,hash,source,...}}；兼容 v1 的数组形式
    pairs = ents.items() if isinstance(ents, dict) else [(None, x) for x in ents]
    for key, raw in pairs:
        if not isinstance(raw, dict):
            continue
        rid = str(raw.get('id') or '')
        field = str(raw.get('field') or '')
        if key and not rid:
            parts = str(key).split(':')
            if len(parts) >= 3:
                rid, field = parts[-2], parts[-1]
        j = zh_by_id.get(rid)
        current = j.get(field) if isinstance(j, dict) else None
        if not isinstance(current, str):
            orphan += 1
            continue
        want = str(raw.get('valueHash') or raw.get('hash') or '')
        got = hashlib.sha1(current.encode('utf-8')).hexdigest()
        item = {
            'key': key or raw.get('key') or ('zh:%s:%s' % (rid, field)),
            'id': rid,
            'field': field,
            'value': current,
            'source': raw.get('source') or '拟定',
            'status': raw.get('status') or '待核',
            'note': raw.get('note') or '',
            'updatedAt': raw.get('updatedAt') or '',
            'stale': bool(want) and want != got,
        }
        if item['stale']:
            stale += 1
        entries.append(item)
        by_key[item['key']] = item
    # 其他译法（站点展示用，不参与主值来源判定）
    alt_path = os.path.join(ROOT, 'convention', '译名别译.json')
    try:
        alt_doc = json.load(open(alt_path, encoding='utf-8-sig'))
        alts = alt_doc.get('entries') or {}
    except Exception:
        alts = {}
    for k, arr in alts.items():
        if k in by_key and isinstance(arr, list) and arr:
            by_key[k]['alt'] = arr
    return {
        'version': 1,
        'entries': entries,
        'byKey': by_key,
        'coverage': {'total': len(entries), 'stale': stale, 'orphan': orphan, 'alt': len(alts)},
        'alts': alts,
    }


def inject_ledger(html, nsrc):
    """把译名来源台账注入页面（与 __SUG__ 并列，前端按 byKey 查）。"""
    if not nsrc or not nsrc.get('byKey'):
        return html
    script = '<script>window.__NSRC__=' + js_literal(nsrc) + ';</script>'
    idx = html.rfind('</body>')
    if idx < 0:
        return html + script
    return html[:idx] + script + html[idx:]


def fighter_pack(recs):
    """每斗士一包：Fighter 摘要 + Tuckbox 全文 + component_list 内卡的精简条目（供 fighter.html 免全库加载）"""
    out = {}
    for tree in TREES:
        rows = [r for r in recs if r['t'] == tree]
        by_id = {str(r['j'].get('id')): r['j'] for r in rows}
        arr = []
        for r in sorted(rows, key=lambda x: str(x['j'].get('id'))):
            f = r['j']
            if f.get('category') != 'Fighter':
                continue
            fid = str(f.get('id') or '')
            tb = by_id.get(fid[:4] + '00') if len(fid) == 4 else None
            cards = []
            for cid in (f.get('component_list') or []):
                cj = by_id.get(str(cid))
                if cj and cj.get('category') != 'Tuckbox':
                    cards.append(slim(cj, CB_KEYS))
            # 公共变招（000401 Switch）：所有斗士的风格块末尾共用同一张卡，
            # 只有 Endrbyt(0212) 不使用 Force 机制；首领页没有风格块，也不挂。
            has_style = any(c.get('category') == 'Style' for c in cards)
            if fid != '0212' and has_style:
                sj = by_id.get('000401')
                if sj and not any(c.get('id') == '000401' for c in cards):
                    cards.append(slim(sj, CB_KEYS))
            arr.append({
                'id': fid,
                'f': slim(f, FB_KEYS),
                'tb': slim(tb, TB_KEYS) if tb else {},
                'cards': cards,
            })
        out[tree] = arr
    return out





BOSS_IDS = ('0210', '0216', '0235', '0236')
BOSS_TEMPLATE = os.path.join(OUT, '_boss_template.html')
BOSS_CATS = ('Setup', 'Platform', 'Foundation')


def _plain(s):
    s = re.sub(r'<br\s*/?>', ' ', str(s or ''))
    s = re.sub(r'<[^>]+>', '', s)
    return re.sub(r'\s+', ' ', s).strip()


def _boss_card(j):
    out = slim(j, ('id', 'name', 'name_zh', 'category', 'category_zh', 'stats', 'crest', 'kind', 'shape'))
    fx = []
    for e in (j.get('effects') or []):
        if not isinstance(e, dict):
            continue
        t = e.get('timing') or e.get('when') or ''
        x = _plain(e.get('effect') or '')
        if not x:
            x = _plain(e.get('text') or '')
        if x:
            fx.append({'t': str(t), 'c': str(e.get('condition') or ''), 'x': x})
    if fx:
        out['fx'] = fx
    return out


def boss_pack(recs):
    """Boss 页数据：Setup/Platform/Foundation 分包；zh 缺卡时回落 en 并打标。"""
    by_tree = {}
    for tree in TREES:
        by_tree[tree] = {str(r['j'].get('id')): r['j'] for r in recs if r['t'] == tree}
    packs = {}
    for tree in ('en', 'zh'):
        rows = by_tree.get(tree, {})
        arr = []
        for fid in BOSS_IDS:
            f = rows.get(fid)
            if not f:
                continue
            buckets = {'setup': [], 'platform': [], 'foundation': [], 'nc': []}
            for cid, cj in sorted(rows.items()):
                if not cid.startswith(fid) or cid == fid or len(cid) != 6:
                    continue
                cat = cj.get('category')
                if cat == 'Setup':
                    buckets['setup'].append(_boss_card(cj))
                elif cat == 'Platform':
                    buckets['platform'].append(_boss_card(cj))
                elif cat == 'Foundation':
                    buckets['foundation'].append(_boss_card(cj))
                elif cat == 'Noncard Component':
                    buckets['nc'].append(_boss_card(cj))
            arr.append({'id': fid, 'f': slim(f, FB_KEYS), **buckets, 'fb': 0})
        packs[tree] = arr
    # zh 树若整位 Boss 还没录入卡牌，就用 en 的内容并标 fb=1
    en_by = {p['id']: p for p in packs['en']}
    for p in packs['zh']:
        src = en_by.get(p['id'])
        if not src:
            continue
        if not (p['setup'] or p['platform'] or p['foundation']):
            for k in ('setup', 'platform', 'foundation', 'nc'):
                p[k] = src.get(k, [])
            p['fb'] = 1
    return packs


def main():
    recs = collect()
    os.makedirs(OUT, exist_ok=True)
    db = build_db(recs)
    sug = load_suggestions()
    nsrc = load_ledger(recs)
    l10n = load_l10n()
    verified = load_verified()
    data = json.dumps(recs, ensure_ascii=False, separators=(',', ':')).replace('</', '<\\/')
    tpl = open(TEMPLATE, encoding='utf-8').read()
    figs = load_figs()
    bco_assets = load_bco_assets()
    browse = inject_bco_assets(inject_noncard(inject_artpos(inject_figs(inject_verified(inject_l10n(inject_ledger(inject_suggestions(tpl.replace('__DATA__', data), sug), nsrc), l10n), verified), figs))), bco_assets)
    browse_out = os.path.join(OUT, 'browse.html')
    open(browse_out, 'w', encoding='utf-8', newline='\n').write(browse)
    home_tpl = open(HOME_TEMPLATE, encoding='utf-8').read()
    home = inject_bco_assets(inject_figs(inject_verified(inject_l10n(inject_ledger(inject_suggestions(home_tpl.replace('__DATA__', data), sug), nsrc), l10n), verified), figs), bco_assets)
    bpack = boss_pack(recs)
    bsum = {p['id']: {'s': len(p['setup']), 'p': len(p['platform']), 'f': len(p['foundation'])}
            for p in bpack['en']}
    _bs = '<script>window.__BOSSUM__=' + js_literal(bsum) + ';</script>'
    _i = home.rfind('</body>')          # 模板注释里也出现了 </body> 字样，只能替换最后一个
    if _i >= 0:
        home = home[:_i] + _bs + home[_i:]
    else:
        home += _bs
    home_out = os.path.join(OUT, 'index.html')
    open(home_out, 'w', encoding='utf-8', newline='\n').write(home)
    # 斗士卡牌总览（每斗士一页，数据按 fighter 分包，不含全库 k 字段）
    fpack = json.dumps(fighter_pack(recs), ensure_ascii=False, separators=(',', ':')).replace('</', '<\\/')
    ftpl = open(FIGHTER_TEMPLATE, encoding='utf-8').read()
    fighter_out = os.path.join(OUT, 'fighter.html')
    open(fighter_out, 'w', encoding='utf-8', newline='\n').write(
        inject_bco_assets(inject_figs(inject_verified(inject_l10n(inject_ledger(inject_suggestions(ftpl.replace('__FDATA__', fpack), sug), nsrc), l10n), verified), figs), bco_assets))
    # Boss 小总览详情页（Setup / Platform / Foundation）
    bdata = json.dumps(bpack, ensure_ascii=False, separators=(',', ':')).replace('</', '<\\/')
    if os.path.exists(BOSS_TEMPLATE):
        btpl = open(BOSS_TEMPLATE, encoding='utf-8').read()
        boss_out = os.path.join(OUT, 'boss.html')
        open(boss_out, 'w', encoding='utf-8', newline='\n').write(
            inject_verified(inject_l10n(inject_ledger(inject_suggestions(btpl.replace('__BDATA__', bdata), sug), nsrc), l10n), verified))
        print('boss', boss_out, round(os.path.getsize(boss_out) / 1048576, 2), 'MB')
    print('records', len(recs))
    print('suggestions', len(sug['items']), 'build', sug['buildSha'] or '(no git)')
    print('nsrc', nsrc['coverage'])
    print('home', home_out, round(os.path.getsize(home_out) / 1048576, 2), 'MB')
    print('fighter', fighter_out, round(os.path.getsize(fighter_out) / 1048576, 2), 'MB')
    print('browse', browse_out, round(os.path.getsize(browse_out) / 1048576, 2), 'MB')
    print('db  ', db, round(os.path.getsize(db) / 1048576, 2), 'MB')


if __name__ == '__main__':
    main()
