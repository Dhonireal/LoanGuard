"""Flask routes and validation; scoring is delegated to scorer.py."""
import json
import logging
import time
from pathlib import Path
from urllib.parse import urlsplit

from flask import Flask, g, jsonify, render_template, request
from werkzeug.exceptions import BadRequest, HTTPException

from config import Config, read_port
from data import CHARGE_POINTS, DISCLAIMER, PERMISSION_POINTS, SAFETY_GUIDE
from scorer import analyze

REQUIRED_TEXT = {"app_name": 160, "developer_name": 160, "promise_text": 2000}
OPTIONAL_TEXT = {"playstore_link": 1024, "description_text": 3000, "loan_amount_time": 160}
ALLOWED = set(REQUIRED_TEXT) | set(OPTIONAL_TEXT) | {
    "permissions", "charges_clear", "recovery_pressure"
}


class InputError(ValueError):
    def __init__(self, message, field=None):
        super().__init__(message)
        self.field = field


def validate_input(payload):
    """Reject malformed types and enums; only public app data is expected."""
    if not isinstance(payload, dict):
        raise InputError("JSON object bhejein.")
    if set(payload) - ALLOWED:
        raise InputError("Sirf listed form fields bhejein.")
    result = {}
    for key, limit in {**REQUIRED_TEXT, **OPTIONAL_TEXT}.items():
        value = payload.get(key, "" if key in OPTIONAL_TEXT else None)
        if not isinstance(value, str) or len(value) > limit:
            raise InputError("Valid text enter karein.", key)
        value = value.strip()
        if key in REQUIRED_TEXT and not value:
            labels = {"app_name": "App ka naam", "developer_name": "Developer ka naam",
                      "promise_text": "Loan offer ya promise"}
            raise InputError(f"{labels[key]} zaroor bharein.", key)
        result[key] = value
    permissions = payload.get("permissions")
    if not isinstance(permissions, list) or len(permissions) > 32 or any(
        not isinstance(p, str) or p not in PERMISSION_POINTS for p in permissions
    ):
        raise InputError("Valid permissions select karein.", "permissions")
    result["permissions"] = list(dict.fromkeys(permissions))
    charges = payload.get("charges_clear")
    if not isinstance(charges, str) or charges not in CHARGE_POINTS:
        raise InputError("Charges ki clarity select karein.", "charges_clear")
    result["charges_clear"] = charges
    recovery = payload.get("recovery_pressure")
    if type(recovery) is not bool:
        raise InputError("Recovery pressure ke liye Yes ya No select karein.", "recovery_pressure")
    result["recovery_pressure"] = recovery
    url = result["playstore_link"]
    if url:
        try:
            parsed = urlsplit(url)
            valid = parsed.scheme.lower() in {"http", "https"} and bool(parsed.hostname)
            valid = valid and parsed.username is None and parsed.password is None
            _ = parsed.port
        except ValueError:
            valid = False
        if not valid or any(c.isspace() for c in url):
            raise InputError("Valid HTTP ya HTTPS link enter karein.", "playstore_link")
    return result


def create_app(test_config=None):
    app = Flask(__name__)
    app.config.from_object(Config)
    if test_config:
        app.config.update(test_config)
    app.logger.setLevel(logging.INFO)
    # Read trusted bundled sample data, never data from users' links.
    samples = json.loads((Path(__file__).parent / "samples" / "demo_cases.json").read_text(encoding="utf-8"))

    @app.before_request
    def start_timer():
        g.started = time.monotonic()

    @app.after_request
    def secure_response(response):
        response.headers["Cache-Control"] = "no-store"
        response.headers["X-Content-Type-Options"] = "nosniff"
        response.headers["Referrer-Policy"] = "no-referrer"
        response.headers["X-Frame-Options"] = "DENY"
        response.headers["Permissions-Policy"] = "camera=(), microphone=(), geolocation=()"
        response.headers["Content-Security-Policy"] = (
            "default-src 'self'; script-src 'self'; style-src 'self'; "
            "img-src 'self' data:; connect-src 'self'; object-src 'none'; "
            "base-uri 'none'; frame-ancestors 'none'; form-action 'self'"
        )
        # Log fixed route patterns/status only: no request bodies, query strings or IPs.
        if request.endpoint and request.endpoint != "static":
            app.logger.info(json.dumps({
                "event": "request", "endpoint": request.endpoint,
                "status": response.status_code,
                "duration_ms": round((time.monotonic() - g.started) * 1000),
            }))
        return response

    @app.get("/")
    def index():
        return render_template("index.html", disclaimer=DISCLAIMER, safety=SAFETY_GUIDE)

    @app.get("/health")
    def health():
        return jsonify(status="ok")

    @app.get("/api/demos")
    def demo_cases():
        """Only trusted fictional examples; shared by the UI and test script."""
        return jsonify(samples)

    @app.post("/api/analyze")
    def analyze_route():
        if not request.is_json:
            return jsonify(error="JSON format mein data bhejein."), 400
        try:
            payload = request.get_json()
        except BadRequest:
            return jsonify(error="JSON invalid hai."), 400
        try:
            data = validate_input(payload)
        except InputError as exc:
            body = {"error": str(exc)}
            if exc.field:
                body["field"] = exc.field
            return jsonify(body), 400
        return jsonify(analyze(data))

    @app.errorhandler(HTTPException)
    def http_error(exc):
        messages = {413: "Request bahut badi hai.", 404: "Page nahi mila.", 405: "Method allowed nahi hai."}
        return jsonify(error=messages.get(exc.code, "Request process nahi ho saki.")), exc.code

    @app.errorhandler(Exception)
    def unexpected_error(exc):
        # Never log possibly sensitive exception messages or raw data.
        app.logger.error(json.dumps({"event": "unexpected_error", "type": type(exc).__name__}))
        return jsonify(error="Kuch problem hui hai. Please dobara try karein."), 500

    return app


app = create_app()

if __name__ == "__main__":
    app.run(host="127.0.0.1", port=read_port(), debug=False)
