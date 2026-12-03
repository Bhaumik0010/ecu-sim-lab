import random
import time
import can


class Fuzzer:
    """Sends random, malformed CAN frames to probe for crashes or unexpected behavior."""

    def __init__(self, channel="vcan0"):
        self.bus = can.Bus(interface="virtual", channel=channel)

    def fuzz(self, duration=3, target_ids=None):
        """
        Sends random frames. If target_ids is given, only fuzzes those IDs
        (more realistic: an attacker often focuses on known IDs, like the UDS one).
        Otherwise, fuzzes completely random IDs too.
        """
        print(f"[fuzzer] sending random/malformed frames for {duration}s...")
        sent = 0
        end = time.time() + duration

        while time.time() < end:
            arb_id = random.choice(target_ids) if target_ids else random.randint(0, 0x7FF)
            # Random length, including invalid/edge-case lengths (even 0 or weird values)
            length = random.choice([0, 1, 2, 3, 5, 8])
            data = bytes(random.randint(0, 255) for _ in range(length))

            msg = can.Message(arbitration_id=arb_id, data=data, is_extended_id=False)
            try:
                self.bus.send(msg)
                sent += 1
            except Exception as e:
                print(f"[fuzzer] send failed (not necessarily a bug): {e}")

        print(f"[fuzzer] sent {sent} fuzzed frames")

    def shutdown(self):
        self.bus.shutdown()


def run_fuzzing_demo():
    from ecus.dashboard import DashboardECU
    from ecus.engine import EngineECU
    from ecus.brake import BrakeECU
    from uds.server import UDSServer, UDS_REQUEST_ID

    engine = EngineECU()
    brake = BrakeECU()
    dashboard = DashboardECU()
    server = UDSServer()

    for ecu in (engine, brake, dashboard, server):
        ecu.start()

    time.sleep(0.5)
    print("All ECUs running normally before fuzzing.\n")

    fuzzer = Fuzzer()

    print("Round 1: fuzzing completely random IDs and data")
    fuzzer.fuzz(duration=2)

    print("\nRound 2: fuzzing ONLY the UDS request ID, with garbage data")
    fuzzer.fuzz(duration=2, target_ids=[UDS_REQUEST_ID])

    fuzzer.shutdown()
    time.sleep(0.5)

    print(f"\nDashboard STILL alive and showing state: {dashboard.status_line()}")
    print("(if this line prints with no crash, our ECUs survived the fuzzing)")

    for ecu in (engine, brake, dashboard, server):
        ecu.stop()