# -*- coding: utf-8 -*-
"""卡名条拼图实读：把多个卡图的顶部卡名条纵向拼成一张大图，一次读完所有卡名。

用法：
  python -S title_montage.py <目录> [输出名] [--ratio-top 0.04] [--ratio-bot 0.13]

必须用 -S 启动，并先把 nvidia 三个 bin 目录加入 PATH（见 ocr-scan.md §二）。
"""
import sys
import os

sys.path.insert(0, r"D:\Arkham Horror PSD\BattleConDB\mt-venv\Lib\site-packages")

import numpy as np
import cv2

TOP = 0.04
BOT = 0.13
WIDTH = 880
BAR_H = 28
LABEL_LEN = 26


def build(src_dir, out_name="titles.png", top=TOP, bot=BOT):
    files = sorted(f for f in os.listdir(src_dir)
                   if os.path.splitext(f)[1].lower() in (".png", ".jpg", ".jpeg"))
    if not files:
        print("无图片:", src_dir)
        return None
    imgs = []
    for f in files:
        p = os.path.join(src_dir, f)
        img = cv2.imdecode(np.fromfile(p, dtype=np.uint8), cv2.IMREAD_COLOR)
        if img is None:
            print("读取失败:", f)
            continue
        h, w = img.shape[:2]
        c = img[int(top * h):int(bot * h), 0:int(0.88 * w)]
        if c.size == 0:
            continue
        big = cv2.resize(c, (WIDTH, max(1, int(c.shape[0] * WIDTH / c.shape[1]))),
                         interpolation=cv2.INTER_CUBIC)
        bar = np.full((BAR_H, WIDTH, 3), 255, np.uint8)
        cv2.putText(bar, f[:LABEL_LEN], (4, BAR_H - 7),
                    cv2.FONT_HERSHEY_SIMPLEX, 0.6, (0, 0, 255), 2)
        imgs.append(bar)
        imgs.append(big)
    if not imgs:
        return None
    out = np.vstack(imgs)
    fp = os.path.join(src_dir, out_name)
    cv2.imencode(".png", out)[1].tofile(fp)
    print("拼图: %s  %d 张  %s" % (fp, len(files), out.shape))
    return fp


if __name__ == "__main__":
    if len(sys.argv) < 2:
        print(__doc__)
        raise SystemExit(1)
    d = sys.argv[1]
    name = sys.argv[2] if len(sys.argv) > 2 else "titles.png"
    build(d, name)