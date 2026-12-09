#!/usr/bin/env python3
"""已核验斗士的「卡面文本」锁定检查。

锁定范围只包括实卡上能看到的文本字段：
    name / name_zh / flavor / flavor_zh
    effects[].text / effects[].effect / effects[].condition
其余元数据（level、archetype、series、intro、kit_content、component_list、
source、id、stats 等）不在锁定范围，可正常维护——用户只核验过「自己拍照提供的那些卡面文本」。

授权方式：提交信息里带 ``[核验授权:0211,0230]``。

用法：
    python scripts/check_verified_lock.py                 # 对比 HEAD~1..HEAD
    python scripts/check_verified_lock.py --base <rev>     # 对比 <rev>..HEAD
退出码：0 合规；1 有未授权的卡面文本改动。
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

TEXT_KEYS = {'name', 'name_zh', 'flavor', 'flavor_zh'}
TEXT_EFFECT_KEYS = {'text', 'effect', 'condition'}


def load_verified() -> set[str]:
    with open(STATUS, encoding='utf-8') as fh:
        data = json.load(fh)
    ids: set[str] = set()
    if 'verified' in data:  # 旧格式
        ids |= {str(k).zfill(4) for k in data['verified']}
    # 只有「用户拍照核验」的斗士才锁定：记录在 zh 下；
    # en 下的条目是我自己对照 TTS 切图的核对记录，不作锁定依据。
    ids |= {str(k).zfill(4) for k in (data.get('zh') or {})}
    return ids


def git(*args: str) -> str:
    result = subprocess.run(['git', *args], cwd=ROOT, capture_output=True, text=True,
                            encoding='utf-8', errors='replace')
    return result.stdout


def show(rev: str, path: str) -> dict | None:
    out = subprocess.run(['git', 'show', f'{rev}:{path}'], cwd=ROOT, capture_output=True)
    if out.returncode != 0:
        return None
    try:
        return json.loads(out.stdout.decode('utf-8-sig'))
    except Exception:
        return None


def text_paths(old: dict | None, new: dict | None) -> list[str]:
    """返回发生变化的卡面文本字段路径。"""
    changed: list[str] = []
    old = old or {}
    new = new or {}
    for key in TEXT_KEYS:
        if old.get(key) != new.get(key):
            changed.append(key)
    old_effects = old.get('effects') or []
    new_effects = new.get('effects') or []
    if isinstance(old_effects, list) and isinstance(new_effects, list):
        for index in range(max(len(old_effects), len(new_effects))):
            a = old_effects[index] if index < len(old_effects) else {}
            b = new_effects[index] if index < len(new_effects) else {}
            if not isinstance(a, dict) or not isinstance(b, dict):
                continue
            for key in TEXT_EFFECT_KEYS:
                if a.get(key) != b.get(key):
                    changed.append(f'effects[{index}].{key}')
    return changed


def fighter_of(path: str) -> str | None:
    # 核验锁只覆盖 zh 中文卡面文本；en 文本由维护者按 TTS 图自行核对，用户 2026-12-09 确认不锁。
    if not path.startswith('json-db/zh/') or not path.endswith('.json'):
        return None
    match = re.match(r'^(\d{4})', os.path.basename(path))
    return match.group(1) if match else None


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument('--base', default='HEAD~1')
    parser.add_argument('--quiet', action='store_true')
    args = parser.parse_args()

    verified = load_verified()
    if not verified:
        return 0

    rev_range = f'{args.base}..HEAD'
    files = [line.strip() for line in git('diff', '--name-only', rev_range).splitlines() if line.strip()]
    commit_text = git('log', '--format=%B', rev_range)

    touched: dict[str, list[str]] = {}
    for path in files:
        fid = fighter_of(path)
        if not fid or fid not in verified:
            continue
        old = show(args.base, path)  # 文件在 base 不存在时返回 None（新增文件）
        new_path = os.path.join(ROOT, path)
        new = None
        if os.path.exists(new_path):
            try:
                with open(new_path, encoding='utf-8-sig') as fh:
                    new = json.load(fh)
            except Exception:
                new = None
        if old is not None and new is None:
            touched.setdefault(fid, []).append(f'{path} :: file deleted')
            continue
        diffs = text_paths(old, new)
        if diffs:
            touched.setdefault(fid, []).extend(f'{path} :: {", ".join(diffs[:4])}' for _ in [0])

    if not touched:
        return 0

    allowed: set[str] = set()
    for match in AUTH_RE.finditer(commit_text):
        allowed |= {x.strip().zfill(4) for x in match.group(1).split(',') if x.strip()}

    blocked = sorted(set(touched) - allowed)
    if blocked:
        print('已核验斗士的卡面文本被改动，且未取得授权：')
        for fid in blocked:
            print(f'  {fid}')
            for line in touched[fid]:
                print(f'    - {line}')
        print('\n卡面文本（name/flavor/effects 文本）锁定；'
              '授权需在提交信息写 [核验授权:<4位id,...>]。')
        return 1

    if not args.quiet:
        print(f'已核验斗士的卡面文本改动均已授权：{", ".join(sorted(allowed & set(touched)))}')
    return 0


if __name__ == '__main__':
    sys.exit(main())
