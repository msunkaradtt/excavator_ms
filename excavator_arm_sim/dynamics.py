#
# This is the core physics engine of the simulation, implementing the principles of
# rigid body dynamics.
#
# The `base_machine_mass` is initialized based on the 'Light/Medium' excavator
# [cite_start]class, which has a weight of 10-30 tons (10,000-30,000 kg)[cite: 25].
#
# The `update` method calculates the motion of the arm. The stresses and movements of
# the components depend on the combination of external loads (like digging resistance),
# the weight of the mechanism parts (boom, arm, shovel), inertial forces, and the
# [cite_start]forces exerted by the hydraulic cylinders[cite: 265]. This is simulated by
# calculating the net torque on each joint and deriving the angular acceleration.
#
# The simulation conceptually models digging resistance, which on the bucket teeth (R)
# [cite_start]can be divided into a tangential force (R1) and a normal force (R2)[cite: 262]. The
# [cite_start]document provides the formula for cutting resistance as R1 = k1 * b * k [N][cite: 269].
#
# The `check_stability` method is crucial for realistic simulation. It calculates the
# [cite_start]machine's stability against tipping over, a critical safety consideration[cite: 323].
# [cite_start]The calculation is based on the balance of moments around the tipping axis[cite: 324, 326].
# The method implements the static stability formula:
# [cite_start]R_st = (G0*l0 + Gg*lg + Gd*ld + Gl*ll) / l_ki[cite: 327].
# [cite_start]- G0 is the weight of the base machine[cite: 328].
# [cite_start]- Gg is the boom weight[cite: 339].
# [cite_start]- Gd is the arm/stick weight[cite: 340].
# [cite_start]- Gl is the weight of the shovel with soil[cite: 341].
#
# A safety factor 'k' is determined by the ratio of stability moments to overturning
# [cite_start]moments[cite: 354]. The simulation considers the excavator stable if this factor
# [cite_start]is above 1.33, which corresponds to operating at 75% of the tipping limit[cite: 356].
#

import numpy as np
from .components import Boom, Stick, Bucket
from .hydraulic_system import HydraulicCylinder

GRAVITY = 9.81  # m/s^2

class ExcavatorArm:
    """Manages the dynamics of the entire excavator arm."""
    def __init__(self):
        # --- Components ---
        self.boom = Boom()
        self.stick = Stick()
        self.bucket = Bucket()

        # --- Hydraulic System ---
        self.boom_cylinder = HydraulicCylinder()
        self.stick_cylinder = HydraulicCylinder()
        self.bucket_cylinder = HydraulicCylinder()

        # --- Base Machine Parameters for Stability ---
        self.base_machine_mass = 15000 # kg, 'Go' in the document
        self.base_machine_com_x = -1.5 # Center of mass relative to front pivot O2

    def get_kinematics(self):
        """Calculates the positions of key points on the arm."""
        p0 = np.array([0, 1.5]) # Boom pivot raised 1.5m above ground
        
        # Boom kinematics
        boom_com = p0 + np.array([self.boom.center_of_mass * np.cos(self.boom.angle),
                                  self.boom.center_of_mass * np.sin(self.boom.angle)])
        p1 = p0 + np.array([self.boom.length * np.cos(self.boom.angle),
                            self.boom.length * np.sin(self.boom.angle)])

        # Stick kinematics
        stick_absolute_angle = self.boom.angle - self.stick.angle
        stick_com = p1 + np.array([self.stick.center_of_mass * np.cos(stick_absolute_angle),
                                   self.stick.center_of_mass * np.sin(stick_absolute_angle)])
        p2 = p1 + np.array([self.stick.length * np.cos(stick_absolute_angle),
                            self.stick.length * np.sin(stick_absolute_angle)])

        # Bucket kinematics
        bucket_absolute_angle = stick_absolute_angle - self.bucket.angle
        bucket_com = p2 + np.array([self.bucket.radius * 0.5 * np.cos(bucket_absolute_angle), # Approx COM
                                    self.bucket.radius * 0.5 * np.sin(bucket_absolute_angle)])
        bucket_tip = p2 + np.array([self.bucket.radius * np.cos(bucket_absolute_angle),
                                    self.bucket.radius * np.sin(bucket_absolute_angle)])

        return {
            "p0": p0, "p1": p1, "p2": p2,
            "boom_com": boom_com, "stick_com": stick_com, "bucket_com": bucket_com,
            "bucket_tip": bucket_tip
        }

    def update(self, delta_time):
        """
        Updates the simulation using torque-based rigid body dynamics for all components.
        """
        kinematics = self.get_kinematics()
        total_bucket_mass = self.bucket.mass + self.bucket.soil_mass

        # --- Torque Calculations ---
        # Note: A full physics engine uses inverse dynamics (e.g., Lagrange or Newton-Euler methods).
        # This is a simplified but more complete version. Lever arms are approximations.
        
        # 1. Bucket Torque (around pivot p2)
        torque_bucket_gravity = total_bucket_mass * GRAVITY * (kinematics["bucket_com"][0] - kinematics["p2"][0])
        torque_bucket_hydraulic = self.bucket_cylinder.get_force() * 0.8 # Effective lever arm
        net_torque_bucket = torque_bucket_hydraulic - torque_bucket_gravity
        
        # 2. Stick Torque (around pivot p1)
        torque_stick_gravity = self.stick.mass * GRAVITY * (kinematics["stick_com"][0] - kinematics["p1"][0])
        torque_from_bucket = total_bucket_mass * GRAVITY * (kinematics["bucket_com"][0] - kinematics["p1"][0])
        torque_stick_hydraulic = self.stick_cylinder.get_force() * 1.2
        net_torque_stick = torque_stick_hydraulic - torque_stick_gravity - torque_from_bucket
        
        # 3. Boom Torque (around pivot p0)
        torque_boom_gravity = self.boom.mass * GRAVITY * (kinematics["boom_com"][0] - kinematics["p0"][0])
        torque_from_stick = self.stick.mass * GRAVITY * (kinematics["stick_com"][0] - kinematics["p0"][0])
        torque_from_bucket_on_boom = total_bucket_mass * GRAVITY * (kinematics["bucket_com"][0] - kinematics["p0"][0])
        torque_boom_hydraulic = self.boom_cylinder.get_force() * 1.5
        net_torque_boom = torque_boom_hydraulic - torque_boom_gravity - torque_from_stick - torque_from_bucket_on_boom

        # --- Update Accelerations ---
        self.boom.angular_acceleration = net_torque_boom / self.boom.inertia
        self.stick.angular_acceleration = net_torque_stick / self.stick.inertia
        self.bucket.angular_acceleration = net_torque_bucket / self.bucket.inertia

        # --- Integrate to find new velocities and positions ---
        for component in [self.boom, self.stick, self.bucket]:
            component.angular_velocity += component.angular_acceleration * delta_time
            # Add damping to prevent uncontrolled oscillation
            component.angular_velocity *= 0.98
            component.angle += component.angular_velocity * delta_time

            if not (component.min_angle <= component.angle <= component.max_angle):
                # Clamp the angle to the valid range to stop it from going through the physical limit.
                component.angle = np.clip(component.angle, component.min_angle, component.max_angle)
                # Reset velocity and acceleration to simulate a hard stop.
                component.angular_velocity = 0
                component.angular_acceleration = 0

    def check_stability(self):
        """Checks if the excavator is stable against tipping."""
        kinematics = self.get_kinematics()
        # Weights of components
        g0 = self.base_machine_mass * GRAVITY
        gg = self.boom.mass * GRAVITY
        gd = self.stick.mass * GRAVITY
        gl = (self.bucket.mass + self.bucket.soil_mass) * GRAVITY

        # Lever arms relative to the front tipping point O2 (assuming O2 is at x=1.0)
        tipping_point_x = 1.0
        l0 = abs(self.base_machine_com_x - tipping_point_x)
        lg = abs(kinematics['boom_com'][0] - tipping_point_x)
        ld = abs(kinematics['stick_com'][0] - tipping_point_x)
        ll = abs(kinematics['bucket_com'][0] - tipping_point_x)

        stability_moment = g0 * l0
        overturning_moment = gg * lg + gd * ld + ll * ll

        if overturning_moment > 0:
            safety_factor = stability_moment / overturning_moment
        else:
            safety_factor = float('inf')

        return safety_factor > 1.33, safety_factor

    def get_state(self):
        """Returns the current state of the excavator arm."""
        is_stable, safety_factor = self.check_stability()
        kinematics = self.get_kinematics()
        return {
            "boom_angle_deg": np.rad2deg(self.boom.angle),
            "stick_angle_deg": np.rad2deg(self.stick.angle),
            "bucket_angle_deg": np.rad2deg(self.bucket.angle),
            "is_stable": is_stable,
            "safety_factor": f"{safety_factor:.2f}",
            "bucket_tip_position": (f"{kinematics['bucket_tip'][0]:.2f}", f"{kinematics['bucket_tip'][1]:.2f}")
        }