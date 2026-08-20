from datetime import datetime, timezone

from ..extensions import db


class Url(db.Model):
    __tablename__ = "urls"

    id = db.Column(db.Integer, primary_key=True)
    short_code = db.Column(db.String(32), unique=True, nullable=False, index=True)
    original_url = db.Column(db.Text, nullable=False, index=True)
    clicks = db.Column(db.Integer, nullable=False, default=0)
    created_at = db.Column(db.DateTime(timezone=True), nullable=False, default=lambda: datetime.now(timezone.utc))
    expires_at = db.Column(db.DateTime(timezone=True), nullable=True)
    last_clicked = db.Column(db.DateTime(timezone=True), nullable=True)

    def is_expired(self):
        return self.expires_at is not None and datetime.now(timezone.utc) > _as_aware(self.expires_at)

    def to_dict(self, base_url=None):
        short_url = f"{base_url.rstrip('/')}/{self.short_code}" if base_url else self.short_code
        return {
            "id": self.id,
            "short_code": self.short_code,
            "short_url": short_url,
            "original_url": self.original_url,
            "clicks": self.clicks,
            "created_at": _iso(self.created_at),
            "expires_at": _iso(self.expires_at),
            "last_clicked": _iso(self.last_clicked),
            "expired": self.is_expired(),
        }


class ClickEvent(db.Model):
    __tablename__ = "click_events"

    id = db.Column(db.Integer, primary_key=True)
    url_id = db.Column(db.Integer, db.ForeignKey("urls.id", ondelete="CASCADE"), nullable=False, index=True)
    clicked_at = db.Column(db.DateTime(timezone=True), nullable=False, default=lambda: datetime.now(timezone.utc), index=True)

    url = db.relationship("Url", backref=db.backref("click_events", cascade="all, delete-orphan", lazy=True))


def _as_aware(value):
    if value.tzinfo is None:
        return value.replace(tzinfo=timezone.utc)
    return value


def _iso(value):
    if value is None:
        return None
    return _as_aware(value).isoformat()
