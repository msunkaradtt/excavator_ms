# Advanced Hydraulic Model: Flow-Based Dynamics

The simulation has been upgraded from a simple force-based model to a more realistic flow-based hydraulic model. This enhancement correctly simulates not only the force an excavator can exert but also the speed of its movements, which is often the limiting factor in real-world performance.

## Key Concepts

### a. The Role of the Hydraulic Pump and Flow Rate (Q)

The system is now driven by a central `HydraulicPump`, which is tied to the engine speed. The pump generates a specific flow rate (Q)—the volume of oil it moves per second. This is the total hydraulic power available for all arm movements.

### b. Speed Governed by Flow

The linear velocity (v) of each hydraulic cylinder is now determined by the flow rate of oil directed into it and the cylinder's piston area (A). This is governed by the fundamental hydraulic principle:

```
v = Q/A
```

This means the arm's speed is no longer arbitrary but is physically limited by how quickly the pump can supply oil to the cylinders.

### c. Flow Distribution

The `ControlSystem` has been enhanced to act as a hydraulic valve block. It takes the total flow from the pump and distributes it among the active components (boom, stick, bucket) based on the operator's commands. If the operator performs multiple actions at once (e.g., lifting the boom and curling the bucket), the total pump flow is shared between them, causing each movement to be slower than if it were performed alone. This accurately mimics the behavior of a real excavator.