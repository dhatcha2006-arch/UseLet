from datetime import datetime, timezone
from app import db


class Review(db.Model):
    __tablename__ = "reviews"

    id = db.Column(db.Integer, primary_key=True)
    booking_id = db.Column(db.Integer, db.ForeignKey("bookings.id"), unique=True, nullable=False)
    product_id = db.Column(db.Integer, db.ForeignKey("products.id"), nullable=False, index=True)
    buyer_id = db.Column(db.Integer, db.ForeignKey("users.id"), nullable=False)
    seller_id = db.Column(db.Integer, db.ForeignKey("users.id"), nullable=False, index=True)
    product_rating = db.Column(db.Integer, nullable=False)
    seller_rating = db.Column(db.Integer, nullable=False)
    review_text = db.Column(db.Text, default="")
    created_at = db.Column(db.DateTime, default=lambda: datetime.now(timezone.utc))

    buyer = db.relationship("User", foreign_keys=[buyer_id])

    def to_dict(self):
        return {
            "id": self.id,
            "booking_id": self.booking_id,
            "product_id": self.product_id,
            "buyer_id": self.buyer_id,
            "buyer_name": self.buyer.full_name if self.buyer else "",
            "seller_id": self.seller_id,
            "product_rating": self.product_rating,
            "seller_rating": self.seller_rating,
            "review_text": self.review_text,
            "created_at": self.created_at.isoformat() if self.created_at else None,
        }
