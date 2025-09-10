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
        self.mass = mass  # kg
        self.length = length  # meters
        # Assuming center of mass is at 40% of the length from the pivot
        self.center_of_mass = 0.4 * length
        self.inertia = inertia  # kg*m^2 (moment of inertia)
        self.angle = np.deg2rad(45)  # Start with boom raised
        self.angular_velocity = 0.0
        self.angular_acceleration = 0.0

class Stick:
    """Represents the stick (or arm) of the excavator."""
    def __init__(self, mass=900, length=3.0, inertia=500):
        self.mass = mass  # kg
        self.length = length  # meters, also known as 'arm'
        self.center_of_mass = 0.5 * length
        self.inertia = inertia # kg*m^2
        self.angle = np.deg2rad(90)  # Relative to the boom
        self.angular_velocity = 0.0
        self.angular_acceleration = 0.0

class Bucket:
    """Represents the bucket of the excavator."""
    def __init__(self, mass=324, width=0.9, radius=1.22):
        self.mass = mass  # kg, for a 900mm wide bucket
        self.width = width # meters
        self.radius = radius # meters, Ro
        # Approximate inertia for a filled bucket
        self.inertia = 180  # kg*m^2
        self.angle = np.deg2rad(30)  # Relative to the stick
        self.angular_velocity = 0.0
        self.angular_acceleration = 0.0
        self.soil_mass = 0 # Mass of the soil in the bucket