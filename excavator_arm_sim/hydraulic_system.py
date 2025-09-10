# Models the hydraulic components, including the pump and cylinders.
# This upgraded version incorporates fluid flow (Q) to determine actuator speed.

import numpy as np

class HydraulicPump:
    """Simulates the main hydraulic pump driven by the engine."""
    def __init__(self, displacement=1.6e-4, max_rpm=2200):
        # Displacement in cubic meters per revolution (e.g., 160 cc)
        self.displacement = displacement
        # Engine RPM, directly affects flow rate
        self.engine_rpm = max_rpm # Assume running at max speed for now
    
    def get_flow_rate(self):
        """
        Calculates the total flow rate from the pump.
        Formula: Q = Pump_Displacement * Engine_Speed
        """
        # Convert RPM to revolutions per second
        rps = self.engine_rpm / 60.0
        # Flow rate Q in cubic meters per second
        return self.displacement * rps

class HydraulicCylinder:
    """
    Represents a hydraulic cylinder, now with velocity based on flow rate.
    """
    def __init__(self, piston_diameter=0.1, rod_diameter=0.05):
        # Piston area for extension (piston side)
        self.area_piston = np.pi * (piston_diameter / 2)**2
        # Area for retraction (rod side)
        self.area_rod = self.area_piston - (np.pi * (rod_diameter / 2)**2)
        
        self.pressure = 0.0      # Current pressure in Pascals
        self.flow_rate_in = 0.0  # Flow rate into the cylinder (m^3/s)
        self.velocity = 0.0      # Piston rod linear velocity (m/s)

    def update(self, delta_time):
        """
        Updates the cylinder's state. Calculates velocity based on flow.
        Formula: v = Q / A
        """
        if self.flow_rate_in > 0: # Extending
            self.velocity = self.flow_rate_in / self.area_piston
        elif self.flow_rate_in < 0: # Retracting
            # Use the rod-side area for retraction calculation
            self.velocity = self.flow_rate_in / self.area_rod
        else:
            self.velocity = 0.0

    def get_force(self):
        """Calculates the force exerted by the cylinder based on pressure."""
        if self.pressure > 0:
            return self.pressure * self.area_piston
        else:
            return self.pressure * self.area_rod