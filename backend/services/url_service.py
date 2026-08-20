from datetime import datetime, timedelta, timezone
import secrets

from sqlalchemy import func

from ..extensions import db
from ..models import ClickEvent, Url
from ..utils.validators import normalize_url, validate_alias


EXPIRY_OPTIONS = {
    "1d": timedelta(days=1),
    "7d": timedelta(days=7),
    "30d": timedelta(days=30),
    "never": None,
}


def create_short_url(original_url, custom_alias=None, expiry="never"):
    normalized = normalize_url(original_url)
    alias = validate_alias(custom_alias)
    expires_at = _expiry_date(expiry)
    existing = Url.query.filter_by(original_url=normalized).first()
    if existing and not existing.is_expired():
        if not alias or existing.short_code.lower() == alias.lower():
            return existing, False
        raise ValueError("This URL already has an active short link.")

    if alias:
        existing_alias = Url.query.filter(func.lower(Url.short_code) == alias.lower()).first()
        if existing_alias:
            raise ValueError("That custom alias is already in use.")
        short_code = alias
    else:
        short_code = _generate_unique_code()

    url = Url(short_code=short_code, original_url=normalized, expires_at=expires_at)
    db.session.add(url)
    db.session.commit()
    return url, True


def list_urls(search="", sort="newest", limit=500):
    query = Url.query
    term = (search or "").strip()
    if term:
        like = f"%{term}%"
        query = query.filter((Url.short_code.ilike(like)) | (Url.original_url.ilike(like)))

    if sort == "oldest":
        query = query.order_by(Url.created_at.asc())
    elif sort == "clicks":
        query = query.order_by(Url.clicks.desc(), Url.created_at.desc())
    else:
        query = query.order_by(Url.created_at.desc())

    try:
        safe_limit = int(limit or 500)
    except (TypeError, ValueError):
        safe_limit = 500

    return query.limit(min(max(safe_limit, 1), 1000)).all()


def delete_url(short_code):
    url = Url.query.filter_by(short_code=short_code).first()
    if not url:
        return False
    db.session.delete(url)
    db.session.commit()
    return True


def register_click(url):
    url.clicks += 1
    url.last_clicked = datetime.now(timezone.utc)
    db.session.add(ClickEvent(url=url))
    db.session.commit()


def dashboard_stats():
    total_links = Url.query.count()
    total_clicks = db.session.query(func.coalesce(func.sum(Url.clicks), 0)).scalar()
    today = datetime.now(timezone.utc).date()
    tomorrow = today + timedelta(days=1)
    clicks_today = ClickEvent.query.filter(
        ClickEvent.clicked_at >= datetime.combine(today, datetime.min.time(), tzinfo=timezone.utc),
        ClickEvent.clicked_at < datetime.combine(tomorrow, datetime.min.time(), tzinfo=timezone.utc),
    ).count()
    most_popular = Url.query.order_by(Url.clicks.desc(), Url.created_at.desc()).first()
    return {
        "total_links": total_links,
        "total_clicks": int(total_clicks or 0),
        "most_popular": most_popular.short_code if most_popular and most_popular.clicks else "None",
        "clicks_today": clicks_today,
        "uptime": "99.9%",
    }


def clicks_over_time(days=14):
    now = datetime.now(timezone.utc).date()
    labels = [(now - timedelta(days=offset)) for offset in reversed(range(days))]
    start = datetime.combine(labels[0], datetime.min.time(), tzinfo=timezone.utc)
    rows = (
        db.session.query(func.date(ClickEvent.clicked_at), func.count(ClickEvent.id))
        .filter(ClickEvent.clicked_at >= start)
        .group_by(func.date(ClickEvent.clicked_at))
        .all()
    )
    counts = {str(day): count for day, count in rows}
    values = [counts.get(day.isoformat(), 0) for day in labels]
    return {
        "labels": [day.strftime("%b %d") for day in labels],
        "values": values,
    }


def _generate_unique_code(length=7):
    while True:
        code = secrets.token_urlsafe(length)[:length]
        if not Url.query.filter_by(short_code=code).first():
            return code


def _expiry_date(expiry):
    if expiry not in EXPIRY_OPTIONS:
        raise ValueError("Invalid expiry option.")
    delta = EXPIRY_OPTIONS[expiry]
    return None if delta is None else datetime.now(timezone.utc) + delta


def _aware(value):
    if value.tzinfo is None:
        return value.replace(tzinfo=timezone.utc)
    return value
