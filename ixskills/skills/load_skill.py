"""Load a Skill by name or from a file path."""

from pathlib import Path

import yaml

from .skill import Skill

FRONTMATTER_DELIMITER = "---"
DEFINITIONS_DIRECTORY = Path(__file__).parent / "definitions"


def load_skill(name_or_path: str) -> Skill:
    """Load a Skill by name or from a file path.

    If the argument is a path to an existing file, loads from that file.
    Otherwise, treats it as a skill name and looks it up in the bundled
    definitions directory. Underscores and hyphens are interchangeable
    when matching by name.

    Args:
        name_or_path: Either a skill name (e.g., "claim-pypi-name") or
            a path to a .md skill definition file.

    Returns:
        A Skill instance.

    Raises:
        KeyError: If no bundled skill with the given name exists.
        ValueError: If the file does not contain valid YAML frontmatter.
    """
    path = Path(name_or_path)
    if path.is_file():
        return _load_from_file(str(path))

    return _load_by_name(name_or_path)


def _load_by_name(name: str) -> Skill:
    """Look up a bundled skill by name and load it.

    Args:
        name: The skill name (e.g., "claim-pypi-name").

    Returns:
        A Skill instance.

    Raises:
        KeyError: If no skill with the given name exists.
    """
    normalised_name = name.replace("-", "_")

    for path in DEFINITIONS_DIRECTORY.glob("*.md"):
        if path.stem.replace("-", "_") == normalised_name:
            return _load_from_file(str(path))

    available = [p.stem for p in DEFINITIONS_DIRECTORY.glob("*.md")]
    raise KeyError(
        f"No skill named '{name}'. "
        f"Available skills: {', '.join(sorted(available))}"
    )


def _load_from_file(file_path: str) -> Skill:
    """Load a Skill from a markdown file with YAML frontmatter.

    Args:
        file_path: Path to the .md file containing the skill definition.

    Returns:
        A Skill instance populated from the file's frontmatter and content.

    Raises:
        ValueError: If the file does not contain valid YAML frontmatter.
    """
    with open(file_path) as file:
        text = file.read()

    frontmatter, content = _parse_frontmatter(text)
    metadata = yaml.safe_load(frontmatter)

    if not isinstance(metadata, dict):
        raise ValueError(
            f"Invalid frontmatter in {file_path}: expected a YAML mapping"
        )

    return Skill(
        name=metadata["name"],
        description=metadata["description"].strip(),
        content=content.strip(),
        globs=metadata.get("globs", []),
        always_apply=metadata.get("always_apply", False),
        user_invocable=metadata.get("user_invocable", True),
        argument_hint=metadata.get("argument_hint"),
        allowed_tools=metadata.get("allowed_tools", []),
    )


def _parse_frontmatter(text: str) -> tuple[str, str]:
    """Split a markdown file into frontmatter and content.

    Args:
        text: The full text of the markdown file.

    Returns:
        A tuple of (frontmatter_string, content_string).

    Raises:
        ValueError: If the file does not start with a frontmatter delimiter
            or does not contain a closing delimiter.
    """
    stripped = text.strip()
    if not stripped.startswith(FRONTMATTER_DELIMITER):
        raise ValueError(
            "File does not start with a frontmatter delimiter (---)"
        )

    after_opening = stripped[len(FRONTMATTER_DELIMITER):]
    closing_index = after_opening.find(FRONTMATTER_DELIMITER)
    if closing_index == -1:
        raise ValueError(
            "File does not contain a closing frontmatter delimiter (---)"
        )

    frontmatter = after_opening[:closing_index]
    content = after_opening[closing_index + len(FRONTMATTER_DELIMITER):]

    return frontmatter, content
