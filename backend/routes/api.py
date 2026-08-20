from flask import Blueprint, jsonify, request, send_file

from ..extensions import limiter
from ..models import Url
from ..services.qr_service import png_qr, svg_qr
from ..services.url_service import create_short_url, dashboard_stats, delete_url, list_urls, clicks_over_time
from ..utils.urls import public_base_url, public_short_url


api_bp = Blueprint("api", __name__)


@api_bp.after_request
def no_store_api_responses(response):
    response.headers["Cache-Control"] = "no-store, no-cache, must-revalidate, max-age=0"
    response.headers["Pragma"] = "no-cache"
    response.headers["Expires"] = "0"
    return response


@api_bp.post("/shorten")
@limiter.limit("20 per minute")
def shorten():
    payload = request.get_json(silent=True) or {}
    try:
        url, created = create_short_url(
            payload.get("url"),
            payload.get("custom_alias"),
            payload.get("expiry", "never"),
        )
    except ValueError as exc:
        return jsonify({"error": str(exc)}), 400

    return jsonify({"url": url.to_dict(public_base_url()), "created": created}), 201 if created else 200


@api_bp.get("/urls")
def urls():
    search = request.args.get("search", "")
    sort = request.args.get("sort", "newest")
    limit = request.args.get("limit", 500)
    items = [url.to_dict(public_base_url()) for url in list_urls(search, sort, limit)]
    return jsonify({
        "urls": items,
        "stats": dashboard_stats(),
        "chart": clicks_over_time(),
    })


@api_bp.get("/urls/<short_code>")
def get_url(short_code):
    url = Url.query.filter_by(short_code=short_code).first()
    if not url:
        return jsonify({"error": "Short URL not found."}), 404
    return jsonify({"url": url.to_dict(public_base_url())})


@api_bp.delete("/urls/<short_code>")
def remove_url(short_code):
    if not delete_url(short_code):
        return jsonify({"error": "Short URL not found."}), 404
    return jsonify({"message": "Deleted successfully."})


@api_bp.get("/qr/<short_code>")
def qr(short_code):
    url = Url.query.filter_by(short_code=short_code).first()
    if not url:
        return jsonify({"error": "Short URL not found."}), 404

    file_format = request.args.get("format", "png").lower()
    if file_format not in {"png", "svg"}:
        return jsonify({"error": "Unsupported QR format."}), 400

    short_url = public_short_url(short_code)
    if file_format == "svg":
        return send_file(
            svg_qr(short_url),
            mimetype="image/svg+xml",
            as_attachment=request.args.get("download") == "1",
            download_name=f"{short_code}.svg",
        )
    return send_file(
        png_qr(short_url),
        mimetype="image/png",
        as_attachment=request.args.get("download") == "1",
        download_name=f"{short_code}.png",
    )


@api_bp.get("/config")
def config():
    return jsonify({"base_url": public_base_url()})
