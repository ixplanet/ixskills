# ixskills

A Python package for creating and managing AI skills across platforms (Claude Code, Cursor, etc.).

## What It Does

ixskills lets you define a skill once and deploy it to multiple AI platforms. Each skill is a markdown file with YAML frontmatter. Platform-specific renderers convert it into the right format — `SKILL.md` for Claude Code, `.mdc` for Cursor.

The package also includes reusable tools (Python functions) that skills can call to do actual work, like checking PyPI package name availability.

## Structure

- **Skills** — platform-agnostic definitions in markdown with frontmatter, loaded into Python `Skill` objects.
- **Renderers** — convert a `Skill` into a platform-specific file (Claude, Cursor).
- **Tools** — Python functions that skills reference and invoke.

## Available Skills

### claim-pypi-name

Check if a Python package name is available on PyPI and claim it by uploading a placeholder package. Useful when starting a new project and you want to reserve the name before someone else takes it.

**Invocation:** `/claim-pypi-name [package-name]`

**How it works:**

1. Asks which PyPI account to use and where the `.env` file with the token is located.
2. Calls `is_package_name_available()` from `ixskills.tools.platforms.pypi` to check availability.
3. If available, the name is immediately claimed by uploading a minimal placeholder — this is permanent, as PyPI does not allow deleting packages after upload.
4. If taken, suggests alternative names.

**Allowed tools:** Bash

---

### learn

Research a concept by searching the web and reading official documentation, then create reference documents explaining it. Use when you want to build a lasting reference for a topic, technology, protocol, library, or API.

**Invocation:** `/learn [concept]`

**How it works:**

1. Looks for existing references in `docs/references/` and reads them to avoid duplication.
2. Searches the web and fetches official documentation (prioritising authoritative sources over blog posts).
3. Creates a reference folder under `docs/references/<concept>/` with one or more markdown files, each covering a distinct aspect (e.g., `protocol.md`, `configuration.md`).
4. If references already exist, updates and expands them rather than rewriting from scratch.

**Output structure:**
```
docs/references/<concept>/
  <aspect_1>.md
  <aspect_2>.md
```

**Allowed tools:** Bash, Read, Write, Edit, WebSearch, WebFetch, Glob, Grep

## Installation

```bash
pip install ixskills
```

## Quick Example

```python
from ixskills.install_skill import install_skill

# Install a skill for Claude Code (~/.claude/skills/claim-pypi-name/SKILL.md)
install_skill("claim-pypi-name", platform="claude")

# Install a skill for Cursor (.cursor/rules/claim-pypi-name.mdc)
install_skill("claim-pypi-name", platform="cursor")
```
