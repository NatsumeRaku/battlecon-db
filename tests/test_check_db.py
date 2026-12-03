"""校验器关键行为的内存回归测试，不创建卡牌文件。"""
import sys
from pathlib import Path
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
from check_db import audit_records, note_paths, parse_document


def record(tree, entry_id, **fields):
    data = {"id": entry_id, "name": "Example", "category": "Style"}
    data.update(fields)
    return tree, f"data/cards/{tree}/{entry_id}_example.json", data


class CheckDatabaseTests(unittest.TestCase):
    def test_duplicate_keys_keep_their_nested_location(self):
        data, duplicates = parse_document('{"id":"010101","effects":[{"text":"a","text":"b"}]}')
        self.assertEqual(duplicates, ["$.effects[0].text"])
        self.assertEqual(data["effects"][0]["text"], "b")

    def test_nested_notes_are_found_without_scanning_text(self):
        data = {"effects": [{"text": "note is an ordinary word", "notes": "metadata"}]}
        self.assertEqual(list(note_paths(data)), ["$.effects[0].notes"])
        errors, _ = audit_records([record("en", "010101", **data)])
        self.assertEqual([item["code"] for item in errors], ["note_field"])

    def test_diy_legacy_model_is_reported_separately(self):
        errors, coverage = audit_records([
            ("zh-diy", "data/cards/zh-diy/角色/风格.json", {"名称": "示例", "备注": "旧资料"}),
        ])
        self.assertFalse(errors)
        self.assertEqual([item["code"] for item in coverage], ["diy_note_field"])

    def test_placeholder_differences_are_not_conflicts(self):
        errors, coverage = audit_records([
            record("en", "010101", stats={"power": 2}),
            record("zh", "010101", name="[blank]", stats={}),
        ])
        self.assertFalse(errors)
        self.assertEqual([item["code"] for item in coverage], ["placeholder"])

    def test_known_shared_fields_must_match(self):
        errors, _ = audit_records([
            record("en", "010101", name="Human", stats={}),
            record("zh", "010101", name="Elemental", stats={"power": "+2"}),
        ])
        self.assertEqual([item["code"] for item in errors], ["shared_field_difference"] * 2)

    def test_name_spacing_is_reviewed_separately_from_identity(self):
        errors, coverage = audit_records([
            record("en", "010101", name="Cross Up"),
            record("zh", "010101", name="CrossUp"),
        ])
        self.assertFalse(errors)
        self.assertEqual([item["code"] for item in coverage], ["shared_name_format"])

    def test_reference_available_only_in_other_language_is_coverage(self):
        errors, coverage = audit_records([
            record("en", "010101", component_list=["010102"]),
            record("en", "010102"),
            record("zh", "010101", component_list=["010102"]),
        ])
        self.assertFalse(errors)
        self.assertEqual(sum(item["code"] == "reference_other_language" for item in coverage), 1)

    def test_missing_reference_in_both_languages_is_an_error(self):
        errors, _ = audit_records([record("en", "010101", produced_by="010199")])
        self.assertEqual([item["code"] for item in errors], ["missing_reference"])

    def test_linked_target_must_reference_the_original(self):
        errors, _ = audit_records([
            record("en", "010101", linked={"side": "face", "id": "010101b"}),
            record("en", "010101b"),
        ])
        self.assertEqual([item["code"] for item in errors], ["linked_reciprocal"])

    def test_linked_side_is_required(self):
        errors, _ = audit_records([
            record("en", "010101", linked={"id": "010101b"}),
            record("en", "010101b", linked={"side": "back", "id": "010101"}),
        ])
        self.assertEqual([item["code"] for item in errors], ["linked_side_format"])

    def test_unrecognized_linked_side_is_reported(self):
        errors, _ = audit_records([
            record("en", "010101", linked={"side": "alpha", "id": "010101b"}),
            record("en", "010101b", linked={"side": "back", "id": "010101"}),
        ])
        self.assertEqual([item["code"] for item in errors], ["linked_side_format"])

    def test_mutual_face_back_pair_passes(self):
        errors, _ = audit_records([
            record("en", "010101", linked={"side": "face", "id": "010101b"}),
            record("en", "010101b", linked={"side": "back", "id": "010101"}),
        ])
        self.assertFalse(errors)

    def test_bad_filename_and_duplicate_ids_are_errors(self):
        tree, _, data = record("en", "010101")
        errors, _ = audit_records([
            record("en", "010101"),
            (tree, "data/cards/en/010102_wrong.json", data),
        ])
        self.assertEqual({item["code"] for item in errors}, {"filename_id", "duplicate_id"})


if __name__ == "__main__":
    unittest.main()
