"""
Darksite.py - /api/darksite route group.
"""

from flask import Blueprint, request, jsonify
from facelessbanned import ban_via_darksite

darksite_bp = Blueprint("darksite", __name__)


@darksite_bp.route("/api/darksite/ban", methods=["POST"])
def darksite_ban():
    d = request.get_json(silent=True) or {}
    num = str(d.get("number", "")).strip().replace("+", "").replace(" ", "")
    if not num:
        return jsonify({"ok": False, "error": "target number required"}), 400
    return jsonify({"ok": True, "result": ban_via_darksite(num, str(d.get("cc", "91")))})
