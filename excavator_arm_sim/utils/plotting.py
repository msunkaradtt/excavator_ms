# A utility for plotting the results of the excavator arm simulation.
# This module uses Matplotlib to generate graphs for key performance indicators.

import matplotlib.pyplot as plt

class SimulationPlotter:
    """Collects simulation data and generates plots."""
    def __init__(self):
        self.history = []

    def log_state(self, time_step, state, flow_rates):
        """Records the state of the simulation at a single time step."""
        log_entry = {
            'time': time_step,
            'boom_angle': state['boom_angle_deg'],
            'stick_angle': state['stick_angle_deg'],
            'bucket_angle': state['bucket_angle_deg'],
            'safety_factor': float(state['safety_factor']),
            'flow_boom': flow_rates['boom'],
            'flow_stick': flow_rates['stick'],
            'flow_bucket': flow_rates['bucket']
        }
        self.history.append(log_entry)

    def plot_results(self):
        """Generates and displays all the summary plots."""
        if not self.history:
            print("No data to plot.")
            return

        # Extract data into lists for plotting
        time = [entry['time'] for entry in self.history]
        boom_angle = [entry['boom_angle'] for entry in self.history]
        stick_angle = [entry['stick_angle'] for entry in self.history]
        bucket_angle = [entry['bucket_angle'] for entry in self.history]
        safety_factor = [entry['safety_factor'] for entry in self.history]
        flow_boom = [entry['flow_boom'] * 1000 * 60 for entry in self.history] # Convert to L/min
        flow_stick = [entry['flow_stick'] * 1000 * 60 for entry in self.history]
        flow_bucket = [entry['flow_bucket'] * 1000 * 60 for entry in self.history]

        # --- Create Plots ---
        fig, axs = plt.subplots(3, 1, figsize=(12, 15), sharex=True)
        fig.suptitle('Excavator Simulation Results', fontsize=16)

        # 1. Digging Cycle Plot (Arm Angles)
        axs[0].plot(time, boom_angle, label='Boom Angle', color='blue')
        axs[0].plot(time, stick_angle, label='Stick Angle', color='green')
        axs[0].plot(time, bucket_angle, label='Bucket Angle', color='red')
        axs[0].set_ylabel('Angle (degrees)')
        axs[0].set_title('Digging Cycle: Component Angles')
        axs[0].legend()
        axs[0].grid(True)

        # 2. Hydraulic Flow Plot
        axs[1].plot(time, flow_boom, label='Boom Cylinder Flow', color='blue', linestyle='--')
        axs[1].plot(time, flow_stick, label='Stick Cylinder Flow', color='green', linestyle='--')
        axs[1].plot(time, flow_bucket, label='Bucket Cylinder Flow', color='red', linestyle='--')
        axs[1].set_ylabel('Flow Rate (Liters/min)')
        axs[1].set_title('Hydraulic System: Flow Distribution')
        axs[1].legend()
        axs[1].grid(True)

        # 3. Stability Plot
        axs[2].plot(time, safety_factor, label='Safety Factor', color='purple')
        # Draw a horizontal line at the stability limit for reference
        axs[2].axhline(y=1.33, color='orange', linestyle=':', linewidth=2, label='Tipping Limit (k=1.33)')
        axs[2].set_xlabel('Time (s)')
        axs[2].set_ylabel('Safety Factor (k)')
        axs[2].set_title('Machine Stability')
        axs[2].legend()
        axs[2].grid(True)

        plt.tight_layout(rect=[0, 0.03, 1, 0.96])
        plt.show()