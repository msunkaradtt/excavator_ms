# Simulation Stability: Physical Joint Limits

A critical improvement has been the introduction of physical joint limits to solve the problem of numerical instability, which previously caused component angles to grow to unrealistic, infinite values.

## The Problem: Runaway Angles

In earlier versions, a constant hydraulic force would create constant acceleration, leading to a velocity that increased indefinitely. This is physically impossible, as a real excavator's joints are constrained by mechanical stops and the finite stroke of the hydraulic cylinders.

## The Solution: Angle Clamping

To fix this, we have defined a valid range of motion (a minimum and maximum angle) for each component, based on realistic operational limits from the source documentation (Fig. 7.18).

At the end of each simulation step, the `dynamics.py` engine checks if any component has moved beyond its limits. If it has:

1. The angle is clamped to its boundary value (e.g., `max_angle`).
2. The component's angular velocity is reset to zero.

This process simulates the component hitting a hard physical stop, ensuring the simulation remains stable and the arm operates within its actual working envelope.

## Implemented Angle Limits

| Component | Minimum Angle | Maximum Angle | Notes |
|-----------|---------------|---------------|-------|
| Boom | -45° | 80° | Relative to horizontal. |
| Stick | 0° | 170° | Relative to the boom's axis. |
| Bucket | -45° | 120° | Relative to the stick's axis. |
