"""Render a Skill into Claude Code's SKILL.md format."""

from ..skills.skill import Skill


def render_claude_skill(skill: Skill) -> str:
    """Render a Skill into Claude Code's SKILL.md format.

    Produces a markdown file with YAML frontmatter compatible with
    Claude Code's skill system.

    Args:
        skill: The platform-agnostic skill definition.

    Returns:
        The full contents of a SKILL.md file as a string.
    """
    frontmatter_lines = []
    frontmatter_lines.append(f"name: {skill.name}")
    frontmatter_lines.append(f"description: >\n  {skill.description}")

    if skill.argument_hint is not None:
        frontmatter_lines.append(f"argument-hint: {skill.argument_hint}")

    if not skill.user_invocable:
        frontmatter_lines.append("user-invocable: false")

    if skill.allowed_tools:
        frontmatter_lines.append(
            f"allowed-tools: {', '.join(skill.allowed_tools)}"
        )

    frontmatter = "\n".join(frontmatter_lines)

    return f"---\n{frontmatter}\n---\n\n{skill.content}\n"
