#!/usr/bin/env python3
"""Check tracked project files for material that should stay local."""

from __future__ import annotations

import shutil
import subprocess
from pathlib import Path
from typing import Iterable

ALLOWED_ROOT_DIRECTORIES = {
    ".github",
    "LICENSES",
    "benchmarks",
    "docs",
    "mycoder",
    "scripts",
    "tests",
    "ui-tui",
}
ALLOWED_ROOT_FILES = {
    ".gitignore",
    ".pre-commit-config.yaml",
    "AGENTS.md",
    "CHANGELOG.md",
    "CODE_OF_CONDUCT.md",
    "CONTRIBUTING.md",
    "LICENSE",
    "Makefile",
    "NOTICES.md",
    "README.md",
    "README.zh-CN.md",
    "RELEASING.md",
    "SECURITY.md",
    "commitlint.config.cjs",
    "eslint.base.mjs",
    "hatch_build.py",
    "install.ps1",
    "install.sh",
    "package-lock.json",
    "package.json",
    "prettier.config.mjs",
    "pyproject.toml",
    "uv.lock",
}
FORBIDDEN_PATHS = {
    "HISTORY.md",
    "report.md",
    "CLAUDE.md",
    "CONTEXT-MAP.md",
    "CONTEXT.md",
    "ui-tui/CONTEXT.md",
}
DOC_IMAGE_SUFFIXES = {".gif", ".jpeg", ".jpg", ".png", ".svg", ".webp"}
FORBIDDEN_ASSET_SUFFIXES = {
    ".html",
    ".mov",
    ".mp4",
    ".pdf",
    ".wasm",
}
FORBIDDEN_SECRET_SUFFIXES = {".key", ".p12", ".pem", ".pfx"}
FORBIDDEN_BENCHMARK_DIRECTORIES = {"evidence", "logs", "output", "outputs", "private", "raw", "results"}
FORBIDDEN_TEST_MARKERS = {
    "live_feishu",
    "openrouter",
    "private_real",
    "real_channel",
    "real_llm",
    "real_vm",
}
FORBIDDEN_TEXT = {
    "github.com/" + "Hackerismydream/" + "myna": "private repository reference",
    "github.com/" + "Hackerismydream/" + "mycoder": "development repository reference",
    "raw.githubusercontent.com/" + "Hackerismydream": "development installer reference",
    "MYNA_" + "WHEEL_URL": "unpublished Memory wheel reference",
}
TEXT_SUFFIXES = {
    "",
    ".cjs",
    ".css",
    ".html",
    ".js",
    ".json",
    ".jsonl",
    ".md",
    ".mjs",
    ".ps1",
    ".py",
    ".sh",
    ".toml",
    ".ts",
    ".tsx",
    ".txt",
    ".yaml",
    ".yml",
}


def _tracked_paths(root: Path) -> list[str]:
    git = shutil.which("git")
    if git is None:
        raise RuntimeError("git is required to inspect the release tree")
    output = subprocess.run(
        [git, "ls-files", "-z"],
        cwd=root,
        check=True,
        capture_output=True,
    ).stdout
    return [item.decode("utf-8") for item in output.split(b"\0") if item]


def check_public_tree(root: Path, tracked_paths: Iterable[str] | None = None) -> list[str]:
    paths = list(tracked_paths) if tracked_paths is not None else _tracked_paths(root)
    findings: list[str] = []

    for relative in sorted(paths):
        path = Path(relative)
        if relative in FORBIDDEN_PATHS or relative.startswith("feishu/"):
            findings.append(f"forbidden path: {relative}")
            continue
        if path.parts[0] in {"benchmarks", "docs"} and any(
            part.lower() in FORBIDDEN_BENCHMARK_DIRECTORIES for part in path.parts[1:-1]
        ):
            findings.append(f"forbidden benchmark artifact path: {relative}")
            continue
        if path.parts[0] == "tests" and any(marker in relative.lower() for marker in FORBIDDEN_TEST_MARKERS):
            findings.append(f"forbidden real-environment test path: {relative}")
            continue
        if len(path.parts) == 1:
            if relative not in ALLOWED_ROOT_FILES:
                findings.append(f"unexpected root file: {relative}")
                continue
        elif path.parts[0] not in ALLOWED_ROOT_DIRECTORIES:
            findings.append(f"unexpected root directory: {path.parts[0]}")
            continue
        suffix = path.suffix.lower()
        if suffix in FORBIDDEN_ASSET_SUFFIXES or (
            suffix in DOC_IMAGE_SUFFIXES and not relative.startswith("docs/assets/")
        ):
            findings.append(f"forbidden binary or web asset: {relative}")
            continue
        if path.name == ".env" or path.suffix.lower() in FORBIDDEN_SECRET_SUFFIXES:
            findings.append(f"forbidden secret-bearing file: {relative}")
            continue

        source = root / path
        if not source.is_file() or path.suffix.lower() not in TEXT_SUFFIXES:
            continue
        if source.stat().st_size > 1024 * 1024:
            findings.append(f"text file exceeds scan limit: {relative}")
            continue
        content = source.read_text(encoding="utf-8", errors="replace")
        for marker, label in FORBIDDEN_TEXT.items():
            if marker.lower() in content.lower():
                findings.append(f"{label}: {relative}")

    return findings


def main() -> int:
    root = Path(__file__).resolve().parents[1]
    findings = check_public_tree(root)
    if findings:
        for finding in findings:
            print(finding)
        return 1
    print("public release tree: OK")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
