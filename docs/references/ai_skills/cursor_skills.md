# Cursor Rules Reference

This document is a factual reference for Cursor AI's rules system, based on official
Cursor documentation. Rules allow developers to provide persistent, structured
instructions to Cursor's AI features.

## Overview

Cursor supports four categories of rules:

1. **Project Rules** -- version-controlled files in `.cursor/rules/`, scoped to a codebase.
2. **User Rules** -- global preferences in Cursor Settings, applied across all projects.
3. **Team Rules** -- organisation-wide rules managed via dashboard (Team/Enterprise plans).
4. **AGENTS.md** -- a simpler, plain-markdown alternative to structured project rules.

There is also a legacy `.cursorrules` file (single file in project root), which is
still supported for backward compatibility but deprecated in favour of the
`.cursor/rules/` directory.

---

## Project Rules

### Location

Project rules live in the `.cursor/rules/` directory at the root of a project.
They are intended to be version-controlled (committed to the repository).

```
.cursor/rules/
  react-patterns.mdc
  api-guidelines.md
  frontend/
    components.md
```

Subdirectories within `.cursor/rules/` are allowed for organisation. Nested rules
automatically attach when files in their directory are referenced.

### File Format

Rule files use either `.mdc` or `.md` extensions. The `.mdc` format (Markdown with
Configuration) combines YAML frontmatter with markdown content.

```markdown
---
description: "Standards for frontend components"
alwaysApply: false
globs: ["src/components/**/*.tsx"]
---

Rule content goes here in markdown.

Use specific component patterns, naming conventions, etc.
```

### Frontmatter Fields

| Field | Type | Description |
|-------|------|-------------|
| `description` | string | Human-readable purpose of the rule. Also used by the agent to decide relevance for "Agent Requested" rules. |
| `alwaysApply` | boolean | When `true`, the rule is included in every chat session regardless of context. Defaults to `false`. |
| `globs` | string or list of strings | Gitignore-style file patterns that determine when the rule is auto-attached. Examples: `"src/**/*.ts"`, `["**/*.py", "**/*.pyi"]`. |

### Rule Application Types

The combination of frontmatter fields determines how a rule is applied. There are
four application modes:

| Mode | Also Called | Frontmatter Configuration | Behaviour |
|------|------------|---------------------------|-----------|
| **Always** | Always Apply | `alwaysApply: true` | Attached to every chat session, unconditionally. |
| **Auto Attached** | Apply to Specific Files | `globs` defined, `alwaysApply: false` | Attached automatically when referenced files match the glob patterns. |
| **Agent Requested** | Apply Intelligently | `description` present, no `globs`, `alwaysApply: false` | The agent reads the `description` and decides whether the rule is relevant to the current query. If selected, full contents are loaded into context. |
| **Manual** | Apply Manually | No `globs`, no `alwaysApply`, no `description` (or explicitly manual) | Only included when the user explicitly mentions the rule via `@rule-name` in chat. |

### Referencing Files in Rules

Rules can reference other files using `@filename` syntax. Referenced files are
included as additional context when the rule is triggered. For example, a rule
might reference `@service-template.ts` to provide a code template.

### Creating Rules

Two methods:

1. **Chat command**: Type `/create-rule` in chat and describe the desired rule. The
   agent generates a properly formatted file in `.cursor/rules/`.
2. **Settings UI**: Open Cursor Settings, navigate to Rules, and click `+ Add Rule`.

---

## User Rules

User Rules are global preferences that apply across all projects. They are configured
in **Cursor Settings > General > Rules for AI** as free-form text.

**Scope limitation**: User Rules apply only to Agent (Chat). They do not activate for:

- Cursor Tab (autocomplete)
- Inline Edit (Cmd/Ctrl+K)
- Other AI-powered features

---

## Team Rules

Available on Team and Enterprise plans only. Managed by administrators through the
Cursor dashboard.

Key characteristics:

- Free-form text format (no folder structure required).
- Support glob patterns for conditional application.
- Two enforcement options:
  - **Enable immediately**: activates upon creation.
  - **Enforce rule**: mandatory for all team members; users cannot disable it.
- Applied across all team repositories when enabled.

---

## AGENTS.md

`AGENTS.md` is a simpler alternative to structured project rules. It uses plain
markdown without frontmatter metadata.

- Place in the project root for global instructions.
- Place in subdirectories for scoped instructions (child rules override parent).
- No frontmatter requirements.
- Supports nested/hierarchical placement.

```
project/
  AGENTS.md              # Global instructions
  frontend/AGENTS.md     # Frontend-specific instructions
  backend/AGENTS.md      # Backend-specific instructions
```

---

## Remote Rules

Rules can be imported from GitHub repositories:

1. Navigate to **Cursor Settings > Rules, Commands**.
2. Select `+ Add Rule` then **Remote Rule (GitHub)**.
3. Paste the repository URL.
4. Rules auto-sync with source repository updates.

Works with both public and private repositories.

---

## Rule Precedence

When multiple rule sources apply, they are merged in this order (earlier sources
take precedence when guidance conflicts):

1. **Team Rules** (highest priority)
2. **Project Rules**
3. **User Rules** (lowest priority)

---

## Legacy: `.cursorrules`

The original approach used a single `.cursorrules` file in the project root. This
is still supported for backward compatibility but is deprecated. Migration to the
`.cursor/rules/` directory is recommended for better flexibility, granularity, and
version control.

---

## Best Practices (from Official Documentation)

- Keep individual rule files under 500 lines.
- Split large rules into composable, focused modules.
- Reference files with `@filename` rather than copying content into rules.
- Use concrete examples and patterns that are frequently applied.
- Avoid duplicating common style guide content or tool documentation.
- Start simple; add rules only when the agent repeatedly makes the same mistakes.
- Check rules into version control.

---

## Complete Example

A project rule for Python backend development:

```markdown
---
description: "Python backend service conventions"
alwaysApply: false
globs: ["backend/**/*.py"]
---

## Python Service Rules

- Use snake_case for all function and variable names.
- All API endpoints must validate input with Pydantic models.
- Database queries go through the repository pattern.
- Use `raise` for error conditions, never return None to indicate failure.
- All public functions require Google-style docstrings.

See @service-template.py for the standard service structure.
```

An always-applied rule:

```markdown
---
description: "General project conventions"
alwaysApply: true
---

## Project Conventions

- Use TypeScript for all new code.
- Prefer functional components with hooks.
- All PRs require tests.
```

A manually invoked rule (no frontmatter or minimal frontmatter):

```markdown
---
description: ""
alwaysApply: false
---

## Database Migration Checklist

1. Create migration file with descriptive name.
2. Test migration up and down locally.
3. Update seed data if schema changes affect it.
4. Add migration to CI pipeline.
```

---

## Sources

- [Cursor Docs -- Rules](https://cursor.com/docs/context/rules)
- [Cursor Docs -- Rules for AI (legacy)](https://docs.cursor.com/context/rules-for-ai)
