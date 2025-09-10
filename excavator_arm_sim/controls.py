#
# This module simulates the operator's control inputs. In a real excavator, the
# [cite_start]operator uses joysticks to control the machine's movements[cite: 241].
#
# While an operator can theoretically achieve three or more simultaneous movements,
# [cite_start]it is practically reduced to two to avoid fatigue[cite: 232, 234]. This control
# system simplifies this by executing one primary command at a time.
#
# The `max_pressure` variable is set to 3e7 Pascals (300 bar), which falls within the
# [cite_start]typical working oil pressure range of 250-350 bar specified in the document[cite: 224].
#

class ControlSystem:
    """Simulates joystick controls for the excavator."""
    def __init__(self, simulation):
        self.sim = simulation
        # Max pressure based on document (250-350 bar)
        # 300 bar = 30,000,000 Pascals
        self.max_pressure = 3e7

    def execute_command(self, command):
        """
        Sets cylinder pressures based on a command.
        Commands: 'boom_up', 'boom_down', 'stick_in', 'stick_out',
                  'bucket_curl', 'bucket_dump', 'idle'
        """
        pressures = {
            'boom': 0,
            'stick': 0,
            'bucket': 0
        }
        if command == 'boom_up':
            pressures['boom'] = self.max_pressure
        elif command == 'boom_down':
            pressures['boom'] = -self.max_pressure / 2 # Gravity assisted
        elif command == 'stick_in':
            pressures['stick'] = self.max_pressure
        elif command == 'stick_out':
            pressures['stick'] = -self.max_pressure
        elif command == 'bucket_curl':
            pressures['bucket'] = self.max_pressure
        elif command == 'bucket_dump':
            pressures['bucket'] = -self.max_pressure
        
        self.sim.set_pressures(
            boom_pressure=pressures['boom'],
            stick_pressure=pressures['stick'],
            bucket_pressure=pressures['bucket']
        )