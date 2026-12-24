from datetime import datetime, timezone
from app import db


class Booking(db.Model):
    __tablename__ = "bookings"

    id = db.Column(db.Integer, primary_key=True)
    booking_reference = db.Column(db.String(30), unique=True, nullable=False, index=True)
    product_id = db.Column(db.Integer, db.ForeignKey("products.id"), nullable=False, index=True)
    buyer_id = db.Column(db.Integer, db.ForeignKey("users.id"), nullable=False, index=True)
    seller_id = db.Column(db.Integer, db.ForeignKey("users.id"), nullable=False, index=True)
    start_date = db.Column(db.Date, nullable=False)
    end_date = db.Column(db.Date, nullable=False)
    rental_days = db.Column(db.Integer, nullable=False)
    daily_price_snapshot = db.Column(db.Numeric(10, 2), nullable=False)
    rental_subtotal = db.Column(db.Numeric(10, 2), nullable=False)
    commission_percentage = db.Column(db.Numeric(5, 2), nullable=False)
    commission_amount = db.Column(db.Numeric(10, 2), nullable=False)
    seller_earnings = db.Column(db.Numeric(10, 2), nullable=False)
    refundable_deposit = db.Column(db.Numeric(10, 2), nullable=False)
    total_payable = db.Column(db.Numeric(10, 2), nullable=False)
    booking_status = db.Column(db.String(20), nullable=False, default="pending", index=True)
    payment_status = db.Column(db.String(20), nullable=False, default="pending")
    pickup_status = db.Column(db.String(20), nullable=False, default="pending")
    return_status = db.Column(db.String(20), nullable=False, default="pending")
    created_at = db.Column(db.DateTime, default=lambda: datetime.now(timezone.utc))
    updated_at = db.Column(
        db.DateTime,
        default=lambda: datetime.now(timezone.utc),
        onupdate=lambda: datetime.now(timezone.utc),
    )

    product = db.relationship("Product", backref="bookings")
    buyer = db.relationship("User", foreign_keys=[buyer_id], backref="buyer_bookings")
    seller = db.relationship("User", foreign_keys=[seller_id], backref="seller_bookings")

    def to_dict(self):
        return {
            "id": self.id,
            "booking_reference": self.booking_reference,
            "product_id": self.product_id,
            "product_name": self.product.name if self.product else "",
            "buyer_id": self.buyer_id,
            "buyer_name": self.buyer.full_name if self.buyer else "",
            "seller_id": self.seller_id,
            "seller_name": self.seller.full_name if self.seller else "",
            "start_date": self.start_date.isoformat(),
            "end_date": self.end_date.isoformat(),
            "rental_days": self.rental_days,
            "daily_price_snapshot": float(self.daily_price_snapshot),
            "rental_subtotal": float(self.rental_subtotal),
            "commission_percentage": float(self.commission_percentage),
            "commission_amount": float(self.commission_amount),
            "seller_earnings": float(self.seller_earnings),
            "refundable_deposit": float(self.refundable_deposit),
            "total_payable": float(self.total_payable),
            "booking_status": self.booking_status,
            "payment_status": self.payment_status,
            "pickup_status": self.pickup_status,
            "return_status": self.return_status,
            "created_at": self.created_at.isoformat() if self.created_at else None,
        }


class ReturnRecord(db.Model):
    __tablename__ = "return_records"

    id = db.Column(db.Integer, primary_key=True)
    booking_id = db.Column(db.Integer, db.ForeignKey("bookings.id"), unique=True, nullable=False)
    pickup_confirmed_by_seller = db.Column(db.Boolean, default=False)
    pickup_confirmed_by_buyer = db.Column(db.Boolean, default=False)
    return_confirmed_by_buyer = db.Column(db.Boolean, default=False)
    return_confirmed_by_seller = db.Column(db.Boolean, default=False)
    condition_before = db.Column(db.String(255), default="")
    condition_after = db.Column(db.String(255), default="")
    damage_description = db.Column(db.Text, default="")
    dispute_status = db.Column(db.String(30), default="none")
    pickup_timestamp = db.Column(db.DateTime, nullable=True)
    return_timestamp = db.Column(db.DateTime, nullable=True)

    booking = db.relationship("Booking", backref=db.backref("return_record", uselist=False))


class DepositRecord(db.Model):
    __tablename__ = "deposit_records"

    id = db.Column(db.Integer, primary_key=True)
    booking_id = db.Column(db.Integer, db.ForeignKey("bookings.id"), unique=True, nullable=False)
    deposit_amount = db.Column(db.Numeric(10, 2), nullable=False)
    refund_amount = db.Column(db.Numeric(10, 2), nullable=False, default=0)
    deposit_status = db.Column(db.String(20), nullable=False, default="held")  # held, refunded
    refund_date = db.Column(db.DateTime, nullable=True)

    booking = db.relationship("Booking", backref=db.backref("deposit_record", uselist=False))
