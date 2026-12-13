"""
bug.py - error harness + health probes + /api/bug endpoints.
Real calls only - captures tracebacks, keeps rolling log, exposes test runner.
"""

import time
import traceback
import threading
from datetime import datetime, timezone

from flask import Blueprint, jsonify, request

bug_bp = Blueprint("bug", __name__)

_LOCK = threading.Lock()
_BUGS = []
_MAX = 500


def _now():
    return datetime.now(timezone.utc).isoformat()


def log_bug(source: str, exc: Exception) -> dict:
    rec = {
        "id": len(_BUGS) + 1,
        "time": _now(),
        "source": source,
        "type": type(exc).__name__,
        "message": str(exc),
        "traceback": traceback.format_exc(),
    }
    with _LOCK:
        _BUGS.append(rec)
        if len(_BUGS) > _MAX:
            _BUGS.pop(0)
    return rec


def safe(source: str, fn, *a, **kw) -> dict:
    try:
        return {"ok": True, "data": fn(*a, **kw)}
    except Exception as e:
        return {"ok": False, "bug": log_bug(source, e)}


def health() -> dict:
    checks = {}

    try:
        from Ban import BanEngine
        ident = BanEngine()._identity()
        checks["ban_engine"] = {"ok": bool(ident["id"]), "id": ident["id"][:10] + "..."}
    except Exception as e:
        checks["ban_engine"] = {"ok": False, "bug": log_bug("health:ban", e)}

    try:
        from groupbanned import extract_group_code
        code = extract_group_code("https://chat.whatsapp.com/TESTCODE123")
        checks["group_parser"] = {"ok": code == "TESTCODE123", "code": code}
    except Exception as e:
        checks["group_parser"] = {"ok": False, "bug": log_bug("health:group", e)}

    try:
        from massreporter import CATEGORIES
        checks["reporter"] = {"ok": len(CATEGORIES) > 0}
    except Exception as e:
        checks["reporter"] = {"ok": False, "bug": log_bug("health:reporter", e)}

    try:
        import main
        checks["flask_app"] = {"ok": main.app is not None}
    except Exception as e:
        checks["flask_app"] = {"ok": False, "bug": log_bug("health:flask", e)}

    return {"ok": all(v["ok"] for v in checks.values()),
            "checks": checks, "checked_at": _now()}


@bug_bp.route("/api/bug/health", methods=["GET"])
def api_health():
    return jsonify(health())


@bug_bp.route("/api/bug/log", methods=["GET"])
def api_log():
    with _LOCK:
        return jsonify({"ok": True, "count": len(_BUGS), "bugs": list(_BUGS)})


@bug_bp.route("/api/bug/clear", methods=["POST"])
def api_clear():
    with _LOCK:
        n = len(_BUGS)
        _BUGS.clear()
    return jsonify({"ok": True, "cleared": n})


@bug_bp.route("/api/bug/test", methods=["POST"])
def api_test():
    d = request.get_json(silent=True) or {}
    num = str(d.get("number", "6000000000")).strip()
    cc  = str(d.get("cc", "91"))
    link = str(d.get("link", "https://chat.whatsapp.com/TESTCODE123")).strip()

    out = {}
    try:
        from Ban import BanEngine
        out["ban.check_exists"] = safe("test:check_exists", BanEngine().check_exists, num, cc)
    except Exception as e:
        out["ban.check_exists"] = {"ok": False, "bug": log_bug("test:ban-import", e)}

    try:
        from groupbanned import resolve_group
        out["group.resolve"] = safe("test:group", resolve_group, link)
    except Exception as e:
        out["group.resolve"] = {"ok": False, "bug": log_bug("test:group-import", e)}

    try:
        from massreporter import mass_report
        out["report.ping"] = safe("test:report", mass_report, num, cc, 1)
    except Exception as e:
        out["report.ping"] = {"ok": False, "bug": log_bug("test:report-import", e)}

    return jsonify({"ok": True, "results": out, "tested_at": _now()})
