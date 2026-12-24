from datetime import datetime, timezone
from app import db


class Payment(db.Model):
    __tablename__ = "payments"

    id = db.Column(db.Integer, primary_key=True)
    booking_id = db.Column(db.Integer, db.ForeignKey("bookings.id"), nullable=False, index=True)
    transaction_reference = db.Column(db.String(64), unique=True, nullable=False)
    payment_method = db.Column(db.String(20), nullable=False)  # UPI, Card, Wallet
    payment_amount = db.Column(db.Numeric(10, 2), nullable=False)
    payment_status = db.Column(db.String(20), nullable=False, default="pending")  # pending, success, failed
    payment_type = db.Column(db.String(30), nullable=False, default="booking")
    created_at = db.Column(db.DateTime, default=lambda: datetime.now(timezone.utc))

    booking = db.relationship("Booking", backref="payments")

    def to_dict(self):
        return {
            "id": self.id,
            "booking_id": self.booking_id,
            "transaction_reference": self.transaction_reference,
            "payment_method": self.payment_method,
            "payment_amount": float(self.payment_amount),
            "payment_status": self.payment_status,
            "payment_type": self.payment_type,
            "created_at": self.created_at.isoformat() if self.created_at else None,
        }
