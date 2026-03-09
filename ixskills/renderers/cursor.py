"""Render a Skill into Cursor's .mdc rule format."""

import json

from ..skills.skill import Skill


def render_cursor_rule(skill: Skill) -> str:
    """Render a Skill into Cursor's .mdc rule format.

    Produces a markdown file with YAML frontmatter compatible with
    Cursor's rule system.

    Args:
        skill: The platform-agnostic skill definition.

    Returns:
        The full contents of a .mdc rule file as a string.
    """
    frontmatter_lines = []
    frontmatter_lines.append(f"description: \"{skill.description}\"")
    frontmatter_lines.append(f"alwaysApply: {'true' if skill.always_apply else 'false'}")

    if skill.globs:
        if len(skill.globs) == 1:
            frontmatter_lines.append(f"globs: \"{skill.globs[0]}\"")
        else:
            frontmatter_lines.append(f"globs: {json.dumps(skill.globs)}")

    frontmatter = "\n".join(frontmatter_lines)

    return f"---\n{frontmatter}\n---\n\n{skill.content}\n"
