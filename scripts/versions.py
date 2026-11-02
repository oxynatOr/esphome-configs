#!/usr/bin/env python3
"""List every version number of this repository in one table (read-only).

Usage: python scripts/versions.py [--neighbors DIR ...]
  --neighbors  folders that contain other git repositories (their latest tags are listed for comparison)
"""
import argparse
import re
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SEMVER = r"\d+\.\d+\.\d+"


def git(*args, cwd=ROOT):
    res = subprocess.run(["git", *args], cwd=cwd, capture_output=True, text=True)
    return res.stdout.strip() if res.returncode == 0 else ""


def tags(cwd, limit=4):
    out = git("tag", "--sort=-v:refname", cwd=cwd).splitlines()
    return ", ".join(out[:limit]) or "-"


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--neighbors", nargs="*", default=[], help="folders with other git repositories")
    args = ap.parse_args()
    values = {}  # label -> set of version strings found in this repository's files

    print("== git")
    print(f"branch        {git('rev-parse', '--abbrev-ref', 'HEAD') or '-'}")
    print(f"describe      {git('describe', '--tags', '--always', '--dirty') or '-'}")
    print(f"local tags    {tags(ROOT)}")
    remote = [l.split("refs/tags/")[1] for l in git("ls-remote", "--tags", "origin").splitlines()
              if "refs/tags/" in l and not l.endswith("^{}")]
    print(f"remote tags   {', '.join(sorted(remote)) or '- (or no network)'}")

    print("\n== files")
    vf = ROOT / "VERSION"
    version = vf.read_text(encoding="utf-8").strip() if vf.exists() else None
    print(f"VERSION       {version or '(missing)'}")
    values["VERSION"] = {version} if version else set()

    log = ROOT / "CHANGELOG.md"
    heads = re.findall(r"^## \[([^\]]+)\](?: - (\S+))?", log.read_text(encoding="utf-8"), re.M) if log.exists() else []
    print("CHANGELOG     " + (", ".join(f"{h}{' (' + d + ')' if d else ''}" for h, d in heads) or "-"))
    released = [h for h, _ in heads if re.fullmatch(SEMVER, h)]
    values["CHANGELOG (latest)"] = {released[0]} if released else set()

    print(f"{'project':32} {'project.version':16} {'import url tag':16} {'min_version'}")
    for path in sorted((ROOT / "projects").rglob("*.yaml")):
        text = path.read_text(encoding="utf-8")
        ver = re.search(r'project:\s*\n\s+name:\s*"[^"]*"\s*\n\s+version:\s*"([^"]*)"', text)
        url = re.search(r"package_import_url:\s*\S+@(\S+)", text)
        mv = re.search(r'min_version:\s*"?([\d.]+)', text)
        rel = path.relative_to(ROOT / "projects").as_posix()
        print(f"{rel:32} {ver.group(1) if ver else '-':16} {url.group(1) if url else '-':16} {mv.group(1) if mv else '-'}")
        if ver:
            values.setdefault("project.version", set()).add(ver.group(1))
        if url:
            values.setdefault("import url tag", set()).add(url.group(1).lstrip("v"))

    placeholders = set()
    for d in ("templates", "examples"):
        for path in sorted((ROOT / d).rglob("*.yaml")):
            for m in re.finditer(r'(?<![\w])version:\s*"(' + SEMVER + r')"|@v(' + SEMVER + ")", path.read_text(encoding="utf-8")):
                placeholders.add(m.group(1) or m.group(2))
    print(f"templates/examples  {', '.join(sorted(placeholders)) or '-'}")

    if args.neighbors:
        print("\n== neighbouring repositories (own counters, listed for comparison)")
        for base in args.neighbors:
            for repo in sorted(Path(base).iterdir()):
                if (repo / ".git").exists() and repo.resolve() != ROOT:
                    print(f"{repo.name:34} {tags(repo)}")

    print("\n== consistency of this repository")
    flat = {v for s in values.values() for v in s}
    for label, found in values.items():
        print(f"{label:20} {', '.join(sorted(found)) or '-'}")
    if len(flat) <= 1:
        print("-> all repository-owned numbers agree")
        return 0
    print("-> DIFFERENT numbers found: " + ", ".join(sorted(flat)))
    return 1


if __name__ == "__main__":
    sys.exit(main())
