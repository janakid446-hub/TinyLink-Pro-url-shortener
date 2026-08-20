from pathlib import Path

from flask import Flask, jsonify, send_from_directory
from werkzeug.middleware.proxy_fix import ProxyFix

from .config import Config
from .extensions import cors, db, limiter
from .routes.api import api_bp
from .routes.redirects import redirect_bp


FRONTEND_DIR = Path(__file__).resolve().parent.parent / "frontend"
PAGES_DIR = FRONTEND_DIR / "pages"


def create_app(config_class=Config):
    app = Flask(
        __name__,
        static_folder=str(FRONTEND_DIR),
        static_url_path="",
    )
    app.config.from_object(config_class)
    app.wsgi_app = ProxyFix(app.wsgi_app, x_for=1, x_proto=1, x_host=1, x_prefix=1)

    db.init_app(app)
    cors.init_app(app, resources={r"/api/*": {"origins": app.config["CORS_ORIGINS"]}})
    limiter.init_app(app)

    app.register_blueprint(api_bp, url_prefix="/api")
    app.register_blueprint(redirect_bp)

    with app.app_context():
        db.create_all()

    @app.get("/")
    def home():
        return send_from_directory(PAGES_DIR, "index.html")

    @app.get("/dashboard")
    def dashboard():
        return send_from_directory(PAGES_DIR, "dashboard.html")

    @app.get("/qr/<short_code>")
    def qr_page(short_code):
        return send_from_directory(PAGES_DIR, "qr.html")

    @app.get("/health")
    def health():
        return {"status": "ok", "service": "TinyLink Pro"}

    @app.errorhandler(404)
    def not_found(_error):
        return jsonify({"error": "Resource not found."}), 404

    @app.errorhandler(429)
    def rate_limited(error):
        return jsonify({"error": "Rate limit exceeded.", "detail": str(error.description)}), 429

    @app.errorhandler(500)
    def server_error(_error):
        return jsonify({"error": "Internal server error."}), 500

    @app.after_request
    def security_headers(response):
        response.headers.setdefault("X-Content-Type-Options", "nosniff")
        response.headers.setdefault("X-Frame-Options", "DENY")
        response.headers.setdefault("Referrer-Policy", "strict-origin-when-cross-origin")
        response.headers.setdefault("Permissions-Policy", "geolocation=(), microphone=(), camera=()")
        return response

    return app
