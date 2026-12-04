#!/usr/bin/env python3
"""统一只读验证入口，使用 Python 3.9+ 标准库。

默认运行工具回归测试、TypeScript 类型与规则场景检查、卡库审计、登记比对、目录投影及当前 Markdown 链接检查。
仓库资料只读；部分回归测试在临时目录中构造夹具。
仅精确放行人工记录的已知差异；--strict 对任何卡库错误返回失败。
资料检查使用 Python 标准库，规则核心检查使用项目锁定的 Node.js 开发依赖。
"""
import argparse
from collections import Counter
import importlib
import json
from pathlib import Path
import re
import shutil
import subprocess
import sys
from urllib.parse import unquote, urlsplit

if __package__:
    from . import check_db
else:
    import check_db

ROOT = Path(__file__).resolve().parent.parent
BASELINE_PATH = Path("data/provenance/validation-baseline.json")
# 下列目录保存原始转录、原创稿或历史记录。其链接是当时的来源语境，
# 不作为当前工程文档的链接门禁；新增工程设计文档仍可放在 docs/design/ 根下。
HISTORICAL_DOC_DIRS = (
    "docs/history", "docs/rules/rulebook", "docs/rules/transcriptions",
    "docs/rules/bases", "docs/design/cards", "docs/design/background", "docs/design/research",
)
def error_key(error):
    return error["code"], error["path"], error["detail"]


def load_baseline(root):
    path = Path(root) / BASELINE_PATH
    data, duplicates = check_db.parse_document(path.read_text(encoding="utf-8"))
    if duplicates or not isinstance(data, dict) or data.get("schema_version") != 1:
        raise ValueError("验证基线格式错误或含重复键")
    entries = data.get("known_errors")
    if not isinstance(entries, list):
        raise ValueError("known_errors 应为精确差异列表")
    for entry in entries:
        if (not isinstance(entry, dict) or set(entry) != {"code", "path", "detail"}
                or not all(isinstance(value, str) and value for value in entry.values())):
            raise ValueError("每项基线必须完整记录 code、path、detail")
    if len({error_key(entry) for entry in entries}) != len(entries):
        raise ValueError("验证基线不能重复登记同一差异")
    return entries


def compare_baseline(errors, baseline, strict=False):
    """按完整差异及出现次数比对；数量相同不能替代身份相同。"""
    remaining = Counter(error_key(entry) for entry in baseline)
    known, unexpected = [], []
    for error in errors:
        key = error_key(error)
        if remaining[key]:
            remaining[key] -= 1
            known.append(error)
        else:
            unexpected.append(error)
    resolved = [entry for entry in baseline if remaining[error_key(entry)]]
    return {
        "known": known, "unexpected": unexpected, "resolved": resolved,
        "passed": not unexpected and not (strict and errors),
    }


def local_markdown_links(text):
    """读取行内及引用式链接；忽略代码块、行内代码及普通正文中的路径。"""
    fence = None
    for number, raw in enumerate(text.splitlines(), 1):
        marker = re.match(r"^\s{0,3}(`{3,}|~{3,})", raw)
        if marker:
            value = marker.group(1)
            if fence is None:
                fence = value
            elif value[0] == fence[0] and len(value) >= len(fence):
                fence = None
            continue
        if fence is not None or raw.startswith("    ") or raw.startswith("\t"):
            continue
        line = re.sub(r"(`+).*?\1", lambda match: " " * len(match.group()), raw)
        reference = re.match(r"^\s{0,3}\[[^\]]+\]:\s*(?:<([^>]+)>|(\S+))", line)
        if reference:
            yield reference.group(1) or reference.group(2), number
        for match in re.finditer(r"!?\[[^\]\n]*\]\(", line):
            start = match.end()
            tail = line[start:].lstrip()
            if tail.startswith("<"):
                end = tail.find(">")
                if end > 0:
                    yield tail[1:end], number
                continue
            depth, escaped, chars = 1, False, []
            for char in line[start:]:
                if escaped:
                    chars.append(char)
                    escaped = False
                    continue
                if char == "\\":
                    escaped = True
                    continue
                if char == "(":
                    depth += 1
                elif char == ")":
                    depth -= 1
                    if depth == 0:
                        target = re.split(r"\s+[\"']", "".join(chars).strip(), maxsplit=1)[0]
                        if target:
                            yield target, number
                        break
                chars.append(char)


def check_document_links(root):
    root = Path(root).resolve()
    paths = list(root.glob("*.md"))
    paths.extend((root / "data").glob("README.md"))
    paths.extend((root / "docs").rglob("*.md"))
    errors, checked = [], 0
    for path in sorted(set(paths)):
        rel = path.relative_to(root).as_posix()
        if ("history" in Path(rel).parts
                or any(rel == prefix or rel.startswith(prefix + "/") for prefix in HISTORICAL_DOC_DIRS)):
            continue
        checked += 1
        try:
            text = path.read_text(encoding="utf-8")
        except (OSError, UnicodeError) as exc:
            errors.append(check_db.issue("document_read", rel, str(exc)))
            continue
        for target, number in local_markdown_links(text):
            try:
                parsed = urlsplit(target)
            except ValueError as exc:
                errors.append(check_db.issue("document_link", rel, f"第 {number} 行链接格式错误：{exc}"))
                continue
            if parsed.scheme or parsed.netloc or not parsed.path:
                continue
            local = unquote(parsed.path)
            resolved = root / local.lstrip("/") if local.startswith("/") else path.parent / local
            if not resolved.exists():
                errors.append(check_db.issue("document_link", rel,
                                             f"第 {number} 行链接目标不存在：{target}"))
    return {"checked_files": checked, "errors": errors}


def run_command(argv, root):
    try:
        result = subprocess.run(argv, cwd=root, capture_output=True, text=True, check=False)
        return {"passed": result.returncode == 0, "returncode": result.returncode,
                "stdout": result.stdout, "stderr": result.stderr}
    except OSError as exc:
        return {"passed": False, "returncode": 1, "stdout": "", "stderr": str(exc)}


def run_engine_checks(root):
    """使用已安装的本地依赖；验证时不安装软件，也不调用统一入口自身。"""
    root = Path(root)
    missing = []
    for name in ("typescript", "vitest"):
        if not (root / "node_modules" / name / "package.json").is_file():
            missing.append(name)
    if not shutil.which("node") or not shutil.which("npm") or missing:
        return {
            "passed": False, "returncode": 1, "stdout": "",
            "stderr": "规则核心检查缺少 Node.js/npm 或本地开发依赖。请安装项目要求的 Node.js，并在仓库根目录执行 npm ci。",
        }
    return run_command(["npm", "run", "check:engine"], root)


def check_projection(root):
    module_name = f"{__package__}.catalog" if __package__ else "catalog"
    try:
        catalog = importlib.import_module(module_name)
        report = catalog.check_catalog(root=Path(root), write=False)
        # 全量投影已有独立文件及 catalog --json 入口，门禁只收集检查结果。
        return {"errors": report["errors"], "review": report.get("review", []),
                "counts": report.get("counts", {})}
    except (ImportError, OSError, ValueError) as exc:
        return {"errors": [check_db.issue("catalog_check", "scripts/catalog.py", str(exc))],
                "review": [], "counts": {}}


def run_validation(root=ROOT, strict=False, run_tests=True):
    """测试可在内存中跳过子测试调用，CLI 始终运行全套，避免递归发现。"""
    root = Path(root).resolve()
    tests = (run_command([sys.executable, "-B", "-m", "unittest", "discover", "-s",
                          str(root / "tests"), "-v"], root)
             if run_tests else {"passed": True, "skipped": True})
    engine = run_engine_checks(root) if run_tests else {"passed": True, "skipped": True}
    database = check_db.check_database(root)
    baseline_errors = []
    try:
        baseline = load_baseline(root)
    except (OSError, UnicodeError, ValueError) as exc:
        baseline = []
        baseline_errors.append(check_db.issue("baseline_config", BASELINE_PATH, str(exc)))
    comparison = compare_baseline(database["errors"], baseline, strict)
    verification = run_command([sys.executable, "-B", str(root / "scripts/verify_dir.py"), "check"], root)
    projection = check_projection(root)
    links = check_document_links(root)
    passed = (tests["passed"] and engine["passed"] and not baseline_errors and comparison["passed"]
              and verification["passed"] and not projection["errors"] and not links["errors"])
    return {"passed": bool(passed), "strict": strict, "tests": tests, "engine": engine, "database": database,
            "baseline": comparison, "baseline_errors": baseline_errors,
            "verification": verification, "catalog": projection, "documents": links}


def describe(error):
    if not isinstance(error, dict):
        return str(error)
    return f"{error.get('code', 'error')} {error.get('path', '')} — {error.get('detail', error.get('message', ''))}"


def print_report(report):
    print("单元测试：" + ("通过" if report["tests"]["passed"] else "失败"))
    if not report["tests"]["passed"]:
        print(report["tests"].get("stdout", "") + report["tests"].get("stderr", ""))
    print("规则核心类型与场景测试：" + ("通过" if report["engine"]["passed"] else "失败"))
    print(report["engine"].get("stdout", "").strip())
    if report["engine"].get("stderr"):
        print(report["engine"]["stderr"].strip())
    database, baseline = report["database"], report["baseline"]
    print("卡库文件：" + " / ".join(f"{tree} {count}" for tree, count in database["files"].items()))
    print(f"卡库已知待核：{len(baseline['known'])}；新增错误：{len(baseline['unexpected'])}；覆盖待核：{len(database['coverage'])}")
    for entry in baseline["known"]:
        print("  known " + describe(entry))
    for entry in baseline["unexpected"] + report["baseline_errors"]:
        print("  ERROR " + describe(entry))
    if baseline["resolved"]:
        print("基线中已有差异消失，请人工确认并更新基线；本命令未改动基线：")
        for entry in baseline["resolved"]:
            print("  resolved " + describe(entry))
    if report["strict"] and database["errors"]:
        print("严格模式：已知差异仍属于卡库错误，验证失败。")
    print("鉴别登记：" + ("比对命令完成" if report["verification"]["passed"] else "失败"))
    print(report["verification"].get("stdout", "").strip())
    if report["verification"].get("stderr"):
        print(report["verification"]["stderr"].strip())
    catalog = report["catalog"]
    print(f"目录投影：错误 {len(catalog['errors'])}，待核 {len(catalog.get('review', []))}")
    for entry in catalog["errors"] + report["documents"]["errors"]:
        print("  ERROR " + describe(entry))
    print(f"当前文档链接：检查 {report['documents']['checked_files']} 个文件，错误 {len(report['documents']['errors'])}")
    print("验证通过。已知及覆盖待核仍需处理。" if report["passed"] else "验证失败；未修改数据或基线。")


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", type=Path, default=ROOT, help="仓库根目录，默认由脚本位置确定")
    parser.add_argument("--strict", action="store_true", help="对所有卡库错误失败，包括已知差异")
    parser.add_argument("--json", action="store_true", help="输出完整验证报告")
    args = parser.parse_args(argv)
    if sys.version_info < (3, 9):
        parser.error("维护工具需要 Python 3.9 或更高版本")
    report = run_validation(args.root, strict=args.strict)
    if args.json:
        print(json.dumps(report, ensure_ascii=False, indent=2))
    else:
        print_report(report)
    return 0 if report["passed"] else 1


if __name__ == "__main__":
    sys.exit(main())
