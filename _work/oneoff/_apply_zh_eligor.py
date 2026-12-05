# -*- coding: utf-8 -*-
"""zh 树 Eligor 试点：按用户裁定写入 name_zh + 指定字段汉化。
只允许操作 json-db/zh；字段白名单之外的任何键值保持原样。
"""
import json, io, os

ROOT = r"D:\Arkham Horror PSD\BattleConDB\battlecon-diy-zh"
DIR = os.path.join(ROOT, "json-db", "zh", "02DEV", "0211 Eligor Larington")

# name_zh：行283实读表（报复/链缠/雪恨/反攻/武技/庇护）；缺名一律 [blank]；Sweet Revenge=甜美的复仇（用户指定）
NAME_ZH = {
    "021101b": "[blank]",
    "021105": "甜美的复仇",
    "021105b": "[blank]",
    "021106": "报复",
    "021107": "链缠",
    "021108": "雪恨",
    "021109": "反攻",
    "021110": "武技",
    "021111": "庇护",
    "021198": "[blank]",
    "021199": "埃力格",
    "0211": "埃力格",
}

# 每条 effects[].text 的汉化（按 id + 原文索引）；condition/timing/background 不动
TEXT = {
    "021101b": [
        "<b>初始设置：</b>你拥有 2 报仇。消耗所有剩余的报仇。",
        "<o-b>投注：</o-b>使用 1 报仇来 <i-sb>+2 韧性</i-sb>。若你本回合使用了 5 报仇，眩晕免疫。",
        "<p-b>每当</p-b>你受到伤害时，每受到 1 点伤害回收 1 报仇。",
    ],
    "021105": [
        "你的生命不能降至 1 以下。（你仍然承受所有造成的伤害。）",
        "<g-b>开始：</g-b> +X 威力。X 为对手的风格与招式印刷威力的 3 倍。",
    ],
    "021105b": [
        "<r-b>命中：</r-b>逼近 6。对手下回合不能移动。",
    ],
    "021106": [
        "<p-b>当</p-b>你被命中时，回收 <i-sb>2 报仇</i-sb>。",
        "<b>护甲 2</b>",
        "<bl-b>前置，你被命中：</bl-b>逼近 6。",
    ],
    "021107": [
        "<bl-b>前置，可选：</bl-b>消耗任意数量的 <i-sb>报仇</i-sb>，每消耗 1 拉动 1。",
    ],
    "021108": [
        "你不能被推动或拉动。",
        "<bl-b>前置：</bl-b>前进 1。",
        "<r-b>命中：</r-b>回收 <i-sb>2 报仇</i-sb>。",
    ],
    "021109": [
        "<g-b>开始，对手的 <i-sb>招式</i-sb>与你的同名：</g-b>眩晕对手。",
        "<bl-b>前置，你被命中：</bl-b>前进 1-3。",
    ],
    "021110": [
        "<bl-b>前置，你被命中：</bl-b> <i-sb>+2 威力</i-sb>。",
        "<bl-b>前置，5 报仇：</bl-b> <i-sb>+2 威力</i-sb>。",
    ],
    "021111": [
        "<g-b>开始：</g-b> +X 威力。X 为对手的风格与招式的印刷威力值。（它不复制终结技的威力。）",
        "<g-b>开始：</g-b>每投注 1 报仇获得护甲 1。",
    ],
}

FLAVOR = {
    "021105": '"我将报仇……"',
    "021105b": '"你不配成为我传说的一部分。"',
    "0211": '"我将报仇……"',
}

FIGHTER = {
    "title": "圣凯尔布兰的继任者",
    "level": "初级",
    "fighting_styles": "强攻型",
}

for fn in sorted(os.listdir(DIR)):
    if not fn.endswith(".json"):
        continue
    p = os.path.join(DIR, fn)
    d = json.load(io.open(p, encoding="utf-8"))
    eid = d["id"]
    assert eid in NAME_ZH, (fn, eid)

    # 重建键序：name 之后紧跟 name_zh
    nd = {}
    for k, v in d.items():
        nd[k] = v
        if k == "name":
            nd["name_zh"] = NAME_ZH[eid]
    d = nd

    if eid in TEXT:
        eff = d["effects"]
        assert len(eff) == len(TEXT[eid]), (fn, len(eff), len(TEXT[eid]))
        for e, zh in zip(eff, TEXT[eid]):
            assert isinstance(e, dict) and "text" in e, fn
            e["text"] = zh
    if eid in FLAVOR:
        d["flavor"] = FLAVOR[eid]
    if eid == "0211":
        for k, v in FIGHTER.items():
            assert k in d, k
            d[k] = v

    io.open(p, "w", encoding="utf-8").write(json.dumps(d, ensure_ascii=False, indent=1) + "\n")
    print("WROTE", fn)
