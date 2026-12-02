"""只读完整性核查。

用法：python db_audit.py <db_root> [--json]
db_root 通常是 .../battlecon-diy-zh（其下含 json-db/en 等）。
"""
import argparse
import collections
import json
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from dbcore import (all_json, load, tree_of, walk, sort_keys, CREST_VALUES,
                    NA_KEYS, LINKED_SIDES, TIMING_EN, NOTE_KEYS, KIND_SHAPE, ID_RE,
                    FILE_ID_RE)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('root')
    ap.add_argument('--json', action='store_true', help='输出 JSON 而非文本')
    args = ap.parse_args()

    # 只审 json-db 三棵树，排除 backup / _work / memory-pending 等旁支
    files = [p for p in all_json(args.root)
             if tree_of(p, args.root) in ('en', 'zh', 'zh-diy')]
    trees = collections.Counter()
    res = dict(parse=[], dupkeys=[], newline=[], order=[], id_bad=[], id_dup=[],
               filename=[], comp_missing=[], comp_unsorted=[], comp_dup=[],
               link_missing=[], link_shape=[], kind_shape=[], crest=[], na=[], notes=[],
               timing=[], zh=[], glyph=[], effects_shape=[])

    def hook(pairs):
        d = {}
        for k, v in pairs:
            if k in d:
                res['dupkeys'].append(k)
            d[k] = v
        return d

    docs = {}
    for p in files:
        tree = tree_of(p, args.root)
        trees[tree] += 1
        raw = open(p, encoding='utf-8').read()
        if not raw.endswith('\n'):
            res['newline'].append(p)
        try:
            d = json.loads(raw, object_pairs_hook=hook)
        except Exception as e:
            res['parse'].append((p, str(e)))
            continue
        docs[p] = d
        if tree == 'en' and sort_keys(d) != d:
            res['order'].append(p)
        if re.search(r'[\u4e00-\u9fff]', raw) and tree == 'en':
            res['zh'].append(p)
        if tree == 'en' and re.search(r'[▲🛡👥]', raw):
            res['glyph'].append(p)

    ids = collections.defaultdict(list)
    for p, d in docs.items():
        if tree_of(p, args.root) != 'en':
            continue
        i = d.get('id')
        if not isinstance(i, str) or not ID_RE.fullmatch(i):
            res['id_bad'].append((p, i))
        else:
            ids[i].append(p)
        m = FILE_ID_RE.match(os.path.basename(p))
        if not m or m.group(1) != i:
            res['filename'].append((p, i, m.group(1) if m else None))

    res['id_dup'] = [[k, v] for k, v in ids.items() if len(v) > 1]

    for p, d in docs.items():
        if tree_of(p, args.root) != 'en':
            continue
        if 'crest' in d and d['crest'] not in CREST_VALUES:
            res['crest'].append((p, d['crest']))
        if d.get('category') == 'Noncard Component':
            k, sh = d.get('kind'), d.get('shape')
            if k not in KIND_SHAPE or KIND_SHAPE[k] != sh:
                res['kind_shape'].append((p, k, sh))
        for path, v in walk(d):
            leaf = path.split('.')[-1].replace('[]', '')
            if v == 'N/A' and leaf not in NA_KEYS:
                res['na'].append((p, path))
            if leaf in NOTE_KEYS:
                res['notes'].append((p, path))
        if d.get('timing') in TIMING_EN:
            pass
        eff = d.get('effects')
        if isinstance(eff, list):
            for x in eff:
                if isinstance(x, dict):
                    if not all(k in x for k in ('timing', 'condition', 'text')):
                        res['effects_shape'].append(p)
                    if x.get('timing') not in TIMING_EN:
                        res['timing'].append((p, x.get('timing')))
        comp = d.get('component_list')
        if isinstance(comp, list):
            if comp != sorted(comp):
                res['comp_unsorted'].append(p)
            if len(comp) != len(set(comp)):
                res['comp_dup'].append(p)
            for i in comp:
                if i not in ids:
                    res['comp_missing'].append((p, i))
        link = d.get('linked')
        if isinstance(link, dict):
            if set(link) != {'side', 'id'} or link.get('side') not in LINKED_SIDES:
                res['link_shape'].append((p, link))
            if link.get('id') not in ids:
                res['link_missing'].append((p, link.get('id')))

    out = {
        'trees': dict(trees), 'files': len(files),
        'counts': {k: len(v) for k, v in res.items()},
        'samples': {k: v[:5] for k, v in res.items() if v},
    }
    if args.json:
        print(json.dumps(out, ensure_ascii=False, indent=1))
        return

    print(f'文件数 {len(files)} | 分布 {dict(trees)}')
    labels = {
        'parse': '解析错误', 'dupkeys': '重复键', 'newline': '末尾无换行',
        'order': 'en 键序违规', 'id_bad': 'id 格式异常', 'id_dup': 'id 重复',
        'filename': '文件名≠id', 'comp_missing': 'component_list 悬空',
        'comp_unsorted': 'component_list 未排序', 'comp_dup': 'component_list 重复',
        'link_missing': 'linked 悬空', 'link_shape': 'linked 键形异常',
        'kind_shape': 'kind/shape 越界或非 1:1', 'crest': 'crest 越界', 'na': 'N/A 越界', 'notes': '备注字段',
        'timing': '时点越界', 'zh': 'en 中文残留', 'glyph': '图形字符',
        'effects_shape': 'effects 三键不全',
    }
    for k, label in labels.items():
        n = len(res[k])
        if n:
            print(f'  {label}: {n} 例: {res[k][:3]}')
        else:
            print(f'  {label}: 0')


if __name__ == '__main__':
    main()
