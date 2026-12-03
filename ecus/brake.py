import random
import struct
from ecus.base_ecu import BaseECU

BRAKE_ID = 0x0A0  # lower ID = higher priority than Engine (0x100)


class BrakeECU(BaseECU):
    """Sends brake pressure (0-100%) and an ABS flag every 100 ms."""

    def __init__(self, channel="vcan0"):
        super().__init__("Brake", channel)
        self.pressure = 0
        self.braking_ticks = 0

    def on_tick(self):
        if self.braking_ticks > 0:
            self.braking_ticks -= 1
            self.pressure = min(100, self.pressure + random.randint(10, 30))
        else:
            self.pressure = max(0, self.pressure - 20)
            if random.random() < 0.05:
                self.braking_ticks = random.randint(5, 15)

        abs_active = 1 if self.pressure > 80 else 0
        self.send(BRAKE_ID, struct.pack(">BB", self.pressure, abs_active))