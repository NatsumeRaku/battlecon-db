"""统一入口的基线、只读性和命令行行为；不递归启动验证入口。"""
import contextlib
import io
from pathlib import Path
import sys
import unittest
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
import note
import validate
import verify_dir


def problem(detail="id=010611 name differs"):
    return {"code": "shared_field_difference", "path": "data/cards/zh/010611_example.json", "detail": detail}


class ValidationTests(unittest.TestCase):
    def test_exact_known_problem_passes_default(self):
        result = validate.compare_baseline([problem()], [problem()])
        self.assertTrue(result["passed"])
        self.assertEqual(result["known"], [problem()])

    def test_same_count_different_problem_fails(self):
        result = validate.compare_baseline([problem("different identity")], [problem()])
        self.assertFalse(result["passed"])
        self.assertEqual(len(result["unexpected"]), 1)
        self.assertEqual(len(result["resolved"]), 1)

    def test_extra_occurrence_is_not_covered_by_one_baseline_entry(self):
        result = validate.compare_baseline([problem(), problem()], [problem()])
        self.assertFalse(result["passed"])
        self.assertEqual(len(result["unexpected"]), 1)

    def test_strict_fails_even_for_exact_known_problem(self):
        self.assertFalse(validate.compare_baseline([problem()], [problem()], strict=True)["passed"])

    def test_resolved_entry_is_explicitly_reported(self):
        result = validate.compare_baseline([], [problem()])
        self.assertEqual(result["resolved"], [problem()])

    def test_invalid_cli_arguments_return_two_before_running_checks(self):
        for function, args in ((validate.main, ["--unknown"]), (note.main, ["unknown"]),
                               (note.main, ["get"]), (note.main, ["list", "extra"])):
            with self.subTest(args=args), contextlib.redirect_stderr(io.StringIO()):
                with self.assertRaises(SystemExit) as raised:
                    function(args)
                self.assertEqual(raised.exception.code, 2)

    def test_markdown_parser_ignores_code_and_handles_parentheses(self):
        text = ('[current](data.md#section)\n`[code](missing.md)`\n'
                '```md\n[example](missing.md)\n```\n'
                '[asset](cards/崩坠(Downfall).md "title")\n[ref]: <a file.md>\n')
        self.assertEqual(list(validate.local_markdown_links(text)),
                         [("data.md#section", 1), ("cards/崩坠(Downfall).md", 6), ("a file.md", 7)])

    def test_unit_test_stage_is_invoked_once(self):
        command_result = {"passed": True, "returncode": 0, "stdout": "", "stderr": ""}
        with patch.object(validate, "run_command", return_value=command_result) as command, \
                patch.object(validate, "run_engine_checks", return_value=command_result) as engine, \
                patch.object(validate.check_db, "check_database", return_value={"files": {}, "errors": [], "coverage": []}), \
                patch.object(validate, "load_baseline", return_value=[]), \
                patch.object(validate, "check_projection", return_value={"errors": [], "review": [], "counts": {}}), \
                patch.object(validate, "check_document_links", return_value={"errors": [], "checked_files": 0}):
            report = validate.run_validation()
        self.assertTrue(report["passed"])
        calls = [call.args[0] for call in command.call_args_list]
        self.assertEqual(sum("unittest" in args for args in calls), 1)
        self.assertFalse(any("validate.py" in arg for args in calls for arg in args))
        engine.assert_called_once_with(validate.ROOT)

    def test_engine_check_uses_project_script_once_without_installing(self):
        success = {"passed": True, "returncode": 0, "stdout": "ok", "stderr": ""}
        with patch.object(Path, "is_file", return_value=True), \
                patch.object(validate.shutil, "which", return_value="/usr/bin/example"), \
                patch.object(validate, "run_command", return_value=success) as command:
            result = validate.run_engine_checks(validate.ROOT)
        self.assertEqual(result, success)
        command.assert_called_once_with(["npm", "run", "check:engine"], validate.ROOT)

    def test_missing_engine_dependencies_fail_without_running_or_installing(self):
        with patch.object(Path, "is_file", return_value=False), \
                patch.object(validate.shutil, "which", return_value="/usr/bin/example"), \
                patch.object(validate, "run_command") as command:
            result = validate.run_engine_checks(validate.ROOT)
        self.assertFalse(result["passed"])
        self.assertIn("npm ci", result["stderr"])
        command.assert_not_called()

    def test_engine_failure_blocks_default_and_strict_validation(self):
        success = {"passed": True, "returncode": 0, "stdout": "", "stderr": ""}
        failure = {"passed": False, "returncode": 1, "stdout": "", "stderr": "type or scenario failure"}
        for strict in (False, True):
            with self.subTest(strict=strict), \
                    patch.object(validate, "run_command", return_value=success), \
                    patch.object(validate, "run_engine_checks", return_value=failure) as engine, \
                    patch.object(validate.check_db, "check_database", return_value={"files": {}, "errors": [], "coverage": []}), \
                    patch.object(validate, "load_baseline", return_value=[]), \
                    patch.object(validate, "check_projection", return_value={"errors": [], "review": [], "counts": {}}), \
                    patch.object(validate, "check_document_links", return_value={"errors": [], "checked_files": 0}):
                report = validate.run_validation(strict=strict)
            self.assertFalse(report["passed"])
            self.assertEqual(report["engine"], failure)
            engine.assert_called_once()

    def test_in_memory_validation_skips_all_child_tests(self):
        with patch.object(validate, "run_command", return_value={"passed": True}) as command, \
                patch.object(validate, "run_engine_checks") as engine, \
                patch.object(validate.check_db, "check_database", return_value={"files": {}, "errors": [], "coverage": []}), \
                patch.object(validate, "load_baseline", return_value=[]), \
                patch.object(validate, "check_projection", return_value={"errors": [], "review": [], "counts": {}}), \
                patch.object(validate, "check_document_links", return_value={"errors": [], "checked_files": 0}):
            report = validate.run_validation(run_tests=False)
        self.assertTrue(report["passed"])
        self.assertTrue(report["tests"]["skipped"])
        self.assertTrue(report["engine"]["skipped"])
        engine.assert_not_called()
        calls = [call.args[0] for call in command.call_args_list]
        self.assertFalse(any("unittest" in args or "npm" in args for args in calls))

    def test_validation_only_reads_existing_data(self):
        original_open = io.open
        original_builtin_open = open

        def guarded_open(file, mode="r", *args, **kwargs):
            if isinstance(mode, str) and any(flag in mode for flag in "wax+"):
                raise AssertionError("validation attempted a write")
            return original_open(file, mode, *args, **kwargs)

        def guarded_builtin_open(file, mode="r", *args, **kwargs):
            if isinstance(mode, str) and any(flag in mode for flag in "wax+"):
                raise AssertionError("validation attempted a write")
            return original_builtin_open(file, mode, *args, **kwargs)

        with patch("io.open", side_effect=guarded_open), \
                patch("builtins.open", side_effect=guarded_builtin_open), \
                patch.object(Path, "write_text", side_effect=AssertionError("write forbidden")), \
                patch.object(Path, "write_bytes", side_effect=AssertionError("write forbidden")), \
                patch.object(validate, "run_command", return_value={"passed": True}), \
                patch.object(validate, "check_projection", return_value={"errors": [], "review": [], "counts": {}}):
            # 内存测试不再启动子测试；真实读取现库、基线和当前文档。
            report = validate.run_validation(run_tests=False)
        self.assertIn("database", report)

    def test_old_nonempty_verification_paths_require_explicit_migration(self):
        payload = '{"schema":1,"已鉴别":{"json-db/en/01WAR/0101 Cadenza":{"文件":{}}}}'
        with patch.object(verify_dir.os.path, "exists", return_value=True), \
                patch("builtins.open", return_value=io.StringIO(payload)):
            with self.assertRaises(SystemExit) as raised:
                verify_dir.load()
        self.assertIn("人工确认路径迁移", str(raised.exception))


if __name__ == "__main__":
    unittest.main()
