# 生成 docs/index.html（斗士主页）+ docs/browse.html（单文件查询器）+ docs/battlecon.db（SQLite 索引）
# 用法: python _build_index.py
import json, os, glob, sqlite3, sys, re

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
CB_KEYS = ('id', 'category', 'category_zh', 'name', 'name_zh', 'crest', 'kind', 'stats',
           'level', 'level_zh')


def slim(j, keys):
    return {k: j[k] for k in keys if j.get(k) not in (None, '', [], {})}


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
            arr.append({
                'id': fid,
                'f': slim(f, FB_KEYS),
                'tb': slim(tb, TB_KEYS) if tb else {},
                'cards': cards,
            })
        out[tree] = arr
    return out





def main():
    recs = collect()
    os.makedirs(OUT, exist_ok=True)
    db = build_db(recs)
    data = json.dumps(recs, ensure_ascii=False, separators=(',', ':')).replace('</', '<\\/')
    tpl = open(TEMPLATE, encoding='utf-8').read()
    browse = tpl.replace('__DATA__', data)
    browse_out = os.path.join(OUT, 'browse.html')
    open(browse_out, 'w', encoding='utf-8', newline='\n').write(browse)
    home_tpl = open(HOME_TEMPLATE, encoding='utf-8').read()
    home = home_tpl.replace('__DATA__', data)
    home_out = os.path.join(OUT, 'index.html')
    open(home_out, 'w', encoding='utf-8', newline='\n').write(home)
    # 斗士卡牌总览（每斗士一页，数据按 fighter 分包，不含全库 k 字段）
    fpack = json.dumps(fighter_pack(recs), ensure_ascii=False, separators=(',', ':')).replace('</', '<\\/')
    ftpl = open(FIGHTER_TEMPLATE, encoding='utf-8').read()
    fighter_out = os.path.join(OUT, 'fighter.html')
    open(fighter_out, 'w', encoding='utf-8', newline='\n').write(ftpl.replace('__FDATA__', fpack))
    print('records', len(recs))
    print('home', home_out, round(os.path.getsize(home_out) / 1048576, 2), 'MB')
    print('fighter', fighter_out, round(os.path.getsize(fighter_out) / 1048576, 2), 'MB')
    print('browse', browse_out, round(os.path.getsize(browse_out) / 1048576, 2), 'MB')
    print('db  ', db, round(os.path.getsize(db) / 1048576, 2), 'MB')


if __name__ == '__main__':
    main()
