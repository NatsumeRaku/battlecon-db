#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""批量探名：读 en 角色目录，逐个卡名在译名源中检索命中行。

用法:
  python probe_names.py --dir "json-db/en/01WAR/0105 Hikaru Sorayama" [--root "D:/Arkham Horror PSD/BattleConDB"]
"""
import argparse
import glob
import json
import os
import re
import sys

if hasattr(sys.stdout, 'reconfigure'):
    sys.stdout.reconfigure(encoding='utf-8')

SOURCES = [
    ('双树', '_work/双树官方对照.csv'),
    ('裁决', '_work/译名裁决清单.csv'),
    ('对照表', 'battlecon-diy-zh/convention/中英译名对照表.md'),
    ('赤鸮术语', 'battlecon-diy-zh/rulebook/赤鸮用词库对照.csv'),
]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--dir', required=True)
    ap.add_argument('--root', default='D:/Arkham Horror PSD/BattleConDB')
    a = ap.parse_args()

    texts = {}
    for name, rel in SOURCES:
        p = os.path.join(a.root, rel)
        if os.path.exists(p):
            texts[name] = open(p, encoding='utf-8', errors='replace').read().splitlines()

    names = []
    for f in sorted(glob.glob(os.path.join(a.dir, '*.json'))):
        d = json.load(open(f, encoding='utf-8'))
        for k in ('name', 'title', 'level', 'fighting_styles'):
            v = d.get(k)
            if isinstance(v, str) and v.strip() and v not in names:
                names.append(v)

    for n in names:
        pat = re.compile(r'(?<![A-Za-z])' + re.escape(n) + r'(?![A-Za-z])', re.I)
        print(f'\n### {n}')
        hit = False
        for src, lines in texts.items():
            shown = 0
            for ln in lines:
                if pat.search(ln) and shown < 3:
                    hit = True
                    shown += 1
                    print(f'  [{src}] {ln.strip()[:130]}')
        if not hit:
            print('  <无命中>')


if __name__ == '__main__':
    sys.exit(main())
