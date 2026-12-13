from flask import Flask, jsonify, render_template, request

from config import Config
from database.db import get_history, init_db, insert_detection
from detection.email_detector import EmailDetector
from detection.sms_detector import detect_sms
from detection.url_detector import URLDetector
from services.email_parser import parse_raw_email
from services.web_risk_service import WebRiskError, WebRiskService


def create_app() -> Flask:
    app = Flask(__name__)
    app.config.from_object(Config)

    init_db(app.config["DATABASE_PATH"])
    web_risk = WebRiskService(
        api_key=app.config["WEB_RISK_API_KEY"],
        endpoint=app.config["WEB_RISK_ENDPOINT"],
        timeout=app.config["WEB_RISK_TIMEOUT"],
        threat_types=app.config["WEB_RISK_THREAT_TYPES"],
    )
    url_detector = URLDetector(web_risk)
    email_detector = EmailDetector(url_detector)

    @app.route("/")
    def index():
        return render_template("index.html")

    @app.route("/sms", methods=["GET", "POST"])
    def sms():
        if request.method == "GET":
            return render_template("sms.html")

        try:
            result = detect_sms(request.form.get("message", ""))
            insert_detection(
                app.config["DATABASE_PATH"],
                "sms",
                result["input"],
                result["label"],
                result["confidence"],
            )
            return render_template("result.html", result=result)
        except (ValueError, FileNotFoundError) as exc:
            return render_template("result.html", error=str(exc)), 400

    @app.route("/email", methods=["GET", "POST"])
    def email():
        if request.method == "GET":
            return render_template("email.html")

        try:
            raw_email = request.form.get("raw_email", "").strip()
            if raw_email:
                parsed = parse_raw_email(raw_email)
                subject = parsed["subject"]
                body = parsed["body"]
            else:
                subject = request.form.get("subject", "")
                body = request.form.get("body", "")

            result = email_detector.detect_email(subject, body)
            web_risk_status = (
                "threat"
                if result["threat_urls"]
                else "safe"
                if result["url_results"]
                else "not_checked"
            )
            threats = ",".join(
                threat_type
                for url_result in result["url_results"]
                for threat_type in url_result["threat_types"]
            )
            insert_detection(
                app.config["DATABASE_PATH"],
                "email",
                result["input"],
                result["label"],
                result["confidence"],
                web_risk_status,
                threats,
            )
            return render_template("result.html", result=result)
        except (ValueError, FileNotFoundError, WebRiskError) as exc:
            return render_template("result.html", error=str(exc)), 400

    @app.route("/url", methods=["GET", "POST"])
    def url():
        if request.method == "GET":
            return render_template("url.html")

        try:
            result = url_detector.detect_url(request.form.get("url", ""))
            insert_detection(
                app.config["DATABASE_PATH"],
                "url",
                result["input"],
                result["label"],
                result["confidence"],
                result["web_risk_status"],
                ",".join(result["threat_types"]),
            )
            return render_template("result.html", result=result)
        except (ValueError, WebRiskError) as exc:
            return render_template("result.html", error=str(exc)), 400

    @app.route("/history")
    def history():
        return render_template(
            "history.html",
            records=get_history(app.config["DATABASE_PATH"]),
        )

    @app.route("/api/detect/sms", methods=["POST"])
    def api_sms():
        try:
            result = detect_sms(request.get_json(silent=True).get("text", ""))
            return jsonify(result)
        except (AttributeError, ValueError, FileNotFoundError) as exc:
            return jsonify({"error": str(exc)}), 400

    @app.route("/api/detect/email", methods=["POST"])
    def api_email():
        try:
            payload = request.get_json(silent=True) or {}
            result = email_detector.detect_email(
                payload.get("subject", ""),
                payload.get("body", ""),
            )
            return jsonify(result)
        except (ValueError, FileNotFoundError, WebRiskError) as exc:
            return jsonify({"error": str(exc)}), 400

    @app.route("/api/detect/url", methods=["POST"])
    def api_url():
        try:
            payload = request.get_json(silent=True) or {}
            return jsonify(url_detector.detect_url(payload.get("url", "")))
        except (ValueError, WebRiskError) as exc:
            return jsonify({"error": str(exc)}), 400

    return app


app = create_app()


if __name__ == "__main__":
    app.run(debug=True)