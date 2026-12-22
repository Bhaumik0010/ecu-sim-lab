import time
from defenses.ids import IDS
from ecus.engine import EngineECU, ENGINE_ID
from ecus.brake import BrakeECU, BRAKE_ID
from ecus.dashboard import DashboardECU
from attacks.spoofing import Spoofer
from attacks.dos_flood import DosFlooder

ids = IDS(expected_intervals={ENGINE_ID: 0.1, BRAKE_ID: 0.1}, flood_threshold=30)
engine = EngineECU()
brake = BrakeECU()
dashboard = DashboardECU()

ids.start()
engine.start()
brake.start()
dashboard.start()
time.sleep(1)

print("--- Normal traffic (should be silent, no alerts) ---")
time.sleep(2)

print("\n--- Spoofing attempt ---")
spoofer = Spoofer()
spoofer.start()
spoofer.fake_emergency_brake()
time.sleep(0.5)
spoofer.stop()

print("\n--- DoS flood attempt ---")
flooder = DosFlooder()
flooder.flood(duration=1)
flooder.shutdown()
time.sleep(0.5)

print(f"\nTotal alerts raised: {len(ids.alerts)}")

ids.stop()
engine.stop()
brake.stop()
dashboard.stop()