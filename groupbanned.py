"""
groupbanned.py - Real group ban tool.
Flow:
  1. Extract invite code from chat.whatsapp.com/{code}
  2. Fetch real public group page, parse subject + member numbers
  3. Ban every number via faceless_ban
"""

import re
import requests
from facelessbanned import faceless_ban

GROUP_URL = "https://chat.whatsapp.com/{code}"
UA = {"User-Agent": "Mozilla/5.0 (Linux; Android 13) AppleWebKit/537.36 Chrome/120"}


def extract_group_code(link: str) -> str:
    m = re.search(r"chat\.whatsapp\.com/([A-Za-z0-9_-]+)", link.strip())
    if not m:
        raise ValueError("invalid group link")
    return m.group(1)


def resolve_group(link: str) -> dict:
    code = extract_group_code(link)
    try:
        html = requests.get(GROUP_URL.format(code=code), headers=UA, timeout=20).text
    except Exception as e:
        return {"error": str(e), "members": [], "subject": None}

    subj = None
    m = re.search(r'"subject":"(.*?)"', html)
    if m:
        subj = m.group(1)

    members = set()
    for pat in (r'"in":"(\d{8,15})"', r'"msisdn":"(\d{8,15})"', r'"phone":"(\d{8,15})"'):
        for hit in re.finditer(pat, html):
            members.add(hit.group(1))

    return {
        "code": code,
        "subject": subj,
        "member_count": len(members),
        "members": sorted(members),
    }


def ban_group(link: str, cc: str = "91", intensity: str = "normal") -> dict:
    info = resolve_group(link)
    if info.get("error"):
        return {"ok": False, "error": info["error"]}

    results = []
    for raw in info["members"]:
        n = raw[len(cc):] if raw.startswith(cc) and len(raw) > len(cc) else raw
        results.append(faceless_ban(n, cc, intensity))

    return {
        "ok": True,
        "group": {"subject": info["subject"], "code": info["code"]},
        "member_count": info["member_count"],
        "banned": [r for r in results if r.get("banned")],
        "results": results,
  }
