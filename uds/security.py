import hashlib
import struct

# Shared secret between tester and ECU. In a real system this would be
# stored in a hardware security module, never in plain source code.
SECRET = b"a_much_longer_random_secret_value_2026"


def compute_key(seed):
    """
    key = first 2 bytes of SHA-256(seed || secret)
    Hashing is one-way: knowing many (seed, key) pairs does NOT let an
    attacker recover SECRET, unlike the old XOR version.
    """
    seed_bytes = struct.pack(">H", seed)
    digest = hashlib.sha256(seed_bytes + SECRET).digest()
    return struct.unpack(">H", digest[:2])[0]