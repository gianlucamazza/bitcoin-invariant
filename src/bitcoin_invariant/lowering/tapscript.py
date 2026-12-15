"""Lower deployed-opcode leaves (``sig``, ``older``, ``after``) to tapscript and taproot outputs.

Correspondence (research/expressibility/protocol-synthesis.md §6):

- ``sig(k)``   -> ``<k> OP_CHECKSIG`` (last) / ``<k> OP_CHECKSIGVERIFY`` (not last)
- ``older(n)`` -> ``<n> OP_CHECKSEQUENCEVERIFY`` (BIP 112; age = inclusion height - coin height)
- ``after(n)`` -> ``<n-1> OP_CHECKLOCKTIMEVERIFY`` — the model's ``after(n)`` is the *earliest
  inclusion height* ``n`` (Lean ``minHeight = nLockTime + 1``, IsFinalTx is ``nLockTime < height``).

Leaf layout follows Miniscript ``and_v(v:pk(K), and_v(v:after(m'), older(n)))`` so that addresses
can be compared with Bitcoin Core descriptors. Covenant atoms (CTV, CCV, TXHASH, ...) are **not**
lowered: they have no deployed implementation.
"""

from __future__ import annotations

from dataclasses import dataclass

from .secp import G, add, lift_x, mul, tagged_hash

OP_CHECKSIG, OP_CHECKSIGVERIFY = 0xAC, 0xAD
OP_CLTV, OP_CSV, OP_VERIFY = 0xB1, 0xB2, 0x69
LEAF_VERSION = 0xC0


def push_num(n: int) -> bytes:
    """Minimal CScriptNum push (BIP 62 minimal encoding)."""
    if n == 0:
        return b"\x00"
    if 1 <= n <= 16:
        return bytes([0x50 + n])
    if n < 0:
        raise ValueError("negative lock values are not used")
    raw = n.to_bytes((n.bit_length() + 7) // 8, "little")
    if raw[-1] & 0x80:
        raw += b"\x00"
    return bytes([len(raw)]) + raw


def compact_size(n: int) -> bytes:
    if n < 0xFD:
        return bytes([n])
    if n <= 0xFFFF:
        return b"\xfd" + n.to_bytes(2, "little")
    return b"\xfe" + n.to_bytes(4, "little")


@dataclass(frozen=True)
class Leaf:
    key: bytes  # x-only public key (32 bytes)
    after: int | None = None  # model atom after(n): earliest inclusion height n (n >= 2)
    older: int | None = None  # model atom older(n) (n >= 1)

    def script(self) -> bytes:
        timers: list[bytes] = []
        if self.after is not None:
            if self.after < 2:
                raise ValueError("after(n) needs n >= 2 (CLTV operand n-1 >= 1 for Miniscript)")
            timers.append(push_num(self.after - 1) + bytes([OP_CLTV]))
        if self.older is not None:
            timers.append(push_num(self.older) + bytes([OP_CSV]))
        if not timers:
            return b"\x20" + self.key + bytes([OP_CHECKSIG])
        s = b"\x20" + self.key + bytes([OP_CHECKSIGVERIFY])
        for i, t in enumerate(timers):
            s += t + (bytes([OP_VERIFY]) if i < len(timers) - 1 else b"")
        return s

    def miniscript(self, keyhex: str) -> str:
        parts = []
        if self.after is not None:
            parts.append(f"after({self.after - 1})")
        if self.older is not None:
            parts.append(f"older({self.older})")
        if not parts:
            return f"pk({keyhex})"
        inner = parts[-1]
        for p in reversed(parts[:-1]):
            inner = f"and_v(v:{p},{inner})"
        return f"and_v(v:pk({keyhex}),{inner})"


def leaf_hash(script: bytes) -> bytes:
    return tagged_hash("TapLeaf", bytes([LEAF_VERSION]) + compact_size(len(script)) + script)


def taproot_output(internal: bytes, script: bytes) -> tuple[bytes, int]:
    """Output key (x-only) and its y-parity for a single-leaf script tree."""
    t = int.from_bytes(tagged_hash("TapTweak", internal + leaf_hash(script)), "big")
    q = add(lift_x(int.from_bytes(internal, "big")), mul(G, t))
    assert q is not None
    return q[0].to_bytes(32, "big"), q[1] & 1


def control_block(internal: bytes, script: bytes) -> bytes:
    _, parity = taproot_output(internal, script)
    return bytes([LEAF_VERSION | parity]) + internal


# --- bech32m (BIP 350) -------------------------------------------------------------------------
_CHARSET = "qpzry9x8gf2tvdw0s3jn54khce6mua7l"


def _polymod(values: list[int]) -> int:
    gen = [0x3B6A57B2, 0x26508E6D, 0x1EA119FA, 0x3D4233DD, 0x2A1462B3]
    chk = 1
    for v in values:
        b = chk >> 25
        chk = (chk & 0x1FFFFFF) << 5 ^ v
        for i in range(5):
            chk ^= gen[i] if (b >> i) & 1 else 0
    return chk


def _convertbits(data: bytes, frombits: int, tobits: int) -> list[int]:
    acc = bits = 0
    ret: list[int] = []
    maxv = (1 << tobits) - 1
    for value in data:
        acc = (acc << frombits) | value
        bits += frombits
        while bits >= tobits:
            bits -= tobits
            ret.append((acc >> bits) & maxv)
    if bits:
        ret.append((acc << (tobits - bits)) & maxv)
    return ret


def p2tr_address(output_key: bytes, hrp: str = "bcrt") -> str:
    data = [1, *_convertbits(output_key, 8, 5)]
    hrp_exp = [ord(x) >> 5 for x in hrp] + [0] + [ord(x) & 31 for x in hrp]
    pm = _polymod([*hrp_exp, *data, 0, 0, 0, 0, 0, 0]) ^ 0x2BC830A3
    checksum = [(pm >> 5 * (5 - i)) & 31 for i in range(6)]
    return hrp + "1" + "".join(_CHARSET[d] for d in data + checksum)


def p2tr_spk(output_key: bytes) -> bytes:
    return b"\x51\x20" + output_key
