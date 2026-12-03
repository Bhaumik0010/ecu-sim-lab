import struct
import can
from uds.server import UDS_REQUEST_ID, UDS_RESPONSE_ID, SID_SECURITY


class Sniffer:
    """Passively listens to the bus and captures Security Access seed/key pairs."""

    def __init__(self, channel="vcan0"):
        self.bus = can.Bus(interface="virtual", channel=channel)

    def capture_seed_key(self, timeout=10):
        """
        Watches the bus for a 'request seed' (0x27 0x01) followed by
        a 'send key' (0x27 0x02 ...). Returns (seed, key) or None.
        """
        last_seed = None
        import time
        end = time.time() + timeout

        while time.time() < end:
            msg = self.bus.recv(timeout=0.5)
            if msg is None:
                continue
            data = bytes(msg.data)
            length = data[0]
            payload = data[1:1 + length]

            if msg.arbitration_id == UDS_RESPONSE_ID and len(payload) >= 4:
                if payload[0] == 0x67 and payload[1] == 0x01:
                    last_seed = struct.unpack(">H", payload[2:4])[0]
                    print(f"[sniffer] saw a SEED on the bus: {last_seed:#06x}")

            if msg.arbitration_id == UDS_REQUEST_ID and len(payload) >= 4:
                if payload[0] == SID_SECURITY and payload[1] == 0x02 and last_seed is not None:
                    key = struct.unpack(">H", payload[2:4])[0]
                    print(f"[sniffer] saw the matching KEY: {key:#06x}")
                    return last_seed, key

        return None

    def shutdown(self):
        self.bus.shutdown()