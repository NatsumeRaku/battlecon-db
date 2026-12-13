# -*- coding: utf-8 -*-
"""五色风格角标识别（BattleCON style1~style5）。

映射（已视觉 + 全库 OCR 双重验证，465 张 100% 一致）：
    style1 = 红菱形
    style2 = 橙五边形
    style3 = 黄(黄绿)六边形
    style4 = 绿倒三角
    style5 = 蓝圆形

用法：
    import badge_style as B
    cid, shape, info = B.detect(card_rgb)   # card 为归一化后的 RGB ndarray
    print(B.LABEL[cid])                     # 打印颜色名

关键陷阱：角标区上方常有一条白色横条，若只按"饱和度 + 面积"筛选，
横条会以长宽比 2.4 左右胜出，被误判成图标（实测 465 张错 43 张）。
必须加长宽比过滤：图标本体接近方形，取 0.65~1.45。
"""
import numpy as np
import cv2

LABEL = {1: "红-菱形", 2: "橙-五边形", 3: "黄-六边形", 4: "绿-倒三角", 5: "蓝-圆形"}
SHAPE = {1: "diamond", 2: "pentagon", 3: "hexagon", 4: "tri-down", 5: "circle"}


def detect(card, roi_y=(0.005, 0.13), roi_x=(0.005, 0.14),
           ar_lo=0.65, ar_hi=1.45, min_area=60, min_fill=0.35):
    """识别左上角风格标。

    返回 (颜色编号 1~5 或 None, 形状名或 None, 诊断字符串)。
    """
    H, W = card.shape[:2]
    roi = card[int(H * roi_y[0]):int(H * roi_y[1]),
               int(W * roi_x[0]):int(W * roi_x[1])]
    hsv = cv2.cvtColor(roi, cv2.COLOR_RGB2HSV)
    h, s, v = hsv[:, :, 0].astype(int), hsv[:, :, 1], hsv[:, :, 2]
    mask = ((s > 130) & (v > 70)).astype(np.uint8)
    if mask.sum() < 30:
        return None, None, "无彩色"

    n, lab, stats, _ = cv2.connectedComponentsWithStats(mask, 8)
    cands = []
    for i in range(1, n):
        x, y, ww, hh, area = stats[i]
        ar = ww / max(hh, 1)
        if not (ar_lo <= ar <= ar_hi):
            continue          # 横条 / 竖条，不是图标
        if area < min_area:
            continue
        fill = area / (ww * hh)
        if fill < min_fill:
            continue
        cands.append((area, i, x, y, ww, hh, ar, fill))
    if not cands:
        return None, None, "无近方形图标"
    cands.sort(reverse=True)
    area, best_i, x, y, ww, hh, ar, fill = cands[0]
    comp = (lab[y:y + hh, x:x + ww] == best_i).astype(np.uint8)

    # 颜色：取连通域内色相中位数（OpenCV H 为 0~179，×2 得 0~358°）
    hs = h[y:y + hh, x:x + ww][comp > 0]
    if len(hs) == 0:
        return None, None, "无色相"
    hm = float(np.median(hs)) * 2

    if hm >= 330 or hm < 18:
        cid = 1
    elif hm < 45:
        cid = 2
    elif hm < 88:
        cid = 3
    elif hm < 162:
        cid = 4
    else:
        cid = 5

    # 形状（仅用于人工核对，判类以颜色为准）
    cnts, _ = cv2.findContours(comp, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
    cnt = max(cnts, key=cv2.contourArea)
    peri = cv2.arcLength(cnt, True)
    approx = cv2.approxPolyDP(cnt, 0.045 * peri, True)
    nv = len(approx)
    if ar > 1.25 and nv <= 5:
        shape = "tri-down"
    elif nv <= 4:
        shape = "diamond"
    elif nv == 5:
        shape = "pentagon"
    elif nv == 6:
        shape = "hexagon"
    else:
        shape = "circle" if fill > 0.72 else f"poly{nv}"

    return cid, shape, f"hue={hm:.0f} nv={nv} ar={ar:.2f} fill={fill:.2f}"


def body(path, base_w=349):
    """载入卡图并归一化卡体宽度（先按内容外接框裁剪）。"""
    from PIL import Image
    a = np.asarray(Image.open(path).convert("RGB"))
    g = cv2.cvtColor(a, cv2.COLOR_RGB2GRAY)
    c = g > 28
    rows = np.where(c.mean(axis=1) > 0.15)[0]
    cols = np.where(c.mean(axis=0) > 0.15)[0]
    if len(rows) == 0 or len(cols) == 0:
        return a
    card = a[rows.min():rows.max() + 1, cols.min():cols.max() + 1]
    h, w = card.shape[:2]
    if base_w and w != base_w:
        card = cv2.resize(card, (base_w, max(1, int(h * base_w / w))),
                          interpolation=cv2.INTER_LANCZOS4)
    return card


if __name__ == "__main__":
    import os
    import sys
    sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
    import card_scan
    import re

    print("=== 五色风格角标全库校验 ===\n")
    ok = bad = 0
    fails = []
    for series, role, rd in card_scan.iter_role_dirs():
        for f in card_scan.iter_files(rd):
            if "_style" not in f or "reference" in f:
                continue
            m = re.search(r"_style(\d)_", f)
            if not m:
                continue
            label = int(m.group(1))
            cid, shape, info = detect(body(os.path.join(rd, f)))
            if cid == label:
                ok += 1
            else:
                bad += 1
                if len(fails) < 10:
                    fails.append((series, role, f, label, cid, shape, info))
    print(f"总数 {ok + bad}  正确 {ok}  错误 {bad}  "
          f"准确率 {ok / max(ok + bad, 1) * 100:.1f}%")
    for s, r, f, lb, cid, sh, info in fails:
        print(f"  {s}/{r} {f} 文件={lb} 判={cid} {sh} {info}")