import importlib
import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
SCRIPT = REPO / "skills/artifact-acceptance/scripts/artifact_acceptance.py"
sys.path.insert(0, str(SCRIPT.parent))
app = importlib.import_module("artifact_acceptance")


class AcceptanceTests(unittest.TestCase):
    def test_examples_through_cli(self):
        for name, exit_code in [("contract.json", 0), ("broken-contract.json", 1)]:
            run = subprocess.run(
                [sys.executable, str(SCRIPT), "examples/delivery", f"examples/{name}", "--format", "json"],
                cwd=REPO, capture_output=True, text=True, check=False,
            )
            self.assertEqual(run.returncode, exit_code, run.stderr)
            report = json.loads(run.stdout)
            self.assertEqual(report["passed"], exit_code == 0)
            self.assertRegex(report["files"][0]["sha256"], r"^[a-f0-9]{64}$")
            if exit_code == 1:
                self.assertEqual([item["status"] for item in report["files"]], ["failed"] * 3)

    def test_rejects_escape_and_case_insensitive_duplicate(self):
        with tempfile.TemporaryDirectory() as temp:
            contract = Path(temp) / "contract.json"
            for rules in [[{"path": "../item"}], [{"path": "a"}, {"path": "A"}], [{"path": "c:/item"}]]:
                contract.write_text(json.dumps({"schema": app.SCHEMA, "files": rules}), encoding="utf-8")
                with self.assertRaises(ValueError):
                    app.load_contract(contract)

    def test_case_mismatch_and_digest_mismatch_are_findings(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp).resolve()
            (root / "file.txt").write_bytes(b"abc")
            self.assertIn("case mismatch", app.inspect_file(root, {"path": "File.txt"})["findings"][0])
            result = app.inspect_file(root, {"path": "file.txt", "sha256": "0" * 64})
            self.assertEqual(result["status"], "failed")
            self.assertEqual(result["bytes"], 3)

    def test_transfer_checks_the_trusted_receipt_and_rejects_changed_contract(self):
        examples = REPO / "examples"
        contract = examples / "contract.json"
        approved = app.check(examples / "delivery", contract)
        self.assertTrue(app.check(examples / "transferred", contract)["passed"])
        with tempfile.TemporaryDirectory() as temp:
            receipt = Path(temp) / "receipt.json"
            receipt.write_text(json.dumps(approved), encoding="utf-8")
            checked = app.check(examples / "transferred", contract, receipt)
            self.assertTrue(checked["referenceChecked"])
            self.assertFalse(checked["passed"])
            self.assertEqual(checked["files"][0]["findings"], ["SHA-256 differs from the reference receipt"])
            self.assertEqual(checked["files"][2]["status"], "absent_optional")
            with self.assertRaisesRegex(ValueError, "passing receipt"):
                app.check(examples / "delivery", examples / "broken-contract.json", receipt)
