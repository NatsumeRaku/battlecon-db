# -*- coding: utf-8 -*-
"""zh 树 Eligor 试点：本地 Qwen 初译 effects[].text / flavor；确定性字段不喂模型。
仅读 json-db/zh，草稿写 memory-pending/mt-draft-qwen/，不写库。
"""
import json, io, os, glob, urllib.request

ROOT = r"D:\Arkham Horror PSD\BattleConDB\battlecon-diy-zh"
SRC = os.path.join(ROOT, "json-db", "zh", "02DEV", "0211 Eligor Larington")
OUTD = os.path.join(ROOT, "memory-pending", "mt-draft-qwen")
os.makedirs(OUTD, exist_ok=True)

GLOSS = """你是《战链 BattleCON》卡牌效果翻译器。只输出译文，禁解释、禁元话语。
术语硬表（必须遵守）：Opponent=对手；Power=威力；Priority=速度；Range=距离；Guard=韧性；Armor=护甲；Stun=眩晕；Stun Immunity=眩晕免疫；Life=生命；Chip=削命；Force=能量；Base=招式；Style=风格；Finisher=终结技；beat=回合；this beat=本回合；next beat=下回合；printed=印刷的；Vengeance=报仇。
时点：Setup=初始设置；Ante=投注；Reveal=展示；Start=开始；Before=前置；Hit=命中；Damage=伤害；After=后置；End=结束；Recycle=循环；When=当；Whenever=每当。
动作：Advance=前进；Retreat=后退；Close=逼近；Push=推动；Pull=拉动；regain=回收；spend/use=消耗/使用；Deplete=消耗；anted=投注；Stun=眩晕。
规则：
1. 保留所有标签原样（<b> <o-b> <p-b> <bl-b> <g-b> <r-b> <i-sb> <i>），只译标签之间的文字。
2. 时点词+全角冒号放在对应标签内，如 <g-b>开始：</g-b>；<p-b>每当</p-b>只包「每当」二字。
3. 数字、符号（+X、+2、1-3、~）原样保留；数量词「1 报仇」「2 报仇」中间空一格。
4. 修正值短语整体入 <i-sb> 并逆序：<i-sb>+2 威力</i-sb>、<i-sb>+X 威力</i-sb>。
5. 句子用中文句号。不要翻译条件字段（不在输入里）。"""

def chat(u):
    req = urllib.request.Request("http://127.0.0.1:7711/v1/chat/completions",
        data=json.dumps({"model": "qwen", "messages": [
            {"role": "system", "content": GLOSS},
            {"role": "user", "content": "翻译：" + u}],
            "temperature": 0.1, "max_tokens": 320}).encode(),
        headers={"Content-Type": "application/json"})
    with urllib.request.urlopen(req, timeout=300) as r:
        return json.load(r)["choices"][0]["message"]["content"].strip()

rows = []
for p in sorted(glob.glob(os.path.join(SRC, "*.json"))):
    d = json.load(io.open(p, encoding="utf-8"))
    fn = os.path.basename(p)
    for i, e in enumerate(d.get("effects", [])):
        if isinstance(e, dict) and str(e.get("text", "")).strip():
            rows.append((fn, "text", i, e["text"]))
    if d.get("flavor"):
        rows.append((fn, "flavor", 0, d["flavor"]))

out = []
for i, (fn, field, idx, src) in enumerate(rows, 1):
    try:
        zh = chat(src)
    except Exception as ex:
        zh = "ERR " + str(ex)
    out.append({"file": fn, "field": field, "idx": idx, "en": src, "zh": zh})
    print(i, "/", len(rows), fn, "->", zh[:60].replace("\n", " "), flush=True)

p = os.path.join(OUTD, "draft-eligor.json")
io.open(p, "w", encoding="utf-8").write(json.dumps(out, ensure_ascii=False, indent=1))
print("DRAFT", p)
