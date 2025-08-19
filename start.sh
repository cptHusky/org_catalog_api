#!/usr/bin/env bash
set -euo pipefail
echo "Running alembic upgrade..."
alembic upgrade head
echo "Starting uvicorn..."
exec uvicorn app.main:app --host 0.0.0.0 --port 8000
