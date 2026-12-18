#!/bin/sh
# SPDX-FileCopyrightText: 2026 Peter van Liesdonk
# SPDX-License-Identifier: MIT

# The pre-push hook's sign-off check (lefthook.yml). git writes the refs a
# push sends to the hook's stdin; the script reads them from its own.
exec uv run python -m scripts.check_sign_off --hook
