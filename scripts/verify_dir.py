#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""鉴别登记：把用户已鉴别的目录锁定成快照，日后任何改动都要先过用户审核。

用法（在库根目录执行，仅标准库）：
    python scripts/verify_dir.py mark "data/cards/en/01WAR/0101 Cadenza"
    python scripts/verify_dir.py check [data/cards/en/...]
    python scripts/verify_dir.py list
    python scripts/verify_dir.py status [data/cards/en]
    python scripts/verify_dir.py unmark data/cards/en/xxx
    python scripts/verify_dir.py index

登记表：data/provenance/verification/manifest.json
人读索引：data/provenance/verification/INDEX.md
"""
import argparse
import hashlib
import json
import os
import sys
from datetime import datetime, timezone, timedelta

if hasattr(sys.stdout, 'reconfigure'):
    sys.stdout.reconfigure(encoding='utf-8')

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
REG_DIR = os.path.join(ROOT, 'data', 'provenance', 'verification')
MANIFEST = os.path.join(REG_DIR, 'manifest.json')
INDEX = os.path.join(REG_DIR, 'INDEX.md')
SKIP_DIRS = {'.git', '__pycache__', '鉴别登记', '.workbuddy', 'node_modules'}
TZ = timezone(timedelta(hours=8))
# 库根 + 工作区根（库外素材如 output/ 也允许登记，键记作 ../output/...）
ALLOWED_ROOTS = [os.path.normpath(ROOT), os.path.normpath(os.path.dirname(ROOT))]


def is_under(abs_p):
    for r in ALLOWED_ROOTS:
        if abs_p == r or abs_p.startswith(r + os.sep):
            return True
    return False


def now_iso():
    return datetime.now(TZ).replace(microsecond=0).isoformat()


def sha256_of(path):
    h = hashlib.sha256()
    with open(path, 'rb') as f:
        for chunk in iter(lambda: f.read(1 << 20), b''):
            h.update(chunk)
    return h.hexdigest()


def norm(rel):
    rel = rel.replace('\\', '/').strip('/')
    if rel in ('', '.'):
        raise SystemExit('✗ 不能登记库根目录本身，请指定具体目录')
    abs_p = os.path.normpath(os.path.join(ROOT, rel))
    if not is_under(abs_p):
        raise SystemExit('✗ 路径越界：%s' % rel)
    if not os.path.isdir(abs_p):
        raise SystemExit('✗ 目录不存在：%s' % rel)
    return os.path.relpath(abs_p, ROOT).replace('\\', '/'), abs_p


def scan(abs_p):
    """递归列出目录下全部文件（相对该目录的路径）→ {relpath: {sha256, 字节, 修改时间}}"""
    files = {}
    for dirpath, dirnames, filenames in os.walk(abs_p):
        dirnames[:] = sorted(d for d in dirnames if d not in SKIP_DIRS)
        for fn in sorted(filenames):
            ap = os.path.join(dirpath, fn)
            rel = os.path.relpath(ap, abs_p).replace('\\', '/')
            st = os.stat(ap)
            files[rel] = {
                'sha256': sha256_of(ap),
                '字节': st.st_size,
                '修改时间': datetime.fromtimestamp(st.st_mtime, TZ).replace(microsecond=0).isoformat(),
            }
    return files


def digest(files):
    h = hashlib.sha256()
    for rel in sorted(files):
        h.update(rel.encode('utf-8') + b'\0' + files[rel]['sha256'].encode() + b'\n')
    return h.hexdigest()


def load():
    if not os.path.exists(MANIFEST):
        raise SystemExit('登记册不存在：%s。请先确认迁移位置，不自动建立空基线。' % MANIFEST)
    with open(MANIFEST, encoding='utf-8') as f:
        data = json.load(f)
    if not isinstance(data, dict) or not isinstance(data.get('已鉴别'), dict):
        raise SystemExit('登记册格式错误：应含“已鉴别”对象。')
    legacy = [rel for rel in data['已鉴别'] if rel.replace('\\', '/').startswith('json-db/')]
    if legacy:
        raise SystemExit('登记册仍使用旧目录，须先人工确认路径迁移，保留原核验快照，不重新 mark：\n' +
                         '\n'.join('  %s → data/cards/%s' % (rel, rel[len('json-db/'):]) for rel in legacy))
    return data


def save(data):
    os.makedirs(REG_DIR, exist_ok=True)
    tmp = MANIFEST + '.tmp'
    with open(tmp, 'w', encoding='utf-8') as f:
        json.dump(data, f, ensure_ascii=False, indent=1, sort_keys=True)
        f.write('\n')
    os.replace(tmp, MANIFEST)
    write_index(data)


def write_index(data):
    rows = data['已鉴别']
    lines = ['# 鉴别登记索引', '',
             '> 本文件由 `scripts/verify_dir.py index` 自动生成。登记数据见 `manifest.json`。',
             '> 登记与修改约定见 `docs/data/人工核验.md`。', '']
    if not rows:
        lines.append('_（尚无已鉴别目录）_')
    else:
        lines += ['| 目录 | 鉴别时间 | 文件数 | 子树摘要 | 备注 |', '|---|---|---|---|---|']
        for rel in sorted(rows):
            e = rows[rel]
            lines.append('| `%s` | %s | %d | `%s` | %s |' % (
                rel, e['鉴别时间'], e.get('文件数', len(e.get('文件', {}))),
                e.get('子树摘要', '')[:12], e.get('备注', '').replace('|', '/') or ''))
        lines += ['', '## 文件清单', '']
        for rel in sorted(rows):
            lines += ['### %s' % rel, '', '鉴别时间：%s ｜ 鉴别人：%s ｜ 文件数：%d' % (
                rows[rel]['鉴别时间'], rows[rel].get('鉴别人', '用户'), rows[rel].get('文件数', 0)), '']
            for fp in sorted(rows[rel].get('文件', {})):
                lines.append('- `%s`' % fp)
            lines.append('')
    with open(INDEX, 'w', encoding='utf-8') as f:
        f.write('\n'.join(lines))


def cmd_mark(args):
    rel, abs_p = norm(args.path)
    files = scan(abs_p)
    if not files:
        raise SystemExit('✗ 目录下没有文件，未登记：%s' % rel)
    data = load()
    old = data['已鉴别'].get(rel)
    entry = {
        '鉴别时间': now_iso(),
        '鉴别人': args.by,
        '备注': args.note or (old or {}).get('备注', ''),
        '文件数': len(files),
        '总字节': sum(v['字节'] for v in files.values()),
        '子树摘要': 'sha256:' + digest(files),
        '文件': files,
    }
    if old:
        hist = (old.get('鉴别历史') or []) + [{
            '鉴别时间': old['鉴别时间'], '鉴别人': old.get('鉴别人'), '文件数': old.get('文件数'),
            '子树摘要': old.get('子树摘要'), '备注': old.get('备注', ''),
        }]
        entry['鉴别历史'] = hist
        print('⚠ 该目录原已登记（%s），已用当前状态覆盖快照；旧快照进「鉴别历史」。' % old['鉴别时间'])
    data['已鉴别'][rel] = entry
    save(data)
    print('✓ 已登记 %s：%d 个文件，%d 字节，%s' % (rel, len(files), entry['总字节'], entry['鉴别时间']))
    print('  基线后任何增/删/改都需用户审核（python scripts/verify_dir.py check）')


def diff_one(rel, entry):
    abs_p = os.path.join(ROOT, rel)
    if not os.path.isdir(abs_p):
        return {'缺失目录': True}, {}, {}
    cur = scan(abs_p)
    old = entry.get('文件', {})
    added = sorted(set(cur) - set(old))
    removed = sorted(set(old) - set(cur))
    changed = sorted(k for k in set(cur) & set(old) if cur[k]['sha256'] != old[k]['sha256'])
    return {}, {'新增': added, '删除': removed, '修改': changed}, cur


def cmd_check(args):
    data = load()
    if not data['已鉴别']:
        print('登记册为空：没有已登记目录可供比对，当前数据的人工核验状态未确认。')
        return 0
    rels = [norm(args.path)[0]] if args.path else sorted(data['已鉴别'])
    bad = 0
    for rel in rels:
        if rel not in data['已鉴别']:
            print('✗ %s：未登记' % rel)
            bad += 1
            continue
        entry = data['已鉴别'][rel]
        miss, d, cur = diff_one(rel, entry)
        if miss.get('缺失目录'):
            print('✗ %s：目录已不存在（基线 %s）' % (rel, entry['鉴别时间']))
            bad += 1
            continue
        n = sum(len(v) for v in d.values())
        if n == 0:
            print('✓ %s：与 %s 基线一致（%d 文件）' % (rel, entry['鉴别时间'], len(cur)))
            continue
        bad += 1
        print('✗ %s：相对 %s 基线有 %d 处变化 —— 需用户审核' % (rel, entry['鉴别时间'], n))
        for k in ('新增', '删除', '修改'):
            for f in d[k]:
                print('   %s %s' % (k, f))
    print()
    print('结论：%s' % ('全部符合登记（可安全继续）' if bad == 0 else '%d 个目录需要用户审核，未获批准前不得改动' % bad))
    return 0 if bad == 0 else 1


def cmd_list(args):
    data = load()
    rows = data['已鉴别']
    if not rows:
        print('（尚无已鉴别目录）')
        return 0
    print('%-52s %-26s %6s  %s' % ('目录', '鉴别时间', '文件数', '备注'))
    for rel in sorted(rows):
        e = rows[rel]
        print('%-52s %-26s %6d  %s' % (rel, e['鉴别时间'], e.get('文件数', 0), e.get('备注', '')))
    print('\n共 %d 个已鉴别目录，%d 个文件' % (len(rows), sum(e.get('文件数', 0) for e in rows.values())))
    return 0


def cmd_status(args):
    base = args.path or 'data/cards'
    base_abs = os.path.join(ROOT, base)
    if not os.path.isdir(base_abs):
        raise SystemExit('✗ 目录不存在：%s' % base)
    data = load()
    marked = data['已鉴别']
    yes = no = 0
    print('图例：✓已鉴别  ✗未鉴别  ◐已鉴别但内容已变\n')
    for series in sorted(os.listdir(base_abs)):
        sp = os.path.join(base_abs, series)
        if not os.path.isdir(sp) or series in SKIP_DIRS:
            continue
        subs = [s for s in sorted(os.listdir(sp)) if os.path.isdir(os.path.join(sp, s))]
        if not subs:
            rel = '%s/%s' % (base, series)
            print('  %s %s' % (mark_of(rel, marked), series))
            yes, no = bump(rel, marked, yes, no)
            continue
        print('%s %s' % (mark_of('%s/%s' % (base, series), marked), series))
        for s in subs:
            rel = '%s/%s/%s' % (base, series, s)
            print('    %s %s' % (mark_of(rel, marked), s))
            yes, no = bump(rel, marked, yes, no)
    print('\n已鉴别 %d ／ 未鉴别 %d' % (yes, no))
    return 0


def bump(rel, marked, yes, no):
    if rel in marked:
        return yes + 1, no
    return yes, no + 1


def mark_of(rel, marked):
    if rel not in marked:
        return '✗'
    miss, d, _ = diff_one(rel, marked[rel])
    if miss or any(d.values()):
        return '◐'
    return '✓'


def cmd_unmark(args):
    rel, _ = norm(args.path)
    data = load()
    if rel not in data['已鉴别']:
        raise SystemExit('✗ 未登记：%s' % rel)
    e = data['已鉴别'].pop(rel)
    save(data)
    print('✓ 已撤销登记 %s（原基线 %s，%d 文件）' % (rel, e['鉴别时间'], e.get('文件数', 0)))
    return 0


def main():
    ap = argparse.ArgumentParser(description='鉴别登记/校验')
    sub = ap.add_subparsers(dest='cmd', required=True)

    m = sub.add_parser('mark', help='登记某目录为已鉴别（快照当前全部文件）')
    m.add_argument('path')
    m.add_argument('--note', default='')
    m.add_argument('--by', default='用户')
    m.set_defaults(func=cmd_mark)

    c = sub.add_parser('check', help='校验已登记目录')
    c.add_argument('path', nargs='?')
    c.set_defaults(func=cmd_check)

    sub.add_parser('list', help='列出已登记目录').set_defaults(func=cmd_list)
    l = sub.add_parser('status', help='目录树 ✓/✗ 标注')
    l.add_argument('path', nargs='?')
    l.set_defaults(func=cmd_status)

    u = sub.add_parser('unmark', help='撤销登记')
    u.add_argument('path')
    u.set_defaults(func=cmd_unmark)

    sub.add_parser('index', help='重新生成 INDEX.md').set_defaults(func=lambda a: (write_index(load()), print('✓ 已重建索引'), 0)[2])

    args = ap.parse_args()
    sys.exit(args.func(args) or 0)


if __name__ == '__main__':
    main()
