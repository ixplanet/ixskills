"""Resolve a secret value from multiple sources."""

import os

from dotenv import dotenv_values


def resolve_secret(
    value: str | None = None,
    *,
    env_file_key: str | None = None,
    env_file_path: str | None = None,
    environment_variable: str | None = None,
) -> str:
    """Resolve a secret from one of three sources.

    Tries each provided source in order: direct value, .env file key,
    system environment variable. Returns the first one found.

    Args:
        value: The secret string itself.
        env_file_key: A key to look up in the .env file.
        env_file_path: Path to the .env file. Required when env_file_key
            is provided.
        environment_variable: A system environment variable name.

    Returns:
        The resolved secret string.

    Raises:
        ValueError: If no secret could be resolved from any source, or if
            env_file_key is provided without env_file_path.
    """
    if value is not None:
        return value

    if env_file_key is not None:
        if env_file_path is None:
            raise ValueError(
                "env_file_path is required when env_file_key is provided"
            )
        env_values = dotenv_values(env_file_path)
        resolved = env_values.get(env_file_key)
        if resolved is not None:
            return resolved

    if environment_variable is not None:
        resolved = os.environ.get(environment_variable)
        if resolved is not None:
            return resolved

    sources = []
    if env_file_key is not None:
        sources.append(f"env_file_key='{env_file_key}' in {env_file_path}")
    if environment_variable is not None:
        sources.append(f"environment_variable='{environment_variable}'")
    raise ValueError(
        "Could not resolve secret from any source. "
        f"Tried: {', '.join(sources) if sources else 'none provided'}"
    )
