# PX4 SITL Notes

This project is PX4-first. The default adapter is `ADAPTER_MODE=px4`, which connects the Python orchestrator to PX4 SITL through MAVSDK/MAVLink.

Typical PX4 SITL command:

```bash
cd PX4-Autopilot
make px4_sitl gz_x500
```

The Python MAVSDK adapter connects to `udp://:14540` by default. Use `MAVSDK_SYSTEM_ADDRESS` if your PX4 MAVLink endpoint is different.
