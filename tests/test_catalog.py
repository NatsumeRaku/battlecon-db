"""目录投影、候选隔离及人工登记保护的回归测试。"""
from contextlib import redirect_stdout
import hashlib
import io
import json
from pathlib import Path
import sys
import tempfile
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
from catalog import CARDS, IDENTITY_MAP, VERSIONS, check_catalog, json_text, main


def pack(ref, directory, diy=False):
    result = {"pack_ref": ref, "directory": directory, "ruleset_version": None,
              "printing_version": None,
              "text_provenance": {language: {"status": "pending_verification", "nature": None,
                                             "evidence": []}
                                  for language in (("zh",) if diy else ("en", "zh"))},
              "notes": None}
    if diy:
        result["design_version"] = None
    return result


class CatalogTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name)
        for tree in ("en", "zh", "zh-diy"):
            (self.root / CARDS / tree).mkdir(parents=True)
        self.versions = {"schema_version": 1,
                         "official_packs": [pack("official:WAR", "01WAR")],
                         "diy_packs": [pack("diy:demo", "原创", True)]}
        self.save_versions()

    def save_versions(self):
        target = self.root / VERSIONS
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_text(json_text(self.versions), encoding="utf-8")

    def card(self, tree="en", entry_id="010101", filename=None, **fields):
        data = {"id": entry_id, "name": "Example", "category": "Style"}
        data.update(fields)
        target = self.root / CARDS / tree / "01WAR" / "0101 Example" / (
            filename or f"{entry_id}_example.json")
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_text(json_text(data), encoding="utf-8")
        return target

    def generate(self):
        report = check_catalog(self.root, write=True)
        self.assertFalse(report["errors"], report["errors"])
        return report

    def test_default_check_is_read_only_and_requires_existing_projection(self):
        source = self.card()
        original = source.read_bytes()
        metadata = (self.root / VERSIONS).read_bytes()
        report = check_catalog(self.root)
        self.assertEqual([item["code"] for item in report["errors"]], ["projection_read"])
        self.assertFalse((self.root / IDENTITY_MAP).exists())
        self.assertEqual(source.read_bytes(), original)
        self.assertEqual((self.root / VERSIONS).read_bytes(), metadata)

    def test_deterministic_projection_preserves_sources_and_omits_card_effects(self):
        source = self.card(effects=[{"text": "UNIQUE_EFFECT_TEXT"}])
        original = source.read_bytes()
        first = self.generate()
        serialized = (self.root / IDENTITY_MAP).read_bytes()
        second = self.generate()
        self.assertTrue(first["updated"])
        self.assertFalse(second["updated"])
        self.assertEqual((self.root / IDENTITY_MAP).read_bytes(), serialized)
        self.assertEqual(source.read_bytes(), original)
        record = first["projection"]["records"][0]
        self.assertEqual(record["record_ref"], "official:en:010101")
        self.assertEqual(record["sha256"], hashlib.sha256(original).hexdigest())
        self.assertIsNone(record["physical_card_id"])
        self.assertIsNone(record["rule_entity_id"])
        self.assertNotIn("UNIQUE_EFFECT_TEXT", serialized.decode())
        self.assertFalse(check_catalog(self.root)["errors"])

    def test_source_change_reports_drift_without_rewriting_projection(self):
        source = self.card()
        self.generate()
        old_projection = (self.root / IDENTITY_MAP).read_bytes()
        source.write_text(source.read_text() + "\n", encoding="utf-8")
        changed = source.read_bytes()
        report = check_catalog(self.root)
        self.assertEqual([item["code"] for item in report["errors"]], ["projection_drift"])
        self.assertEqual((self.root / IDENTITY_MAP).read_bytes(), old_projection)
        self.generate()
        self.assertEqual(source.read_bytes(), changed)

    def test_identity_conflict_is_quarantined_but_does_not_fail_catalog_check(self):
        self.card(entry_id="010611", name="Human", category="Form", stats={})
        self.card(tree="zh", entry_id="010611", name="Elemental", category="Form",
                  stats={"power": "+2"})
        report = self.generate()
        pair = report["projection"]["candidate_pairs"][0]
        self.assertEqual(pair["status"], "identity_conflict")
        self.assertEqual(pair["different_fields"], ["name", "stats"])
        self.assertEqual(report["projection"]["quarantined_record_refs"],
                         ["official:en:010611", "official:zh:010611"])
        self.assertFalse(check_catalog(self.root)["errors"])

    def test_name_format_and_placeholder_are_distinct_from_identity_conflicts(self):
        self.card(name="Cross Up")
        self.card(tree="zh", name="CrossUp")
        self.card(entry_id="010102", name="Real name")
        self.card(tree="zh", entry_id="010102", name="[blank]")
        self.card(entry_id="010103", name="A")
        self.card(tree="zh", entry_id="010103", name="A")
        report = self.generate()
        statuses = {p["original_id"]: p["status"] for p in report["projection"]["candidate_pairs"]}
        self.assertEqual(statuses, {"010101": "format_difference", "010102": "placeholder",
                                    "010103": "same_id_candidate"})
        self.assertEqual(report["projection"]["quarantined_record_refs"], [])

    def test_placeholder_is_not_quarantined_even_when_other_fields_are_incomplete(self):
        self.card(stats={"power": "+1"})
        self.card(tree="zh", name="[blank]", stats={})
        report = self.generate()
        pair = report["projection"]["candidate_pairs"][0]
        self.assertEqual(pair["status"], "placeholder")
        self.assertEqual(pair["different_fields"], ["name", "stats"])
        self.assertEqual(report["projection"]["quarantined_record_refs"], [])

    def test_card_face_links_stay_within_the_original_language_tree(self):
        link = {"side": "face", "id": "010101b"}
        self.card(linked=link)
        self.card(entry_id="010101b", linked={"side": "back", "id": "010101"})
        self.card(tree="zh", linked=link)
        report = self.generate()
        records = {r["record_ref"]: r for r in report["projection"]["records"]}
        self.assertEqual(records["official:en:010101"]["face_link"]["target_record_ref"],
                         "official:en:010101b")
        self.assertIsNone(records["official:zh:010101"]["face_link"]["target_record_ref"])
        self.assertIn("source_link_unresolved", [item["code"] for item in report["review"]])

    def test_diy_without_id_uses_path_locator_and_does_not_infer_versions(self):
        source = self.root / CARDS / "zh-diy" / "原创" / "斗士" / "风格.json"
        source.parent.mkdir(parents=True)
        source.write_text(json_text({"名称": {"α面": "正面", "β面": "背面"},
                                     "来源": "DIY-工坊v2"}), encoding="utf-8")
        self.card(source="Official Card 2025 (TTS Mod)")
        metadata = (self.root / VERSIONS).read_bytes()
        report = self.generate()
        record = next(r for r in report["projection"]["records"] if r["tree"] == "zh-diy")
        self.assertEqual(record["record_ref"], "diy-path:" + source.relative_to(self.root).as_posix())
        self.assertEqual(record["language"], "zh")
        self.assertEqual(record["name_status"], "known")
        self.assertIsNone(record["original_id"])
        self.assertEqual((self.root / VERSIONS).read_bytes(), metadata)
        self.assertIsNone(self.versions["diy_packs"][0]["design_version"])
        self.assertIsNone(self.versions["official_packs"][0]["printing_version"])

    def test_manual_version_decisions_survive_regeneration(self):
        self.card()
        entry = self.versions["official_packs"][0]
        entry.update(ruleset_version="example-ruleset", printing_version="example-printing")
        entry["text_provenance"]["en"] = {"status": "verified", "nature": "example-classification",
                                           "evidence": ["evidence/example"]}
        self.save_versions()
        original = (self.root / VERSIONS).read_bytes()
        self.generate()
        self.assertEqual((self.root / VERSIONS).read_bytes(), original)
        self.assertEqual(entry["text_provenance"]["zh"]["status"], "pending_verification")

    def test_unknown_metadata_fields_are_errors_and_do_not_overwrite_existing_files(self):
        self.card()
        self.generate()
        original = (self.root / IDENTITY_MAP).read_bytes()
        self.versions["official_packs"][0]["unrecognized_decision"] = "preserve me"
        self.save_versions()
        metadata = (self.root / VERSIONS).read_bytes()
        report = check_catalog(self.root, write=True)
        self.assertIn("version_metadata", [item["code"] for item in report["errors"]])
        self.assertEqual((self.root / VERSIONS).read_bytes(), metadata)
        self.assertEqual((self.root / IDENTITY_MAP).read_bytes(), original)

    def test_duplicate_official_ids_and_unknown_packs_cannot_be_projected(self):
        self.card()
        self.card(filename="010101_duplicate.json")
        report = check_catalog(self.root, write=True)
        self.assertIn("duplicate_record_ref", [item["code"] for item in report["errors"]])
        self.assertFalse((self.root / IDENTITY_MAP).exists())
        self.versions["official_packs"] = []
        self.save_versions()
        report = check_catalog(self.root, write=True)
        self.assertIn("unknown_pack", [item["code"] for item in report["errors"]])

    def test_json_cli_includes_full_projection_and_review(self):
        self.card(name="Cross Up")
        self.card(tree="zh", name="CrossUp")
        self.generate()
        stream = io.StringIO()
        with redirect_stdout(stream):
            code = main(["check", "--root", str(self.root), "--json"])
        report = json.loads(stream.getvalue())
        self.assertEqual(code, 0)
        self.assertEqual(report["counts"], {"en": 1, "zh": 1, "zh-diy": 0})
        self.assertEqual(len(report["projection"]["records"]), 2)
        self.assertEqual(report["review"][0]["code"], "format_difference")


if __name__ == "__main__":
    unittest.main()
