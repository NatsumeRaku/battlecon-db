"""zh 文本批量修复：A5 标签、A4 标点、A3/A6 英文层复位。

- A5：文本里 `<i>` 比 `</i>` 多一个且没有其它标签问题 → 末尾补 `</i>`
- A4：中文紧邻的半角 , ; : 改成全角
- A3/A6：zh 卡若存在 en 同名卡，且 effect 含中文 → 用 en 的 effect 按 eid 覆盖
"""
import glob
import io
import json
import os
import re

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..'))
REPO = os.path.join(ROOT, 'battlecon-diy-zh')
CJK = re.compile(r'[\u4e00-\u9fff]')
FIX_PUNCT = [('，', ','), ('；', ';'), ('：', ':')]


def load(p):
    return json.load(io.open(p, encoding='utf-8-sig'))


def save(p, d):
    raw = io.open(p, 'rb').read()
    enc = 'utf-8-sig' if raw.startswith(b'\xef\xbb\xbf') else 'utf-8'
    crlf = b'\r\n' in raw
    txt = json.dumps(d, ensure_ascii=False, indent=1)
    if crlf:
        txt = txt.replace('\n', '\r\n')
    io.open(p, 'wb').write(txt.encode(enc))


def fix_tags(s):
    for tag in ('i', 'b', 'i-sb', 'b-sb', 'g-b', 'r-b', 'bl-b', 'gy-b', 'o-b', 'p-b'):
        opens = s.count('<%s>' % tag)
        closes = s.count('</%s>' % tag)
        if opens == closes + 1 and s.rstrip().endswith('.') or opens == closes + 1:
            s = s + '</%s>' % tag
    return s


def fix_punct(s):
    for full, half in FIX_PUNCT:
        s = re.sub(r'(?<=[\u4e00-\u9fff])\s*%s\s*' % re.escape(half), full, s)
    return s


def main():
    en = {}
    for p in glob.glob(os.path.join(REPO, 'json-db', 'en', '**', '*.json'), recursive=True):
        try:
            j = load(p)
        except Exception:
            continue
        en[str(j.get('id'))] = j

    n_tag = n_punct = n_effect = 0
    for p in glob.glob(os.path.join(REPO, 'json-db', 'zh', '**', '*.json'), recursive=True):
        rel = os.path.relpath(p, os.path.join(REPO, 'json-db', 'zh')).replace('\\', '/')
        if rel.startswith('zh-diy/'):
            continue
        try:
            j = load(p)
        except Exception:
            continue
        e0 = en.get(str(j.get('id')))
        emap = {}
        if e0:
            for e in e0.get('effects') or []:
                if isinstance(e, dict):
                    emap[e.get('eid')] = e.get('effect')
        changed = False
        for e in j.get('effects') or []:
            if not isinstance(e, dict):
                continue
            t = e.get('text') or ''
            t2 = fix_tags(t)
            if t2 != t:
                e['text'] = t2
                n_tag += 1
                changed = True
            t = e.get('text') or ''
            t2 = fix_punct(t)
            if t2 != t:
                e['text'] = t2
                n_punct += 1
                changed = True
            eff = e.get('effect') or ''
            if CJK.search(eff) and emap.get(e.get('eid')):
                e['effect'] = emap[e.get('eid')]
                n_effect += 1
                changed = True
        if changed:
            save(p, j)
    print('A5 补闭合', n_tag, '| A4 标点', n_punct, '| A3/A6 effect 复位', n_effect)


if __name__ == '__main__':
    main()
