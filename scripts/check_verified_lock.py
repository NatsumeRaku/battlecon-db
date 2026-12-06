#!/usr/bin/env python3
"""已核验斗士锁定检查。

全核验（convention/斗士核验状态.json 的 zh 或 en 任一）的斗士，其 json-db 文件
禁止在未授权的情况下被修改。授权方式：提交信息里带 ``[核验授权:0211,0230]``。

用法：
    python scripts/check_verified_lock.py                 # 对比 HEAD~1..HEAD
    python scripts/check_verified_lock.py --base <rev>     # 对比 <rev>..HEAD
    python scripts/check_verified_lock.py --range A..B
退出码：0 合规；1 有未授权改动。
"""
from __future__ import annotations

import argparse
import json
import os
import re
import subprocess
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
STATUS = os.path.join(ROOT, 'convention', '斗士核验状态.json')
AUTH_RE = re.compile(r'\[核验授权:([0-9,\s]+)\]')


def load_verified() -> set[str]:
    with open(STATUS, encoding='utf-8') as fh:
        data = json.load(fh)
    ids: set[str] = set()
    if 'verified' in data:  # 旧格式
        ids |= {str(k).zfill(4) for k in data['verified']}
    for tree in ('zh', 'en'):
        block = data.get(tree) or {}
        ids |= {str(k).zfill(4) for k in block}
    return ids


def git(*args: str) -> str:
    return subprocess.run(['git', *args], cwd=ROOT, capture_output=True, text=True,
                          encoding='utf-8', errors='replace').stdout


def changed_files(rev_range: str) -> list[str]:
    out = git('diff', '--name-only', rev_range)
    return [line.strip() for line in out.splitlines() if line.strip()]


def commit_messages(rev_range: str) -> str:
    return git('log', '--format=%B', rev_range)


def fighter_of(path: str) -> str | None:
    if not path.startswith('json-db/'):
        return None
    if not path.endswith('.json'):
        return None
    name = os.path.basename(path)
    match = re.match(r'^(\d{4})', name)
    return match.group(1) if match else None


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument('--base', default='HEAD~1')
    parser.add_argument('--range', default='"base"..HEAD')
    parser.add_argument('--quiet', action='store_true')
    args = parser.parse_args()

    verified = load_verified()
    if not verified:
        return 0

    rev_range = args.range if args.range != '"base"..HEAD' else f'{args.base}..HEAD'
    if rev_range.startswith('"'):
        rev_range = rev_range.strip('"')
        rev_range = rev_range.replace('base', args.base)

    files = changed_files(rev_range)
    touched: dict[str, list[str]] = {}
    for path in files:
        fid = fighter_of(path)
        if fid and fid in verified:
            touched.setdefault(fid, []).append(path)

    if not touched:
        return 0

    text = commit_messages(rev_range)
    allowed: set[str] = set()
    for match in AUTH_RE.finditer(text):
        allowed |= {x.strip().zfill(4) for x in match.group(1).split(',') if x.strip()}

    blocked = sorted(set(touched) - allowed)
    if blocked:
        print('已核验斗士被改动，且未取得授权：')
        for fid in blocked:
            print(f'  {fid}: {len(touched[fid])} 个文件')
            for path in touched[fid][:6]:
                print(f'    - {path}')
        print('\n全核验斗士的改动必须先取得用户明确授权，'
              '并在提交信息中写入 [核验授权:<4位id,...>]。')
        return 1

    if not args.quiet:
        print(f'已核验斗士改动均已授权：{", ".join(sorted(allowed & set(touched)))}')
    return 0


if __name__ == '__main__':
    sys.exit(main())
