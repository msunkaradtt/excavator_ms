#
# This script demonstrates how to use the simulation package to run a complete
# operational sequence.
#
# The `dig_cycle` list simulates the standard working cycle of an excavator. This
# cycle consists of filling the shovel (digging), lifting the boom, turning to the
# [cite_start]unloading place, unloading the material, and turning back to the excavation site[cite: 31].
#
# [cite_start]The duration of this entire cycle is typically about 20 seconds[cite: 32]. The
# sequence of operations in the script (Lowering, Extending, Digging, Lifting, Unloading)
# [cite_start]mirrors the phases shown in the 'Cycle time Tc (s)' Gantt chart in the document[cite: 36, 37, 39, 42, 43, 46].
#

import time
from excavator_arm_sim import Simulation
from excavator_arm_sim import ControlSystem

def print_state(step_name, state):
    """Helper function to print the simulation state."""
    tip_pos = state['bucket_tip_position']
    print(
        f"{step_name:<25} | "
        f"Boom: {state['boom_angle_deg']:.1f}°  "
        f"Stick: {state['stick_angle_deg']:.1f}°  "
        f"Bucket: {state['bucket_angle_deg']:.1f}°  |  "
        f"Tip Pos (x,y): ({tip_pos[0]} m, {tip_pos[1]} m)  |  "
        f"Stable: {state['is_stable']} (SF: {state['safety_factor']})"
    )

def main():
    """Main function to run a controlled simulation."""
    sim = Simulation()
    controller = ControlSystem(sim)

    # Define a simple digging cycle based on the document's timeline
    # Each tuple is (command_name, command, duration_in_steps)
    dig_cycle = [
        ("Lowering Shovel", "boom_down", 15),
        ("Extending Stick", "stick_out", 20),
        ("Digging (Curl Bucket)", "bucket_curl", 10),
        ("Lifting Shovel", "boom_up", 15),
        ("Unloading (Dump Bucket)", "bucket_dump", 15),
        ("Resetting Position", "idle", 5)
    ]

    print("--- Starting Excavator Arm Digging Cycle Simulation ---")
    
    for name, command, duration in dig_cycle:
        controller.execute_command(command)
        for i in range(duration):
            state = sim.run_step(delta_time=0.1)
            # Use carriage return to print on the same line for a smoother animation
            print_state(f"{name} [t={i+1}/{duration}]", state),
            time.sleep(0.05)
        print() # Newline after each command sequence completes

    print("\n--- Simulation Complete ---")

if __name__ == "__main__":
    main()