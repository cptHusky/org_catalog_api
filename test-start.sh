#!/usr/bin/env bash
set -euo pipefail
echo "Running alembic upgrade for tests..."
alembic upgrade head
echo "Running pytest..."
pytest -q
