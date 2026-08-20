from flask import current_app, request


def public_base_url():
    configured = current_app.config.get("BASE_URL", "").strip().rstrip("/")
    if configured:
        return configured

    return request.url_root.rstrip("/")


def public_short_url(short_code):
    return f"{public_base_url()}/{short_code}"
