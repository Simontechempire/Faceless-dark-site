"""
temporarybanned.py - time-bounded ban: one controlled burst + destroy pass.
"""

import time
from Ban import BanEngine
from Destroyer import destroy


def temp_ban(number: str, cc: str = "91", hours: int = 24) -> dict:
    t0 = time.time()
    eng = BanEngine()
    before = eng.check_exists(number, cc)
    burst = eng.request_ban(number, cc, rounds=5)
    destroy_res = destroy(number, cc)
    after = eng.check_exists(number, cc)
    return {
        "mode": "temporary",
        "hours_locked": hours,
        "number": number,
        "cc": cc,
        "exists_before": before,
        "exists_after": after,
        "banned": bool(before) and not bool(after),
        "burst": burst,
        "destroy": destroy_res,
        "elapsed_s": round(time.time() - t0, 2),
    }
