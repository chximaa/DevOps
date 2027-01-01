"""Normalize scanner reports, publish aggregate counts, and enforce the release policy."""
from collections import Counter
import json
import math
import os
from pathlib import Path
import sys

from dast import CHECKS

BLOCKING = {"ERROR", "HIGH", "CRITICAL"}


def classify(tool, identifier, severity, scores=()):
    scores = [float(value) for value in scores]
    if not all(math.isfinite(score) and 0 <= score <= 10 for score in scores):
        raise ValueError("Invalid CVSS")
    score = max(scores, default=None)
    return dict(tool=tool, id=identifier, severity=severity, cvss=score,
                blocked=severity in BLOCKING or (score is not None and score > 5))


def parse(tool, report):
    if tool == "sast":
        if report["errors"] or not report["paths"]["scanned"] or not isinstance(report["results"], list):
            raise ValueError("Incomplete Semgrep analysis")
        for item in report["results"]:
            yield classify(tool, item["check_id"], item["extra"]["severity"])
    elif tool == "dast":
        checks = report["checks"]
        if len(checks) != len(CHECKS) or {item["name"] for item in checks} != {row[0] for row in CHECKS}:
            raise ValueError("Incomplete dynamic checks")
        for item in checks:
            if item["passed"] is not True:
                yield classify(tool, item["name"], "HIGH")
    else:
        if report["SchemaVersion"] != 2 or not report["Results"]:
            raise ValueError("Incomplete Trivy report")
        if not any(r.get("Type") == "jar" and r.get("Packages") for r in report["Results"]):
            raise ValueError("Missing Java package inventory")
        if tool == "container":
            if not any(r.get("Class") == "os-pkgs" and r.get("Packages") for r in report["Results"]):
                raise ValueError("Missing OS package inventory")
            if not any(r.get("Type") == "dockerfile" and r.get("MisconfSummary") for r in report["Results"]):
                raise ValueError("Missing image configuration checks")
        for result in report["Results"]:
            for vuln in result.get("Vulnerabilities", []):
                scores = [value for source in vuln.get("CVSS", {}).values()
                          for key, value in source.items() if key in ("V2Score", "V3Score", "V4Score")]
                yield classify(tool, vuln["VulnerabilityID"], vuln["Severity"], scores)
            for config in result.get("Misconfigurations", []):
                if config.get("Status", "FAIL") == "FAIL":
                    yield classify(tool, config["ID"], config["Severity"])


def evaluate(directory):
    findings, errors, rows = [], [], []
    for tool in ("sast", "sca", "container", "dast"):
        try:
            raw = (directory / f"{tool}.json").read_text(encoding="utf-8-sig")
            records = list(parse(tool, json.loads(raw)))
        except (OSError, ValueError, KeyError, TypeError, AttributeError) as exc:
            errors.append(tool)
            print(f"::error::{tool}: missing or invalid report ({type(exc).__name__})")
            continue
        findings.extend(records)
        rows.append(f"| {tool} | {len(records)} | {sum(item['blocked'] for item in records)} |")
    counts = Counter(item["severity"] for item in findings)
    blocked = sum(item["blocked"] for item in findings)
    status = "BLOCK" if blocked or errors else "PASS"
    summary = dict(status=status, blocking=blocked, invalid=errors, severities=counts, findings=findings)
    directory.mkdir(exist_ok=True, parents=True)
    (directory / "summary.json").write_text(json.dumps(summary, indent=2) + "\n", encoding="utf-8")
    message = "\n".join(["## Security gate: " + status, "| Scan | Findings | Blocking |",
                         "| --- | ---: | ---: |", *rows, "", f"Invalid reports: {len(errors)}"])
    print(message)
    if os.getenv("GITHUB_STEP_SUMMARY"):
        with open(os.environ["GITHUB_STEP_SUMMARY"], "a", encoding="utf-8") as stream:
            print(message, file=stream)
    if os.getenv("GITHUB_OUTPUT"):
        with open(os.environ["GITHUB_OUTPUT"], "a", encoding="utf-8") as stream:
            print(f"blocking={blocked}", file=stream)
    if blocked:
        print(f"::error::{blocked} finding(s) exceed the release threshold.")
    return status == "PASS"


if __name__ == "__main__":
    sys.exit(0 if evaluate(Path("target/security")) else 1)
