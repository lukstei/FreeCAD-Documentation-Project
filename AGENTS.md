# Repository Instructions

## Documentation Search Skill

Use the repo-local documentation search skill at `skills/documentation-search/SKILL.md` for finding, inspecting, summarizing, or citing local documentation pages in this wiki export.

Search the current filesystem each time instead of relying on a static file list:

```bash
python3 skills/documentation-search/scripts/search_docs.py "query terms" --root wiki
```

When working from inside `wiki/`, use:

```bash
python3 ../skills/documentation-search/scripts/search_docs.py "query terms" --root .
```

Prefer `rg --files` or the skill script for recursive discovery. Use `find` as the fallback when `rg` is unavailable. Do not use `ls` as the main search mechanism.

## FreeCAD Version Context

Assume the user is working with FreeCAD 1.1 unless they state otherwise. Prefer FreeCAD 1.1 behavior and documentation when version-specific workflows or command locations differ.

## User Context

The user is currently learning FreeCAD, has some prior experience with Fusion 360, and designs primarily for 3D printing on a Bambu P2S. Favor explanations that map Fusion 360 concepts to FreeCAD when that helps, and keep 3D-print-oriented workflows and tolerances in mind.

## UI Command Names

When an answer mentions FreeCAD UI command names, always include both English and German names for the command. Use this format:

```text
English command name (German: Deutscher Befehlsname)
```

If the German UI label cannot be verified from local documentation or source files, say that the German label was not found locally instead of guessing.
