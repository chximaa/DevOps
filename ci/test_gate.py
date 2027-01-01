import json
from contextlib import redirect_stdout
from io import StringIO
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

from dast import CHECKS
from gate import classify, evaluate, parse


INVENTORY = [{"Type": "jar", "Packages": [{"Name": "sample"}]},
             {"Class": "os-pkgs", "Packages": [{"Name": "system"}]},
             {"Type": "dockerfile", "MisconfSummary": {"Successes": 1}}]


class GateTest(unittest.TestCase):
    def test_strict_boundary_and_equivalents(self):
        self.assertFalse(classify("sca", "example", "MEDIUM", [5])["blocked"])
        self.assertTrue(classify("sca", "example", "MEDIUM", [4, 5.1])["blocked"])
        for level in ("ERROR", "HIGH", "CRITICAL"):
            self.assertTrue(classify("test", "example", level)["blocked"])

    def test_trivy_config_and_scores(self):
        report = {"SchemaVersion": 2, "Results": [*INVENTORY, {
            "Vulnerabilities": [{"VulnerabilityID": "EXAMPLE", "Severity": "MEDIUM",
                                 "CVSS": {"vendor": {"V3Score": 6}}}],
            "Misconfigurations": [{"ID": "TEST", "Severity": "HIGH", "Status": "FAIL"}]}]}
        self.assertEqual([r["blocked"] for r in parse("container", report)], [True, True])

    @patch.dict("os.environ", {"GITHUB_STEP_SUMMARY": "", "GITHUB_OUTPUT": ""})
    def test_empty_missing_and_incomplete_reports(self):
        with tempfile.TemporaryDirectory() as tmp, redirect_stdout(StringIO()):
            root = Path(tmp)
            self.assertFalse(evaluate(root))
            for tool in ["container", "sca"]:
                (root / f"{tool}.json").write_text(json.dumps({"SchemaVersion": 2, "Results": INVENTORY}))
            (root / "sast.json").write_text('{"paths":{"scanned":["x"]},"results":[],"errors":[]}')
            (root / "dast.json").write_text('{"checks":[]}')
            self.assertFalse(evaluate(root))
            checks = [{"name": row[0], "passed": True} for row in CHECKS]
            (root / "dast.json").write_text(json.dumps({"checks": checks}))
            self.assertTrue(evaluate(root))
            checks[0]["passed"] = False
            (root / "dast.json").write_text(json.dumps({"checks": checks}))
            self.assertFalse(evaluate(root))


if __name__ == "__main__":
    unittest.main()
