# PX4 SITL and Gazebo Setup

PX4 SITL is the primary runtime for this repository. Mock mode exists only for local API development when PX4 is unavailable.

## Dependencies

- Ubuntu 22.04 or compatible Linux environment
- PX4-Autopilot source tree
- Gazebo Harmonic or the Gazebo version supported by your PX4 branch
- QGroundControl
- Python 3.12
- MAVSDK Python

## Start PX4 SITL

```bash
git clone https://github.com/PX4/PX4-Autopilot.git
cd PX4-Autopilot
bash ./Tools/setup/ubuntu.sh
make px4_sitl gz_x500
```

PX4 usually exposes MAVLink over UDP port `14540` for offboard clients.

## Open QGroundControl

Install QGroundControl from its official Linux AppImage. Start it after PX4 SITL is running. QGroundControl should auto-detect the simulated vehicle over UDP.

## Run the Python Orchestrator

```bash
cp .env.example .env
docker compose up --build
```

Swagger UI is available at `http://localhost:8000/docs`.

The default adapter is PX4:

```text
ADAPTER_MODE=px4
MAVSDK_SYSTEM_ADDRESS=udp://:14540
```

## Mock Fallback

For development without PX4:

```bash
./scripts/run_mock.sh
```

This exports `ADAPTER_MODE=mock` and runs the same FastAPI app against the deterministic mock adapter.

## Troubleshooting

- If QGroundControl does not connect, check firewall rules and UDP ports.
- If MAVSDK cannot connect, confirm PX4 reports a MAVLink endpoint on `udp://:14540`.
- If Gazebo is slow, reduce world complexity or run headless.
- If arming fails, inspect PX4 preflight failures in QGroundControl.
