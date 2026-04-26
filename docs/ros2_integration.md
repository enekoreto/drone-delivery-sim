# ROS 2 Integration

The ROS 2 package is a realistic skeleton for future PX4 offboard control.

## Intended Flow

1. PX4 publishes uORB topics through uXRCE-DDS.
2. ROS 2 nodes subscribe to PX4 telemetry through `px4_msgs`.
3. The mission node publishes offboard control mode, trajectory setpoints, and vehicle commands.
4. The Python orchestrator remains responsible for delivery lifecycle and high-level mission intent.

## TODO Items in Code

- PX4 uORB topic mapping
- uXRCE-DDS agent setup
- Offboard control mode publishing
- Trajectory setpoint publishing
- Vehicle command publishing

## Build Later With ROS 2

```bash
source /opt/ros/humble/setup.bash
colcon build --packages-select cpp_mission_node
```

CI only checks that the C++ skeleton exists and contains the expected integration markers when ROS 2 is unavailable.
