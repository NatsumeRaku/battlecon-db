#!/usr/bin/env python3
"""只读检查卡牌库；结构错误返回 1，翻译覆盖与占位待核不阻断。

用法：python scripts/check_db.py [仓库根目录] [--json]
只读取 data/cards/en、zh、zh-diy；不规范化、不修复、不写入数据。
"""
import argparse
from collections import Counter, defaultdict
import json
from pathlib import Path
import re
import sys
import unicodedata

ROOT = Path(__file__).resolve().parent.parent
TREES = ("en", "zh", "zh-diy")
OFFICIAL = ("en", "zh")
ID_RE = re.compile(r"(?:[0-9]{4}|[0-9]{6}b?)\Z")
NOTE_KEYS = {
    "note", "notes", "remark", "remarks", "memo", "memos", "comment",
    "comments", "备注", "注释", "说明",
}
PLACEHOLDER_RE = re.compile(r"\[(?:blank(?:-[^\]]+)?|待补[^\]]*|待核[^\]]*)\]", re.I)


class ObjectPairs(list):
    """保留对象键的原始次序及重复项，区别于 JSON 数组。"""


def parse_document(text):
    """返回数据及重复键路径；重复项仍保留最后一个值供后续检查。"""
    duplicates = []

    def convert(value, path):
        if isinstance(value, ObjectPairs):
            result = {}
            for key, child in value:
                child_path = f"{path}.{key}"
                if key in result:
                    duplicates.append(child_path)
                result[key] = convert(child, child_path)
            return result
        if isinstance(value, list):
            return [convert(child, f"{path}[{i}]") for i, child in enumerate(value)]
        return value

    data = convert(json.loads(text, object_pairs_hook=ObjectPairs), "$")
    return data, duplicates


def note_paths(value, path="$"):
    """逐层返回备注字段位置，不检查正文中的普通单词。"""
    if isinstance(value, dict):
        for key, child in value.items():
            child_path = f"{path}.{key}"
            if key.casefold() in NOTE_KEYS:
                yield child_path
            yield from note_paths(child, child_path)
    elif isinstance(value, list):
        for i, child in enumerate(value):
            yield from note_paths(child, f"{path}[{i}]")


def is_placeholder(value):
    return isinstance(value, str) and PLACEHOLDER_RE.fullmatch(value.strip()) is not None


def name_without_formatting(value):
    return "".join(char for char in value.casefold()
                   if not char.isspace() and not unicodedata.category(char).startswith("P"))


def issue(code, path, detail):
    return {"code": code, "path": str(path), "detail": detail}


def load_records(root):
    """只加载指定三树，返回 (树名, 相对路径, 对象)、文件计数及读入错误。"""
    root = Path(root)
    records, errors = [], []
    counts = {tree: 0 for tree in TREES}
    for tree in TREES:
        directory = root / "data" / "cards" / tree
        if not directory.is_dir():
            errors.append(issue("missing_tree", f"data/cards/{tree}", "目录不存在"))
            continue
        for path in sorted(directory.rglob("*.json")):
            rel = path.relative_to(root).as_posix()
            counts[tree] += 1
            try:
                data, duplicates = parse_document(path.read_text(encoding="utf-8"))
            except (OSError, UnicodeError, ValueError) as exc:
                errors.append(issue("parse", rel, str(exc)))
                continue
            for location in duplicates:
                errors.append(issue("duplicate_key", rel, location))
            if not isinstance(data, dict):
                errors.append(issue("object_required", rel, "条目顶层应为对象"))
                continue
            records.append((tree, rel, data))
    return records, counts, errors


def audit_records(records):
    """检查内存条目；DIY 遗留备注列为待核，不套用官方模型。"""
    errors, coverage = [], []
    ids = {tree: defaultdict(list) for tree in OFFICIAL}
    for tree, path, data in records:
        for location in note_paths(data):
            if tree in OFFICIAL:
                errors.append(issue("note_field", path, location))
            else:
                coverage.append(issue("diy_note_field", path, location))
        if tree not in OFFICIAL:
            continue
        entry_id = data.get("id")
        if not isinstance(entry_id, str) or not ID_RE.fullmatch(entry_id):
            errors.append(issue("id_format", path, f"id={entry_id!r}"))
            continue
        ids[tree][entry_id].append((path, data))
        if Path(path).name.split("_", 1)[0] != entry_id:
            errors.append(issue("filename_id", path, f"文件名前缀与 id={entry_id} 不一致"))
        if is_placeholder(data.get("name")):
            coverage.append(issue("placeholder", path, f"id={entry_id}, name={data['name']}"))

    for tree in OFFICIAL:
        other = "zh" if tree == "en" else "en"
        for entry_id, matches in ids[tree].items():
            if len(matches) > 1:
                errors.append(issue("duplicate_id", matches[0][0],
                                    f"{tree} id={entry_id}: " + ", ".join(p for p, _ in matches)))
            for path, data in matches:
                references = []
                components = data.get("component_list")
                if components is not None:
                    if not isinstance(components, list):
                        errors.append(issue("reference_shape", path, "component_list 应为 ID 数组"))
                    else:
                        seen = set()
                        for i, target in enumerate(components):
                            field = f"component_list[{i}]"
                            if isinstance(target, str) and target in seen:
                                errors.append(issue("duplicate_reference", path, f"{field}={target}"))
                            if isinstance(target, str):
                                seen.add(target)
                            references.append((field, target))
                produced = data.get("produced_by")
                if produced not in (None, ""):
                    references.append(("produced_by", produced))
                linked = data.get("linked")
                if linked is not None:
                    if not isinstance(linked, dict):
                        errors.append(issue("reference_shape", path, "linked 应为对象"))
                    else:
                        if linked.get("side") not in ("face", "back"):
                            errors.append(issue("linked_side_format", path,
                                                f"linked.side 缺失或不是 face/back：{linked.get('side')!r}"))
                        references.append(("linked.id", linked.get("id")))
                for field, target in references:
                    if not isinstance(target, str) or not ID_RE.fullmatch(target):
                        errors.append(issue("reference_format", path, f"{field}={target!r}"))
                    elif target not in ids[tree]:
                        result = coverage if target in ids[other] else errors
                        code = "reference_other_language" if target in ids[other] else "missing_reference"
                        result.append(issue(code, path, f"{field}={target} 在 {tree} 树不存在"))
                    elif field == "linked.id" and len(ids[tree][target]) == 1:
                        target_path, target_data = ids[tree][target][0]
                        back = target_data.get("linked")
                        if not isinstance(back, dict) or back.get("id") != entry_id:
                            errors.append(issue("linked_reciprocal", path,
                                                f"{target_path} 未反向关联 {entry_id}"))
                        elif (linked.get("side") in ("face", "back")
                              and back.get("side") == linked.get("side")):
                            errors.append(issue("linked_side", path,
                                                f"与 {target} 的 side 同为 {linked.get('side')}"))

    for entry_id in sorted(set(ids["en"]) | set(ids["zh"])):
        if entry_id not in ids["en"] or entry_id not in ids["zh"]:
            tree = "en" if entry_id in ids["en"] else "zh"
            path = ids[tree][entry_id][0][0]
            coverage.append(issue("language_coverage", path, f"id={entry_id} 仅存在于 {tree} 树"))
            continue
        if len(ids["en"][entry_id]) != 1 or len(ids["zh"][entry_id]) != 1:
            continue
        en_path, en = ids["en"][entry_id][0]
        zh_path, zh = ids["zh"][entry_id][0]
        # 明确占位的条目内容尚不完整；不把它与原文的差异判为冲突。
        if is_placeholder(en.get("name")) or is_placeholder(zh.get("name")):
            continue
        for field in ("name", "category", "stats", "linked"):
            if en.get(field) == zh.get(field):
                continue
            detail = f"id={entry_id} {field}: en={en.get(field)!r}; zh={zh.get(field)!r}; 对照 {en_path}"
            if (field == "name" and isinstance(en.get(field), str) and isinstance(zh.get(field), str)
                    and name_without_formatting(en[field]) == name_without_formatting(zh[field])
                    and all(en.get(key) == zh.get(key) for key in ("category", "stats", "linked"))):
                coverage.append(issue("shared_name_format", zh_path, detail))
            elif (field not in en or field not in zh or en[field] == "" or zh[field] == ""
                    or is_placeholder(en[field]) or is_placeholder(zh[field])):
                coverage.append(issue("shared_field_incomplete", zh_path, detail))
            else:
                errors.append(issue("shared_field_difference", zh_path, detail))
    return errors, coverage


def check_database(root=ROOT):
    records, counts, errors = load_records(root)
    content_errors, coverage = audit_records(records)
    return {"files": counts, "errors": errors + content_errors, "coverage": coverage}


def print_report(report):
    print("JSON 文件：" + " / ".join(f"{tree} {report['files'][tree]}" for tree in TREES))
    for key, label in (("errors", "错误"), ("coverage", "覆盖与待核")):
        items = report[key]
        print(f"{label}：{len(items)} 项")
        groups = Counter(item["code"] for item in items)
        for code, count in sorted(groups.items()):
            print(f"  {code}: {count}")
            selected = [item for item in items if item["code"] == code]
            # 错误全部列出；大批覆盖差异可用 --json 查看完整清单。
            for item in selected if key == "errors" else selected[:5]:
                print(f"    {item['path']} — {item['detail']}")
            if key == "coverage" and count > 5:
                print(f"    其余 {count - 5} 项见 --json")
    print("检查为只读；覆盖差异不代表卡面内容错误，未核对原图或裁定。")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("root", nargs="?", type=Path, default=ROOT)
    parser.add_argument("--json", action="store_true", help="输出完整 JSON 报告")
    args = parser.parse_args()
    report = check_database(args.root.resolve())
    if args.json:
        print(json.dumps(report, ensure_ascii=False, indent=2))
    else:
        print_report(report)
    return 1 if report["errors"] else 0


if __name__ == "__main__":
    sys.exit(main())
