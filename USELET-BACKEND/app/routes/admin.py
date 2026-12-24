from flask import Blueprint, request
from sqlalchemy import func
from app import db
from app.models.user import User
from app.models.product import Product
from app.models.booking import Booking, DepositRecord
from app.models.commission import Commission
from app.services.booking_service import get_platform_settings
from app.utils.decorators import role_required
from app.utils.responses import success_response, error_response

admin_bp = Blueprint("admin", __name__, url_prefix="/api/admin")


@admin_bp.route("/dashboard", methods=["GET"])
@role_required("admin")
def dashboard(user):
    grv = db.session.query(func.coalesce(func.sum(Booking.rental_subtotal), 0)).filter(Booking.payment_status == "paid").scalar()
    comm_rev = db.session.query(func.coalesce(func.sum(Commission.commission_amount), 0)).scalar()
    outstanding_dep = db.session.query(func.coalesce(func.sum(DepositRecord.deposit_amount), 0)).filter(DepositRecord.deposit_status == "held").scalar()
    refunded_dep = db.session.query(func.coalesce(func.sum(DepositRecord.refund_amount), 0)).filter(DepositRecord.deposit_status == "refunded").scalar()

    return success_response(
        "Admin dashboard",
        {
            "seller_count": User.query.filter_by(role="seller").count(),
            "buyer_count": User.query.filter_by(role="buyer").count(),
            "product_count": Product.query.count(),
            "pending_approvals": Product.query.filter_by(approval_status="pending").count(),
            "approved_products": Product.query.filter_by(approval_status="approved").count(),
            "total_bookings": Booking.query.count(),
            "completed_bookings": Booking.query.filter_by(booking_status="completed").count(),
            "cancelled_bookings": Booking.query.filter_by(booking_status="cancelled").count(),
            "gross_rental_value": float(grv),
            "commission_revenue": float(comm_rev),
            "outstanding_deposits": float(outstanding_dep),
            "refunded_deposits": float(refunded_dep),
        },
    )


@admin_bp.route("/sellers", methods=["GET"])
@role_required("admin")
def list_sellers(user):
    return success_response("Sellers", [u.to_dict() for u in User.query.filter_by(role="seller").all()])


@admin_bp.route("/buyers", methods=["GET"])
@role_required("admin")
def list_buyers(user):
    return success_response("Buyers", [u.to_dict() for u in User.query.filter_by(role="buyer").all()])


@admin_bp.route("/products", methods=["GET"])
@role_required("admin")
def list_products(user):
    return success_response("All products", [p.to_dict() for p in Product.query.all()])


@admin_bp.route("/products/<int:product_id>/approve", methods=["POST"])
@role_required("admin")
def approve_product(user, product_id):
    product = Product.query.get(product_id)
    if not product:
        return error_response("Product not found", status_code=404)
    product.approval_status = "approved"
    db.session.commit()
    return success_response("Product approved", product.to_dict())


@admin_bp.route("/products/<int:product_id>/reject", methods=["POST"])
@role_required("admin")
def reject_product(user, product_id):
    product = Product.query.get(product_id)
    if not product:
        return error_response("Product not found", status_code=404)
    product.approval_status = "rejected"
    db.session.commit()
    return success_response("Product rejected", product.to_dict())


@admin_bp.route("/bookings", methods=["GET"])
@role_required("admin")
def list_bookings(user):
    return success_response("All bookings", [b.to_dict() for b in Booking.query.all()])


@admin_bp.route("/revenue", methods=["GET"])
@role_required("admin")
def revenue(user):
    comm_rev = db.session.query(func.coalesce(func.sum(Commission.commission_amount), 0)).scalar()
    return success_response("Revenue summary", {"commission_revenue": float(comm_rev)})


@admin_bp.route("/settings", methods=["GET", "PUT"])
@role_required("admin")
def settings(user):
    s = get_platform_settings()
    if request.method == "GET":
        return success_response("Platform settings", s.to_dict())
    data = request.get_json(silent=True) or {}
    if "commission_percentage" in data:
        s.commission_percentage = data["commission_percentage"]
    if "minimum_daily_price" in data:
        s.minimum_daily_price = data["minimum_daily_price"]
    if "listing_approval_required" in data:
        s.listing_approval_required = bool(data["listing_approval_required"])
    db.session.commit()
    return success_response("Settings updated", s.to_dict())
