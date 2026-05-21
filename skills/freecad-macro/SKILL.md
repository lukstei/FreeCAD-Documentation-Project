---
name: freecad-macro
description: Create, modify, or debug FreeCAD macros in this repository's `macros/` directory. Use when the task is to add a new `.FCMacro`, update an existing macro, adapt macro code to FreeCAD 1.1 behavior, or fix FreeCAD Python API usage in a macro. Always inspect the target macro and nearby examples in `macros/`, consult Context7 for current FreeCAD API docs, and use the local `wiki/` export for task-specific documentation and examples.
---

# FreeCAD Macro

## Scope

- Work in `macros/` unless the user explicitly asks for a different location.
- Treat `.FCMacro` files as the default artifact.
- Assume FreeCAD 1.1 unless the user states otherwise.
- Use existing macros in `macros/` as style and workflow examples, but prefer current API behavior from Context7 when they conflict.

## Required Workflow

1. Inspect the target macro, or if creating a new one, inspect at least one related macro in `macros/`.
2. Fetch current FreeCAD API docs with Context7 before editing:
   - Resolve `FreeCAD`.
   - Select `/freecad/freecad` unless the results show a more relevant FreeCAD-specific match.
   - Query with the actual task and the relevant modules or APIs, for example `FreeCAD`, `FreeCADGui`, `Part`, `Draft`, `Sketcher`, `Spreadsheet`, `PySide`, selection handling, document access, or recompute behavior.
3. Search the local wiki export when you need FreeCAD workflow details, macro usage patterns, UI command behavior, or examples:
   ```bash
   python3 skills/documentation-search/scripts/search_docs.py "query terms" --root wiki
   ```
   From inside `wiki/`:
   ```bash
   python3 ../skills/documentation-search/scripts/search_docs.py "query terms" --root .
   ```
4. Open the most relevant wiki pages and inspect the actual text before relying on them.
5. Only after the doc pass, create or modify the macro in `macros/`.

## FreeCAD MCP Cost Control

- Prefer Context7, the local wiki export, and macro/source inspection over FreeCAD MCP tools when they are sufficient to answer the question or guide the edit.
- Avoid FreeCAD MCP calls that produce screenshots unless a runtime or visual check is actually necessary. Several FreeCAD MCP tools attach screenshots automatically, so do not use them for casual exploration.
- When a FreeCAD MCP validation step is necessary, minimize the number of calls and keep each check tightly scoped so one screenshot-heavy step answers as much as possible.
- If an explicit screenshot is necessary, start with the smallest useful capture, typically `width: 320`, and only increase the resolution when that image is genuinely insufficient.

## Authoring Rules

- Prefer explicit module aliases when they improve readability:
  ```python
  import FreeCAD as App
  import FreeCADGui as Gui
  ```
- Import workbench modules such as `Part`, `Draft`, `Spreadsheet`, or PySide only when needed.
- Guard against missing context when the macro depends on an active document, a selection, or a GUI session.
- Recompute deliberately after geometry or property changes that need document updates. Avoid unnecessary recomputes inside loops unless the API requires them.
- Prefer `App.Console.PrintMessage`, `PrintWarning`, and `PrintError` or a clear dialog over silent failure.
- Preserve existing metadata headers, authorship, and license blocks in edited macros unless the user asks to change them.
- Prefer robust object access patterns over hardcoded names when the macro is meant to operate on the current document state.
- If a macro changes the selection, document structure, or object properties, keep the flow explicit and easy to trace.

## Useful Wiki Searches

- Macro basics and installation:
  ```bash
  python3 skills/documentation-search/scripts/search_docs.py "macros install macro editor FCMacro" --root wiki
  ```
- Python and scripting basics:
  ```bash
  python3 skills/documentation-search/scripts/search_docs.py "Python scripting tutorial FreeCAD" --root wiki
  ```
- Recompute behavior:
  ```bash
  python3 skills/documentation-search/scripts/search_docs.py "recompute macro" --root wiki
  ```
- Macro dialog and storage location:
  ```bash
  python3 skills/documentation-search/scripts/search_docs.py "Std_DlgMacroExecute user macros location" --root wiki
  ```

## Verification

- Run a syntax-only check after edits when practical:
  ```bash
  python3 -m py_compile macros/YourMacro.FCMacro
  ```
- If the FreeCAD MCP tools are available and behavior needs validation, prefer a single minimal scratch document or one tightly scoped `execute_code` check instead of multiple exploratory calls.
- In the final response, mention which Context7 query and which local wiki pages informed the change whenever they materially affected the implementation.
