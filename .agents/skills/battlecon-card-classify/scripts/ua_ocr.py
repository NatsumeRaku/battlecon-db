# -*- coding: utf-8 -*-
"""Unique Ability 卡面逐词 OCR。

整图检测 → 行聚类（修 TTS 切图的行内乱序）→ 墨迹投影切词 → 单词重识别 → 词色
→ 输出 _work/ua_props.json（每卡的行、词、颜色、y 相对位置）。

参数与阈值全部写死在下面（与 references/ua-ocr.md 一一对应），改前先读文档。

用法（必须用 mt-venv 的 python 并加 -S）：
    ./mt-venv/Scripts/python.exe -S scripts/ua_ocr.py --scan        # 建图/库对账清单
    ./mt-venv/Scripts/python.exe -S scripts/ua_ocr.py               # 全量
    ./mt-venv/Scripts/python.exe -S scripts/ua_ocr.py --ids 0101,0102
    ./mt-venv/Scripts/python.exe -S scripts/ua_ocr.py --shard 0 --n 4  # 4 进程并行
环境变量 BCDB_ROOT 指向 BattleConDB 根目录。
"""
import glob
import json
import os
import re
import sys

ROOT = os.environ.get("BCDB_ROOT", r"D:\Arkham Horror PSD\BattleConDB")
WORK = os.path.join(ROOT, "_work")
DB = os.path.join(ROOT, "battlecon-diy-zh", "json-db", "en")
TTS = os.path.join(ROOT, "tts_card", "cards", "sliced_by_code")
CFG = os.path.join(WORK, "rapid_gpu.yaml")

sys.path.insert(0, WORK)
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import ocr_gpu  # 必须先导入：它把 site-packages 与 nvidia DLL 目录塞进环境  # noqa: E402
import numpy as np  # noqa: E402
import cv2  # noqa: E402

# 时点词 -> 规范名 + 允许的实拍色。首个匹配即停，顺序不能改（limited ante 必须在 ante 前）。
KW = [
    (r"^limited\s+ante\b", "Ante (Limited)", {"orange"}),
    (r"^ante\b", "Ante", {"orange"}),
    (r"^on\s+hit\b", "Hit", {"red"}),
    (r"^on\s+damage\b", "Damage", {"red"}),
    (r"^hit\b", "Hit", {"red"}),
    (r"^damage\b", "Damage", {"red"}),
    (r"^setup\b", "Setup", {"black", "gray"}),
    (r"^reveal\b", "Reveal", {"gray", "black"}),
    (r"^start\b", "Start", {"green"}),
    (r"^before\b", "Before", {"blue"}),
    (r"^after\b", "After", {"blue"}),
    (r"^end\b", "End", {"green", "black", "gray"}),
    (r"^recycle\b", "Recycle", {"gray", "black"}),
    (r"^ongoing\b", "Ongoing", {"black", "gray"}),
    (r"^whenever\b", "Whenever", {"purple"}),
    (r"^when\b", "When", {"purple"}),
]
PUNCT = re.compile(r"^[.,;:!?)\]%]+$")


def scan_inventory():
    """列举 en 库角色目录与 tts 里对应的 UA 卡图，写 _work/ua_inventory.json。"""
    rows = []
    imgs = {}
    for p in glob.glob(os.path.join(TTS, "*", "*", "*unique_ability*")):
        imgs.setdefault(os.path.basename(os.path.dirname(p))[:4], []).append(p)
    for series in sorted(os.listdir(DB)):
        sp = os.path.join(DB, series)
        if not os.path.isdir(sp):
            continue
        for name in sorted(os.listdir(sp)):
            m = re.match(r"^(\d{4})\s+(.+)$", name)
            if not m:
                continue
            path = os.path.join(sp, name)
            rows.append({
                "series": series, "id": m.group(1), "name": m.group(2),
                "has_ua_json": os.path.exists(os.path.join(path, "unique_ability.json")),
                "ua_imgs": imgs.get(m.group(1), []),
                "comps": [os.path.basename(f) for f in glob.glob(os.path.join(path, "*.json"))
                          if "配件" in os.path.basename(f)],
            })
    json.dump(rows, open(os.path.join(WORK, "ua_inventory.json"), "w", encoding="utf-8"),
              ensure_ascii=False, indent=1)
    no_img = [r["id"] for r in rows if not r["ua_imgs"]]
    multi = [(r["id"], len(r["ua_imgs"])) for r in rows if len(r["ua_imgs"]) > 1]
    print("角色 %d，无UA图 %d %s，多UA图 %s" % (len(rows), len(no_img), no_img, multi))


def word_color(img, box):
    """单词墨色：先定墨迹（比局部背景暗），再看墨迹里彩色像素占比与色相。

    灰色实拍偏亮、蓝色偏暗，所以底色基准取局部 p92 而不是全局常数。
    """
    x0, y0, x1, y1 = [int(v) for v in box]
    patch = img[max(0, y0):y1, max(0, x0):x1]
    if patch.size == 0:
        return None
    hsv = cv2.cvtColor(patch, cv2.COLOR_BGR2HSV).astype(float)
    h, s, v = hsv[..., 0], hsv[..., 1] / 255.0, hsv[..., 2] / 255.0
    bgv = float(np.percentile(v, 92))
    mask = v < max(0.42, 0.86 * bgv)
    if mask.sum() < 6:
        return None
    col = mask & (v > 0.15) & (s > 0.42)
    frac = float(col.sum()) / float(mask.sum())
    vmed = float(np.median(v[mask]))
    if frac < 0.05 or col.sum() < 12:
        return "black" if vmed < 0.32 else "gray"
    hv = float(np.median(h[col]))
    if hv < 8 or hv > 170:
        return "red"
    if hv < 25:
        return "orange"
    if hv < 45:
        return "yellow"
    if hv < 85:
        return "green"
    if hv < 140:
        return "blue"
    return "purple"


def ink_words(img, box, gap_px):
    """行内按纵向墨迹投影切词。间距 ≥ gap_px（约 1.1% 卡宽）才算词边界。"""
    x0, y0, x1, y1 = [int(v) for v in box]
    x0, y0 = max(0, x0 - 2), max(0, y0 - 2)
    x1, y1 = min(img.shape[1], x1 + 2), min(img.shape[0], y1 + 2)
    crop = img[y0:y1, x0:x1]
    if crop.size == 0:
        return []
    gray = cv2.cvtColor(crop, cv2.COLOR_BGR2GRAY)
    bg = np.percentile(gray, 75)
    mask = gray < (bg - 45)
    colv = mask.sum(0)
    th = max(1, int(0.02 * mask.shape[0]))
    empty = colv <= th
    segs, start = [], None
    for i, e in enumerate(empty):
        if e and start is None:
            start = i
        elif not e and start is not None:
            segs.append((start, i))
            start = None
    if start is not None:
        segs.append((start, len(empty)))
    words, cur0 = [], 0
    for a, b in segs:
        if b - a >= gap_px and a > 0 and b < len(empty):
            words.append((cur0, a))
            cur0 = b
    words.append((cur0, len(empty)))
    out = []
    for a, b in words:
        sub = mask[:, a:b]
        if sub.sum() < 8:
            continue
        ys = np.where(sub.any(1))[0]
        out.append([x0 + a, y0 + int(ys[0]), x0 + b, y0 + int(ys[-1]) + 1])
    return out


def rec_word(ocr, img, box, scale=3):
    """单词重识别：只跑 rec（关 det/cls），放大 3 倍三次插值。"""
    x0, y0, x1, y1 = box
    crop = img[max(0, y0 - 2):y1 + 2, max(0, x0 - 2):x1 + 2]
    if crop.size == 0:
        return ""
    crop = cv2.resize(crop, None, fx=scale, fy=scale, interpolation=cv2.INTER_CUBIC)
    r, _ = ocr(crop, use_det=False, use_cls=False)
    return str(r[0][0]).strip() if r else ""


def line_cluster(boxes, img_h):
    """按 y 中心聚类成行、行内按 x 排序。TTS 切图会把同一行的词打乱，必须靠 x 重排。"""
    items = []
    for box, txt, sc in boxes:
        x0 = min(p[0] for p in box)
        y0 = min(p[1] for p in box)
        x1 = max(p[0] for p in box)
        y1 = max(p[1] for p in box)
        items.append({"x0": x0, "y0": y0, "x1": x1, "y1": y1,
                      "yc": (y0 + y1) / 2.0, "h": y1 - y0, "text": txt, "sc": sc})
    if not items:
        return []
    med_h = float(np.median([i["h"] for i in items]))
    items.sort(key=lambda z: (z["yc"], z["x0"]))
    lines, cur = [], [items[0]]
    for it in items[1:]:
        if abs(it["yc"] - np.mean([c["yc"] for c in cur])) <= max(6.0, 0.45 * med_h):
            cur.append(it)
        else:
            lines.append(cur)
            cur = [it]
    lines.append(cur)
    out = []
    for ln in lines:
        ln.sort(key=lambda z: z["x0"])
        out.append({"x0": min(z["x0"] for z in ln), "x1": max(z["x1"] for z in ln),
                    "y0": min(z["y0"] for z in ln), "y1": max(z["y1"] for z in ln),
                    "yc": float(np.mean([z["yc"] for z in ln])), "parts": ln})
    out.sort(key=lambda z: z["yc"])
    return out


def join_tokens(tokens):
    s = ""
    for t in tokens:
        if not s:
            s = t
        elif PUNCT.match(t) or t in (")", "]"):
            s += t
        elif s.endswith("("):
            s += t
        else:
            s += " " + t
    return s


def analyze(path, ocr):
    img = cv2.imdecode(np.fromfile(path, dtype=np.uint8), cv2.IMREAD_COLOR)
    h, w = img.shape[:2]
    gap_px = max(3, int(round(0.011 * w)))
    res, _ = ocr(img)
    rows = []
    for ln in line_cluster(res or [], h):
        toks = []
        for p in ln["parts"]:
            for wb in ink_words(img, (p["x0"], p["y0"], p["x1"], p["y1"]), gap_px):
                t = rec_word(ocr, img, wb)
                if not t:
                    # 破折号切不出墨迹：细长且高度远小于行高的空白段补 "-"
                    bw, bh = wb[2] - wb[0], wb[3] - wb[1]
                    if bw >= 1.4 * max(bh, 1) and bh <= 0.30 * (ln["y1"] - ln["y0"] + 1):
                        t = "-"
                    else:
                        continue
                toks.append({"t": t, "c": word_color(img, wb) or "?",
                             "x": wb[0], "box": [int(v) for v in wb]})
        if not toks:
            text = ln["parts"][0]["text"].strip()
            toks = [{"t": text, "c": "?", "x": ln["x0"],
                     "box": [int(ln["x0"]), int(ln["y0"]), int(ln["x1"]), int(ln["y1"])]}]
        rows.append({"text": join_tokens([t["t"] for t in toks]),
                     "y": int(ln["y0"]), "h": int(ln["y1"] - ln["y0"]),
                     "y_rel": round(ln["y0"] / h, 3), "x0": int(ln["x0"]),
                     "tokens": toks, "score": round(float(ln["parts"][0]["sc"]), 2),
                     # raw_line 保留整行级识别结果，用于和词级结果互相校验
                     "raw_line": " ".join(p["text"] for p in ln["parts"])})
    return {"size": [w, h], "lines": rows}


def main():
    if "--scan" in sys.argv:
        return scan_inventory()
    inv_path = os.path.join(WORK, "ua_inventory.json")
    if not os.path.exists(inv_path):
        return scan_inventory()
    rows = json.load(open(inv_path, encoding="utf-8"))
    only = None
    if "--ids" in sys.argv:
        only = set(sys.argv[sys.argv.index("--ids") + 1].split(","))
    todo = [r for r in rows if r["ua_imgs"] and (not only or r["id"] in only)]
    shard, nsh = 0, 1
    if "--shard" in sys.argv:
        shard = int(sys.argv[sys.argv.index("--shard") + 1])
        nsh = int(sys.argv[sys.argv.index("--n") + 1])
        todo = [r for i, r in enumerate(todo) if i % nsh == shard]
    ocr = ocr_gpu.make_ocr(CFG)
    print("providers", ocr_gpu.active_providers(ocr))
    out = []
    for r in todo:
        a = analyze(r["ua_imgs"][0], ocr)
        a.update({"id": r["id"], "name": r["name"], "series": r["series"],
                  "file": os.path.basename(r["ua_imgs"][0])})
        out.append(a)
        print("[%s] %s lines=%d" % (r["id"], r["name"], len(a["lines"])), flush=True)
    suffix = "" if nsh == 1 else "_shard%d" % shard
    outp = os.path.join(WORK, "ua_props%s.json" % suffix)
    json.dump(out, open(outp, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print("done", len(out), outp)


if __name__ == "__main__":
    main()
