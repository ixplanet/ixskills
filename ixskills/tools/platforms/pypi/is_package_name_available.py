"""Check whether a package name is available on PyPI by attempting to upload a placeholder."""

import os
import shutil
import subprocess
import tempfile

from ...secrets.resolve_secret import resolve_secret

SETUP_CFG_TEMPLATE = (
    "[metadata]\n"
    "name = {package_name}\n"
    "version = 0.0.1\n"
    "description = Placeholder for name availability check\n"
    "\n"
    "[options]\n"
    "py_modules = placeholder\n"
)

SETUP_PY_CONTENT = "from setuptools import setup; setup()"

PYPROJECT_TOML_CONTENT = (
    "[build-system]\n"
    "requires = [\"setuptools\"]\n"
    "build-backend = \"setuptools.build_meta\"\n"
)


def is_package_name_available(
    package_name: str,
    *,
    pypi_token: str | None = None,
    env_file_key: str | None = None,
    env_file_path: str | None = None,
    environment_variable: str | None = None,
) -> bool:
    """Check whether a package name is available on PyPI.

    Creates a temporary package with the given name and attempts to upload
    it to PyPI. If the upload succeeds, the name was available (and is now
    claimed). If it fails due to a name conflict, the name is taken.

    The token can be provided in three ways (tried in this order):
    1. Directly via ``pypi_token``.
    2. As a key in a .env file via ``env_file_key`` and ``env_file_path``.
    3. As a system environment variable via ``environment_variable``.

    Args:
        package_name: The package name to check.
        pypi_token: The PyPI API token string.
        env_file_key: Key name to look up in the .env file.
        env_file_path: Path to the .env file. Required when env_file_key
            is provided.
        environment_variable: System environment variable name containing
            the token.

    Returns:
        True if the name is available (upload succeeded), False if taken.

    Raises:
        ValueError: If no token could be resolved from any source.
        RuntimeError: If the build or upload fails for an unexpected reason.
    """
    token = resolve_secret(
        pypi_token,
        env_file_key=env_file_key,
        env_file_path=env_file_path,
        environment_variable=environment_variable,
    )

    temporary_directory = tempfile.mkdtemp()
    try:
        return _build_and_upload(
            package_name=package_name,
            token=token,
            directory=temporary_directory,
        )
    finally:
        shutil.rmtree(temporary_directory)


def _build_and_upload(
    package_name: str,
    *,
    token: str,
    directory: str,
) -> bool:
    """Build a placeholder package and attempt to upload it to PyPI.

    Args:
        package_name: The package name to use.
        token: The PyPI API token.
        directory: The temporary directory to build in.

    Returns:
        True if the upload succeeded (name available), False if name is taken.

    Raises:
        RuntimeError: If the build or upload fails for an unexpected reason.
    """
    _create_package_files(package_name=package_name, directory=directory)
    _build_package(directory=directory)
    return _upload_package(token=token, directory=directory)


def _create_package_files(
    package_name: str,
    *,
    directory: str,
) -> None:
    """Create the minimal files needed for a placeholder package.

    Args:
        package_name: The package name to use in setup.cfg.
        directory: The directory to create files in.
    """
    setup_cfg_path = os.path.join(directory, "setup.cfg")
    with open(setup_cfg_path, "w") as file:
        file.write(SETUP_CFG_TEMPLATE.format(package_name=package_name))

    setup_py_path = os.path.join(directory, "setup.py")
    with open(setup_py_path, "w") as file:
        file.write(SETUP_PY_CONTENT)

    pyproject_path = os.path.join(directory, "pyproject.toml")
    with open(pyproject_path, "w") as file:
        file.write(PYPROJECT_TOML_CONTENT)

    placeholder_path = os.path.join(directory, "placeholder.py")
    with open(placeholder_path, "w") as file:
        file.write("# Placeholder for name availability check\n")


def _build_package(*, directory: str) -> None:
    """Build the package distribution.

    Args:
        directory: The directory containing the package files.

    Raises:
        RuntimeError: If the build command fails.
    """
    result = subprocess.run(
        ["python", "-m", "build", "--sdist"],
        cwd=directory,
        capture_output=True,
        text=True,
    )
    if result.returncode != 0:
        raise RuntimeError(f"Package build failed:\n{result.stderr}")


def _upload_package(*, token: str, directory: str) -> bool:
    """Attempt to upload the package to PyPI.

    Args:
        token: The PyPI API token.
        directory: The directory containing the built distribution.

    Returns:
        True if upload succeeded (name available), False if name is taken.

    Raises:
        RuntimeError: If the upload fails for a reason other than a name conflict.
    """
    dist_directory = os.path.join(directory, "dist")

    result = subprocess.run(
        [
            "python", "-m", "twine", "upload",
            "--username", "__token__",
            "--password", token,
            os.path.join(dist_directory, "*"),
        ],
        capture_output=True,
        text=True,
    )

    if result.returncode == 0:
        return True

    stderr_lower = result.stderr.lower()
    if "already exists" in stderr_lower or "conflict" in stderr_lower:
        return False

    raise RuntimeError(f"Upload failed unexpectedly:\n{result.stderr}")
