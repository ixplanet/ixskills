"""Tests for resolve_secret."""

import os
import tempfile

import pytest

from ixskills.tools.secrets.resolve_secret import resolve_secret


def test_resolve_from_direct_value():
    result = resolve_secret("my-secret-token")
    assert result == "my-secret-token"


def test_resolve_from_env_file():
    with tempfile.NamedTemporaryFile(mode="w", suffix=".env", delete=False) as file:
        file.write("MY_TOKEN=token-from-env-file\n")
        file.flush()
        env_file_path = file.name

    try:
        result = resolve_secret(
            env_file_key="MY_TOKEN",
            env_file_path=env_file_path,
        )
        assert result == "token-from-env-file"
    finally:
        os.unlink(env_file_path)


def test_resolve_from_environment_variable():
    os.environ["TEST_RESOLVE_SECRET_VAR"] = "token-from-env"
    try:
        result = resolve_secret(
            environment_variable="TEST_RESOLVE_SECRET_VAR",
        )
        assert result == "token-from-env"
    finally:
        del os.environ["TEST_RESOLVE_SECRET_VAR"]


def test_direct_value_takes_priority_over_env_file():
    with tempfile.NamedTemporaryFile(mode="w", suffix=".env", delete=False) as file:
        file.write("MY_TOKEN=from-file\n")
        file.flush()
        env_file_path = file.name

    try:
        result = resolve_secret(
            "direct-value",
            env_file_key="MY_TOKEN",
            env_file_path=env_file_path,
        )
        assert result == "direct-value"
    finally:
        os.unlink(env_file_path)


def test_env_file_takes_priority_over_environment_variable():
    with tempfile.NamedTemporaryFile(mode="w", suffix=".env", delete=False) as file:
        file.write("MY_TOKEN=from-file\n")
        file.flush()
        env_file_path = file.name

    os.environ["TEST_RESOLVE_SECRET_PRIO"] = "from-env"
    try:
        result = resolve_secret(
            env_file_key="MY_TOKEN",
            env_file_path=env_file_path,
            environment_variable="TEST_RESOLVE_SECRET_PRIO",
        )
        assert result == "from-file"
    finally:
        os.unlink(env_file_path)
        del os.environ["TEST_RESOLVE_SECRET_PRIO"]


def test_env_file_key_without_path_raises_value_error():
    with pytest.raises(ValueError, match="env_file_path is required"):
        resolve_secret(env_file_key="MY_TOKEN")


def test_missing_key_in_env_file_falls_through_to_environment_variable():
    with tempfile.NamedTemporaryFile(mode="w", suffix=".env", delete=False) as file:
        file.write("OTHER_KEY=other-value\n")
        file.flush()
        env_file_path = file.name

    os.environ["TEST_RESOLVE_FALLBACK"] = "fallback-value"
    try:
        result = resolve_secret(
            env_file_key="NONEXISTENT_KEY",
            env_file_path=env_file_path,
            environment_variable="TEST_RESOLVE_FALLBACK",
        )
        assert result == "fallback-value"
    finally:
        os.unlink(env_file_path)
        del os.environ["TEST_RESOLVE_FALLBACK"]


def test_no_sources_provided_raises_value_error():
    with pytest.raises(ValueError, match="none provided"):
        resolve_secret()


def test_all_sources_fail_raises_value_error():
    with tempfile.NamedTemporaryFile(mode="w", suffix=".env", delete=False) as file:
        file.write("OTHER_KEY=value\n")
        file.flush()
        env_file_path = file.name

    try:
        with pytest.raises(ValueError, match="Could not resolve secret"):
            resolve_secret(
                env_file_key="MISSING_KEY",
                env_file_path=env_file_path,
                environment_variable="NONEXISTENT_ENV_VAR_12345",
            )
    finally:
        os.unlink(env_file_path)
