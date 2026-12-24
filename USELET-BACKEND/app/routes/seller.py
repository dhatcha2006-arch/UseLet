from flask import Blueprint, request
from sqlalchemy import func
from app import db
from app.models.product import Product
from app.models.booking import Booking
from app.utils.decorators import role_required
from app.utils.responses import success_response, error_response

seller_bp = Blueprint("seller", __name__, url_prefix="/api/seller")


@seller_bp.route("/dashboard", methods=["GET"])
@role_required("seller")
def dashboard(user):
    total_products = Product.query.filter_by(seller_id=user.id).count()
    total_bookings = Booking.query.filter_by(seller_id=user.id).count()
    earnings = (
        db.session.query(func.coalesce(func.sum(Booking.seller_earnings), 0))
        .filter(Booking.seller_id == user.id, Booking.payment_status == "paid")
        .scalar()
    )
    return success_response(
        "Seller dashboard",
        {
            "total_products": total_products,
            "total_bookings": total_bookings,
            "total_earnings": float(earnings),
        },
    )


@seller_bp.route("/products", methods=["GET"])
@role_required("seller")
def my_products(user):
    items = Product.query.filter_by(seller_id=user.id).order_by(Product.created_at.desc()).all()
    return success_response("Seller products", [p.to_dict() for p in items])


@seller_bp.route("/products", methods=["POST"])
@role_required("seller")
def create_product(user):
    data = request.get_json(silent=True) or {}
    required = ["category_id", "name", "description", "rental_price_per_day", "city", "area", "pickup_address"]
    for field in required:
        if not data.get(field):
            return error_response(f"{field} is required", status_code=400)

    product = Product(
        seller_id=user.id,
        category_id=data["category_id"],
        name=data["name"].strip(),
        description=data["description"].strip(),
        brand=(data.get("brand") or "").strip(),
        model=(data.get("model") or "").strip(),
        condition=(data.get("condition") or "Good").strip(),
        rental_price_per_day=data["rental_price_per_day"],
        refundable_deposit=data.get("refundable_deposit", 0),
        city=data["city"].strip(),
        area=data["area"].strip(),
        pickup_address=data["pickup_address"].strip(),
        approval_status="pending",
        listing_status="active",
    )
    db.session.add(product)
    db.session.commit()
    return success_response("Product created and pending admin approval", product.to_dict(), 201)


@seller_bp.route("/products/<int:product_id>", methods=["GET", "PUT", "DELETE"])
@role_required("seller")
def manage_product(user, product_id):
    product = Product.query.filter_by(id=product_id, seller_id=user.id).first()
    if not product:
        return error_response("Product not found or unauthorized", status_code=404)

    if request.method == "GET":
        return success_response("Product fetched", product.to_dict())

    if request.method == "DELETE":
        db.session.delete(product)
        db.session.commit()
        return success_response("Product deleted")

    data = request.get_json(silent=True) or {}
    for f in ["name", "description", "brand", "model", "condition", "rental_price_per_day", "refundable_deposit", "city", "area", "pickup_address"]:
        if f in data:
            setattr(product, f, data[f])
    db.session.commit()
    return success_response("Product updated", product.to_dict())


@seller_bp.route("/products/<int:product_id>/activate", methods=["PATCH"])
@role_required("seller")
def activate_product(user, product_id):
    product = Product.query.filter_by(id=product_id, seller_id=user.id).first()
    if not product:
        return error_response("Product not found", status_code=404)
    product.listing_status = "active"
    db.session.commit()
    return success_response("Product activated", product.to_dict())


@seller_bp.route("/products/<int:product_id>/deactivate", methods=["PATCH"])
@role_required("seller")
def deactivate_product(user, product_id):
    product = Product.query.filter_by(id=product_id, seller_id=user.id).first()
    if not product:
        return error_response("Product not found", status_code=404)
    product.listing_status = "inactive"
    db.session.commit()
    return success_response("Product deactivated", product.to_dict())


@seller_bp.route("/requests", methods=["GET"])
@role_required("seller")
def rental_requests(user):
    bookings = Booking.query.filter_by(seller_id=user.id).order_by(Booking.created_at.desc()).all()
    return success_response("Rental requests", [b.to_dict() for b in bookings])


@seller_bp.route("/bookings/<int:booking_id>/accept", methods=["POST"])
@role_required("seller")
def accept_booking(user, booking_id):
    booking = Booking.query.filter_by(id=booking_id, seller_id=user.id).first()
    if not booking:
        return error_response("Booking not found", status_code=404)
    booking.booking_status = "confirmed"
    db.session.commit()
    return success_response("Booking accepted", booking.to_dict())


@seller_bp.route("/bookings/<int:booking_id>/reject", methods=["POST"])
@role_required("seller")
def reject_booking(user, booking_id):
    booking = Booking.query.filter_by(id=booking_id, seller_id=user.id).first()
    if not booking:
        return error_response("Booking not found", status_code=404)
    booking.booking_status = "cancelled"
    db.session.commit()
    return success_response("Booking rejected", booking.to_dict())


@seller_bp.route("/earnings", methods=["GET"])
@role_required("seller")
def earnings(user):
    paid = Booking.query.filter_by(seller_id=user.id, payment_status="paid").all()
    total = sum(float(b.seller_earnings) for b in paid)
    return success_response("Seller earnings", {"total_earnings": total, "bookings": [b.to_dict() for b in paid]})


@seller_bp.route("/profile", methods=["GET", "PUT"])
@role_required("seller")
def seller_profile(user):
    if request.method == "GET":
        return success_response("Seller profile", user.to_dict())
    data = request.get_json(silent=True) or {}
    for f in ["full_name", "city", "area", "address"]:
        if f in data:
            setattr(user, f, data[f])
    db.session.commit()
    return success_response("Seller profile updated", user.to_dict())
