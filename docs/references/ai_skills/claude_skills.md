# Claude Code Skills Reference

Based on official Anthropic documentation at
[code.claude.com/docs/en/slash-commands](https://code.claude.com/docs/en/slash-commands).

Last updated: 2026-03-08.


## Overview

Skills extend Claude Code with reusable instructions, workflows, and domain knowledge.
A skill is a directory containing a `SKILL.md` file (and optional supporting files).
Claude can load skills automatically when relevant, or users can invoke them
directly with `/skill-name`.

Claude Code skills follow the [Agent Skills](https://agentskills.io) open standard.
Claude Code extends the standard with additional features like invocation control,
subagent execution, and dynamic context injection.

Skills supersede the older "custom commands" system. A file at
`.claude/commands/review.md` and a skill at `.claude/skills/review/SKILL.md` both
create `/review` and work the same way. Existing `.claude/commands/` files continue
to work. If a skill and a command share the same name, the skill takes precedence.


## Where Skills Live

| Location   | Path                                     | Applies to                     |
|:-----------|:-----------------------------------------|:-------------------------------|
| Enterprise | Managed settings (organisation-wide)     | All users in the organisation  |
| Personal   | `~/.claude/skills/<skill-name>/SKILL.md` | All your projects              |
| Project    | `.claude/skills/<skill-name>/SKILL.md`   | Current project only           |
| Plugin     | `<plugin>/skills/<skill-name>/SKILL.md`  | Where plugin is enabled        |

Priority (highest to lowest): enterprise > personal > project.
Plugin skills use a `plugin-name:skill-name` namespace, so they cannot conflict
with other levels.

### Automatic Discovery from Nested Directories

When you work with files in subdirectories, Claude Code automatically discovers
skills from nested `.claude/skills/` directories. For example, editing a file in
`packages/frontend/` causes Claude Code to also look in
`packages/frontend/.claude/skills/`. This supports monorepo setups.

### Skills from Additional Directories

Skills in `.claude/skills/` within directories added via `--add-dir` are loaded
automatically and picked up by live change detection (editable during a session
without restarting).


## Directory Structure

Each skill is a directory with `SKILL.md` as the entrypoint. Other files are
optional.

```
my-skill/
  SKILL.md           # Main instructions (required)
  template.md        # Template for Claude to fill in
  examples/
    sample.md        # Example output showing expected format
  scripts/
    validate.sh      # Script Claude can execute
```


## SKILL.md Format

A `SKILL.md` file has two parts:

1. YAML frontmatter (between `---` markers) -- configures behaviour.
2. Markdown content -- instructions Claude follows when the skill is invoked.

```yaml
---
name: explain-code
description: >
  Explains code with visual diagrams and analogies. Use when explaining
  how code works, teaching about a codebase, or when the user asks
  "how does this work?"
---

When explaining code, always include:

1. **Start with an analogy**: Compare the code to something from everyday life
2. **Draw a diagram**: Use ASCII art to show the flow, structure, or relationships
3. **Walk through the code**: Explain step-by-step what happens
4. **Highlight a gotcha**: What's a common mistake or misconception?
```


## Frontmatter Reference

All fields are optional. Only `description` is recommended.

| Field                        | Required    | Description                                                                                                                                          |
|:-----------------------------|:------------|:-----------------------------------------------------------------------------------------------------------------------------------------------------|
| `name`                       | No          | Display name. If omitted, uses the directory name. Lowercase letters, numbers, and hyphens only (max 64 characters).                                 |
| `description`                | Recommended | What the skill does and when to use it. Claude uses this to decide when to apply the skill automatically. If omitted, uses the first paragraph of the markdown content. |
| `argument-hint`              | No          | Hint shown during autocomplete. Example: `[issue-number]` or `[filename] [format]`.                                                                 |
| `disable-model-invocation`   | No          | Set to `true` to prevent Claude from automatically loading this skill. User must invoke with `/name`. Default: `false`.                              |
| `user-invocable`             | No          | Set to `false` to hide from the `/` menu. Use for background knowledge users should not invoke directly. Default: `true`.                            |
| `allowed-tools`              | No          | Tools Claude can use without asking permission when this skill is active.                                                                            |
| `model`                      | No          | Model to use when this skill is active.                                                                                                              |
| `context`                    | No          | Set to `fork` to run in a forked subagent context.                                                                                                   |
| `agent`                      | No          | Which subagent type to use when `context: fork` is set. Options: `Explore`, `Plan`, `general-purpose`, or any custom subagent name.                  |
| `hooks`                      | No          | Hooks scoped to this skill's lifecycle.                                                                                                              |


## Invocation Control

### Who Can Invoke a Skill

| Frontmatter                        | User can invoke | Claude can invoke | Context loading                                                  |
|:-----------------------------------|:----------------|:------------------|:-----------------------------------------------------------------|
| (default)                          | Yes             | Yes               | Description always in context; full skill loads when invoked     |
| `disable-model-invocation: true`   | Yes             | No                | Description not in context; full skill loads when user invokes   |
| `user-invocable: false`            | No              | Yes               | Description always in context; full skill loads when invoked     |

### Restricting Claude's Skill Access

Three approaches:

1. **Disable all skills** -- deny the `Skill` tool in `/permissions`.
2. **Allow or deny specific skills** using permission rules:
   - `Skill(commit)` -- exact match.
   - `Skill(review-pr *)` -- prefix match with any arguments.
   - `Skill(deploy *)` -- in deny rules to block.
3. **Per-skill** -- add `disable-model-invocation: true` to the frontmatter.


## String Substitutions

| Variable               | Description                                                                                       |
|:-----------------------|:--------------------------------------------------------------------------------------------------|
| `$ARGUMENTS`           | All arguments passed when invoking the skill. If not present in content, arguments are appended as `ARGUMENTS: <value>`. |
| `$ARGUMENTS[N]`        | Access a specific argument by 0-based index (e.g., `$ARGUMENTS[0]`).                             |
| `$N`                   | Shorthand for `$ARGUMENTS[N]` (e.g., `$0`, `$1`).                                                |
| `${CLAUDE_SESSION_ID}` | Current session ID.                                                                               |
| `${CLAUDE_SKILL_DIR}`  | Directory containing the skill's `SKILL.md` file.                                                 |

### Example: Positional Arguments

```yaml
---
name: migrate-component
description: Migrate a component from one framework to another
---

Migrate the $0 component from $1 to $2.
Preserve all existing behaviour and tests.
```

Invoked as `/migrate-component SearchBar React Vue`.

### Example: Fix a GitHub Issue

```yaml
---
name: fix-issue
description: Fix a GitHub issue
disable-model-invocation: true
---

Fix GitHub issue $ARGUMENTS following our coding standards.

1. Read the issue description
2. Understand the requirements
3. Implement the fix
4. Write tests
5. Create a commit
```

Invoked as `/fix-issue 123`.


## Dynamic Context Injection

The `` !`command` `` syntax runs shell commands before the skill content is sent to
Claude. The command output replaces the placeholder.

```yaml
---
name: pr-summary
description: Summarise changes in a pull request
context: fork
agent: Explore
allowed-tools: Bash(gh *)
---

## Pull request context
- PR diff: !`gh pr diff`
- PR comments: !`gh pr view --comments`
- Changed files: !`gh pr diff --name-only`

## Your task
Summarise this pull request...
```

Each `` !`command` `` executes immediately (before Claude sees anything). Claude
receives the fully-rendered prompt with actual data.


## Running Skills in a Subagent

Add `context: fork` to run a skill in isolation. The skill content becomes the
prompt that drives the subagent. It will not have access to conversation history.

The `agent` field specifies which subagent configuration to use:
- Built-in agents: `Explore`, `Plan`, `general-purpose`
- Any custom subagent from `.claude/agents/`
- If omitted, defaults to `general-purpose`

```yaml
---
name: deep-research
description: Research a topic thoroughly
context: fork
agent: Explore
---

Research $ARGUMENTS thoroughly:

1. Find relevant files using Glob and Grep
2. Read and analyse the code
3. Summarise findings with specific file references
```

### Skills vs Subagents

| Approach                    | System prompt                              | Task                         | Also loads   |
|:----------------------------|:-------------------------------------------|:-----------------------------|:-------------|
| Skill with `context: fork`  | From agent type (`Explore`, `Plan`, etc.)  | SKILL.md content             | CLAUDE.md    |
| Subagent with `skills` field| Subagent's markdown body                   | Claude's delegation message  | Preloaded skills + CLAUDE.md |


## Supporting Files

Keep `SKILL.md` under 500 lines. Move detailed reference material to separate
files. Reference them from `SKILL.md` so Claude knows what they contain and when
to load them.

```
my-skill/
  SKILL.md              # Overview and navigation (required)
  reference.md          # Detailed API docs (loaded when needed)
  examples.md           # Usage examples (loaded when needed)
  scripts/
    helper.py           # Utility script (executed, not loaded)
```

In `SKILL.md`:

```markdown
## Additional resources

- For complete API details, see [reference.md](reference.md)
- For usage examples, see [examples.md](examples.md)
```

### Progressive Disclosure

Skills use a three-tier information hierarchy:

1. **Level 1**: Metadata (name, description) pre-loaded in system prompt at startup.
2. **Level 2**: Full `SKILL.md` content loaded when Claude determines relevance.
3. **Level 3+**: Additional referenced files loaded as needed.

This keeps context consumption minimal while making detailed content available.


## Tool Restrictions

Use `allowed-tools` to limit which tools Claude can use when a skill is active.

```yaml
---
name: safe-reader
description: Read files without making changes
allowed-tools: Read, Grep, Glob
---
```


## Extended Thinking

To enable extended thinking in a skill, include the word "ultrathink" anywhere in
the skill content.


## Context Budget

Skill descriptions are loaded into context so Claude knows what is available. If
you have many skills, they may exceed the character budget. The budget scales
dynamically at 2% of the context window, with a fallback of 16,000 characters.

Run `/context` to check for a warning about excluded skills.

To override the limit, set the `SLASH_COMMAND_TOOL_CHAR_BUDGET` environment
variable.


## Bundled Skills

These ship with Claude Code and are available in every session:

| Skill         | Purpose                                                                                             |
|:--------------|:----------------------------------------------------------------------------------------------------|
| `/simplify`   | Reviews recently changed files for code reuse, quality, and efficiency, then fixes issues.          |
| `/batch`      | Orchestrates large-scale changes across a codebase in parallel using git worktrees.                 |
| `/debug`      | Troubleshoots the current Claude Code session by reading the session debug log.                     |
| `/loop`       | Runs a prompt repeatedly on an interval (e.g., `/loop 5m check if the deploy finished`).           |
| `/claude-api` | Loads Claude API reference material. Also activates automatically when code imports the Anthropic SDK. |


## Skills in Plugins

Plugin skills live in `<plugin-root>/skills/<skill-name>/SKILL.md` and are
namespaced as `/plugin-name:skill-name`.

Plugin directory structure:

```
my-plugin/
  .claude-plugin/
    plugin.json         # Manifest: name, description, version, author
  skills/
    code-review/
      SKILL.md
  agents/               # Optional: custom subagents
  hooks/                # Optional: hooks.json
  .mcp.json             # Optional: MCP server configs
  settings.json         # Optional: default settings
```


## Sharing and Distribution

| Method   | How                                                         |
|:---------|:------------------------------------------------------------|
| Project  | Commit `.claude/skills/` to version control                 |
| Plugins  | Create a `skills/` directory in a plugin; distribute via marketplace |
| Managed  | Deploy organisation-wide through managed settings           |


## Troubleshooting

| Problem                        | Solution                                                                                     |
|:-------------------------------|:---------------------------------------------------------------------------------------------|
| Skill not triggering           | Check the description includes keywords users would naturally say. Verify with "What skills are available?" Try `/skill-name` directly. |
| Skill triggers too often       | Make the description more specific. Add `disable-model-invocation: true`.                    |
| Claude does not see all skills | Skills may exceed the context budget. Run `/context` to check. Set `SLASH_COMMAND_TOOL_CHAR_BUDGET` to override. |


## Sources

- [Extend Claude with skills](https://code.claude.com/docs/en/slash-commands)
- [Introducing Agent Skills](https://claude.com/blog/skills)
- [Equipping agents for the real world with Agent Skills](https://claude.com/blog/equipping-agents-for-the-real-world-with-agent-skills)
- [Create custom subagents](https://code.claude.com/docs/en/sub-agents)
- [Create plugins](https://code.claude.com/docs/en/plugins)
