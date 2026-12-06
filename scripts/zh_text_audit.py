"""中文树文本层审计（非目视）：找「condition 未汉化 / 英文残留 / 标点混用 / 标签失衡 / 未译」等。

用法：
  python _plans/scripts/zh_text_audit.py            # 报告，写 _plans/zh-text-audit.csv
  python _plans/scripts/zh_text_audit.py --strict   # 有 A1/A2/A3/A5 即返回 1
"""
import csv
import glob
import io
import json
import os
import re
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
REPO = os.path.join(ROOT, 'battlecon-diy-zh')
OUT = os.path.join(ROOT, '_plans', 'zh-text-audit.csv')
TABLE = os.path.join(REPO, 'convention', '条件对照表.json')


def load_scope():
    try:
        with io.open(TABLE, encoding='utf-8-sig') as f:
            return json.load(f).get('scope') or {}
    except Exception:
        return {}

TAG = re.compile(r'</?([a-z][a-z0-9-]*)(?:\s[^>]*)?>')
CJK = re.compile(r'[\u4e00-\u9fff]')
LATIN_WORD = re.compile(r'[A-Za-z][A-Za-z\'-]{1,}')
# 允许出现在中文文本里的英文片段（规则符号、卡名缩写、单位）
ALLOW = {'X', 'N/A', 'OK'}
ASCII_PUNCT_NEAR_CJK = re.compile(r'[\u4e00-\u9fff][,;:!?]|[,;:!?][\u4e00-\u9fff]')
TAGS_OK = {
    'i', 'b', 'i-sb', 'b-sb', 'p-b', 'g-b', 'r-b', 'bl-b', 'gy-b', 'o-b', 'br',
    'initiative', 'draw', 'group-attack', 'stun-shield',
}
VOID_TAGS = {'br', 'initiative', 'draw', 'group-attack', 'stun-shield'}


def latin_words(s):
    return [w for w in LATIN_WORD.findall(s or '') if w.upper() not in ALLOW]


def strip_tags(s):
    return TAG.sub('', s or '')


SCOPE = load_scope()


def check_effect_file(path, tree):
    rows = []
    with io.open(path, encoding='utf-8-sig') as f:
        j = json.load(f)
    cid = str(j.get('id') or '')
    if tree == 'en':
        return rows
    is_diy = cid[:2] in ('21', '22', '23', '24', '25')
    if cid.startswith(tuple(SCOPE.get('skipIds') or ())):
        return rows
    for idx, e in enumerate(j.get('effects') or []):
        if not isinstance(e, dict):
            continue
        cond = e.get('condition') or ''
        text = e.get('text') or ''
        effect = e.get('effect') or ''
        plain = strip_tags(text)
        # A1 condition 未汉化（有英文词但整句没有中文）
        if latin_words(cond) and not CJK.search(cond) and cond.strip() not in ('[blank]', '[TODO]'):
            rows.append((cid, 'condition', 'A1 condition 未汉化', cond[:120]))
        # A2 text 英文残留（≥3 个连续英文词或纯英文行）
        words = latin_words(plain)
        if len(words) >= 3 and not CJK.search(plain):
            rows.append((cid, 'text', 'A2 text 英文残留', plain[:120]))
        elif len(words) >= 6:
            rows.append((cid, 'text', 'A2 text 夹大量英文', plain[:120]))
        # A3 effect 层混中文
        if CJK.search(effect) and not is_diy:
            rows.append((cid, 'effect', 'A3 effect 含中文', effect[:120]))
        # A4 ASCII 标点紧邻中文
        m = ASCII_PUNCT_NEAR_CJK.search(plain)
        if m:
            rows.append((cid, 'text', 'A4 标点混用', plain[max(0, m.start() - 12):m.end() + 12]))
        # A5 标签失衡 / 未知标签
        opens = [t for t in TAG.findall(text) if not t.startswith('/')]
        closes = [t for t in TAG.findall(text) if t.startswith('/')] if False else []
        for t in TAG.findall(text):
            if t.startswith('/'):
                closes.append(t)
        for name in set(opens + closes):
            if name not in TAGS_OK:
                rows.append((cid, 'text', 'A5 未知标签', '<%s>' % name))
        for name in set(opens):
            if name in VOID_TAGS:
                continue
            exact_open = len(re.findall(r'<%s(?:\s[^>]*)?>' % re.escape(name), text))
            exact_close = len(re.findall(r'</%s\s*>' % re.escape(name), text))
            if exact_open != exact_close:
                rows.append((cid, 'text', 'A5 标签不平衡', '<%s>' % name))
        # A6 未译（text 去标签 == effect）
        if plain.strip() and plain.strip() == effect.strip() and not is_diy:
            rows.append((cid, 'text', 'A6 与英文层相同', plain[:80]))
    return rows


def main():
    strict = '--strict' in sys.argv
    rows = []
    for tree in ('zh', 'zh-diy'):
        for path in glob.glob(os.path.join(REPO, 'json-db', tree, '**', '*.json'), recursive=True):
            try:
                rows.extend(check_effect_file(path, tree))
            except Exception as e:
                rows.append(('?', path, 'ERR', str(e)[:80]))
    with io.open(OUT, 'w', encoding='utf-8-sig', newline='') as f:
        w = csv.writer(f)
        w.writerow(['id', '字段', '问题', '片段'])
        w.writerows(rows)
    from collections import Counter
    c = Counter(r[2] for r in rows)
    print('问题条数', len(rows))
    for k, v in c.most_common():
        print('  %-16s %d' % (k, v))
    print('明细 ->', OUT)
    hard = sum(v for k, v in c.items() if k.startswith(('A1', 'A2', 'A3', 'A5')))
    if strict and hard:
        print('STRICT FAIL', hard)
        return 1
    return 0


if __name__ == '__main__':
    sys.exit(main())
