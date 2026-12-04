import importlib.util
import json
import unittest
from contextlib import redirect_stderr, redirect_stdout
from io import StringIO
from pathlib import Path
from tempfile import TemporaryDirectory

ROOT = Path(__file__).resolve().parents[1]
SPEC = importlib.util.spec_from_file_location(
    "check_auto_ison", ROOT / "digital_scores" / "check_auto_ison.py"
)
check_auto_ison = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(check_auto_ison)


class CheckAutoIsonTests(unittest.TestCase):
    def setUp(self):
        self.temporary = TemporaryDirectory()
        self.root = Path(self.temporary.name)

    def tearDown(self):
        self.temporary.cleanup()

    def write_score(self, *, sidecar=None):
        byzx = self.root / "draft-hymn.byzx"
        elements = [{"elementType": "Martyria", "note": "Thi"}]
        elements += [{"elementType": "Note"} for _ in range(3)]
        elements += [{"elementType": "Martyria", "note": "Thi"}]
        elements += [{"elementType": "Note"} for _ in range(3)]
        byzx.write_text(json.dumps({"staff": {"elements": elements}}), encoding="utf-8")
        if sidecar is not None:
            byzx.with_suffix(".notes.json").write_text(
                json.dumps({"schema": 1, "physical": sidecar}), encoding="utf-8"
            )
        return byzx

    def run_check(self, *argv):
        output = StringIO()
        with redirect_stdout(output), redirect_stderr(StringIO()):
            code = check_auto_ison.main(list(argv))
        return code, output.getvalue()

    def test_reports_the_mode_default_and_a_missing_sidecar(self):
        byzx = self.write_score()
        code, output = self.run_check(str(byzx), "--tone-label", "Ἦχος βαρύς")
        self.assertEqual(code, 0)
        self.assertIn("ήχος: 7", output)
        self.assertIn("προεπιλογή: Ζω", output)
        self.assertIn("σημάδια (1): [1] Ζω", output)
        self.assertIn("Λείπει το .notes.json", output)
        self.assertIn("μπαίνει Ζω", output)

    def test_plygal_fourth_switches_to_di_above_pa(self):
        byzx = self.write_score(
            sidecar={
                "1": ["Thi"],
                "2": ["Ke"],
                "3": ["Zo"],
                "5": ["Pa"],
                "6": ["Vou"],
                "7": ["Ga"],
            }
        )
        code, output = self.run_check(
            str(byzx), "--tone-label", "Ἦχος πλ. δ΄ · Νη · διατονικός"
        )
        self.assertEqual(code, 0)
        self.assertIn("προεπιλογή: Νη", output)
        self.assertIn("σημάδια (2): [1] Νη · [5] Δι", output)
        self.assertNotIn("Λείπει το .notes.json", output)

    def test_a_score_without_a_mode_gets_no_ison(self):
        byzx = self.write_score()
        code, output = self.run_check(
            str(byzx), "--tone-label", "Δεν δηλώνεται μαρτυρία/ήχος"
        )
        self.assertEqual(code, 1)
        self.assertIn("Δεν αναγνωρίζεται ήχος", output)

    def test_a_byzx_without_a_tone_label_is_a_usage_error(self):
        byzx = self.write_score()
        with self.assertRaises(SystemExit) as raised:
            self.run_check(str(byzx))
        self.assertEqual(raised.exception.code, 2)

    def test_genus_override_is_temporary(self):
        byzx = self.write_score()
        code, output = self.run_check(
            str(byzx),
            "--tone-label",
            "Ἦχος βαρύς · Ζω",
            "--genus",
            "enharmonic",
        )
        self.assertEqual(code, 0)
        self.assertIn("προεπιλογή: Γα", output)
        self.assertNotIn("draft-hymn", check_auto_ison.ison_genus_table())


if __name__ == "__main__":
    unittest.main()
