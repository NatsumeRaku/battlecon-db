# -*- coding: utf-8 -*-
"""状态效果牌（status effect）角标定位：环状暗框模板匹配 + 内部填充配色。

状态牌版式：顶部卡名（全大写）、上部彩色修正块、中部偏左一个「深色框 + 单色图标」的
来源角标、下部括号说明。角标纵向位置逐卡浮动（实测 y 0.42~0.68），颜色与背景插画都能
骗过阈值法，唯一稳定特征是那个**近正方形、约卡宽 0.22~0.26 的暗色圆角框**。

因此做法固定为：暗度图（255-gray）上做环状方框模板多尺度匹配 → 取最高分框 →
内缩 18% 取填充中位色 → 色名。形状交给拼版目视（`--montage`），
因为六边形/五边形/八角星在 30px 尺度上 IoU 差距不足 0.05，机器不可靠。

用法：
    python status_badge.py --list names.txt --out badge.json --montage out_dir
"""
import argparse
import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
import cv2

NORM_W, NORM_H = 242, 372
SEARCH = (0.10, 0.38, 0.80, 0.72)   # 搜索窗（相对卡体）
BASE = 60                            # 环模板基准边长（归一卡宽 242 下）
SCALES = (0.80, 0.88, 0.95, 1.0, 1.06, 1.12, 1.20, 1.30)


def imread_u(path):
    buf = np.fromfile(path, dtype=np.uint8)
    return cv2.imdecode(buf, cv2.IMREAD_COLOR) if buf.size else None


def normalize(img):
    return cv2.resize(img, (NORM_W, NORM_H), interpolation=cv2.INTER_AREA)


def ring_tpl(n, thick):
    t = np.full((n, n), -0.35, np.float32)
    c = n / 2.0
    yy, xx = np.mgrid[0:n, 0:n]
    d = np.maximum(np.abs(xx - c + .5), np.abs(yy - c + .5))
    t[d > n * 0.48] = 0
    t[d > n * 0.48 - thick] = 1.0
    return t


def locate(img):
    gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY).astype(np.float32)
    sig = 255.0 - gray
    h, w = sig.shape
    x0, y0 = int(w * SEARCH[0]), int(h * SEARCH[1])
    win = sig[y0:int(h * SEARCH[3]), x0:int(w * SEARCH[2])]
    best = (-9.0, 0, 0, 0)
    for s in SCALES:
        n = int(round(BASE * s))
        t = cv2.resize(ring_tpl(n, max(3, int(round(6 * s)))), (n, n), interpolation=cv2.INTER_AREA)
        if win.shape[0] <= n or win.shape[1] <= n:
            continue
        r = cv2.matchTemplate(win, t, cv2.TM_CCOEFF_NORMED)
        _, mx, _, ml = cv2.minMaxLoc(r)
        if mx > best[0]:
            best = (float(mx), ml[0] + x0, ml[1] + y0, n)
    return best


def fill_color(img, x, y, n, inset=0.20):
    m = int(n * inset)
    roi = img[y + m:y + n - m, x + m:x + n - m]
    if roi.size == 0:
        return 'unknown', 0.0, 0.0
    hsv = cv2.cvtColor(roi, cv2.COLOR_BGR2HSV).reshape(-1, 3)
    # 取中部 60% 亮度像素，避开高光与描边
    v = hsv[:, 2]
    lo, hi = np.percentile(v, 20), np.percentile(v, 80)
    sel = hsv[(v >= lo) & (v <= hi)]
    if sel.size == 0:
        sel = hsv
    s = float(np.median(sel[:, 1]))
    vv = float(np.median(sel[:, 2]))
    if s < 55:
        name = 'white' if vv > 200 else 'silver' if vv > 150 else 'gray' if vv > 100 else 'black'
        return name, s, vv
    hue = float(np.median(sel[:, 0])) * 2
    for lo_, hi_, nm in ((335, 25, 'red'), (25, 45, 'orange'), (45, 70, 'yellow'),
                         (70, 165, 'green'), (165, 250, 'blue'), (250, 320, 'purple'), (320, 335, 'magenta')):
        ok = (lo_ <= hue < hi_) if lo_ < hi_ else (hue >= lo_ or hue < hi_)
        if ok:
            return nm, s, vv
    return 'unknown', s, vv


def montage(items, out_dir, per=12, cell=132):
    os.makedirs(out_dir, exist_ok=True)
    from PIL import Image, ImageDraw
    files = []
    for gi in range(0, len(items), per):
        grp = items[gi:gi + per]
        cols = 4
        rows = (len(grp) + cols - 1) // cols
        cnv = Image.new('RGB', (cell * cols, (cell + 26) * rows), (250, 250, 250))
        for i, it in enumerate(grp):
            b = it['badge']
            img = it['img']
            if b:
                pad = 5
                y1_ = max(0, b['y'] - pad)
                y2_ = min(img.shape[0], b['y'] + b['n'] + pad)
                x1_ = max(0, b['x'] - pad)
                x2_ = min(img.shape[1], b['x'] + b['n'] + pad)
                crop = img[y1_:y2_, x1_:x2_]
                im = Image.fromarray(cv2.cvtColor(crop, cv2.COLOR_BGR2RGB)).resize((cell, cell), Image.LANCZOS)
            else:
                im = Image.new('RGB', (cell, cell), (255, 190, 190))
            cx = (i % cols) * cell
            cy = (i // cols) * (cell + 26)
            cnv.paste(im, (cx, cy + 26))
            tag = it['id'] + ' ' + (b['color'][:5] if b else 'NONE')
            ImageDraw.Draw(cnv).text((cx + 3, cy + 7), tag, fill=(0, 0, 0))
        p = os.path.join(out_dir, f'badge_g{gi // per + 1:02d}.png')
        cnv.save(p)
        files.append(p)
    return files


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--list')
    ap.add_argument('--image', action='append', default=[])
    ap.add_argument('--out', required=True)
    ap.add_argument('--montage')
    ap.add_argument('--min-score', type=float, default=0.35)
    a = ap.parse_args()
    paths = list(a.image)
    if a.list:
        paths += [l.strip() for l in open(a.list, encoding='utf-8') if l.strip()]
    res, items = {}, []
    for p in paths:
        img = imread_u(p)
        if img is None:
            print('READFAIL', p)
            continue
        img = normalize(img)
        sc, x, y, n = locate(img)
        badge = None
        if sc >= a.min_score:
            cname, s, v = fill_color(img, x, y, n)
            badge = dict(x=x, y=y, n=n, score=round(sc, 3), color=cname,
                         sat=round(s, 1), val=round(v, 1))
        cid = os.path.basename(p)[:6]
        res[os.path.basename(p)] = badge
        items.append(dict(id=cid, path=p, img=img, badge=badge))
        if badge:
            print(f"{cid} {os.path.basename(p)[:40]:40s} score={sc:.3f} n={n:2d} "
                  f"({x},{y}) {cname:7s} S={s:.0f} V={v:.0f}")
        else:
            print(f"{cid} {os.path.basename(p)[:40]:40s} NONE (score={sc:.3f})")
    json.dump(res, open(a.out, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    if a.montage:
        print('montage:', montage(items, a.montage))


if __name__ == '__main__':
    main()
