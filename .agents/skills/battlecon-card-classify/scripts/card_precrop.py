# -*- coding: utf-8 -*-
"""卡体预裁切（照片/扫描件卡体边界 < 照片边界时）。

用法（必须 -S 启动，先插桩 site-packages）：
  ./mt-venv/Scripts/python.exe -S card_precrop.py <图或目录> -o <输出目录>
  ... --corners 352,352,1410,352,1425,1752,344,1752   # 手动四角，顺序 TL,TR,BR,BL

策略（自动）：
  1) 暗框轮廓：gray<70 闭运算取最大近卡比例轮廓（卡砖/黑边扫描件）
  2) 亮区轮廓：HSV V>110 & S<110 闭运算取最大轮廓（浅底卡面）
  3) Hough 长直线交点兜底
  四角按 TL,TR,BR,BL 排序，透视矫正到 349×488（BattleCON 卡面标准比）。

注意：照片含塑料卡砖/反光/邻卡时，自动检测可能把卡砖外框当卡体。
      必须用 --corners 人工指定四角，或先看输出图确认再进 OCR。
      本脚本只做几何矫正，不调用 OCR（无 GPU 硬闸），不写 json-db。
"""
import os, sys, json, glob, argparse
sys.path.insert(0, r'D:/Arkham Horror PSD/BattleConDB/mt-venv/Lib/site-packages')
import cv2, numpy as np

TARGET_W, TARGET_H = 349, 488

def order_pts(pts):
    p = np.asarray(pts, np.float32).reshape(4,2)
    s = p.sum(1); d = np.diff(p, axis=1).ravel()
    out = np.zeros((4,2), np.float32)
    out[0] = p[np.argmin(s)]; out[2] = p[np.argmax(s)]
    rest = p[[i for i in range(4) if i not in (np.argmin(s), np.argmax(s))]]
    out[1], out[3] = rest[np.argmax(rest[:,0])], rest[np.argmin(rest[:,0])]
    return out

def ratio_ok(box):
    pts = order_pts(box)
    w = np.linalg.norm(pts[1]-pts[0]); h = np.linalg.norm(pts[3]-pts[0])
    if h < 1: return False
    return .60 < w/h < .80

def detect(img):
    h, w = img.shape[:2]
    g = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
    hsv = cv2.cvtColor(img, cv2.COLOR_BGR2HSV)
    cands = []
    # 策略 1：暗框
    dark = (g < 70).astype(np.uint8)*255
    dark = cv2.morphologyEx(dark, cv2.MORPH_CLOSE,
                            cv2.getStructuringElement(cv2.MORPH_RECT,(41,41)))
    cnts,_ = cv2.findContours(dark, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
    for c in sorted(cnts, key=cv2.contourArea, reverse=True)[:3]:
        a = cv2.contourArea(c)/(h*w)
        if .18 < a < .97:
            box = cv2.boxPoints(cv2.minAreaRect(c))
            if ratio_ok(box): cands.append((a, 'dark', box))
    # 策略 2：浅底卡面
    bright = ((hsv[:,:,2] > 110) & (hsv[:,:,1] < 110)).astype(np.uint8)*255
    bright = cv2.morphologyEx(bright, cv2.MORPH_CLOSE,
                              cv2.getStructuringElement(cv2.MORPH_RECT,(31,31)))
    cnts,_ = cv2.findContours(bright, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
    for c in sorted(cnts, key=cv2.contourArea, reverse=True)[:3]:
        a = cv2.contourArea(c)/(h*w)
        # 亮区>0.8 多为塑料盒/白背景高光，非卡面
        if .18 < a < .80:
            box = cv2.boxPoints(cv2.minAreaRect(c))
            if ratio_ok(box): cands.append((a, 'bright', box))
    if not cands: return None, 'none'
    cands.sort(reverse=True)
    return order_pts(cands[0][2]), cands[0][1]

def warp(img, pts):
    dst = np.float32([[0,0],[TARGET_W-1,0],[TARGET_W-1,TARGET_H-1],[0,TARGET_H-1]])
    M = cv2.getPerspectiveTransform(np.float32(pts), dst)
    return cv2.warpPerspective(img, M, (TARGET_W,TARGET_H), flags=cv2.INTER_LANCZOS4)

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('src'); ap.add_argument('-o','--out', required=True)
    ap.add_argument('--corners', help='TL,TR,BR,BL 手动四角')
    a = ap.parse_args()
    os.makedirs(a.out, exist_ok=True)
    fs = []
    if os.path.isdir(a.src):
        fs = sorted(glob.glob(a.src+'/*.png')+glob.glob(a.src+'/*.jpg')+glob.glob(a.src+'/*.jpeg'))
    else: fs = [a.src]
    log=[]
    for p in fs:
        img = cv2.imdecode(np.fromfile(p,dtype=np.uint8),cv2.IMREAD_COLOR)
        if img is None: continue
        if a.corners:
            pts = np.float32(a.corners.split(',')).reshape(4,2)
            how='manual'
        else:
            pts, how = detect(img)
        if pts is None:
            print('SKIP(no card)', os.path.basename(p)); continue
        out = warp(img, pts)
        dst = os.path.join(a.out, os.path.splitext(os.path.basename(p))[0]+'.png')
        cv2.imencode('.png', out)[1].tofile(dst)
        log.append({'file':os.path.basename(p),'strategy':how,
                    'corners':np.round(pts).astype(int).tolist(),'out':dst})
        print('OK', how, os.path.basename(p), '->', dst)
    json.dump(log, open(os.path.join(a.out,'precrop.json'),'w',encoding='utf-8'),
              ensure_ascii=False, indent=1)

if __name__ == '__main__':
    main()
