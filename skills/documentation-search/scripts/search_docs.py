#!/usr/bin/env python3
"""Rank local documentation files for a query.

The script intentionally builds its candidate list from the live filesystem on
each run. Do not replace that with a checked-in manifest.
"""

from __future__ import annotations

import argparse
import json
import os
import re
import shutil
import subprocess
import sys
from pathlib import Path


TEXT_SUFFIXES = {
    ".adoc",
    ".html",
    ".htm",
    ".md",
    ".rst",
    ".txt",
    ".wiki",
    ".wikitext",
}

SKIP_DIRS = {
    ".git",
    ".hg",
    ".svn",
    ".cache",
    ".pytest_cache",
    ".ruff_cache",
    "__pycache__",
    "node_modules",
    "dist",
    "build",
}


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Search and rank local documentation files.")
    parser.add_argument("query", help="Search query, such as a page title or topic.")
    parser.add_argument("--root", default=".", help="Documentation root to search. Defaults to cwd.")
    parser.add_argument("--limit", type=int, default=20, help="Maximum results to print.")
    parser.add_argument("--json", action="store_true", help="Emit JSON instead of plain text.")
    parser.add_argument(
        "--include-locales",
        action="store_true",
        help="Include non-English two-letter locale directories instead of preferring English docs.",
    )
    return parser.parse_args()


def query_terms(query: str) -> list[str]:
    return [term.lower() for term in re.findall(r"[A-Za-z0-9]+", query) if len(term) > 1]


def is_locale_dir(path: Path) -> bool:
    name = path.name.lower()
    return bool(re.fullmatch(r"[a-z]{2}(-[a-z]+)?", name)) and name != "en"


def should_skip(path: Path, include_locales: bool) -> bool:
    parts = path.parts
    for part in parts:
        if part in SKIP_DIRS:
            return True
    if not include_locales:
        return any(is_locale_dir(Path(part)) for part in parts)
    return False


def is_text_doc(path: Path) -> bool:
    if path.suffix.lower() in TEXT_SUFFIXES:
        return True
    return path.suffix == "" and path.name.lower() in {"manual", "readme"}


def rg_files(root: Path) -> list[Path] | None:
    if shutil.which("rg") is None:
        return None
    try:
        proc = subprocess.run(
            ["rg", "--files", str(root)],
            check=True,
            text=True,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
        )
    except subprocess.CalledProcessError:
        return None
    return [Path(line) for line in proc.stdout.splitlines() if line]


def walk_files(root: Path) -> list[Path]:
    files: list[Path] = []
    for current, dirs, names in os.walk(root):
        dirs[:] = [directory for directory in dirs if directory not in SKIP_DIRS]
        for name in names:
            files.append(Path(current) / name)
    return files


def candidate_files(root: Path, include_locales: bool) -> list[Path]:
    files = rg_files(root) or walk_files(root)
    return [
        path
        for path in files
        if is_text_doc(path) and not should_skip(path.relative_to(root) if path.is_relative_to(root) else path, include_locales)
    ]


def safe_read(path: Path, max_bytes: int = 1_000_000) -> str:
    try:
        with path.open("rb") as handle:
            raw = handle.read(max_bytes)
    except OSError:
        return ""
    return raw.decode("utf-8", errors="ignore")


def first_snippet(text: str, phrase: str, terms: list[str]) -> str:
    needles = [phrase.lower(), *terms]
    for line in text.splitlines():
        low = line.lower()
        if any(needle and needle in low for needle in needles):
            compact = re.sub(r"\s+", " ", line).strip()
            return compact[:220]
    return ""


def score_file(path: Path, root: Path, query: str, terms: list[str]) -> dict[str, object] | None:
    rel = path.relative_to(root) if path.is_relative_to(root) else path
    rel_text = str(rel).replace(os.sep, "/")
    rel_low = rel_text.lower()
    name_low = path.stem.lower().replace("_", " ")
    phrase = query.lower()

    score = 0
    if phrase in name_low:
        score += 50
    if phrase in rel_low:
        score += 25
    for term in terms:
        if term in name_low:
            score += 12
        if term in rel_low:
            score += 5

    text = safe_read(path)
    text_low = text.lower()
    phrase_count = text_low.count(phrase) if phrase else 0
    if phrase_count:
        score += min(phrase_count, 8) * 6
    term_count = 0
    for term in terms:
        count = text_low.count(term)
        term_count += count
        score += min(count, 12)

    if score == 0:
        return None

    return {
        "path": rel_text,
        "score": score,
        "phrase_matches": phrase_count,
        "term_matches": term_count,
        "snippet": first_snippet(text, phrase, terms),
    }


def main() -> int:
    args = parse_args()
    root = Path(args.root).resolve()
    if not root.exists():
        print(f"Root does not exist: {root}", file=sys.stderr)
        return 2

    terms = query_terms(args.query)
    results = [
        result
        for path in candidate_files(root, args.include_locales)
        if (result := score_file(path.resolve(), root, args.query, terms))
    ]
    results.sort(key=lambda item: (-int(item["score"]), str(item["path"])))
    results = results[: max(args.limit, 0)]

    if args.json:
        print(json.dumps(results, indent=2))
        return 0

    if not results:
        print("No matching documentation files found.")
        return 1

    for index, item in enumerate(results, start=1):
        print(f"{index}. {item['path']}  score={item['score']}")
        if item["snippet"]:
            print(f"   {item['snippet']}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
