#!/usr/bin/env python3
"""Consistency checks for esphome-configs (see CONVENTIONS.md).

Usage: python scripts/check.py [--esphome] [--tag vX.Y.Z]
  --esphome  additionally run `esphome config` for every file in projects/ and examples/
             (needs esphome installed and a secrets.yaml next to the repo root)
  --tag      CI on a tag push: the tag must be v<VERSION>
"""
import importlib.util
import re
import shutil
import tempfile
import subprocess
import sys
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parent.parent
CONTENT_DIRS = ["core", "hardware", "i18n", "projects", "examples", "templates"]
HEADER_DIRS = {"core", "hardware", "i18n", "projects", "templates"}
TAG_DIRS = {"core", "hardware", "i18n", "projects"}
ALLOWED_SECRETS = {"wifi_ssid", "wifi_password", "wifi_ap_password"}
PROJECT_PREFIX = "ioxys."
DOC_IP_PREFIXES = ("192.0.2.", "198.51.100.", "203.0.113.", "0.0.0.0", "255.255.255.")

KEBAB = re.compile(r"^[a-z0-9]+(-[a-z0-9]+)*$")
SNAKE = re.compile(r"^[a-z][a-z0-9_]*$")
IP_RE = re.compile(r"\b(?:\d{1,3}\.){3}\d{1,3}\b")
MAC_RE = re.compile(r"\b(?:[0-9A-Fa-f]{2}:){5}[0-9A-Fa-f]{2}\b")
SECRET_RE = re.compile(r"!secret\s+([^\s#]+)")
TXT_REF_RE = re.compile(r"\$\{?(txt_[a-z0-9_]+)\}?")
SEMVER_RE = re.compile(r"^\d+\.\d+\.\d+$")
SEMVER_TAG_RE = re.compile(r"^v\d+\.\d+\.\d+$")
COMMIT_RE = re.compile(r"^[0-9a-f]{40}$")
COMPONENT_REF_RE = re.compile(r"source:\s*github://([^/\s\"']+/[^/@\s\"']+)@([A-Za-z0-9._-]+)")
ESPHOME_VERSION_RE = re.compile(r"^(\d{4})\.(\d{1,2})\.\d+$")
REPO_NAME = "esphome-configs"
REPO_REF_RE = re.compile(rf"github://[^/\s\"']+/{REPO_NAME}/")
INCLUDE_RE = re.compile(r"!include\s+([^\s{#]+\.yaml)")
FILE_KEY_RE = re.compile(r"^\s*file:\s*([^\s#]+\.yaml)\s*$", re.M)
GITREF_RE = re.compile(r"github://([^/\s\"']+)/([^/\s\"']+)/([^\s\"'@]+)@([A-Za-z0-9._-]+)")


class Loader(yaml.SafeLoader):
    """SafeLoader that tolerates ESPHome's custom tags (!secret, !lambda, !include ...)."""


def _any_tag(loader, _suffix, node):
    if isinstance(node, yaml.ScalarNode):
        return loader.construct_scalar(node)
    if isinstance(node, yaml.SequenceNode):
        return loader.construct_sequence(node, deep=True)
    return loader.construct_mapping(node, deep=True)


Loader.add_multi_constructor("!", _any_tag)

errors = []


def err(path, msg):
    errors.append(f"{path.relative_to(ROOT).as_posix()}: {msg}")


def yaml_files():
    for d in CONTENT_DIRS:
        base = ROOT / d
        if base.is_dir():
            yield from sorted(base.rglob("*.yaml"))


def walk_ids(path, obj):
    if isinstance(obj, dict):
        for k, v in obj.items():
            if k == "id" and isinstance(v, str) and "${" not in v and not SNAKE.match(v):
                err(path, f"id '{v}' is not snake_case")
            walk_ids(path, v)
    elif isinstance(obj, list):
        for item in obj:
            walk_ids(path, item)


def subs_of(data):
    subs = data.get("substitutions") if isinstance(data, dict) else None
    return subs if isinstance(subs, dict) else {}


def main():
    run_esphome = "--esphome" in sys.argv
    tag = sys.argv[sys.argv.index("--tag") + 1] if "--tag" in sys.argv else None
    parsed = {}

    for path in yaml_files():
        rel = path.relative_to(ROOT)
        top = rel.parts[0]
        text = path.read_text(encoding="utf-8")

        # naming
        for part in rel.parts[:-1]:
            if not KEBAB.match(part):
                err(path, f"directory '{part}' is not kebab-case")
        if not KEBAB.match(path.stem):
            err(path, "file name is not kebab-case")
        if re.fullmatch(r"v\d+", path.stem):
            err(path, "revision files are named rev<N>.yaml, not v<N> (v<N> looks like a release)")

        # parse
        try:
            data = yaml.load(text, Loader=Loader)
        except yaml.YAMLError as e:
            err(path, f"YAML error: {str(e).splitlines()[0]}")
            continue
        parsed[path] = data

        # header block
        if top in HEADER_DIRS:
            head = "\n".join(text.splitlines()[:15])
            for key in ("# Purpose:", "# Substitutions:"):
                if key not in head:
                    err(path, f"header block is missing '{key}' in the first 15 lines")

        # substitutions naming
        for key in () if top == "templates" else subs_of(data):
            if not SNAKE.match(str(key)):
                err(path, f"substitution '{key}' is not snake_case")
            if top == "i18n" and not str(key).startswith("txt_"):
                err(path, f"i18n key '{key}' must start with 'txt_'")

        walk_ids(path, data)

        # secrets, IPs, MACs
        for name in SECRET_RE.findall(text):
            if name not in ALLOWED_SECRETS:
                err(path, f"!secret '{name}' is not in the allowed list {sorted(ALLOWED_SECRETS)}")
        for ip in IP_RE.findall(text):
            if not ip.startswith(DOC_IP_PREFIXES):
                err(path, f"IP address '{ip}' (use documentation ranges 192.0.2.x etc.)")
        for mac in MAC_RE.findall(text):
            err(path, f"MAC address '{mac}' must not be committed")

        # references between repository files must be relative includes; github:// is only for package_import_url
        for line in text.splitlines():
            if REPO_REF_RE.search(line) and not line.lstrip().startswith("package_import_url"):
                err(path, f"use a relative !include instead of a github:// reference to this repository: {line.strip()[:90]}")
        if top != "templates":
            for target in INCLUDE_RE.findall(text) + FILE_KEY_RE.findall(text):
                if "${" in target or target.startswith(("/", "http")):
                    continue
                if not (path.parent / target).is_file():
                    err(path, f"!include target '{target}' does not exist")

        # package_import_url must not point to a moving branch
        for line in text.splitlines():
            m = GITREF_RE.search(line)
            if m and m.group(4) in ("main", "master"):
                err(path, f"reference @{m.group(4)} is not allowed, use a release tag")
            # external components of other repositories: a release tag or a full commit, never a branch
            m = COMPONENT_REF_RE.search(line)
            if m and not (SEMVER_TAG_RE.match(m.group(2)) or COMMIT_RE.match(m.group(2))):
                err(path, f"external component {m.group(1)} is pinned to '{m.group(2)}': use a release tag (vX.Y.Z) or a full commit hash")

        # projects
        if top == "projects":
            check_project(path, rel, data)

    check_versions(parsed, tag)
    check_i18n(parsed)
    check_markdown()
    check_catalog()

    if run_esphome:
        run_esphome_config()

    if errors:
        print(f"{len(errors)} problem(s) found:")
        for e in errors:
            print("  - " + e)
        return 1
    print(f"OK ({len(parsed)} YAML files checked)")
    return 0


def read_single_line(name):
    """first line of a one-value file in the repository root (VERSION, .esphome-version), or None"""
    f = ROOT / name
    if not f.is_file():
        errors.append(f"{name}: file is missing")
        return None
    return f.read_text(encoding="utf-8").strip()


def check_versions(parsed, tag):
    """One number for the whole repository (see CONVENTIONS.md, Versioning).

    VERSION is the last released version. Every project, every package_import_url and the changelog must agree with it;
    scripts/release.py is the only thing that writes these numbers.
    """
    version = read_single_line("VERSION")
    if version is not None and not SEMVER_RE.match(version):
        errors.append(f"VERSION: '{version}' is not MAJOR.MINOR.PATCH")
        version = None
    esphome_version = read_single_line(".esphome-version")
    min_version = None
    if esphome_version is not None:
        m = ESPHOME_VERSION_RE.match(esphome_version)
        if m:
            min_version = f"{m.group(1)}.{m.group(2)}.0"
        else:
            errors.append(f".esphome-version: '{esphome_version}' is not YYYY.M.P")
    if version is None:
        return

    if tag is not None and tag != f"v{version}":
        errors.append(f"tag {tag} does not match VERSION {version} (expected v{version})")

    for path, data in parsed.items():
        rel = path.relative_to(ROOT)
        if rel.parts[0] != "projects" or not isinstance(data, dict):
            continue
        esphome = data.get("esphome") or {}
        project_version = str((esphome.get("project") or {}).get("version", ""))
        if project_version != version:
            err(path, f"esphome.project.version '{project_version}' differs from VERSION {version}")
        m = GITREF_RE.search(str((data.get("dashboard_import") or {}).get("package_import_url", "")))
        if m and m.group(4) != f"v{version}":
            err(path, f"package_import_url tag '@{m.group(4)}' differs from v{version}")
        if min_version and str(esphome.get("min_version", "")) != min_version:
            err(path, f"esphome.min_version '{esphome.get('min_version')}' differs from {min_version} (from .esphome-version)")

    for d in ("templates", "examples"):
        for path in sorted((ROOT / d).rglob("*.yaml")):
            for found in re.findall(r'^\s*version:\s*"(\d+\.\d+\.\d+)"', path.read_text(encoding="utf-8"), re.M):
                if found != "0.0.0":
                    err(path, f"version '{found}' - templates and examples carry the placeholder 0.0.0")

    log = ROOT / "CHANGELOG.md"
    if not log.is_file():
        errors.append("CHANGELOG.md: file is missing")
        return
    heads = re.findall(r"^## \[([^\]]+)\]", log.read_text(encoding="utf-8"), re.M)
    if not heads or heads[0] != "Unreleased":
        errors.append("CHANGELOG.md: the first heading must be '## [Unreleased]'")
    released = [h for h in heads if SEMVER_RE.match(h)]
    if not released or released[0] != version:
        errors.append(f"CHANGELOG.md: the newest released heading is '{released[0] if released else None}', VERSION is {version}")


def check_project(path, rel, data):
    if not isinstance(data, dict):
        err(path, "project is not a mapping")
        return
    project = (data.get("esphome") or {}).get("project") or {}
    name = str(project.get("name", ""))
    if not name.startswith(PROJECT_PREFIX):
        err(path, f"esphome.project.name must start with '{PROJECT_PREFIX}'")
    if not project.get("version"):
        err(path, "esphome.project.version is missing")
    url = str((data.get("dashboard_import") or {}).get("package_import_url", ""))
    m = GITREF_RE.search(url)
    if not m:
        err(path, "dashboard_import.package_import_url is missing or malformed")
    elif m.group(3) != rel.as_posix():
        err(path, f"package_import_url points to '{m.group(3)}', expected '{rel.as_posix()}'")


def check_i18n(parsed):
    en_path = ROOT / "i18n" / "en.yaml"
    if en_path not in parsed:
        return
    en_keys = set(subs_of(parsed[en_path]))
    for path, data in parsed.items():
        if path.parent == en_path.parent and path != en_path:
            for key in subs_of(data):
                if key not in en_keys:
                    err(path, f"key '{key}' does not exist in en.yaml")
    for path in parsed:
        if path.parent == en_path.parent:
            continue
        for ref in set(TXT_REF_RE.findall(path.read_text(encoding="utf-8"))):
            if ref not in en_keys:
                err(path, f"uses ${{{ref}}} which is not defined in en.yaml")


def md_files():
    yield from sorted(ROOT.glob("*.md"))
    yield from sorted((ROOT / "docs").glob("*.md"))


def md_slug(heading):
    """GitHub anchor of a heading"""
    return re.sub(r"[^\w\- ]", "", heading.replace("`", "").strip().lower()).replace(" ", "-")


def check_markdown():
    """Markdown style of the documents (CONVENTIONS.md, Documents): characters, list markers, personal data, links and anchors"""
    texts = {p: p.read_text(encoding="utf-8") for p in md_files()}
    anchors = {}
    for p, text in texts.items():
        fenced, found = False, set()
        for line in text.splitlines():
            if line.startswith("```"):
                fenced = not fenced
            elif not fenced and (m := re.match(r"#{1,6}\s+(.*)", line)):
                found.add(md_slug(m.group(1)))
        anchors[p] = found
    for p, text in texts.items():
        fenced = False
        for n, line in enumerate(text.splitlines(), 1):
            if line.startswith("```"):
                fenced = not fenced
                continue
            where = f"line {n}"
            if "—" in line or re.search("[‘’“”]", line) or "→" in line:
                err(p, f"{where}: no em dash, curly quote or arrow in prose (use a colon, comma, straight quotes or words)")
            if fenced:
                continue
            if re.match(r"\s*\*\s", line):
                err(p, f"{where}: list items start with '-', not '*'")
            if re.match(r"\|(-+\|)+$", line):
                err(p, f"{where}: table separator is '| --- |'")
            for mac in MAC_RE.findall(line):
                err(p, f"{where}: MAC address '{mac}' must not be committed")
            for ip in IP_RE.findall(line):
                if not ip.startswith(DOC_IP_PREFIXES) and not re.fullmatch(r"\d{4}\.\d+\.\d+\.\d+", ip):
                    err(p, f"{where}: IP address '{ip}' (use documentation ranges 192.0.2.x etc.)")
            for target in re.findall(r"\]\(([^)\s]+)\)", re.sub(r"`[^`]*`", "", line)):
                if target.startswith(("http://", "https://", "mailto:")):
                    continue
                file_part, _, anchor = target.partition("#")
                dest = (p.parent / file_part).resolve() if file_part else p
                if not dest.exists():
                    err(p, f"{where}: link target '{target}' does not exist")
                elif anchor and dest.suffix == ".md" and dest in anchors and anchor not in anchors[dest]:
                    err(p, f"{where}: anchor '#{anchor}' not found in {dest.name}")


def check_catalog():
    """docs/CATALOG.md must match the header blocks (python scripts/gen-catalog.py)"""
    spec = importlib.util.spec_from_file_location("gen_catalog", ROOT / "scripts" / "gen-catalog.py")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    for path in sorted((ROOT / "projects").rglob("*.yaml")):
        rel = path.relative_to(ROOT).as_posix()
        if not module.doc_page(rel):
            errors.append(f"{rel}: no documentation page or section (add a row '| `{rel}` | ... |' to the Files table of a page in docs/)")
    target = ROOT / "docs" / "CATALOG.md"
    if not target.exists() or target.read_text(encoding="utf-8") != module.build():
        errors.append("docs/CATALOG.md: stale - run python scripts/gen-catalog.py")


def run_esphome_config():
    exe = shutil.which("esphome")
    if not exe:
        errors.append("--esphome given but esphome is not installed")
        return
    if not (ROOT / "secrets.yaml").exists():
        errors.append("--esphome needs secrets.yaml (copy secrets.example.yaml)")
        return
    # work on a temp copy so that esphome's .esphome build folders and the secrets copies stay out of the repository
    with tempfile.TemporaryDirectory() as tmp:
        tmp = Path(tmp)
        for d in ("core", "hardware", "i18n", "projects", "examples"):
            shutil.copytree(ROOT / d, tmp / d)
        targets = sorted((tmp / "projects").rglob("*.yaml")) + sorted((tmp / "examples").rglob("*.yaml"))
        for path in targets:
            shutil.copy(ROOT / "secrets.yaml", path.parent / "secrets.yaml")  # !secret is resolved next to the main config
            res = subprocess.run([exe, "config", str(path)], capture_output=True, text=True, cwd=tmp)
            if res.returncode != 0:
                lines = (res.stdout + res.stderr).strip().splitlines()
                at = next((i for i, l in enumerate(lines) if l.startswith("Failed config")), None)
                tail = [l for l in lines[at + 1:at + 14] if l.strip()][:6] if at is not None else lines[-8:]
                err(ROOT / path.relative_to(tmp), "esphome config failed:\n      " + "\n      ".join(tail))


if __name__ == "__main__":
    sys.exit(main())
