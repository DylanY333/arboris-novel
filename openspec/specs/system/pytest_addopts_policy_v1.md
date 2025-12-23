# Pytest Addopts Policy SSOT v1

This SSOT defines whether repo-wide pytest.ini addopts are allowed.

ALLOW_PYTEST_INI_ADDOPTS: YES

Notes:
- This does NOT allow per-task overrides (PYTEST_ADDOPTS pollution is still a failure).
- This SSOT exists only to prevent GX-05 from blocking freezes due to the repo's global pytest.ini policy.
