# Defines the control system, which now acts as a valve block to
# distribute the pump's total flow rate to the cylinders.

class ControlSystem:
    """Simulates joystick controls and the main hydraulic valve block."""
    def __init__(self, simulation, pump):
        self.sim = simulation
        self.pump = pump
        self.max_pressure = 3e7 # 300 bar
        
        # Stores the "opening" of each valve spool (0.0 to 1.0)
        self.valve_openings = {'boom': 0.0, 'stick': 0.0, 'bucket': 0.0}

    def execute_command(self, command, intensity=1.0):
        """
        Sets the valve openings based on a command. Intensity simulates
        how far the operator pushes the joystick.
        """
        # Reset all valves before applying new command
        self.valve_openings = {k: 0.0 for k in self.valve_openings}

        if command == 'boom_up':
            self.valve_openings['boom'] = intensity
        elif command == 'boom_down':
            self.valve_openings['boom'] = -intensity
        elif command == 'stick_in':
            self.valve_openings['stick'] = intensity
        elif command == 'stick_out':
            self.valve_openings['stick'] = -intensity
        elif command == 'bucket_curl':
            self.valve_openings['bucket'] = intensity
        elif command == 'bucket_dump':
            self.valve_openings['bucket'] = -intensity
    
    def update_hydraulics(self):
        """
        Distributes the pump's total flow among the active cylinders.
        This simulates the core function of the main control valve.
        """
        total_flow = self.pump.get_flow_rate()
        
        # Calculate the total demand from all valves
        total_demand = sum(abs(v) for v in self.valve_openings.values())
        
        if total_demand == 0:
            # No commands, no flow to cylinders
            self.sim.excavator_arm.boom_cylinder.flow_rate_in = 0
            self.sim.excavator_arm.stick_cylinder.flow_rate_in = 0
            self.sim.excavator_arm.bucket_cylinder.flow_rate_in = 0
            return

        # Distribute the total pump flow proportionally to the demand
        flow_fraction_boom = self.valve_openings['boom'] / total_demand
        flow_fraction_stick = self.valve_openings['stick'] / total_demand
        flow_fraction_bucket = self.valve_openings['bucket'] / total_demand
        
        # Assign flow to each cylinder
        self.sim.excavator_arm.boom_cylinder.flow_rate_in = total_flow * flow_fraction_boom
        self.sim.excavator_arm.stick_cylinder.flow_rate_in = total_flow * flow_fraction_stick
        self.sim.excavator_arm.bucket_cylinder.flow_rate_in = total_flow * flow_fraction_bucket

        # Set pressures (simplified for now, a real system has complex feedback)
        self.sim.set_pressures(
            boom_pressure=self.max_pressure if self.valve_openings['boom'] != 0 else 0,
            stick_pressure=self.max_pressure if self.valve_openings['stick'] != 0 else 0,
            bucket_pressure=self.max_pressure if self.valve_openings['bucket'] != 0 else 0
        )