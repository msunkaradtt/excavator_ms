# Provides the main simulation environment for the excavator arm.

# This module contains the Simulation class, which orchestrates the entire
# simulation process. It initializes the excavator arm and its dynamics,
# and provides a simple interface to run the simulation, update its state,
# and control the hydraulic system. This class serves as the primary
# entry point for interacting with the simulation package.

from .dynamics import ExcavatorArm
from .hydraulic_system import HydraulicPump

class Simulation:
    """Main class to run the excavator arm simulation."""
    def __init__(self):
        self.excavator_arm = ExcavatorArm()
        self.pump = HydraulicPump()

    def run_step(self, delta_time):
        """Update cylinder velocities based on flow"""
        self.excavator_arm.boom_cylinder.update(delta_time)
        self.excavator_arm.stick_cylinder.update(delta_time)
        self.excavator_arm.bucket_cylinder.update(delta_time)

        """The dynamics update would now use these velocities"""
        self.excavator_arm.update(delta_time)
        return self.excavator_arm.get_state()

    def set_pressures(self, boom_pressure, stick_pressure, bucket_pressure):
        """Sets the pressures for the hydraulic cylinders."""
        self.excavator_arm.boom_cylinder.pressure = boom_pressure
        self.excavator_arm.stick_cylinder.pressure = stick_pressure
        self.excavator_arm.bucket_cylinder.pressure = bucket_pressure