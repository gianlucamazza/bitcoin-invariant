"""One-input taproot script-path spend: BIP 341 sighash (SIGHASH_DEFAULT) and serialization.

Amounts are integer satoshis. Synthetic regtest use only.
"""

from __future__ import annotations

import hashlib
from dataclasses import dataclass

from .secp import sign, tagged_hash
from .tapscript import compact_size, control_block, leaf_hash


def _sha(b: bytes) -> bytes:
    return hashlib.sha256(b).digest()


@dataclass(frozen=True)
class Spend:
    prev_txid: str  # big-endian hex as shown by RPC
    prev_vout: int
    prev_amount: int  # sat
    prev_spk: bytes
    sequence: int
    locktime: int
    out_amount: int  # sat
    out_spk: bytes
    version: int = 2

    def _outpoint(self) -> bytes:
        return bytes.fromhex(self.prev_txid)[::-1] + self.prev_vout.to_bytes(4, "little")

    def _outputs(self) -> bytes:
        return (
            self.out_amount.to_bytes(8, "little") + compact_size(len(self.out_spk)) + self.out_spk
        )

    def sighash(self, script: bytes) -> bytes:
        msg = b"\x00\x00"  # epoch, SIGHASH_DEFAULT
        msg += self.version.to_bytes(4, "little") + self.locktime.to_bytes(4, "little")
        msg += _sha(self._outpoint())
        msg += _sha(self.prev_amount.to_bytes(8, "little"))
        msg += _sha(compact_size(len(self.prev_spk)) + self.prev_spk)
        msg += _sha(self.sequence.to_bytes(4, "little"))
        msg += _sha(self._outputs())
        msg += b"\x02"  # spend_type: ext_flag 1 (script path), no annex
        msg += (0).to_bytes(4, "little")
        msg += leaf_hash(script) + b"\x00" + b"\xff\xff\xff\xff"
        return tagged_hash("TapSighash", msg)

    def serialize(self, witness: list[bytes]) -> bytes:
        tx = self.version.to_bytes(4, "little") + b"\x00\x01"
        tx += b"\x01" + self._outpoint() + b"\x00" + self.sequence.to_bytes(4, "little")
        tx += b"\x01" + self._outputs()
        tx += compact_size(len(witness)) + b"".join(compact_size(len(w)) + w for w in witness)
        return tx + self.locktime.to_bytes(4, "little")


def signed_script_spend(sp: Spend, seckey: int, internal: bytes, script: bytes) -> bytes:
    sig = sign(seckey, sp.sighash(script))
    return sp.serialize([sig, script, control_block(internal, script)])
