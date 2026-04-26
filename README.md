# PX4 Autonomous Delivery Simulator

PX4 Autonomous Delivery Simulator is a PX4-first autonomous drone delivery simulation project. It combines PX4 SITL, Gazebo, MAVSDK/MAVLink, ROS 2 integration concepts, a FastAPI mission orchestrator, a Rust safety gateway, and a static operator console.

The system accepts delivery requests, validates route and payload safety, sends the mission to PX4 SITL through MAVSDK, and exposes mission status plus telemetry through an API and browser console. Mock mode is included as a development fallback when PX4 is not installed.

## Architecture

```mermaid
flowchart TD
  Operator[Operator Console or API Client] --> API[FastAPI Mission Orchestrator]
  API --> Validator[Mission Validator]
  Validator --> Store[In-Memory Mission Store]
  API --> Adapter{Drone Adapter}
  Adapter --> MAVSDK[MAVSDK PX4 Adapter]
  MAVSDK --> PX4[PX4 SITL Autopilot]
  PX4 --> Gazebo[Gazebo Simulation]
  PX4 --> QGC[QGroundControl]
  PX4 -. uXRCE-DDS .-> ROS2[ROS 2 C++ Mission Node]
  Adapter -. fallback .-> Mock[Mock Drone Adapter]
  API --> Telemetry[Telemetry Service]
  Safety[Rust Safety Gateway] -. policy model .-> API
```

## What Is Implemented

- PX4-first adapter selection with `ADAPTER_MODE=px4` as the default.
- MAVSDK adapter for PX4 SITL connection, arm, takeoff, waypoint flight, land, delivery wait, return-to-launch, cancellation, and telemetry mirroring.
- FastAPI REST API for delivery creation, validation, mission start/cancel, request history, health, and latest telemetry.
- Mission validation for coordinates, payload weight, route distance, battery budget, return-home reserve, and circular no-fly zones.
- Mock drone adapter for development without PX4.
- Rust safety gateway crate with mission, battery, no-fly-zone, and command-filter policies.
- ROS 2 C++ package skeleton for future `px4_msgs` and uXRCE-DDS offboard integration.
- Static frontend console for creating requests and watching telemetry.
- Docker Compose, local scripts, Python tests, Rust tests, and GitHub Actions CI.

## Repository Layout

```text
backend/python_orchestrator/   FastAPI API, PX4 MAVSDK adapter, mock adapter, validators, tests
safety/rust_safety_gateway/    Rust safety policy crate and tests
ros2/cpp_mission_node/         ROS 2 C++ package for PX4 offboard integration work
simulation/gazebo_worlds/      Gazebo delivery world
simulation/px4/                PX4 SITL notes
frontend/src/                  Static operator console
docs/                          Architecture, PX4, ROS 2, RTOS, and safety notes
scripts/                       Run helpers for PX4 SITL, mock mode, and tests
```

## Requirements

For mock mode and tests:

- Python 3.10+
- Docker, optional
- Rust toolchain, optional for local Rust tests

For PX4 mode:

- Linux or a Linux VM/container suitable for PX4 SITL
- PX4-Autopilot checkout
- Gazebo supported by your PX4 branch
- QGroundControl, optional but recommended
- Python dependencies from `backend/python_orchestrator/requirements-px4.txt`

## Run With PX4 SITL

Start PX4 SITL:

```bash
cd px4-autonomous-delivery-simulator
PX4_DIR=$HOME/PX4-Autopilot ./scripts/run_px4_sitl.sh
```

In a second terminal, start the orchestrator:

```bash
cd px4-autonomous-delivery-simulator
cp .env.example .env
docker compose up --build
```

The API will be available at:

```text
http://localhost:8000/docs
```

The default PX4 connection is:

```text
ADAPTER_MODE=px4
MAVSDK_SYSTEM_ADDRESS=udp://:14540
```

## Run Without PX4

Mock mode uses the same API with an in-process drone simulation:

```bash
cd px4-autonomous-delivery-simulator
./scripts/run_mock.sh
```

## Frontend Console

Start the backend, then open:

[frontend/src/index.html](frontend/src/index.html)

The console can create delivery requests, start or cancel missions, poll telemetry, and display request history.

If the backend is not running on port `8000`, pass the API URL as a query parameter:

```text
frontend/src/index.html?api=http://127.0.0.1:8001
```

## API

Endpoints:

```text
POST /delivery-requests
GET  /delivery-requests
GET  /delivery-requests/{id}
POST /delivery-requests/{id}/start
POST /delivery-requests/{id}/cancel
GET  /telemetry/latest
GET  /health
```

Example request:

```bash
curl -X POST http://localhost:8000/delivery-requests \
  -H "Content-Type: application/json" \
  -d '{
    "pickup_latitude": 47.398,
    "pickup_longitude": 8.546,
    "delivery_latitude": 47.399,
    "delivery_longitude": 8.547,
    "package_weight_kg": 1.2,
    "priority": "HIGH",
    "notes": "Medical package simulation"
  }'
```

Start and monitor:

```bash
curl -X POST http://localhost:8000/delivery-requests/<id>/start
curl http://localhost:8000/telemetry/latest
```

## Mission Statuses

```text
PENDING
VALIDATING
ACCEPTED
REJECTED
TAKEOFF
FLYING_TO_PICKUP
PICKING_UP
FLYING_TO_DELIVERY
LANDING
DELIVERED
RETURNING_HOME
COMPLETED
FAILED
CANCELLED
```

## Testing

```bash
./scripts/run_tests.sh
```

The test script runs:

- Python unit and API tests
- Rust tests when `cargo` is available
- lightweight ROS 2 package checks that do not require ROS 2

GitHub Actions runs Python, Rust, and C++ skeleton checks on every push and pull request.

## PX4 Control Path

The main PX4 integration lives in:

[backend/python_orchestrator/app/mavsdk_adapter.py](backend/python_orchestrator/app/mavsdk_adapter.py)

The runtime flow is:

```text
FastAPI request
  -> mission validation
  -> MavsdkDroneAdapter
  -> MAVSDK Python API
  -> MAVLink UDP
  -> PX4 SITL
  -> Gazebo vehicle
  -> telemetry back to API
```

## Safety Model

The Python mission validator rejects unsafe delivery requests before mission start. The Rust crate models the command-gateway policy layer that should sit between higher-level autonomy and vehicle commands as the project evolves.

Current checks include:

- valid coordinates
- maximum payload
- maximum route distance
- estimated battery usage
- return-home reserve
- circular no-fly-zone intersection
- command altitude and battery reserve policies in Rust

## Limitations

- PX4 mode targets SITL, not real hardware.
- The in-memory mission store resets on service restart.
- ROS 2 offboard control is structured but not wired to `px4_msgs` yet.
- The Rust safety gateway is implemented as a testable crate, not yet bound into the Python runtime.
- This project is not certified or suitable for real-world flight operations.

## Roadmap

- Persist missions in SQLite or Postgres.
- Bind Rust safety decisions into the Python command path.
- Replace circular-only no-fly zones with polygon geofences.
- Add authenticated operator sessions.
- Add ROS 2 `px4_msgs` offboard command publishing.
- Add richer frontend telemetry visualizations.
