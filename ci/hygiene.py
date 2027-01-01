"""Run identical hygiene checks on the index or every incoming commit."""
import argparse
import hashlib
import os
from pathlib import Path
import platform
import subprocess
import tarfile
import tempfile
import urllib.request
import zipfile

VERSION = "8.30.1"
DOWNLOADS = {
    "Windows": ("windows_x64.zip", "d29144deff3a68aa93ced33dddf84b7fdc26070add4aa0f4513094c8332afc4e"),
    "Linux": ("linux_x64.tar.gz", "551f6fc83ea457d62a0d98237cbad105af8d557003051f41f3e7ca7b3f2470eb"),
}


def git(*args):
    return subprocess.check_output(["git", *args], text=True).strip()


def install():
    if platform.machine().lower() not in ("amd64", "x86_64") or platform.system() not in DOWNLOADS:
        raise SystemExit("Automatic installation supports Windows/Linux x64 only.")
    suffix, checksum = DOWNLOADS[platform.system()]
    binary = "gitleaks.exe" if os.name == "nt" else "gitleaks"
    tool = Path(git("rev-parse", "--git-path", "hook-tools")) / VERSION / binary
    if not tool.is_file():
        tool.parent.mkdir(parents=True, exist_ok=True)
        url = f"https://github.com/gitleaks/gitleaks/releases/download/v{VERSION}/gitleaks_{VERSION}_{suffix}"
        with tempfile.TemporaryDirectory() as tmp:
            archive = Path(tmp) / suffix
            urllib.request.urlretrieve(url, archive)
            if hashlib.sha256(archive.read_bytes()).hexdigest() != checksum:
                raise SystemExit("Gitleaks checksum mismatch")
            if os.name == "nt":
                with zipfile.ZipFile(archive) as package:
                    data = package.read(binary)
            else:
                with tarfile.open(archive) as package:
                    data = package.extractfile(binary).read()
            tool.write_bytes(data)
            tool.chmod(0o755)
    return str(tool.resolve())


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--base", help="Previous push SHA or pull request base")
    parser.add_argument("--head", default="HEAD")
    opt = parser.parse_args()
    cmd = [install(), "git", "--redact=100", "--no-banner"]
    if opt.base is None:
        subprocess.run(["git", "diff", "--cached", "--check"], check=True, stdout=subprocess.DEVNULL)
        cmd.append("--staged")
        print("Whitespace: OK (staged files)", flush=True)
    else:
        head = git("rev-parse", "--verify", opt.head + "^{commit}")
        if opt.base == "0" * 40:
            revision = head
        else:
            base = git("rev-parse", "--verify", opt.base + "^{commit}")
            revision = base + ".." + head
        commits = git("rev-list", revision).splitlines()
        for commit in commits:
            subprocess.run(["git", "diff-tree", "--root", "-r", "-m", "--check", commit],
                           check=True, stdout=subprocess.DEVNULL)
        print(f"Whitespace: OK ({len(commits)} incoming commits)", flush=True)
        cmd += ["--log-opts", "--full-history -m " + revision]
    subprocess.run(cmd, check=True)


if __name__ == "__main__":
    try:
        main()
    except subprocess.CalledProcessError as error:
        raise SystemExit(f"Commit refused: {error.cmd[0]} {error.cmd[1]} failed ({error.returncode}). "
                         "Check whitespace with git diff --check and remove any secrets.")
