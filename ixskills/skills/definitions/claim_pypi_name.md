---
name: claim-pypi-name
description: >
  Check if a Python package name is available on PyPI and claim it.
  Use when starting a new Python project and you need to reserve
  a package name before someone else takes it.
argument_hint: "[package-name]"
user_invocable: true
always_apply: false
allowed_tools:
  - Bash
---

## Claim a PyPI Package Name

Check whether the given package name is available on PyPI and
claim it by uploading a placeholder package.

### Steps

1. Ask the user which PyPI account to use and where their `.env`
   file is located.
2. Run the following Python code to check and claim the name:

```python
from ixskills.tools.platforms.pypi.is_package_name_available import (
    is_package_name_available,
)

result = is_package_name_available(
    "$ARGUMENTS",
    env_file_key="<ENV_FILE_KEY>",
    env_file_path="<ENV_FILE_PATH>",
)
```

3. Replace `<ENV_FILE_KEY>` with the token variable name and
   `<ENV_FILE_PATH>` with the path the user provided.
4. If `result` is `True`, the name was available and is now claimed.
   Tell the user the name has been reserved.
5. If `result` is `False`, the name is already taken. Suggest
   alternative names.

### Important

- A successful check **claims** the name permanently. PyPI does
  not allow deleting packages after upload.
- Always confirm the package name with the user before running.
