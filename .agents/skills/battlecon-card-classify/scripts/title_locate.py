# -*- coding: utf-8 -*-
"""卡名模板滑窗自定位（BattleCON 卡面标题识别）。

为什么不 OCR：卡名用艺术字体（ANGRYBLU.TTF 一类），字体连字与字距会让 OCR
丢字母（STINGING 读成 STNGNG）。但字形轮廓稳定，正适合模板匹配。

为什么不猜坐标：卡名纵向位置逐卡浮动（实测 y 在卡体 4%~13%），任何固定
比例窗口都会抓到数值条或插画。让渲染模板滑窗自己找到位置。

用法：
    import title_locate as T
    card = T.body(path)
    name, score, pos = T.identify(card, ["Burrowing", "Biting", "Stinging"])
"""
import os
import numpy as np
import cv2
from PIL import Image, ImageDraw, ImageFont

# 字体路径：需与本图包卡面所用艺术字体一致，按实际项目修改
FONT = os.environ.get("BATTLECON_TITLE_FONT", "")

_font_cache = {}
_render_cache = {}


def _get_font(size=220):
    if size in _font_cache:
        return _font_cache[size]
    if not FONT or not os.path.exists(FONT):
        raise FileNotFoundError(
            "未配置卡名字体。请设置环境变量 BATTLECON_TITLE_FONT 指向卡面所用字体文件"
            "（BattleCON 官方图包为 ANGRYBLU.TTF）。")
    f = ImageFont.truetype(FONT, size)
    _font_cache[size] = f
    return f


def body(path, base_w=349):
    """载入卡图，按内容外接框裁剪后归一化卡体宽度。"""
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


def render(text):
    """把候选名渲染成黑字白底，裁到字迹外接框，返回灰度 ndarray。"""
    if text in _render_cache:
        return _render_cache[text]
    im = Image.new("L", (4000, 520), 255)
    ImageDraw.Draw(im).text((30, 90), str(text), font=_get_font(220), fill=0)
    a = np.asarray(im)
    ys, xs = np.where(a < 190)
    if len(ys) == 0:
        _render_cache[text] = None
        return None
    t = a[ys.min():ys.max() + 1, xs.min():xs.max() + 1]
    _render_cache[text] = t
    return t


def search(card, cand_names, y_range=(0.010, 0.150),
           h_range=(0.055, 0.105), h_step=0.006, topk=5):
    """在上部区域全宽滑窗搜索卡名，返回 [(分数, 名称, 位置信息)]。

    h_range 下限 0.055 是硬约束：允许更小尺寸时模板会缩到极小骗高分，
    实测出现过 41x13 的假匹配。
    """
    H, W = card.shape[:2]
    y_lo, y_hi = int(H * y_range[0]), int(H * y_range[1])
    roi = cv2.cvtColor(card[y_lo:y_hi], cv2.COLOR_RGB2GRAY).astype(np.float32)
    rh, rw = roi.shape
    if rh < 10 or rw < 10:
        return []

    out = []
    for name in cand_names:
        tpl = render(name)
        if tpl is None:
            continue
        best = (-1, None)
        for hfrac in np.arange(h_range[0], h_range[1], h_step):
            th = int(H * hfrac)
            if th < 8 or th > rh:
                continue
            tw = int(round(tpl.shape[1] * th / tpl.shape[0]))
            if tw < 8 or tw > rw:
                continue
            t = cv2.resize(tpl, (tw, th),
                           interpolation=cv2.INTER_AREA).astype(np.float32)
            r = cv2.matchTemplate(roi, t, cv2.TM_CCOEFF_NORMED)
            _, mx, _, mxloc = cv2.minMaxLoc(r)

            # 宽度合理性惩罚：太窄/太宽的候选基本不可能是本卡卡名
            wr = tw / W
            if wr < 0.18:
                mx *= 0.72
            elif wr > 0.78:
                mx *= 0.88

            # 墨迹密度一致性：短词只蹭到长标题局部时，密度差异会很大
            px, py = mxloc
            patch = roi[py:py + th, px:px + tw]
            if patch.size and patch.shape == t.shape:
                ink_p = (patch < 110).mean()
                ink_t = (t < 110).mean()
                if ink_t > 0.01:
                    cov = min(ink_p, ink_t) / max(ink_p, ink_t)
                    mx *= (0.70 + 0.30 * cov)

            if mx > best[0]:
                best = (mx, {"x": px, "y": py + y_lo, "w": tw, "h": th,
                             "h_frac": round(float(hfrac), 3)})
        if best[1] is not None:
            out.append((round(best[0], 3), name, best[1]))
    out.sort(reverse=True)
    return out[:topk]


def identify(card, cand_names):
    """返回 (最佳名, 分数, 位置)。无候选中选时返回 (None, 0.0, None)。"""
    res = search(card, cand_names)
    if not res:
        return None, 0.0, None
    return res[0][1], res[0][0], res[0][2]


if __name__ == "__main__":
    import sys
    sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
    import card_scan

    CASES = [
        ("WAR/Cadenza", "cadenza_style1_29_11_face.jpg",
         ["Hydraulic", "Mechanical", "Battery", "Clockwork", "Grapnel"], "Hydraulic"),
        ("WAR/Cadenza", "cadenza_unique_base_04_11_face.jpg", ["Press"], "Press"),
        ("FAT/Alumis", "alumis_style1_03_56_face.jpg",
         ["Arcane", "Sinister", "Ghastly", "Horrific", "Tenebrous"], "Arcane"),
        ("DEV/Kaija Septie Salix", "kaija_septie_salix_style1_15_31_face.jpg",
         ["Burrowing", "Biting", "Stinging", "Swarming", "Parasitic"], "Burrowing"),
        ("DEV/Kaija Septie Salix", "kaija_septie_salix_unique_base_06_34_face.jpg",
         ["Mandibles"], "Mandibles"),
        ("TRI/Amon Elcela", "amon_elcela_style1_11_01_face.jpg",
         ["High Alert", "Regulation", "Deflection", "Containment", "Impenetrable"],
         "High Alert"),
        ("WAN/Kai Omekai", "kai_omekai_style1_08_26_face.png",
         ["Complex", "Secret", "Hidden", "Mysterious", "Strange"], "Complex"),
        ("SLO/Eliza", "eliza_style1_16_21_face.jpg",
         ["Literary", "Exhaustive", "Indexing", "Serial", "Anthology"], "Literary"),
    ]
    print("=== 卡名模板滑窗自定位（跨系列自检）===\n")
    ok = tot = 0
    for folder, f, pool, truth in CASES:
        p = os.path.join(card_scan.BASE, folder, f)
        if not os.path.exists(p):
            print(f"跳过（文件不存在）{f}")
            continue
        tot += 1
        name, sc, info = identify(body(p), pool)
        good = (name or "").lower() == truth.lower()
        if good:
            ok += 1
        mark = "OK " if good else "FAIL"
        print(f"[{mark}] {f[:36]:38s} 判={str(name):14s} 分={sc}  真值={truth}")
        if info:
            print(f"         位置 x={info['x']} y={info['y']} "
                  f"{info['w']}x{info['h']}")
    print(f"\n=== {ok}/{tot} ===")
    if tot and ok == tot:
        print("全部正确。不同系列分数区间不同，按相对排序取最高分，不要用统一阈值。")