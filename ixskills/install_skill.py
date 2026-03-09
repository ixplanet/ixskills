"""Install a skill into a platform's configuration directory."""

import os
from pathlib import Path

from .renderers.claude import render_claude_skill
from .renderers.cursor import render_cursor_rule
from .skills.load_skill import load_skill
from .skills.skill import Skill

PLATFORM_CLAUDE = "claude"
PLATFORM_CURSOR = "cursor"

CLAUDE_SKILLS_DIRECTORY = Path.home() / ".claude" / "skills"
CURSOR_RULES_DIRECTORY = Path(".cursor") / "rules"


def install_skill(
    name_or_path: str,
    *,
    platform: str,
) -> str:
    """Install a skill into a platform's configuration directory.

    Loads the skill, renders it for the target platform, and writes
    the file to the conventional location.

    Args:
        name_or_path: Skill name (e.g., "claim-pypi-name") or path to
            a .md skill definition file.
        platform: Target platform. One of "claude" or "cursor".

    Returns:
        The path to the installed skill file.

    Raises:
        ValueError: If the platform is not supported.
        FileExistsError: If the skill file already exists at the target
            location.
    """
    skill = load_skill(name_or_path)

    if platform == PLATFORM_CLAUDE:
        return _install_claude_skill(skill)
    elif platform == PLATFORM_CURSOR:
        return _install_cursor_rule(skill)
    else:
        raise ValueError(
            f"Unsupported platform: '{platform}'. "
            f"Supported platforms: {PLATFORM_CLAUDE}, {PLATFORM_CURSOR}"
        )


def _install_claude_skill(skill: Skill) -> str:
    """Install a skill as a Claude Code SKILL.md file.

    Args:
        skill: The skill to install.

    Returns:
        The path to the installed SKILL.md file.

    Raises:
        FileExistsError: If the skill directory already exists.
    """
    skill_directory = CLAUDE_SKILLS_DIRECTORY / skill.name
    output_path = skill_directory / "SKILL.md"

    if output_path.exists():
        raise FileExistsError(
            f"Skill already installed at {output_path}"
        )

    skill_directory.mkdir(parents=True, exist_ok=True)
    rendered = render_claude_skill(skill)
    output_path.write_text(rendered)

    return str(output_path)


def _install_cursor_rule(skill: Skill) -> str:
    """Install a skill as a Cursor .mdc rule file.

    Args:
        skill: The skill to install.

    Returns:
        The path to the installed .mdc file.

    Raises:
        FileExistsError: If the rule file already exists.
    """
    output_path = CURSOR_RULES_DIRECTORY / f"{skill.name}.mdc"

    if output_path.exists():
        raise FileExistsError(
            f"Rule already installed at {output_path}"
        )

    CURSOR_RULES_DIRECTORY.mkdir(parents=True, exist_ok=True)
    rendered = render_cursor_rule(skill)
    output_path.write_text(rendered)

    return str(output_path)
