#!/usr/bin/env bash
set -euo pipefail

cd "$(dirname "$0")/.."
export ADAPTER_MODE=mock

if command -v docker >/dev/null 2>&1 && docker compose version >/dev/null 2>&1; then
  docker compose up --build
else
  cd backend/python_orchestrator
  PYTHON_BIN="${PYTHON_BIN:-$(command -v python3.12 || command -v python3.11 || command -v python3.10 || command -v python3.9 || command -v python3 || command -v python)}"
  "$PYTHON_BIN" -m uvicorn app.main:app --host 0.0.0.0 --port 8000 --reload
fi
