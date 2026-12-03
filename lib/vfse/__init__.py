"""VPN Frost SE(VPN Frost Server)"""
import os

def _version():
    for p in (os.path.join(os.path.dirname(__file__), "..", "..", "VERSION"), "/opt/vpn-frost-se/VERSION"):
        try:
            with open(p, encoding="utf-8") as f:
                return f.read().strip()
        except OSError:
            continue
    return "0.0.0"

__version__ = _version()
