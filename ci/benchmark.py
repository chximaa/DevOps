"""Compare two clean builds without touching the developer's Maven repository."""
import os
from pathlib import Path
import shutil
import subprocess
import tempfile
import time

root = Path(__file__).resolve().parents[1]
with tempfile.TemporaryDirectory(prefix="registry-benchmark-") as tmp:
    work = Path(tmp)
    for name in ("pom.xml", "mvnw", "mvnw.cmd"):
        shutil.copy2(root / name, work)
    for name in ("src", ".mvn"):
        shutil.copytree(root / name, work / name)
    wrapper = work / ("mvnw.cmd" if os.name == "nt" else "mvnw")
    cmd = [str(wrapper), "-B", "-ntp", "-Dmaven.repo.local=" + str(work / "repository"),
           "clean", "package"]
    times = []
    for label in ("cold", "warm"):
        start = time.perf_counter()
        subprocess.run(cmd, cwd=work, check=True)
        times.append(time.perf_counter() - start)
        print(f"{label}: {times[-1]:.2f} s", flush=True)
    summary = (f"Maven clean package | cold: {times[0]:.2f} s | warm: {times[1]:.2f} s"
               f" | reduction: {100 * (1 - times[1] / times[0]):.1f}%")
    print(summary)
    if os.getenv("GITHUB_STEP_SUMMARY"):
        with open(os.environ["GITHUB_STEP_SUMMARY"], "a", encoding="utf-8") as stream:
            print(summary, file=stream)
