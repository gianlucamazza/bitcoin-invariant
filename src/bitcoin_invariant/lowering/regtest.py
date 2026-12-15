"""Isolated regtest harness for EXP-032 (no network: -listen=0 -connect=0 -dnsseed=0).

Synthetic keys only; a temporary datadir per run; the node is stopped at the end. The binary
location comes from ``BITCOIN_BIN`` (directory containing ``bitcoind`` and ``bitcoin-cli``).
"""

from __future__ import annotations

import json
import os
import shutil
import socket
import subprocess
import tempfile
import time
from decimal import Decimal
from pathlib import Path
from typing import Any

DEFAULT_BIN = Path.home() / ".local/opt/bitcoin-32.1/bin"


def bin_dir() -> Path | None:
    d = Path(os.environ.get("BITCOIN_BIN", str(DEFAULT_BIN)))
    return d if (d / "bitcoind").exists() and (d / "bitcoin-cli").exists() else None


def _free_port() -> int:
    with socket.socket() as s:
        s.bind(("127.0.0.1", 0))
        port: int = s.getsockname()[1]
        return port


def sats(btc: Decimal | str) -> int:
    v = Decimal(str(btc)) * 100_000_000
    if v != v.to_integral_value():
        raise ValueError("sub-satoshi amount")
    return int(v)


class Node:
    def __init__(self, bindir: Path) -> None:
        self.bindir = bindir
        self.datadir = Path(tempfile.mkdtemp(prefix="bi-regtest-"))
        self.rpcport = _free_port()
        self.args = [
            f"-datadir={self.datadir}",
            "-regtest",
            f"-rpcport={self.rpcport}",
        ]

    def __enter__(self) -> Node:
        subprocess.run(
            [
                str(self.bindir / "bitcoind"),
                *self.args,
                "-daemonwait",
                "-listen=0",
                "-connect=0",
                "-dnsseed=0",
                "-fixedseeds=0",
                "-txindex=1",
                "-fallbackfee=0.0001",
                f"-port={_free_port()}",
            ],
            check=True,
            capture_output=True,
        )
        self.cli("-rpcwait", "getblockchaininfo")
        return self

    def __exit__(self, *exc: object) -> None:
        pid = self.datadir / "regtest" / "bitcoind.pid"
        try:
            self.cli("stop")
            for _ in range(600):  # up to 60 s for a clean shutdown
                if not pid.exists():
                    break
                time.sleep(0.1)
        finally:
            shutil.rmtree(self.datadir, ignore_errors=True)

    def cli(self, *args: str) -> Any:
        r = subprocess.run(
            [str(self.bindir / "bitcoin-cli"), *self.args, *args],
            capture_output=True,
            text=True,
            timeout=120,
        )
        if r.returncode != 0:
            raise RuntimeError(f"bitcoin-cli {args[0]}: {r.stderr.strip()}")
        out = r.stdout.strip()
        try:
            return json.loads(out, parse_float=Decimal)
        except json.JSONDecodeError:
            return out
