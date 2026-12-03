import random
import struct
from ecus.base_ecu import BaseECU

ENGINE_ID = 0x100


class EngineECU(BaseECU):
    def __init__(self, channel="vcan0"):
        super().__init__("Engine", channel)
        self.rpm = 800

    def on_tick(self):
        self.rpm = max(800, min(6000, self.rpm + random.randint(-100, 150)))
        speed = min(255, self.rpm // 40)
        data = struct.pack(">HB", self.rpm, speed)
        self.send(ENGINE_ID, data)