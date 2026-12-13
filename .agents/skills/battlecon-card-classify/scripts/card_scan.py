# -*- coding: utf-8 -*-
"""卡图库枚举模块：所有分类流程的统一入口。

用法：
    import card_scan
    for series, role, dirpath in card_scan.iter_role_dirs():
        for f in card_scan.iter_files(dirpath):
            path = os.path.join(dirpath, f)

关键设计：待核等特殊子目录也纳入枚举，避免下游流程漏卡。
"""
import os

# 图库根目录：按实际项目修改为卡图根（其下为 <系列>/<角色>/）
BASE = r"D:\Arkham Horror PSD\BattleConDB\tts_card\cards\sliced_by_code"

IMG_EXT = (".jpg", ".jpeg", ".png")


def iter_role_dirs(base=None, include_pending=True):
    """遍历所有角色目录，返回 (series, role, dirpath)。

    规则：
      - 顶层非下划线开头的目录视为系列
      - 系列下每个子目录视为角色
      - include_pending 为真时，同时递归 _待核/<系列>/<角色>/
    """
    base = base or BASE
    if not os.path.isdir(base):
        return

    for series in sorted(os.listdir(base)):
        sdir = os.path.join(base, series)
        if not os.path.isdir(sdir) or series.startswith("_"):
            continue
        for role in sorted(os.listdir(sdir)):
            rdir = os.path.join(sdir, role)
            if os.path.isdir(rdir):
                yield series, role, rdir

    if include_pending:
        pending = os.path.join(base, "_待核")
        if os.path.isdir(pending):
            for series in sorted(os.listdir(pending)):
                sdir = os.path.join(pending, series)
                if not os.path.isdir(sdir):
                    continue
                for role in sorted(os.listdir(sdir)):
                    rdir = os.path.join(sdir, role)
                    if os.path.isdir(rdir):
                        yield series, role, rdir


def iter_files(dirpath):
    """列出目录下的卡图文件名（按名排序）。"""
    if not os.path.isdir(dirpath):
        return
    for f in sorted(os.listdir(dirpath)):
        if f.lower().endswith(IMG_EXT):
            yield f


def count_cards(base=None):
    """返回 (卡片总数, 角色目录数, 按系列计数字典)。"""
    from collections import Counter
    total, dirs, per_series = 0, 0, Counter()
    for series, role, dirpath in iter_role_dirs(base):
        dirs += 1
        for _ in iter_files(dirpath):
            total += 1
            per_series[series] += 1
    return total, dirs, dict(per_series)


if __name__ == "__main__":
    total, dirs, per = count_cards()
    print(f"卡片总数 {total} | 角色目录 {dirs}")
    for k, v in sorted(per.items()):
        print(f"  {k}: {v}")