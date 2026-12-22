import time
import threading
import can


class IDS:
    """
    Watches the bus and flags suspicious activity:
    - too many frames per second for one ID (flooding)
    - a frame arriving much sooner than its expected cycle time (injection)
    """

    def __init__(self, channel="vcan0", expected_intervals=None, flood_threshold=50):
        self.bus = can.Bus(interface="virtual", channel=channel)
        # e.g. {0x100: 0.1} means "ID 0x100 should arrive about every 0.1s"
        self.expected_intervals = expected_intervals or {}
        self.flood_threshold = flood_threshold  # frames/second considered a flood
        self.last_seen = {}
        self.counts_this_second = {}
        self.second_start = time.time()
        self.alerts = []
        self._running = False

    def _check_timing(self, arb_id, now):
        expected = self.expected_intervals.get(arb_id)
        last = self.last_seen.get(arb_id)
        self.last_seen[arb_id] = now
        if expected is None or last is None:
            return
        gap = now - last
        # If a frame shows up much faster than its normal cycle, flag it
        if gap < expected * 0.3:
            self._alert(f"ID 0x{arb_id:03X}: unexpected fast repeat (gap={gap:.3f}s, expected~{expected:.3f}s)")

    def _check_flood(self, arb_id, now):
        if now - self.second_start >= 1.0:
            self.counts_this_second = {}
            self.second_start = now
        self.counts_this_second[arb_id] = self.counts_this_second.get(arb_id, 0) + 1
        if self.counts_this_second[arb_id] > self.flood_threshold:
            self._alert(f"ID 0x{arb_id:03X}: flood detected ({self.counts_this_second[arb_id]} frames/sec)")

    def _alert(self, message):
        entry = f"[IDS ALERT] {message}"
        self.alerts.append(entry)
        print(entry)

    def _loop(self):
        while self._running:
            msg = self.bus.recv(timeout=0.1)
            if msg is None:
                continue
            now = time.time()
            self._check_timing(msg.arbitration_id, now)
            self._check_flood(msg.arbitration_id, now)

    def start(self):
        self._running = True
        self.thread = threading.Thread(target=self._loop, daemon=True)
        self.thread.start()

    def stop(self):
        self._running = False
        self.thread.join(timeout=1)
        self.bus.shutdown()