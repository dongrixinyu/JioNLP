#!/usr/bin/env bash
set -euo pipefail

ROOT_DIR="$(cd "$(dirname "$0")" && pwd)"
cd "$ROOT_DIR"

if command -v pytest >/dev/null 2>&1; then
    exec pytest "$@"
elif python3 -m pytest --version >/dev/null 2>&1; then
    exec python3 -m pytest "$@"
else
    echo "pytest is not installed. Please install it first: pip install pytest" >&2
    exit 1
fi
