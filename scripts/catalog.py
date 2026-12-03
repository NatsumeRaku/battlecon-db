#!/usr/bin/env python3
"""检查卡库目录投影；--write 显式重建索引，不修改卡牌或人工版本表。"""
import argparse
from collections import Counter, defaultdict
import hashlib
import json
from pathlib import Path
import re
import sys
import unicodedata

ROOT = Path(__file__).resolve().parents[1]
CARDS = Path("data/cards")
IDENTITY_MAP = Path("data/provenance/identity-map.json")
VERSIONS = Path("data/provenance/content-versions.json")
TREES = ("en", "zh", "zh-diy")
ID_RE = re.compile(r"(?:[0-9]{4}|[0-9]{6}b?)\Z")
PLACEHOLDER_RE = re.compile(r"\[(?:blank(?:-[^\]]+)?|待补[^\]]*|待核[^\]]*)\]", re.I)
SHARED_FIELDS = ("name", "category", "stats", "linked")


def issue(code, path, detail):
    return {"code": code, "path": str(path), "detail": detail}


def parse_json(text):
    def unique_keys(pairs):
        result = {}
        for key, value in pairs:
            if key in result:
                raise ValueError(f"重复 JSON 键：{key}")
            result[key] = value
        return result

    return json.loads(text, object_pairs_hook=unique_keys)


def read_json(path):
    return parse_json(path.read_text(encoding="utf-8"))


def json_text(data):
    return json.dumps(data, ensure_ascii=False, indent=2) + "\n"


def validate_versions(data):
    """人工表使用封闭字段；未知字段报错，绝不重写或清除人工决定。"""
    errors, registry = [], {}

    def error(location, detail):
        errors.append(issue("version_metadata", VERSIONS, f"{location}: {detail}"))

    def fields(value, expected, location):
        if not isinstance(value, dict):
            error(location, "应为对象")
            return False
        if set(value) != set(expected):
            error(location, f"缺少字段 {sorted(set(expected) - set(value))}；"
                  f"未知字段 {sorted(set(value) - set(expected))}")
            return False
        return True

    def nullable_text(value):
        return value is None or isinstance(value, str) and bool(value.strip())

    if not fields(data, {"schema_version", "official_packs", "diy_packs"}, "$"):
        return registry, errors
    if type(data["schema_version"]) is not int or data["schema_version"] != 1:
        error("schema_version", "仅支持索引格式版本 1")
    refs = set()
    for group, kind in (("official_packs", "official"), ("diy_packs", "diy")):
        if not isinstance(data[group], list):
            error(group, "应为内容包数组")
            continue
        directories = set()
        for i, pack in enumerate(data[group]):
            location = f"{group}[{i}]"
            expected = {"pack_ref", "directory", "ruleset_version", "printing_version",
                        "text_provenance", "notes"}
            if kind == "diy":
                expected.add("design_version")
            if not fields(pack, expected, location):
                continue
            ref, directory = pack["pack_ref"], pack["directory"]
            if (not isinstance(ref, str) or
                    not re.fullmatch(rf"{kind}:[A-Za-z0-9_-]+", ref)):
                error(location, "pack_ref 与 official/diy 分组不符")
                continue
            if ref in refs:
                error(location, f"重复 pack_ref：{ref}")
            refs.add(ref)
            if (not isinstance(directory, str) or directory in ("", ".", "..") or
                    "/" in directory or "\\" in directory):
                error(location, "directory 应为一个目录名")
                continue
            if directory in directories:
                error(location, f"重复 directory：{directory}")
            directories.add(directory)
            for key in ("ruleset_version", "printing_version", "notes") + (
                    ("design_version",) if kind == "diy" else ()):
                if not nullable_text(pack[key]):
                    error(f"{location}.{key}", "应为非空字符串或 null")
            languages = {"zh"} if kind == "diy" else {"en", "zh"}
            provenances = pack["text_provenance"]
            if fields(provenances, languages, f"{location}.text_provenance"):
                for language in sorted(languages):
                    provenance = provenances[language]
                    provenance_location = f"{location}.text_provenance.{language}"
                    if not fields(provenance, {"status", "nature", "evidence"}, provenance_location):
                        continue
                    validate_provenance(provenance, provenance_location, error, nullable_text)
            registry[(kind, directory)] = ref
    return registry, errors


def validate_provenance(provenance, location, error, nullable_text):
    status = provenance["status"]
    if status not in ("pending_verification", "verified"):
        error(location, "status 不在支持范围内")
    if not nullable_text(provenance["nature"]):
        error(location, "nature 应为非空字符串或 null")
    evidence = provenance["evidence"]
    if not isinstance(evidence, list) or any(
            not isinstance(item, str) or not item.strip() for item in evidence):
        error(location, "evidence 应为来源定位符数组")
    elif status == "verified" and (provenance["nature"] is None or not evidence):
        error(location, "标为 verified 时须填写 nature 与 evidence")


def name_status(value):
    if isinstance(value, dict):
        statuses = [name_status(name) for name in value.values()]
        if statuses and all(status == "known" for status in statuses):
            return "known"
        return "placeholder" if "placeholder" in statuses else "missing"
    if not isinstance(value, str) or not value.strip():
        return "missing"
    return "placeholder" if PLACEHOLDER_RE.fullmatch(value.strip()) else "known"


def comparable_name(value):
    return "".join(char for char in value.casefold()
                   if not char.isspace() and not unicodedata.category(char).startswith("P"))


def classify_pair(en, zh):
    """仅分类同 ID 候选；一致的字段也不构成实体同一性的证明。"""
    differences = [field for field in SHARED_FIELDS if en.get(field) != zh.get(field)]
    unknown_names = [tree for tree, data in (("en", en), ("zh", zh))
                     if name_status(data.get("name")) != "known"]
    if unknown_names:
        return "placeholder", differences
    conflicts, incomplete = [], []
    for field in differences:
        left, right = en.get(field), zh.get(field)
        if left in (None, "") or right in (None, ""):
            incomplete.append(field)
        elif (field == "name" and isinstance(left, str) and isinstance(right, str)
              and comparable_name(left) == comparable_name(right)):
            continue
        else:
            conflicts.append(field)
    if conflicts:
        status = "identity_conflict"
    elif incomplete:
        status = "incomplete"
    elif differences:
        status = "format_difference"
    else:
        status = "same_id_candidate"
    return status, differences


def build_projection(root, registry):
    root = Path(root)
    records, payloads, errors, review = [], {}, [], []
    counts = {tree: 0 for tree in TREES}
    ids = {tree: {} for tree in TREES}
    for tree in TREES:
        directory = root / CARDS / tree
        if not directory.is_dir():
            errors.append(issue("missing_tree", CARDS / tree, "目录不存在"))
            continue
        for path in sorted(directory.rglob("*.json")):
            relative = path.relative_to(root).as_posix()
            counts[tree] += 1
            try:
                raw = path.read_bytes()
                data = parse_json(raw.decode("utf-8"))
                if not isinstance(data, dict):
                    raise ValueError("条目顶层应为对象")
            except (OSError, UnicodeError, ValueError) as exc:
                errors.append(issue("source_parse", relative, str(exc)))
                continue
            parts = path.relative_to(directory).parts
            kind = "diy" if tree == "zh-diy" else "official"
            pack = registry.get((kind, parts[0])) if len(parts) > 1 else None
            if pack is None:
                errors.append(issue("unknown_pack", relative, "内容包未在版本表登记"))
                continue
            entry_id = data.get("id")
            if kind == "official" and (not isinstance(entry_id, str) or not ID_RE.fullmatch(entry_id)):
                errors.append(issue("source_id", relative, "官方条目缺少有效原 ID"))
                continue
            if kind == "diy" and entry_id is not None and not isinstance(entry_id, str):
                errors.append(issue("source_id", relative, "DIY 原 ID 应为字符串或缺省"))
                continue
            ref = f"official:{tree}:{entry_id}" if kind == "official" else f"diy-path:{relative}"
            if ref in payloads:
                errors.append(issue("duplicate_record_ref", relative, ref))
                continue
            if entry_id is not None:
                if entry_id in ids[tree]:
                    errors.append(issue("duplicate_source_id", relative, f"{tree}:{entry_id}"))
                ids[tree][entry_id] = ref
            record = {
                "record_ref": ref, "original_id": entry_id, "language": "zh" if kind == "diy" else tree,
                "tree": tree, "path": relative, "pack_ref": pack,
                "sha256": hashlib.sha256(raw).hexdigest(),
                "name_status": name_status(data.get("name", data.get("名称"))),
                "face_link": None, "physical_card_id": None, "rule_entity_id": None,
            }
            records.append(record)
            payloads[ref] = data
    for record in records:
        linked = payloads[record["record_ref"]].get("linked")
        if linked is None:
            continue
        if not isinstance(linked, dict):
            review.append(issue("source_link_shape", record["path"], "linked 不是对象，未推断卡面关联"))
            continue
        target = linked.get("id")
        target_ref = ids[record["tree"]].get(target) if isinstance(target, str) else None
        record["face_link"] = {
            "side": linked.get("side"), "original_target_id": target,
            "target_record_ref": target_ref,
        }
        if target_ref is None:
            review.append(issue("source_link_unresolved", record["path"],
                                "未找到同树目标；没有跨语言推断正反面"))
    pairs, quarantined = [], []
    for entry_id in sorted(set(ids["en"]) & set(ids["zh"])):
        en_ref, zh_ref = ids["en"][entry_id], ids["zh"][entry_id]
        status, differences = classify_pair(payloads[en_ref], payloads[zh_ref])
        pairs.append({"original_id": entry_id, "en_ref": en_ref, "zh_ref": zh_ref,
                      "status": status, "different_fields": differences})
        if status == "identity_conflict":
            quarantined.extend((en_ref, zh_ref))
        if status != "same_id_candidate":
            review.append(issue(status, f"en+zh:{entry_id}", ", ".join(differences) or "名称待核"))
    for record in records:
        if record["name_status"] != "known":
            review.append(issue("name_" + record["name_status"], record["path"], record["record_ref"]))
    projection = {
        "schema_version": 1, "pairing_policy": "same_id_candidates_only",
        "records": sorted(records, key=lambda item: item["record_ref"]),
        "candidate_pairs": pairs, "quarantined_record_refs": sorted(quarantined),
    }
    return projection, counts, errors, review


def check_catalog(root=ROOT, write=False):
    """检查或重建投影；身份待核单列 review，不作为目录错误。"""
    root = Path(root)
    errors = []
    report = {"counts": {tree: 0 for tree in TREES}, "errors": errors, "review": [],
              "updated": False, "projection": None}
    try:
        versions = read_json(root / VERSIONS)
    except (OSError, UnicodeError, ValueError) as exc:
        errors.append(issue("version_read", VERSIONS, str(exc)))
        return report
    registry, metadata_errors = validate_versions(versions)
    errors.extend(metadata_errors)
    if errors:
        return report
    projection, counts, source_errors, review = build_projection(root, registry)
    report.update(counts=counts, review=review, projection=projection)
    errors.extend(source_errors)
    if errors:
        return report
    target = root / IDENTITY_MAP
    if write:
        try:
            serialized = json_text(projection)
            if not target.exists() or target.read_text(encoding="utf-8") != serialized:
                target.write_text(serialized, encoding="utf-8")
                report["updated"] = True
        except (OSError, UnicodeError) as exc:
            errors.append(issue("projection_write", IDENTITY_MAP, str(exc)))
    else:
        try:
            current = read_json(target)
        except (OSError, UnicodeError, ValueError) as exc:
            errors.append(issue("projection_read", IDENTITY_MAP, str(exc)))
        else:
            if current != projection:
                errors.append(issue("projection_drift", IDENTITY_MAP,
                                    "投影与源库或当前目录规则不一致；核对后用 --write 更新"))
    return report


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("command", nargs="?", choices=("check",), default="check")
    parser.add_argument("--root", type=Path, default=ROOT, help="仓库根目录")
    parser.add_argument("--write", action="store_true", help="显式更新目录投影；不改人工版本表")
    parser.add_argument("--json", action="store_true", help="完整报告，含每条目录记录与候选关系")
    args = parser.parse_args(argv)
    report = check_catalog(args.root.resolve(), args.write)
    if args.json:
        print(json_text(report), end="")
    else:
        print("目录记录：" + " / ".join(f"{tree} {n}" for tree, n in report["counts"].items()))
        for item in report["errors"]:
            print(f"错误 {item['code']}: {item['path']} — {item['detail']}")
        groups = Counter(item["code"] for item in report["review"])
        print("身份与覆盖待核：" + (" / ".join(f"{key} {n}" for key, n in sorted(groups.items())) or "0"))
        print("投影已更新" if report["updated"] else "未写入文件")
        print("原卡牌与人工版本表均未修改；同 ID 关系仅为候选，不合并实体。")
    return 1 if report["errors"] else 0


if __name__ == "__main__":
    sys.exit(main())
