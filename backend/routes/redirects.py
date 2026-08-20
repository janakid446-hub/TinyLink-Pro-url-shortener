from flask import Blueprint, jsonify, redirect

from ..models import Url
from ..services.url_service import register_click
from ..utils.validators import RESERVED_ALIASES


redirect_bp = Blueprint("redirects", __name__)


@redirect_bp.get("/<short_code>")
def follow(short_code):
    if short_code.lower() in RESERVED_ALIASES:
        return jsonify({"error": "Resource not found."}), 404

    url = Url.query.filter_by(short_code=short_code).first()
    if not url:
        return jsonify({"error": "Short link not found."}), 404
    if url.is_expired():
        return "This link has expired.", 410

    register_click(url)
    return redirect(url.original_url)
