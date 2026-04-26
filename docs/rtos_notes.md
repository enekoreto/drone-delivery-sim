# NuttX RTOS Notes

PX4 runs on NuttX on many flight controllers. This repository does not build NuttX, but it models RTOS-relevant concepts:

- Deterministic command validation before actuation.
- State-machine mission transitions.
- Explicit failsafe states for low battery and cancellation.
- Separation between high-level mission orchestration and low-level vehicle command publication.
- Bounded command types with clear safety policy checks.

When moving toward hardware, the safety gateway should be treated as a companion-computer layer. PX4/NuttX remains the real-time flight-control authority.
