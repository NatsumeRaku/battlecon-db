# -*- coding: utf-8 -*-
"""id_note 台账的快速读写工具。

台账位置：data/provenance/id_note.json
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
import sys
import json
import argparse
from pathlib import Path

if __package__:
    from .check_db import load_records, note_paths
else:
    from check_db import load_records, note_paths

BASE = Path(__file__).resolve().parent.parent
NOTE = BASE / "data" / "provenance" / "id_note.json"
META = ("_说明", "_用法", "_维护")


def load():
    with open(NOTE, encoding="utf-8") as f:
        data = json.load(f)
    if not isinstance(data, dict):
        raise ValueError("备注台账顶层应为对象")
    return data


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
    records, _, errors = load_records(BASE)
    for error in errors:
        print("读入错误 %s : %s" % (error["path"], error["detail"]), file=sys.stderr)
    for tree, path, x in records:
        if x.get("id"):
            m.setdefault(str(x["id"]), []).append(Path(path).relative_to("data/cards").as_posix())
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


def cmd_audit(d, args):
    records, _, errors = load_records(BASE)
    for error in errors:
        print("  读入错误 %s : %s" % (error["path"], error["detail"]))
    bad = legacy = 0
    for tree, path, x in records:
        for field in note_paths(x):
            if tree == "zh-diy":
                legacy += 1
                print("  DIY 遗留备注 %s : %s" % (field, path))
            else:
                bad += 1
                print("  违规字段 %s : %s" % (field, path))
    print("备注类字段检查完成，违规 %d 处" % bad)
    print("DIY 遗留备注 %d 处，单列待核，不套用官方模型。" % legacy)
    if errors:
        print("另有 %d 处读入错误，检查未完整通过。" % len(errors))
    return 1 if bad or errors else 0


CMDS = {"get": cmd_get, "set": cmd_set, "del": cmd_del, "list": cmd_list,
        "find": cmd_find, "where": cmd_where, "audit": cmd_audit}


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest="command", required=True)
    for command in ("get", "del", "where"):
        commands.add_parser(command).add_argument("id")
    setter = commands.add_parser("set")
    setter.add_argument("id")
    setter.add_argument("text", nargs="+")
    commands.add_parser("find").add_argument("text", nargs="+")
    commands.add_parser("list")
    commands.add_parser("audit")
    parsed = parser.parse_args(argv)
    cmd = parsed.command
    args = [parsed.id] if hasattr(parsed, "id") else []
    if hasattr(parsed, "text"):
        args.extend(parsed.text if cmd == "set" else [" ".join(parsed.text)])
    # audit 不依赖备注台账能否读入，也不会改动它。
    try:
        d = None if cmd == "audit" else load()
        return CMDS[cmd](d, args) or 0
    except (OSError, ValueError) as exc:
        print("读取或写入失败：%s" % exc, file=sys.stderr)
        return 2


if __name__ == "__main__":
    sys.exit(main())
