"""Start a disposable candidate and a separate HTTP client, with no published ports."""
import argparse
import json
from pathlib import Path
import subprocess
import uuid


def sarif(checks):
    """Export failed HTTP checks for DefectDojo without any request or response bodies."""
    results = [{"ruleId": item["name"], "level": "error",
                "message": {"text": f"HTTP policy check failed: {item['name']}"},
                "locations": [{"physicalLocation": {"artifactLocation": {"uri": "ci/dast.py"}}}]}
               for item in checks if not item["passed"]]
    return {"version": "2.1.0", "runs": [
        {"tool": {"driver": {"name": "Registry HTTP checks"}}, "results": results}]}


def docker(*args):
    return subprocess.check_output(["docker", *args], text=True).strip()


def check(image, output):
    name = "registry-check-" + uuid.uuid4().hex[:12]
    isolated = ["--cap-drop=ALL", "--security-opt=no-new-privileges", "--read-only",
                "--tmpfs", "/tmp:rw,nosuid,nodev,size=64m"]
    docker("run", "--name", name, "-d", "--network=none", *isolated,
           "-e", "SPRING_DATASOURCE_URL=jdbc:h2:mem:security", image)
    try:
        print("Candidate:", docker("inspect", "--format",
              "{{.Config.Image}} user={{.Config.User}} network={{.HostConfig.NetworkMode}}", name))
        script = Path(__file__).with_name("dast.py").resolve()
        raw = docker("run", "--rm", "--network=container:" + name, *isolated,
                     "--user=65534:65534", "-v", f"{script}:/dast.py:ro",
                     "python:3.13-alpine", "python", "-B", "/dast.py")
        checks = json.loads(raw)["checks"]
        output.parent.mkdir(exist_ok=True, parents=True)
        output.write_text(raw + "\n", encoding="utf-8")
        output.with_suffix(".sarif").write_text(json.dumps(sarif(checks)), encoding="utf-8")
        for item in checks:
            print(f"{item['name']:18} expected={item['expected']} observed={item['observed']} "
                  f"passed={item['passed']}")
        if not checks or not all(item["passed"] for item in checks):
            raise SystemExit("Dynamic security checks failed")
    finally:
        docker("rm", "-fv", name)


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("image")
    parser.add_argument("--output", type=Path, default=Path("target/security/dast.json"))
    args = parser.parse_args()
    check(args.image, args.output)
