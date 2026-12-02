"""按键序安全写入：接受 patch JSON，先备份再写，写完自检。

用法：
  python db_apply.py <db_root> <patch.json> [--apply] [--backup-dir DIR]

patch 格式：
{
  "create": [{"path": "相对db_root的路径", "value": {...}}],
  "update": [{"path": "...", "set": {"k": "v"}, "unset": ["k"]}],
  "delete": ["相对路径"],
  "raw": [{"path": "...", "text": "完整文件内容"}]   # 仅用于键序表已覆盖的纯字节级改动
}

默认 dry-run；加 --apply 才写入。
"""
import argparse
import datetime
import json
import os
import shutil
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from dbcore import load, dump, sort_keys, backup, ID_RE, FILE_ID_RE


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('root')
    ap.add_argument('patch')
    ap.add_argument('--apply', action='store_true')
    ap.add_argument('--backup-dir', default=None)
    args = ap.parse_args()

    patch = json.load(open(args.patch, encoding='utf-8'))
    root = os.path.abspath(args.root)
    touch = []
    actions = []

    for item in patch.get('create', []):
        p = os.path.join(root, item['path'])
        assert not os.path.exists(p), f'已存在，拒绝覆盖: {p}'
        obj = sort_keys(item['value'])
        actions.append(('create', p, obj))
        touch.append(p)

    for item in patch.get('update', []):
        p = os.path.join(root, item['path'])
        obj = load(p)
        for k, v in item.get('set', {}).items():
            obj[k] = v
        for k in item.get('unset', []):
            obj.pop(k, None)
        actions.append(('update', p, sort_keys(obj)))
        touch.append(p)

    for rel in patch.get('delete', []):
        p = os.path.join(root, rel)
        assert os.path.exists(p), f'不存在: {p}'
        actions.append(('delete', p, None))
        touch.append(p)

    for item in patch.get('raw', []):
        p = os.path.join(root, item['path'])
        actions.append(('raw', p, item['text']))
        touch.append(p)

    # id / 文件名一致性预检（仅 en 树新条目）
    for kind, p, obj in actions:
        if kind == 'create' and '/json-db/en/' in p.replace('\\', '/'):
            i = obj.get('id')
            assert isinstance(i, str) and ID_RE.fullmatch(i), f'id 非法: {p}'
            m = FILE_ID_RE.match(os.path.basename(p))
            assert m and m.group(1) == i, f'文件名前缀≠id: {p} ({i})'

    if not args.apply:
        print(f'dry-run: {len(actions)} 项待写 ({len(touch)} 文件)')
        for kind, p, _ in actions:
            print(' ', kind, os.path.relpath(p, root))
        return

    stamp = datetime.datetime.now().strftime('%Y%m%d_%H%M')
    dst = args.backup_dir or os.path.join(
        os.path.dirname(root), '..', 'backup', f'db_apply_{stamp}')
    n = backup(sorted(set(touch)), dst, root)

    for kind, p, payload in actions:
        if kind == 'delete':
            os.remove(p)
        elif kind == 'raw':
            with open(p, 'w', encoding='utf-8', newline='\n') as f:
                f.write(payload)
        else:
            dump(p, payload)

    print(f'已写 {len(actions)} 项；备份 {n} 文件到 {dst}')


if __name__ == '__main__':
    main()
