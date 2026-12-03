import threading
import time
import struct
from uds.server import UDSServer
from uds.tester import UDSTester
from attacks.seed_key_attack import run_attack


def legitimate_mechanic():
    """Simulates a real tool unlocking the ECU normally, a few seconds in."""
    time.sleep(2)
    tester = UDSTester()
    tester.request([0x10, 0x03])
    r = tester.request([0x27, 0x01])
    seed = struct.unpack(">H", r[2:4])[0]
    from uds.security import compute_key
    key = compute_key(seed)
    tester.request([0x27, 0x02] + list(struct.pack(">H", key)))
    tester.shutdown()


server = UDSServer()
server.start()

mechanic_thread = threading.Thread(target=legitimate_mechanic)
mechanic_thread.start()

run_attack()

mechanic_thread.join()
server.stop()
from attacks.spoofing import run_spoofing_demo

print("\n--- Attack 2: Spoofing ---")
run_spoofing_demo()
from attacks.replay import run_replay_demo

print("\n--- Attack 3: Replay ---")
run_replay_demo()
from attacks.dos_flood import run_dos_demo

print("\n--- Attack 4: DoS Flood ---")
run_dos_demo()
from attacks.fuzzing import run_fuzzing_demo

print("\n--- Attack 5: Fuzzing ---")
run_fuzzing_demo()