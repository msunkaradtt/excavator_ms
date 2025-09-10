#
# This file defines the physical properties of the excavator's main components.
# The default values for mass and length are chosen to represent a 'Light/Medium'
# [cite_start]class excavator, which typically weighs between 10-30 tons[cite: 25].
#
# The main parts of the lever mechanism are the boom, the arm (stick), and the
# [cite_start]shovel (bucket)[cite: 3]. The geometry of this mechanism is determined by the
# length of the boom (lg), the length of the arm (ld), and the radius of the
# [cite_start]shovel (Ro)[cite: 260].
#
# The Bucket class parameters, such as mass and width, are derived from the
# [cite_start]'General purpose buckets' table in the document[cite: 180]. For a 900mm wide
# [cite_start]bucket, the corresponding mass is 324 kg[cite: 180]. The bucket radius (Ro)
# [cite_start]is also specified in this table[cite: 180].
#

import numpy as np

class Boom:
    """Represents the boom of the excavator."""
    def __init__(self, mass=1800, length=5.0, inertia=1500):
        self.mass = mass
        self.length = length
        self.center_of_mass = 0.4 * length
        self.inertia = inertia
        self.angle = np.deg2rad(45)
        self.angular_velocity = 0.0
        self.angular_acceleration = 0.0
        # --- NEW: Physical Angle Limits ---
        # A boom can typically go from 45 degrees below horizontal to 80 above.
        self.min_angle = np.deg2rad(-45)
        self.max_angle = np.deg2rad(80)

class Stick:
    """Represents the stick (or arm) of the excavator."""
    def __init__(self, mass=900, length=3.0, inertia=500):
        self.mass = mass
        self.length = length
        self.center_of_mass = 0.5 * length
        self.inertia = inertia
        self.angle = np.deg2rad(90)
        self.angular_velocity = 0.0
        self.angular_acceleration = 0.0
        # --- NEW: Physical Angle Limits ---
        # The stick's angle is relative to the boom.
        self.min_angle = np.deg2rad(0)
        self.max_angle = np.deg2rad(170)

class Bucket:
    """Represents the bucket of the excavator."""
    def __init__(self, mass=324, width=0.9, radius=1.22):
        self.mass = mass
        self.width = width
        self.radius = radius
        self.inertia = 180
        self.angle = np.deg2rad(30)
        self.angular_velocity = 0.0
        self.angular_acceleration = 0.0
        self.soil_mass = 0
        # --- NEW: Physical Angle Limits ---
        # The bucket's angle is relative to the stick.
        self.min_angle = np.deg2rad(-45) # Dumped position
        self.max_angle = np.deg2rad(120) # Curled position