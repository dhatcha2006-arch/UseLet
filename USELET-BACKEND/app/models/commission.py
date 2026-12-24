from datetime import datetime, timezone
from app import db


class Commission(db.Model):
    __tablename__ = "commissions"

    id = db.Column(db.Integer, primary_key=True)
    booking_id = db.Column(db.Integer, db.ForeignKey("bookings.id"), unique=True, nullable=False)
    seller_id = db.Column(db.Integer, db.ForeignKey("users.id"), nullable=False, index=True)
    commission_percentage = db.Column(db.Numeric(5, 2), nullable=False)
    rental_subtotal = db.Column(db.Numeric(10, 2), nullable=False)
    commission_amount = db.Column(db.Numeric(10, 2), nullable=False)
    seller_earnings = db.Column(db.Numeric(10, 2), nullable=False)
    commission_status = db.Column(db.String(20), nullable=False, default="recorded")
    created_at = db.Column(db.DateTime, default=lambda: datetime.now(timezone.utc))

    booking = db.relationship("Booking", backref=db.backref("commission_record", uselist=False))
