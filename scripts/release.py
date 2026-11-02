#!/usr/bin/env python3
"""Prepare a release. The only tool that writes version numbers (see CONVENTIONS.md, Versioning).

Usage:
  python scripts/release.py 0.2.0                  dry run: checks, shows what would change and which projects are affected
  python scripts/release.py 0.2.0 --apply          write the changes
  python scripts/release.py 0.2.0 --apply --git    additionally commit "Release v0.2.0" and create the annotated tag
  python scripts/release.py 0.2.0 --owner myname   also replace OWNER in package_import_url and the READMEs
  python scripts/release.py --affected             only list the projects changed since the last tag

It writes VERSION, esphome.project.version and esphome.min_version of every project, the tag of every
package_import_url and the changelog (new heading, comparison links). Nothing is ever pushed; the commands are printed.
"""
import argparse
import datetime
import re
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
YAML_DIRS = ("core", "hardware", "i18n", "projects", "examples")
SEMVER = re.compile(r"^(\d+)\.(\d+)\.(\d+)$")
IMPORT_URL = re.compile(r"(package_import_url:\s*github://[^\s@]+)@[A-Za-z0-9._-]+")
PROJECT_VERSION = re.compile(r'(project:\n\s+name: "[^"]+"\n\s+version: )"[^"]*"')
MIN_VERSION = re.compile(r'(\n  min_version: )"[^"]*"')
INCLUDE_RE = re.compile(r"!include\s+([^\s{#]+\.yaml)")
FILE_KEY_RE = re.compile(r"^\s*file:\s*([^\s#]+\.yaml)\s*$", re.M)
LINK_LINE = re.compile(r"^\[[^\]]+\]: https?://\S+$")


def git(*args, check=False):
    res = subprocess.run(["git", *args], cwd=ROOT, capture_output=True, text=True)
    if check and res.returncode != 0:
        sys.exit(f"git {' '.join(args)} failed: {res.stderr.strip()}")
    return res


def version_tuple(text):
    m = SEMVER.match(text)
    return tuple(int(x) for x in m.groups()) if m else None


def yaml_files():
    for d in YAML_DIRS:
        yield from sorted((ROOT / d).rglob("*.yaml"))


def read(name, default=None):
    f = ROOT / name
    return f.read_text(encoding="utf-8").strip() if f.is_file() else default


def latest_tag():
    res = git("tag", "--list", "v*", "--sort=-v:refname")
    tags = [t for t in res.stdout.split() if SEMVER.match(t[1:])]
    return tags[0] if tags else None


# ---------------------------------------------------------------------------------- affected projects
def include_graph():
    """file -> set of files it includes (relative !include paths, resolved)"""
    graph = {}
    for path in yaml_files():
        text = path.read_text(encoding="utf-8")
        targets = set()
        for rel in INCLUDE_RE.findall(text) + FILE_KEY_RE.findall(text):
            if "${" in rel:
                continue
            target = (path.parent / rel).resolve()
            if target.is_file():
                targets.add(target)
        graph[path.resolve()] = targets
    return graph


def affected_projects(since):
    """projects that include (directly or indirectly) a file changed since the tag"""
    if since:
        out = git("diff", "--name-only", since, "HEAD", "--", *YAML_DIRS).stdout.split()
        out += git("diff", "--name-only", "HEAD", "--", *YAML_DIRS).stdout.split()
    else:
        return None
    changed = {(ROOT / p).resolve() for p in out}
    graph = include_graph()
    result = {}
    for project in sorted((ROOT / "projects").rglob("*.yaml")):
        seen, todo = set(), [project.resolve()]
        while todo:
            cur = todo.pop()
            if cur in seen:
                continue
            seen.add(cur)
            todo.extend(graph.get(cur, ()))
        hit = sorted(p.relative_to(ROOT).as_posix() for p in seen & changed)
        if hit:
            result[project.relative_to(ROOT).as_posix()] = hit
    return result


def print_affected(since):
    result = affected_projects(since)
    if result is None:
        print("affected projects: no earlier tag, everything is new")
        return
    all_projects = sorted(p.relative_to(ROOT).as_posix() for p in (ROOT / "projects").rglob("*.yaml"))
    print(f"projects changed since {since}: {len(result)} of {len(all_projects)}")
    for proj in all_projects:
        if proj in result:
            more = f" (+{len(result[proj]) - 3} more)" if len(result[proj]) > 3 else ""
            print(f"  changed    {proj}  <- {', '.join(result[proj][:3])}{more}")
        else:
            print(f"  unchanged  {proj}")


# ---------------------------------------------------------------------------------- changelog
def repo_url():
    url = git("remote", "get-url", "origin").stdout.strip()
    m = re.match(r"(?:https://github\.com/|git@github\.com:)([^/]+/[^/.]+)(?:\.git)?$", url)
    return f"https://github.com/{m.group(1)}" if m else None


def rebuild_links(text, base):
    """Keep a Changelog comparison links at the bottom, rebuilt from the headings"""
    lines = [l for l in text.rstrip("\n").split("\n") if not LINK_LINE.match(l)]
    body = "\n".join(lines).rstrip("\n")
    if not base:
        return body + "\n"
    released = re.findall(r"^## \[(\d+\.\d+\.\d+)\]", body, re.M)
    links = [f"[Unreleased]: {base}/compare/v{released[0]}...HEAD"] if released else []
    for i, v in enumerate(released):
        if i + 1 < len(released):
            links.append(f"[{v}]: {base}/compare/v{released[i + 1]}...v{v}")
        else:
            links.append(f"[{v}]: {base}/releases/tag/v{v}")
    return body + "\n\n" + "\n".join(links) + "\n"


def unreleased_has_content(text):
    m = re.search(r"^## \[Unreleased\]\n(.*?)(?=^## \[|\Z)", text, re.M | re.S)
    return bool(m and re.search(r"^\s*[-*] ", m.group(1), re.M))


# ---------------------------------------------------------------------------------- main
def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("version", nargs="?", help="X.Y.Z without the leading v")
    ap.add_argument("--owner", help="GitHub user or organisation that replaces OWNER")
    ap.add_argument("--apply", action="store_true", help="write the changes (default: dry run)")
    ap.add_argument("--git", action="store_true", help="commit and tag (needs --apply)")
    ap.add_argument("--affected", action="store_true", help="only list the projects changed since the last tag")
    args = ap.parse_args()

    last = latest_tag()
    if args.affected and not args.version:
        print_affected(last)
        return
    if not args.version:
        ap.error("version is required")
    new = version_tuple(args.version)
    if not new:
        sys.exit("version must look like 1.2.3 (three numbers, no leading v)")
    if args.git and not args.apply:
        sys.exit("--git needs --apply")
    tag = f"v{args.version}"
    current = read("VERSION", "0.0.0")

    problems = []
    if new <= (version_tuple(current) or (0, 0, 0)):
        problems.append(f"the new version {args.version} must be greater than VERSION {current}")
    if last and new <= version_tuple(last[1:]):
        problems.append(f"the new version {args.version} must be greater than the latest tag {last}")
    if git("rev-parse", "-q", "--verify", f"refs/tags/{tag}").returncode == 0:
        problems.append(f"tag {tag} already exists - tags are never moved or deleted")
    if git("status", "--porcelain", "--untracked-files=no").stdout.strip():
        problems.append("the working tree has uncommitted changes - commit or stash them first (releases are their own commit)")
    branch = git("rev-parse", "--abbrev-ref", "HEAD").stdout.strip()
    if branch != "main":
        problems.append(f"releases are made on main, the current branch is '{branch}'")
    if git("remote").stdout.split():
        git("fetch", "--quiet", "--tags", "origin")
        behind = git("rev-list", "--count", "HEAD..origin/main").stdout.strip()
        if behind not in ("", "0"):
            problems.append(f"main is {behind} commit(s) behind origin/main - pull first")
        if git("ls-remote", "--tags", "origin", tag).stdout.strip():
            problems.append(f"tag {tag} already exists on origin")
    else:
        print("note: no remote configured, skipping the checks against origin")
    log = ROOT / "CHANGELOG.md"
    log_text = log.read_text(encoding="utf-8") if log.is_file() else ""
    if not unreleased_has_content(log_text):
        problems.append("CHANGELOG.md has nothing under '## [Unreleased]'")

    if problems:
        print("cannot release:" if args.apply else "a real release would stop here:")
        for p in problems:
            print("  - " + p)
        if args.apply:
            sys.exit(1)

    print(f"release {args.version} (VERSION now {current}, latest tag {last or 'none'})")
    print_affected(last)

    esphome = read(".esphome-version", "")
    m = re.match(r"(\d{4})\.(\d{1,2})\.\d+$", esphome)
    min_version = f"{m.group(1)}.{m.group(2)}.0" if m else None

    changed = []

    def write(path, new_text, old_text):
        if new_text != old_text:
            changed.append(path)
            if args.apply:
                path.write_text(new_text, encoding="utf-8", newline="\n")

    write(ROOT / "VERSION", f"{args.version}\n", (ROOT / "VERSION").read_text(encoding="utf-8") if (ROOT / "VERSION").is_file() else "")
    for path in yaml_files():
        text = path.read_text(encoding="utf-8")
        new_text = IMPORT_URL.sub(rf"\1@{tag}", text)
        if args.owner:
            new_text = new_text.replace("github://OWNER/", f"github://{args.owner}/")
        if path.relative_to(ROOT).parts[0] == "projects":
            new_text = PROJECT_VERSION.sub(rf'\1"{args.version}"', new_text)
            if min_version:
                new_text = MIN_VERSION.sub(rf'\1"{min_version}"', new_text)
        write(path, new_text, text)
    if args.owner:
        for readme in ROOT.glob("README*.md"):
            text = readme.read_text(encoding="utf-8")
            write(readme, text.replace("github://OWNER/", f"github://{args.owner}/"), text)

    if log_text:
        heading = f"## [Unreleased]\n\n## [{args.version}] - {datetime.date.today().isoformat()}"
        stamped = re.sub(r"^## \[Unreleased\][ \t]*$", heading, log_text, count=1, flags=re.M)
        new_log = rebuild_links(stamped, repo_url())
        write(log, new_log, log_text)

    print(f"{'changed' if args.apply else 'would change'}: {len(changed)} file(s) -> {tag}")
    for path in changed[:12]:
        print("  " + path.relative_to(ROOT).as_posix())
    if len(changed) > 12:
        print(f"  ... and {len(changed) - 12} more")
    if not args.apply:
        print("dry run - add --apply to write")
        return

    check = subprocess.run([sys.executable, str(ROOT / "scripts" / "check.py")], cwd=ROOT)
    if check.returncode != 0:
        sys.exit("check.py failed after the bump - undo with `git checkout -- .` and fix the findings")

    if args.git:
        git("add", "--", *[p.relative_to(ROOT).as_posix() for p in changed], check=True)
        git("commit", "-m", f"Release {tag}", check=True)
        git("tag", "-a", tag, "-m", f"Release {tag}", check=True)
        print(f"committed and tagged {tag}")
        print(f"publish with:  git push origin main && git push origin {tag}")
    else:
        print("review the diff, then commit as 'Release " + tag + "' and tag it, or rerun with --git")


if __name__ == "__main__":
    main()
