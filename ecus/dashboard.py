import struct
from ecus.base_ecu import BaseECU
from ecus.engine import ENGINE_ID
from ecus.brake import BRAKE_ID


class DashboardECU(BaseECU):
    def __init__(self, channel="vcan0"):
        super().__init__("Dashboard", channel)
        self.state = {"rpm": 0, "speed": 0, "brake_pressure": 0, "abs_active": False}
        self.frame_count = 0

    def on_message(self, msg):
        self.frame_count += 1
        if msg.arbitration_id == ENGINE_ID and len(msg.data) == 3:
            rpm, speed = struct.unpack(">HB", bytes(msg.data))
            self.state["rpm"] = rpm
            self.state["speed"] = speed
        elif msg.arbitration_id == BRAKE_ID and len(msg.data) == 2:
            pressure, abs_flag = struct.unpack(">BB", bytes(msg.data))
            self.state["brake_pressure"] = pressure
            self.state["abs_active"] = bool(abs_flag)

    def status_line(self):
        s = self.state
        abs_text = "ABS ON" if s["abs_active"] else "ABS off"
        return (f"RPM={s['rpm']:<5} Speed={s['speed']:<4}km/h "
                f"Brake={s['brake_pressure']:<4}% {abs_text}  "
                f"(frames seen: {self.frame_count})")