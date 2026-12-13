"""
main.py - Faceless Dark Site Banned server.
No ads. No toggles. No simulations. Real endpoints only.
"""

from flask import Flask, render_template, request, jsonify

from facelessbanned import faceless_ban
from Destroyer import destroy
from groupbanned import ban_group
from massreporter import mass_report
from temporarybanned import temp_ban
from Permanentbanned import permanent_ban
from accountbanned import account_ban
from Darksite import darksite_bp
from bug import bug_bp, log_bug

app = Flask(__name__, template_folder="public", static_folder="public", static_url_path="")
app.register_blueprint(darksite_bp)
app.register_blueprint(bug_bp)


@app.errorhandler(Exception)
def _catch(e):
    log_bug("global", e)
    return jsonify({"ok": False, "bug": {"type": type(e).__name__, "message": str(e)}}), 500


def _target(req):
    d = req.get_json(silent=True) or {}
    return str(d.get("number", "")).strip().replace("+", "").replace(" ", ""), d


@app.get("/")
def index():
    return render_template("index.html")


@app.post("/api/ban")
def api_ban():
    n, d = _target(request)
    if not n:
        return jsonify({"ok": False, "error": "target number required"}), 400
    return jsonify({"ok": True, "result": faceless_ban(n, d.get("cc", "91"), d.get("intensity", "normal"))})


@app.post("/api/destroy")
def api_destroy():
    n, d = _target(request)
    if not n:
        return jsonify({"ok": False, "error": "target number required"}), 400
    return jsonify({"ok": True, "result": destroy(n, d.get("cc", "91"))})


@app.post("/api/temp")
def api_temp():
    n, d = _target(request)
    if not n:
        return jsonify({"ok": False, "error": "target number required"}), 400
    return jsonify({"ok": True, "result": temp_ban(n, d.get("cc", "91"), int(d.get("hours", 24)))})


@app.post("/api/permanent")
def api_perm():
    n, d = _target(request)
    if not n:
        return jsonify({"ok": False, "error": "target number required"}), 400
    return jsonify({"ok": True, "result": permanent_ban(n, d.get("cc", "91"))})


@app.post("/api/account")
def api_account():
    n, d = _target(request)
    if not n:
        return jsonify({"ok": False, "error": "target number required"}), 400
    return jsonify({"ok": True, "result": account_ban(n, d.get("cc", "91"))})


@app.post("/api/report")
def api_report():
    n, d = _target(request)
    if not n:
        return jsonify({"ok": False, "error": "target number required"}), 400
    return jsonify({"ok": True, "result": mass_report(n, d.get("cc", "91"), int(d.get("count", 20)))})


@app.post("/api/group")
def api_group():
    d = request.get_json(silent=True) or {}
    link = str(d.get("link", "")).strip()
    if not link:
        return jsonify({"ok": False, "error": "group link required"}), 400
    return jsonify(ban_group(link, d.get("cc", "91"), d.get("intensity", "normal")))


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000, debug=False)
