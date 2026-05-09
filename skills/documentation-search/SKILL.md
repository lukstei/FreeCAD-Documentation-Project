---
name: documentation-search
description: Search a local documentation tree and identify the most relevant docs pages. Use when Codex needs to find, inspect, cite, summarize, or navigate documentation files in this repository or another local docs dump, especially FreeCAD wiki exports with .wikitext pages.
---

# Documentation Search

## Core Rule

Do not maintain a static file list. Enumerate files from the current filesystem each time so results reflect deleted language trees, renamed pages, and fresh imports.

Prefer tools in this order:

1. `rg --files` for fast recursive file discovery.
2. `find` when `rg` is unavailable.
3. Avoid `ls` for search workflows; it is for human directory listing, not robust recursive discovery.

## Quick Search

Use the bundled script when ranking likely documentation pages is useful:

```bash
python3 skills/documentation-search/scripts/search_docs.py "query terms" --root wiki
```

The script ranks filename/path hits first, then content hits. It searches text-like documentation files and skips hidden/build/cache directories.

Useful options:

```bash
python3 skills/documentation-search/scripts/search_docs.py "navigation cube" --root wiki --limit 10
python3 skills/documentation-search/scripts/search_docs.py "Draft Snap" --root wiki --json
python3 ../skills/documentation-search/scripts/search_docs.py "navigation cube" --root . --limit 10
```

## Manual Workflow

For exact text searches, use `rg` directly:

```bash
rg -n -i --glob '*.wikitext' 'search phrase' .
```

For page-title style searches, search paths first:

```bash
rg --files | rg -i 'draft|snap|navigation'
```

For broad topic work:

1. Run the search script with the user's terms.
2. Open the top few matching files with `sed -n` or `rg -n` around matched lines.
3. Prefer English root pages and `en/` pages when this repo contains localized copies.
4. Summarize from the files actually read, and cite local paths in the final answer.

## UI Command Names

When an answer mentions FreeCAD UI command names, always include both the English and German command names:

```text
English command name (German: Deutscher Befehlsname)
```

If the German UI label cannot be verified from local documentation or source files, say that the German label was not found locally instead of guessing.

## Guardrails

- Treat documentation search as read-only unless the user asks to edit docs.
- Keep search roots scoped to the requested documentation tree.
- If many similarly named pages match, inspect multiple candidates before answering.
- If non-English language directories exist and the user asks for English docs, exclude two-letter locale directories except `en`.
