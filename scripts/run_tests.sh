#!/usr/bin/env bash
set -euo pipefail

ROOT_DIR="$(cd "$(dirname "$0")/.." && pwd)"
PYTHON_BIN="${PYTHON_BIN:-$(command -v python3.12 || command -v python3.11 || command -v python3.10 || command -v python3.9 || command -v python3 || command -v python)}"

cd "$ROOT_DIR/backend/python_orchestrator"
PYTHONPATH=. "$PYTHON_BIN" -m pytest tests

cd "$ROOT_DIR/safety/rust_safety_gateway"
if command -v cargo >/dev/null 2>&1; then
  cargo test
else
  echo "Skipping Rust tests because cargo is not installed"
fi

cd "$ROOT_DIR"
test -f ros2/cpp_mission_node/CMakeLists.txt
test -f ros2/cpp_mission_node/package.xml
grep -R "TODO:.*uXRCE-DDS" ros2/cpp_mission_node docs >/dev/null
grep -R "TODO:.*VehicleCommand" ros2/cpp_mission_node >/dev/null
echo "C++ ROS 2 skeleton checks passed"
