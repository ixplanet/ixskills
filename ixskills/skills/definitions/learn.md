---
name: learn
description: >
  Research a concept by searching the web and reading official documentation,
  then create reference documents explaining it. Use when the user asks to
  learn about a topic, technology, protocol, library, or API.
argument_hint: "[concept]"
user_invocable: true
always_apply: false
allowed_tools:
  - Bash
  - Read
  - Write
  - Edit
  - WebSearch
  - WebFetch
  - Glob
  - Grep
---

## Learn a Concept

Research the given concept and produce reference documentation.

### Steps

1. **Find the docs folder.** Look for a `docs/` directory in the current
   project. If it does not exist, ask the user where reference documents
   should be stored.

2. **Check for existing references.** Look inside `docs/references/` for
   a folder matching the concept name (kebab-case or snake_case). If it
   already exists, read the existing files first so you can update and
   expand them rather than duplicating content.

3. **Research the concept.** Use `WebSearch` and `WebFetch` to find
   official documentation, specifications, and authoritative sources.
   Prioritise official docs over blog posts or tutorials.

4. **Create the reference folder.** Use snake_case for the folder name
   (e.g., `docs/references/mcp/`).

5. **Write the reference documents.** Create as many markdown files as
   needed to cover the concept thoroughly. Each file should focus on a
   distinct aspect. Use a single file if the concept is simple enough.
   - Name files descriptively (e.g., `protocol.md`, `configuration.md`,
     `authentication.md`), not vaguely (`overview.md`, `misc.md`).
   - Include the sources (URLs) at the bottom of each document.
   - Use Canadian English.
   - No emojis.
   - Write factual reference material, not tutorials.

6. **If updating existing docs**, preserve what is already correct. Add
   new sections, update outdated information, and fill gaps. Do not
   rewrite content that is already accurate.

### Output Structure

```
docs/
  references/
    <concept>/
      <aspect_1>.md
      <aspect_2>.md
      ...
```

### Important

- Always cite sources with URLs.
- Prefer official documentation over third-party content.
- Keep each file under 500 lines. Split into multiple files if needed.
- The goal is a lasting reference, not a one-time summary.
