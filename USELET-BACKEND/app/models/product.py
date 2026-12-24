from datetime import datetime, timezone
from app import db


class Product(db.Model):
    __tablename__ = "products"

    id = db.Column(db.Integer, primary_key=True)
    seller_id = db.Column(db.Integer, db.ForeignKey("users.id"), nullable=False, index=True)
    category_id = db.Column(db.Integer, db.ForeignKey("categories.id"), nullable=False, index=True)
    name = db.Column(db.String(150), nullable=False)
    description = db.Column(db.Text, nullable=False)
    brand = db.Column(db.String(80), default="")
    model = db.Column(db.String(80), default="")
    condition = db.Column(db.String(40), nullable=False, default="Good")
    rental_price_per_day = db.Column(db.Numeric(10, 2), nullable=False)
    refundable_deposit = db.Column(db.Numeric(10, 2), nullable=False, default=0)
    city = db.Column(db.String(80), nullable=False, index=True)
    area = db.Column(db.String(100), nullable=False, index=True)
    pickup_address = db.Column(db.String(255), nullable=False)
    availability_start = db.Column(db.Date, nullable=True)
    availability_end = db.Column(db.Date, nullable=True)
    approval_status = db.Column(db.String(20), nullable=False, default="pending", index=True)
    listing_status = db.Column(db.String(20), nullable=False, default="active", index=True)
    created_at = db.Column(db.DateTime, default=lambda: datetime.now(timezone.utc))
    updated_at = db.Column(
        db.DateTime,
        default=lambda: datetime.now(timezone.utc),
        onupdate=lambda: datetime.now(timezone.utc),
    )

    seller = db.relationship("User", backref="products")
    category = db.relationship("Category", backref="products")
    images = db.relationship("ProductImage", backref="product", cascade="all, delete-orphan")

    def to_dict(self):
        return {
            "id": self.id,
            "seller_id": self.seller_id,
            "seller_name": self.seller.full_name if self.seller else "",
            "category_id": self.category_id,
            "category_name": self.category.name if self.category else "",
            "name": self.name,
            "description": self.description,
            "brand": self.brand,
            "model": self.model,
            "condition": self.condition,
            "rental_price_per_day": float(self.rental_price_per_day),
            "refundable_deposit": float(self.refundable_deposit),
            "city": self.city,
            "area": self.area,
            "pickup_address": self.pickup_address,
            "availability_start": self.availability_start.isoformat() if self.availability_start else None,
            "availability_end": self.availability_end.isoformat() if self.availability_end else None,
            "approval_status": self.approval_status,
            "listing_status": self.listing_status,
            "images": [img.to_dict() for img in self.images],
            "created_at": self.created_at.isoformat() if self.created_at else None,
        }


class ProductImage(db.Model):
    __tablename__ = "product_images"

    id = db.Column(db.Integer, primary_key=True)
    product_id = db.Column(db.Integer, db.ForeignKey("products.id"), nullable=False, index=True)
    image_path = db.Column(db.String(255), nullable=False)
    is_primary = db.Column(db.Boolean, default=False)

    def to_dict(self):
        return {
            "id": self.id,
            "product_id": self.product_id,
            "image_path": self.image_path,
            "is_primary": self.is_primary,
        }
