import json, os, re, glob, sys

ROOT = 'json-db'
DRY = '--apply' not in sys.argv

# 编号 -> (代号, 英文全称, 中文简称, 中文篇名)
S = {
    '01': ('WAR', 'War of Indines', '战争', '战争篇'),
    '02': ('DEV', 'Devastation of Indines', '毁灭', '毁灭篇'),
    '03': ('FAT', 'Fate of Indines', '命运', '命运篇'),
    '04': ('TRI', 'Trials of Indines', '试炼', '试炼篇'),
    '05': ('WAN', 'Wanderers of Indines', '流浪者', '流浪者篇'),
    '06': ('DEX', 'Devastation Expansion', '毁灭扩展', '毁灭篇扩展'),
    '07': ('SLO', 'Solo / Standalone', '独立', '独立篇'),
}
LEVEL_ZH = {'Novice': '初级', 'Intermediate': '中级', 'Advanced': '高级', '': ''}

stat = {'en': 0, 'zh': 0, 'fighter': 0, 'skip': 0}
missing = []
for tree in ('en', 'zh'):
    for f in sorted(glob.glob(os.path.join(ROOT, tree, '**', '*.json'), recursive=True)):
        rel = os.path.relpath(f, os.path.join(ROOT, tree))
        top = rel.split(os.sep)[0]
        m = re.match(r'(\d{2})([A-Z]+)', top)
        if not m or m.group(1) not in S:
            missing.append((tree, rel))
            continue
        code, full, zh_short, zh_full = S[m.group(1)]
        raw = open(f, encoding='utf-8', newline='').read()
        nl = '\r\n' if '\r\n' in raw else '\n'
        d = json.loads(raw)
        if 'series' in d:
            stat['skip'] += 1
            continue
        is_fighter = d.get('category') == 'Fighter'
        out = {}
        for k, v in d.items():
            out[k] = v
            if k == 'category':
                if tree == 'zh' and is_fighter:
                    out['category_zh'] = '角色'
                out['series'] = code
                if tree == 'zh':
                    out['series_zh'] = zh_short
                out['series_full'] = full
                if tree == 'zh':
                    out['series_full_zh'] = zh_full
            elif k == 'level' and tree == 'zh' and is_fighter:
                out['level_zh'] = LEVEL_ZH.get(v, '')
        stat[tree] += 1
        if is_fighter:
            stat['fighter'] += 1
        if not DRY:
            txt = json.dumps(out, ensure_ascii=False, indent=1).replace('\n', nl) + nl
            with open(f, 'w', encoding='utf-8', newline='') as fh:
                fh.write(txt)

print('DRY' if DRY else 'APPLIED', stat)
if missing:
    print('MISSING', len(missing), missing[:10])
