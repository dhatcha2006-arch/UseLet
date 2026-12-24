from datetime import datetime, timezone
from app import db


class PlatformSettings(db.Model):
    __tablename__ = "platform_settings"

    id = db.Column(db.Integer, primary_key=True)
    commission_percentage = db.Column(db.Numeric(5, 2), nullable=False, default=10.00)
    minimum_daily_price = db.Column(db.Numeric(10, 2), nullable=False, default=100.00)
    maximum_image_size = db.Column(db.Integer, nullable=False, default=5 * 1024 * 1024)
    listing_approval_required = db.Column(db.Boolean, nullable=False, default=True)
    updated_at = db.Column(
        db.DateTime,
        default=lambda: datetime.now(timezone.utc),
        onupdate=lambda: datetime.now(timezone.utc),
    )

    def to_dict(self):
        return {
            "commission_percentage": float(self.commission_percentage),
            "minimum_daily_price": float(self.minimum_daily_price),
            "maximum_image_size": self.maximum_image_size,
            "listing_approval_required": self.listing_approval_required,
            "updated_at": self.updated_at.isoformat() if self.updated_at else None,
        }
