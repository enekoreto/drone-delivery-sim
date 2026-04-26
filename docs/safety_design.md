# Safety Design

The simulator uses two safety layers:

1. Python mission validation for delivery requests.
2. Rust command filtering for low-level commands.

## Python Mission Validation

The validator rejects missions with invalid coordinates, excessive payload, excessive route distance, estimated battery usage above budget, missing return-home reserve, or route intersections with circular no-fly zones.

## Rust Safety Gateway

The Rust crate validates commands before they are forwarded to a drone adapter. It supports:

- `Arm`
- `Takeoff`
- `GoTo`
- `Land`
- `ReturnToLaunch`
- `Cancel`

The gateway rejects invalid coordinates, no-fly-zone targets, low battery reserve, overweight payloads, and unsafe altitude values.

## Future Work

- Bind the Rust gateway to Python through FFI or a local service.
- Add geofence polygons from GeoJSON.
- Add weather, wind, and population-density risk inputs.
- Add signed command authorization for real hardware.
