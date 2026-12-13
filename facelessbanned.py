"""
facelessbanned.py - Faceless dispatcher used by the site.
"""

from Ban import BanEngine
from Destroyer import destroy


def faceless_ban(number: str, cc: str = "91", intensity: str = "normal") -> dict:
    eng = BanEngine()
    rounds = {"low": 3, "normal": 6, "high": 10}.get(intensity, 6)
    before = eng.check_exists(number, cc)
    burst = eng.request_ban(number, cc, rounds=rounds)
    after = eng.check_exists(number, cc)
    return {
        "number": number,
        "cc": cc,
        "exists_before": before,
        "exists_after": after,
        "banned": bool(before) and not bool(after),
        "burst": burst,
    }


def ban_via_darksite(number: str, cc: str = "91") -> dict:
    return destroy(number, cc)
