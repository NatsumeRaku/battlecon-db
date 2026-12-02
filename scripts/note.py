# -*- coding: utf-8 -*-
"""id_note 台账的快速读写工具。

台账位置：battlecon-diy-zh/convention/id_note.json
键 = 条目唯一 id（四位角色 / 六位卡牌 / 六位+b 背面）
值 = 备注文本

用法：
  python note.py get 020105               # 查一条
  python note.py set 020105 "备注内容"     # 写/改一条
  python note.py del 020105               # 删一条
  python note.py list                     # 列出全部
  python note.py find 化石                 # 按备注内容搜索
  python note.py where 020105             # 按 id 反查 json 文件位置
  python note.py audit                    # 检查 json 内是否混入备注字段
"""
import os
import re
import sys
import json

BASE = r"D:\Arkham Horror PSD\BattleConDB"
DB = os.path.join(BASE, "battlecon-diy-zh", "json-db")
NOTE = os.path.join(BASE, "battlecon-diy-zh", "convention", "id_note.json")
META = ("_说明", "_用法", "_维护")


def load():
    with open(NOTE, encoding="utf-8") as f:
        return json.load(f)


def save(d):
    with open(NOTE, "w", encoding="utf-8", newline="\n") as f:
        json.dump(d, f, ensure_ascii=False, indent=1)
        f.write("\n")


def cmd_get(d, args):
    k = args[0]
    print("%s : %s" % (k, d.get(k, "（无备注）")))


def cmd_set(d, args):
    k, v = args[0], " ".join(args[1:])
    old = d.get(k)
    d[k] = v
    save(d)
    print("已写入 %s" % k)
    if old:
        print("  原值:", old)


def cmd_del(d, args):
    k = args[0]
    if k in d:
        del d[k]
        save(d)
        print("已删除 %s" % k)
    else:
        print("无此键:", k)


def cmd_list(d, args):
    keys = [k for k in d if k not in META]
    print("共 %d 条备注" % len(keys))
    for k in sorted(keys):
        print("  %-10s %s" % (k, d[k][:100]))


def cmd_find(d, args):
    kw = " ".join(args)
    hit = [(k, v) for k, v in d.items() if k not in META and kw in v]
    print("命中 %d 条（关键词：%s）" % (len(hit), kw))
    for k, v in hit:
        print("  %-10s %s" % (k, v[:100]))


def index_id():
    """建立 {id: [相对路径]} 索引"""
    m = {}
    for t in ("en", "zh"):
        for r, ds, fs in os.walk(os.path.join(DB, t)):
            for f in fs:
                if not f.endswith(".json"):
                    continue
                p = os.path.join(r, f)
                try:
                    x = json.load(open(p, encoding="utf-8"))
                except Exception:
                    continue
                if isinstance(x, dict) and x.get("id"):
                    m.setdefault(str(x["id"]), []).append(os.path.relpath(p, DB))
    return m


def cmd_where(d, args):
    k = args[0]
    idx = index_id()
    paths = idx.get(k, [])
    if not paths:
        print("未找到该 id:", k)
        return
    print("%s 出现在 %d 处：" % (k, len(paths)))
    for p in paths:
        print("   ", p)
    if k in d:
        print("备注:", d[k])


AUDIT_KW = ("note", "remark", "memo", "备注", "注释", "说明", "comment")


def cmd_audit(d, args):
    bad = 0
    for t in ("en", "zh"):
        for r, ds, fs in os.walk(os.path.join(DB, t)):
            for f in fs:
                if not f.endswith(".json"):
                    continue
                p = os.path.join(r, f)
                try:
                    x = json.load(open(p, encoding="utf-8"))
                except Exception:
                    continue
                if not isinstance(x, dict):
                    continue
                for k in x:
                    if any(w in k.lower() for w in AUDIT_KW):
                        bad += 1
                        print("  违规字段 %s : %s" % (k, os.path.relpath(p, DB)))
    print("备注类字段检查完成，违规 %d 处" % bad)


CMDS = {"get": cmd_get, "set": cmd_set, "del": cmd_del, "list": cmd_list,
        "find": cmd_find, "where": cmd_where, "audit": cmd_audit}


def main():
    if len(sys.argv) < 2 or sys.argv[1] not in CMDS:
        print(__doc__)
        return
    d = load()
    CMDS[sys.argv[1]](d, sys.argv[2:])


if __name__ == "__main__":
    main()