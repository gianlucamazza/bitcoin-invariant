"""Identifiers: tagged hashes, outpoints and domain-separated resource ids (ADR-0003)."""

from __future__ import annotations

import hashlib
from dataclasses import dataclass


def tagged_hash(tag: str, data: bytes) -> bytes:
    """BIP-340-style tagged SHA-256: ``sha256(sha256(tag) || sha256(tag) || data)``."""
    t = hashlib.sha256(tag.encode("utf-8")).digest()
    return hashlib.sha256(t + t + data).digest()


@dataclass(frozen=True, order=True, slots=True)
class Outpoint:
    txid: bytes
    vout: int

    def __post_init__(self) -> None:
        if len(self.txid) != 32:
            raise ValueError("txid must be 32 bytes")
        if not 0 <= self.vout < 2**32:
            raise ValueError("vout out of range")

    def serialize(self) -> bytes:
        return self.txid + self.vout.to_bytes(4, "little")


@dataclass(frozen=True, order=True, slots=True)
class ResourceId:
    """A resource domain (resource class). Units of distinct domains never mix (I8)."""

    digest: bytes

    def __post_init__(self) -> None:
        if len(self.digest) != 32:
            raise ValueError("resource id must be 32 bytes")

    def short(self) -> str:
        return self.digest.hex()[:12]


def domain_id(genesis: Outpoint, tag: bytes) -> ResourceId:
    """Id of the domain created by spending ``genesis`` (single-use: at most one genesis)."""
    if len(tag) > 255:
        raise ValueError("tag too long")
    return ResourceId(
        tagged_hash("BitcoinInvariant/domain", genesis.serialize() + bytes([len(tag)]) + tag)
    )


def mint_id(domain: ResourceId) -> ResourceId:
    """Id of the minting-baton domain of ``domain``; units of it authorize issuance."""
    return ResourceId(tagged_hash("BitcoinInvariant/mint", domain.digest))
