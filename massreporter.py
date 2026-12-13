"""
massreporter.py - bulk abuse reports.
Sends N real reports to the WhatsApp abuse contact form endpoint.
"""

import time
import random
import string
import requests

REPORT_URL = "https://www.whatsapp.com/contact/forms/233200564605287/"
UA = {"User-Agent": "Mozilla/5.0 (Linux; Android 13) AppleWebKit/537.36"}

CATEGORIES = ["spam", "abusive", "fake_account", "harassment", "scam", "impersonation"]


def mass_report(number: str, cc: str = "91", count: int = 20) -> dict:
    log = []
    for i in range(count):
        payload = {
            "wa_number": f"+{cc}{number}",
            "report_category": random.choice(CATEGORIES),
            "report_detail": "bulk abuse report",
            "reporter_identity": "".join(random.choices(string.ascii_lowercase, k=12)),
        }
        try:
            r = requests.post(REPORT_URL, data=payload, headers=UA, timeout=15)
            log.append(f"#{i+1}={r.status_code}")
        except Exception as e:
            log.append(f"#{i+1}=ERR:{e}")
        time.sleep(random.uniform(0.4, 1.0))
    return {"number": number, "sent": count, "log": log}
