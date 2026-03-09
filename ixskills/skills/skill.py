"""Skill definition — the platform-agnostic representation of an AI skill."""

from dataclasses import dataclass, field


@dataclass
class Skill:
    """A platform-agnostic AI skill definition.

    This is the single source of truth for a skill. Platform-specific
    renderers (Claude, Cursor, etc.) convert this into the appropriate
    file format.

    Args:
        name: Short identifier for the skill, using kebab-case
            (e.g., "check-pypi-name").
        description: What the skill does and when to use it. Used by
            AI agents to decide whether to invoke the skill.
        content: The markdown instructions the AI follows when the
            skill is invoked.
        globs: File patterns that trigger this skill automatically
            (e.g., ["*.py", "pyproject.toml"]). Empty means no
            auto-attach.
        always_apply: Whether the skill should always be loaded,
            regardless of context.
        user_invocable: Whether users can invoke this skill directly.
            When False, only the AI can invoke it.
        argument_hint: Hint for arguments shown during autocomplete
            (e.g., "[package-name]").
        allowed_tools: Tools the AI can use without asking permission
            when this skill is active.
    """

    name: str
    description: str
    content: str
    globs: list[str] = field(default_factory=list)
    always_apply: bool = False
    user_invocable: bool = True
    argument_hint: str | None = None
    allowed_tools: list[str] = field(default_factory=list)
