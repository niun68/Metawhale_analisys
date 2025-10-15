#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Shared utilities: logging, I/O, checksumming, retry logic.
All comments are in English as requested.
"""
import os, time, json
from web3 import Web3
from dotenv import load_dotenv

def load_env() -> dict:
    """Load environment variables from .env if present and return a copy of os.environ."""
    load_dotenv(override=False)
    return dict(os.environ)

def to_checksum(addr: str | None) -> str | None:
    """Safely convert an address to checksum form; return addr if invalid/None."""
    if not addr:
        return None
    try:
        return Web3.to_checksum_address(addr)
    except Exception:
        return addr

def ensure_dir(path: str) -> None:
    """Create directory if it does not exist."""
    os.makedirs(path, exist_ok=True)

def read_json(path: str):
    with open(path, "r", encoding="utf-8") as f:
        return json.load(f)

def write_json(obj, path: str) -> None:
    ensure_dir(os.path.dirname(path))
    with open(path, "w", encoding="utf-8") as f:
        json.dump(obj, f, indent=2)

def backoff_sleep(attempt: int, base: float = 1.0, cap: float = 30.0) -> None:
    """Exponential backoff sleep with jitter."""
    import random
    delay = min(cap, base * (2 ** attempt)) * (0.5 + random.random()/2)
    time.sleep(delay)
