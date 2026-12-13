# -*- coding: utf-8 -*-
"""卡名 GPU 读取器：单倍率 8× + CUDA，替代 title_final 的 8 倍率 × 2 引擎 CPU 方案。

title_final.read_title 实测会跑 8 个放大倍率 × 2 个引擎 = 16 次推理/张；
其中 12×/8× 结果一致，5× 以下基本是噪声，故单取 8× 足够。
"""
import os, sys, re, difflib
import cv2
import numpy as np

sys.path.insert(0, r'C:/Users/Natsume/.workbuddy/skills/battlecon-card-classify/scripts')
sys.path.insert(0, r'D:/Arkham Horror PSD/BattleConDB/_work')
import ocr_gpu

CFG = r'D:/Arkham Horror PSD/BattleConDB/_work/rapid_gpu_title.yaml'
_ocr = None


def get_ocr():
    global _ocr
    if _ocr is None:
        _ocr = ocr_gpu.make_ocr(CFG)
    return _ocr


def providers():
    return ocr_gpu.active_providers(get_ocr())


def title_zone(card, is_style, wide=False):
    """风格卡标题在右列、招式在左列。wide=True 时放宽到整幅上半，用于定位失败兜底。"""
    H, W = card.shape[:2]
    if wide:
        return card[int(H * 0.002):int(H * 0.13), int(W * 0.02):int(W * 0.999)]
    if is_style:
        return card[int(H * 0.002):int(H * 0.118), int(W * 0.30):int(W * 0.999)]
    return card[int(H * 0.004):int(H * 0.126), int(W * 0.02):int(W * 0.66)]


def read_raw(card, is_style, up=8, wide=False):
    zone = title_zone(card, is_style, wide)
    if zone is None or zone.size == 0:
        return []
    big = cv2.resize(zone, (zone.shape[1] * up, zone.shape[0] * up), interpolation=cv2.INTER_CUBIC)
    r, _ = get_ocr()(big)
    if not r:
        return []
    out = []
    for item in r:
        t = re.sub(r'[^A-Za-z ]', '', item[1]).strip().upper()
        if len(t) >= 3:
            out.append(t)
    return out


def read_title(card, is_style, up=8):
    """正常窗口读不到时自动退到整幅上半再读一次。"""
    t = read_raw(card, is_style, up)
    if not t:
        t = read_raw(card, is_style, up, wide=True)
    return t


def match_title(cands_text, pool):
    if not cands_text or not pool:
        return None, 0.0
    best, bestsc = None, 0.0
    for c in pool:
        cu = re.sub(r'[^A-Za-z]', '', str(c)).upper()
        if not cu:
            continue
        sc = 0.0
        for t in cands_text:
            tt = re.sub(r'[^A-Za-z]', '', t).upper()
            r = difflib.SequenceMatcher(None, tt, cu).ratio()
            if abs(len(tt) - len(cu)) > 3:
                r *= 0.85
            if r > sc:
                sc = r
        if sc > bestsc:
            bestsc, best = sc, c
    return best, round(bestsc, 3)


def norm_card(path, width=349):
    img = cv2.imdecode(np.fromfile(path, dtype=np.uint8), cv2.IMREAD_COLOR)
    if img is None:
        raise IOError(path)
    h, w = img.shape[:2]
    return cv2.resize(img, (width, int(round(h * width / w))), interpolation=cv2.INTER_LANCZOS4)


if __name__ == '__main__':
    import glob, time
    print('providers:', providers())
    ps = sorted(glob.glob(r'D:/Arkham Horror PSD/BattleConDB/tts_card/cards/sliced_by_code/05WAN/0509 Wendy Thrystle/*style*'))[:6]
    t0 = time.time()
    for p in ps:
        c = norm_card(p)
        print(os.path.basename(p)[:40], read_title(c, True)[:3])
    dt = time.time() - t0
    print(f'{len(ps)} 张 {dt:.2f}s  ({dt/max(1,len(ps)):.3f}s/张)')
