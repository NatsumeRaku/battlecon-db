"""按 convention/条件对照表.json 把 condition 的英文译成中文。

用法：
    python scripts/zh_condition_zh.py            # dry-run，列出未覆盖项
    python scripts/zh_condition_zh.py --apply    # 写盘

规则：表在 `battlecon-diy-zh/convention/条件对照表.json`；
scope.skipIds 前缀 / scope.skipTrees 里的卡不动；When/Whenever 不允许清空。
"""
import glob
import io
import json
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(HERE)
TABLE = os.path.join(REPO, 'convention', '条件对照表.json')
CJK = re.compile(r'[\u4e00-\u9fff]')


def load_table():
    with io.open(TABLE, encoding='utf-8-sig') as f:
        return json.load(f)


def build(table):
    phrases = table.get('phrases') or {}
    patterns = [(re.compile(p['regex']), p['template']) for p in table.get('patterns') or []]
    return phrases, patterns


def translate(c, phrases, patterns):
    c = c.strip()
    if c in phrases:
        return phrases[c]
    for rx, tpl in patterns:
        m = rx.match(c)
        if m:
            return tpl.format(*m.groups())
    return None


def main(apply=False):
    table = load_table()
    phrases, patterns = build(table)
    scope = table.get('scope') or {}
    skip_ids = tuple(scope.get('skipIds') or ())
    skip_trees = set(scope.get('skipTrees') or ())

    fixed, left = [], []
    for p in glob.glob(os.path.join(REPO, 'json-db', 'zh', '**', '*.json'), recursive=True):
        rel = os.path.relpath(p, os.path.join(REPO, 'json-db', 'zh')).replace('\\', '/')
        if rel.split('/')[0] in skip_trees:
            continue
        try:
            d = json.load(io.open(p, encoding='utf-8-sig'))
        except Exception:
            continue
        cid = str(d.get('id') or '')
        if cid.startswith(skip_ids):
            continue
        changed = False
        for e in d.get('effects') or []:
            if not isinstance(e, dict):
                continue
            c = (e.get('condition') or '').strip()
            if not c or CJK.search(c) or not re.search(r'[A-Za-z]', c):
                continue
            nv = translate(c, phrases, patterns)
            if nv is None:
                left.append((cid, c))
                continue
            e['condition'] = nv
            fixed.append((cid, c, nv))
            changed = True
        if changed and apply:
            raw = io.open(p, 'rb').read()
            enc = 'utf-8-sig' if raw.startswith(b'\xef\xbb\xbf') else 'utf-8'
            crlf = b'\r\n' in raw
            txt = json.dumps(d, ensure_ascii=False, indent=1)
            if crlf:
                txt = txt.replace('\n', '\r\n')
            io.open(p, 'wb').write(txt.encode(enc))

    out = os.path.join(os.path.dirname(REPO), '_plans', 'condition-untranslated.csv')
    with io.open(out, 'w', encoding='utf-8-sig', newline='') as f:
        f.write('id,condition\n')
        for cid, c in left:
            f.write('"%s","%s"\n' % (cid, c.replace('"', '""')))
    print('可改 %d | 未覆盖 %d -> %s' % (len(fixed), len(left), out))
    if not apply:
        print('dry-run（加 --apply 写盘）')


if __name__ == '__main__':
    main('--apply' in sys.argv)
