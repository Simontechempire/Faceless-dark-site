"""
accountbanned.py - account-level verdict.
Uses real existence probe before/after a short abuse burst.
"""

from Ban import BanEngine


def account_ban(number: str, cc: str = "91") -> dict:
    eng = BanEngine()
    before = eng.check_exists(number, cc)
    burst = eng.request_ban(number, cc, rounds=7)
    after = eng.check_exists(number, cc)
    return {
        "number": number,
        "cc": cc,
        "exists_before": before,
        "exists_after": after,
        "banned": bool(before) and not bool(after),
        "burst": burst,
    }
