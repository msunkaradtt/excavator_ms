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
from excavator_arm_sim.simulation import Simulation
from excavator_arm_sim.controls import ControlSystem
from excavator_arm_sim.utils.plotting import SimulationPlotter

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
    controller = ControlSystem(sim, sim.pump)
    plotter = SimulationPlotter() # Create an instance of the plotter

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

    current_time = 0.0
    time_step = 0.1
    
    for name, command, duration in dig_cycle:
        controller.execute_command(command)
        for i in range(duration):
            controller.update_hydraulics()
            state = sim.run_step(delta_time=time_step)

            # Log the current state for plotting
            flow_rates = {
                'boom': sim.excavator_arm.boom_cylinder.flow_rate_in,
                'stick': sim.excavator_arm.stick_cylinder.flow_rate_in,
                'bucket': sim.excavator_arm.bucket_cylinder.flow_rate_in
            }

            plotter.log_state(current_time, state, flow_rates)
            # Use carriage return to print on the same line for a smoother animation
            print_state(f"{name} [t={i+1}/{duration}, current_time={current_time:.1f}]", state)
            time.sleep(0.01)
            current_time += time_step
        print() # Newline after each command sequence completes

    print("\n--- Simulation Complete ---")

    # After the simulation is done, generate the plots
    print("Generating plots...")
    plotter.plot_results()

if __name__ == "__main__":
    main()