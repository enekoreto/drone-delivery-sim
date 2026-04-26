#!/usr/bin/env bash
set -euo pipefail

PX4_DIR="${PX4_DIR:-$HOME/PX4-Autopilot}"

if [[ ! -d "$PX4_DIR" ]]; then
  echo "PX4 directory not found at $PX4_DIR"
  echo "Clone PX4-Autopilot or set PX4_DIR=/path/to/PX4-Autopilot"
  exit 1
fi

cd "$PX4_DIR"
make px4_sitl gz_x500
