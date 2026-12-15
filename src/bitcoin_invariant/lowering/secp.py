"""Minimal secp256k1 + BIP 340 Schnorr signing, stdlib only, for **synthetic regtest keys only**.

Follows the BIP 340 reference algorithm (https://github.com/bitcoin/bips/blob/master/bip-0340.mediawiki).
Not constant-time, not hardened: never use with real keys or funds (AGENTS.md rule 5).
"""

from __future__ import annotations

import hashlib

P = 0xFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFEFFFFFC2F
N = 0xFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFEBAAEDCE6AF48A03BBFD25E8CD0364141
G = (
    0x79BE667EF9DCBBAC55A06295CE870B07029BFCDB2DCE28D959F2815B16F81798,
    0x483ADA7726A3C4655DA4FBFC0E1108A8FD17B448A68554199C47D08FFB10D4B8,
)
Point = tuple[int, int] | None


def tagged_hash(tag: str, msg: bytes) -> bytes:
    t = hashlib.sha256(tag.encode()).digest()
    return hashlib.sha256(t + t + msg).digest()


def add(p1: Point, p2: Point) -> Point:
    if p1 is None:
        return p2
    if p2 is None:
        return p1
    if p1[0] == p2[0] and p1[1] != p2[1]:
        return None
    if p1 == p2:
        lam = 3 * p1[0] * p1[0] * pow(2 * p1[1], P - 2, P) % P
    else:
        lam = (p2[1] - p1[1]) * pow(p2[0] - p1[0], P - 2, P) % P
    x3 = (lam * lam - p1[0] - p2[0]) % P
    return x3, (lam * (p1[0] - x3) - p1[1]) % P


def mul(p: Point, k: int) -> Point:
    r: Point = None
    for i in range(256):
        if (k >> i) & 1:
            r = add(r, p)
        p = add(p, p)
    return r


def lift_x(x: int) -> tuple[int, int]:
    if x >= P:
        raise ValueError("x out of range")
    y_sq = (pow(x, 3, P) + 7) % P
    y = pow(y_sq, (P + 1) // 4, P)
    if pow(y, 2, P) != y_sq:
        raise ValueError("not on curve")
    return x, y if y % 2 == 0 else P - y


def xonly(seckey: int) -> bytes:
    pt = mul(G, seckey)
    assert pt is not None
    return pt[0].to_bytes(32, "big")


def sign(seckey: int, msg: bytes, aux: bytes = bytes(32)) -> bytes:
    if not 1 <= seckey < N:
        raise ValueError("bad secret key")
    pt = mul(G, seckey)
    assert pt is not None
    d = seckey if pt[1] % 2 == 0 else N - seckey
    t = (d ^ int.from_bytes(tagged_hash("BIP0340/aux", aux), "big")).to_bytes(32, "big")
    px = pt[0].to_bytes(32, "big")
    k0 = int.from_bytes(tagged_hash("BIP0340/nonce", t + px + msg), "big") % N
    if k0 == 0:
        raise ValueError("zero nonce")
    r = mul(G, k0)
    assert r is not None
    k = k0 if r[1] % 2 == 0 else N - k0
    rx = r[0].to_bytes(32, "big")
    e = int.from_bytes(tagged_hash("BIP0340/challenge", rx + px + msg), "big") % N
    return rx + ((k + e * d) % N).to_bytes(32, "big")


def verify(pubkey: bytes, msg: bytes, sig: bytes) -> bool:
    try:
        pt = lift_x(int.from_bytes(pubkey, "big"))
    except ValueError:
        return False
    r = int.from_bytes(sig[:32], "big")
    s = int.from_bytes(sig[32:], "big")
    if r >= P or s >= N:
        return False
    e = int.from_bytes(tagged_hash("BIP0340/challenge", sig[:32] + pubkey + msg), "big") % N
    rr = add(mul(G, s), mul(pt, N - e))
    return rr is not None and rr[1] % 2 == 0 and rr[0] == r
