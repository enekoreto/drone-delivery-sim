# Architecture

The simulator separates mission intent, safety validation, PX4 vehicle control, and telemetry.

```mermaid
flowchart LR
  User[User or Client] --> API[FastAPI Orchestrator]
  API --> Validator[Python Mission Validator]
  API --> Safety[Rust Safety Gateway]
  API --> Adapter{Drone Adapter}
  Adapter --> MAVSDK[MAVSDK PX4 Adapter]
  MAVSDK --> PX4[PX4 SITL Autopilot]
  PX4 --> Gazebo[Gazebo]
  PX4 --> QGC[QGroundControl]
  PX4 --> ROS2[ROS 2 uXRCE-DDS Bridge]
  ROS2 --> CppNode[C++ Mission Node]
  Adapter -. fallback .-> Mock[Mock Drone Simulator]
```

PX4 mode is the primary runtime. The orchestrator defaults to `ADAPTER_MODE=px4` and sends mission actions to PX4 SITL through MAVSDK/MAVLink. Mock mode is an explicit development fallback.

## Responsibilities

- FastAPI orchestrator: request lifecycle, mission status, telemetry API.
- Python validator: route distance, payload, battery, and no-fly-zone checks.
- MAVSDK PX4 adapter: connect, arm, take off, command waypoints, land, return-to-launch, and mirror PX4 telemetry.
- Mock adapter: fallback simulation of arming, takeoff, flight, landing, pickup, delivery, RTL, and battery drain.
- Rust safety gateway: command-level policy checks before commands reach a drone layer.
- ROS 2 C++ node: package skeleton for future PX4 offboard control through uXRCE-DDS.
