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
    print('records', len(recs))
    print('home', home_out, round(os.path.getsize(home_out) / 1048576, 2), 'MB')
    print('browse', browse_out, round(os.path.getsize(browse_out) / 1048576, 2), 'MB')
    print('db  ', db, round(os.path.getsize(db) / 1048576, 2), 'MB')


if __name__ == '__main__':
    main()
