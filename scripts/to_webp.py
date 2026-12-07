"""把立绘 JPEG 批量转 WebP（可重跑）。

用法：
    python _plans/scripts/to_webp.py <源目录> <目标目录> [--q 92] [--keep-jpg]

- 默认 q=92：卡面会做放大与黑白滤镜，留一点码率余量给渐变。
- 源目录里非 jpg 跳过；目标同名 .webp。
- 转换后打印总量对比。
"""
import argparse
import glob
import os

from PIL import Image


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("src")
    ap.add_argument("dst")
    ap.add_argument("--q", type=int, default=92)
    ap.add_argument("--keep-jpg", action="store_true", help="保留源目录里的 jpg（默认不动源）")
    a = ap.parse_args()

    os.makedirs(a.dst, exist_ok=True)
    src_total = dst_total = n = 0
    for p in sorted(glob.glob(os.path.join(a.src, "*.jpg")) + glob.glob(os.path.join(a.src, "*.png"))):
        im = Image.open(p).convert("RGB")
        out = os.path.join(a.dst, os.path.splitext(os.path.basename(p))[0] + ".webp")
        im.save(out, "WEBP", quality=a.q, method=6)
        src_total += os.path.getsize(p)
        dst_total += os.path.getsize(out)
        n += 1
    print(f"{n} 张  {src_total/1048576:.1f}MB -> {dst_total/1048576:.1f}MB  q={a.q}")


if __name__ == "__main__":
    main()
