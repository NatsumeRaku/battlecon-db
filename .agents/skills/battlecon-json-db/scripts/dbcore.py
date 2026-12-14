"""BattleConDB JSON 公共函数：键序、值域、id、写盘、遍历。

用法：from dbcore import *  （脚本与本文件同目录）
仅标准库。
"""
import json
import os
import re

# ---------- 键序（优先读取 convention/schema.json） ----------
def _load_schema_key_order():
    repo_root = os.path.dirname(
        os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
    )
    schema_path = os.path.join(repo_root, 'convention', 'schema.json')
    if os.path.isfile(schema_path):
        with open(schema_path, encoding='utf-8') as f:
            data = json.load(f)
        order = data.get('keyOrder')
        if isinstance(order, list) and order:
            for k in ('style_class', 'alpha', 'beta', 'blood_cost', 'produced_by', 'target', 'duration'):
                if k not in order:
                    order.append(k)
            return order
    return [
        'id', 'name', 'category', 'style_class', 'kind', 'shape', 'count',
        'crest', 'alpha', 'beta', 'stats', 'blood_cost', 'flavor', 'effects',
        'linked', 'source', 'unique_ability', 'mechanic_summary', 'special_mechanic',
        'full_name', 'title', 'fighting_styles', 'level', 'component_list',
    ]


ROOT_ORDER = _load_schema_key_order()
ORDERS = {
    'root': ROOT_ORDER,
    'stats': ['range', 'power', 'priority', 'guard', 'gold_cost', 'Exceed', 'Stabilize', 'Transform'],
    'effects[]': ['eid', 'timing', 'condition', 'conditionData', 'duration', 'effect', 'text', 'optional', 'background', 'notes'],
    'effects': ['active', 'inactive', 'Transform', 'Stabilize', 'Exceed'],
    'flavor': ['active', 'inactive', 'Transform', 'Stabilize', 'Exceed'],
    'linked': ['side', 'id'],
    'conditionData': ['type', 'value'],
}

# ---------- 值域 ----------
CREST_VALUES = {
    '', '<gray-moon>', '<red-diamond>', '<yellow-hexagon>', '<green-tri-down>',
    '<orange-pentagon>', '<star8-alpha>', '<star8-beta>', '<blue-circle>',
    '<purple-star>', '<black-spade>', '<green-club>', '<purple-diamond>',
    '<purple-heart>',
}
NA_KEYS = {'range', 'power', 'priority', 'guard'}
LINKED_SIDES = {'face', 'back'}
KIND_SHAPE = {'Token': 'Round', 'Marker': 'Square', 'Counter': 'Pentagon', 'Standup': 'Arch'}
TIMING_EN = {
    '', 'Setup', 'Ante', 'Reveal', 'Start', 'Before', 'Hit', 'Damage', 'After',
    'End', 'Recycle', 'When', 'Whenever', 'Ongoing', 'Ante (Limited)', 'Break',
    'Sustain', 'Bind', 'Opponent Ante',
}
NOTE_KEYS = {'notes', 'note', '备注', 'remark', 'memo', 'comment'}
ID_RE = re.compile(r'\d{4}|\d{6}b?')
FILE_ID_RE = re.compile(r'(\d{4}|\d{6}b?)_')

# ---------- 遍历 ----------
def all_json(root):
    out = []
    for dp, _, fs in os.walk(root):
        for f in fs:
            if f.lower().endswith('.json'):
                out.append(os.path.join(dp, f))
    return sorted(out)


def load(path):
    with open(path, encoding='utf-8') as f:
        return json.load(f)


def dump(path, obj):
    """按键序写盘，indent=1, ensure_ascii=False, 末尾单换行。"""
    txt = json.dumps(obj, indent=1, ensure_ascii=False) + '\n'
    with open(path, 'w', encoding='utf-8', newline='\n') as f:
        f.write(txt)


def tree_of(path, root):
    rel = os.path.relpath(path, root).replace('\\', '/')
    if rel.startswith('json-db/en/'):
        return 'en'
    if rel.startswith('json-db/zh-diy/'):
        return 'zh-diy'
    if rel.startswith('json-db/zh/'):
        return 'zh'
    return '?'


def walk(obj, path=''):
    """产出 (路径, 值)；路径用 '.' 连接，数组元素不展开下标。"""
    if isinstance(obj, dict):
        for k, v in obj.items():
            p = f'{path}.{k}' if path else k
            yield p, v
            yield from walk(v, p)
    elif isinstance(obj, list):
        for v in obj:
            yield from walk(v, path + '[]')


# ---------- 键序 ----------
def child_kind(kind, key, value):
    if kind == 'root':
        if key in ('stats', 'linked', 'flavor'):
            return key
        if key == 'effects':
            return 'effects[]' if isinstance(value, list) else 'effects'
    if kind == 'effects' and key in ('active', 'inactive', 'Transform', 'Stabilize', 'Exceed'):
        return 'effects[]' if isinstance(value, list) else 'effects'
    if kind == 'flavor' and key in ('active', 'inactive', 'Transform', 'Stabilize', 'Exceed'):
        return 'flavor'
    if kind == 'effects[]' and key == 'conditionData':
        return 'conditionData'
    return kind


def sort_keys(obj, kind='root', strict=True, unknown=None):
    """递归按键序返回新对象。未知键 strict=True 时抛错，否则追加到末尾并登记。"""
    if not isinstance(obj, dict):
        if isinstance(obj, list):
            return [sort_keys(x, kind, strict, unknown) for x in obj]
        return obj
    if kind == 'conditionData':
        return obj
    order = ORDERS[kind]
    extra = [k for k in obj if k not in order]
    if extra and strict:
        raise ValueError(f'未知键 {extra} @ {kind}；先在 键序表.md 登记锚点')
    if extra and unknown is not None:
        unknown.extend(extra)
    out = {}
    for k in list(order) + extra:
        if k in obj:
            out[k] = sort_keys(obj[k], child_kind(kind, k, obj[k]), strict, unknown)
    return out


def canon(obj):
    """忽略键序的规范化，用于内容比对。"""
    if isinstance(obj, dict):
        return tuple((k, canon(v)) for k, v in sorted(obj.items()))
    if isinstance(obj, list):
        return tuple(canon(x) for x in obj)
    return obj


# ---------- 备份 ----------
def backup(files, dst_root, root):
    import shutil
    n = 0
    for p in files:
        rel = os.path.relpath(p, root)
        out = os.path.join(dst_root, rel)
        os.makedirs(os.path.dirname(out), exist_ok=True)
        shutil.copy2(p, out)
        n += 1
    return n
