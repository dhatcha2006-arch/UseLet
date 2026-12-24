from flask import Blueprint, request
from app import db
from app.models.booking import Booking
from app.services.booking_service import create_booking
from app.utils.decorators import role_required
from app.utils.responses import success_response, error_response

buyer_bp = Blueprint("buyer", __name__, url_prefix="/api/buyer")


@buyer_bp.route("/dashboard", methods=["GET"])
@role_required("buyer")
def dashboard(user):
    bookings = Booking.query.filter_by(buyer_id=user.id).all()
    return success_response(
        "Buyer dashboard",
        {
            "total_bookings": len(bookings),
            "active_bookings": sum(1 for b in bookings if b.booking_status in ("confirmed", "active")),
            "completed_bookings": sum(1 for b in bookings if b.booking_status == "completed"),
        },
    )


@buyer_bp.route("/bookings", methods=["GET"])
@role_required("buyer")
def list_bookings(user):
    bookings = Booking.query.filter_by(buyer_id=user.id).order_by(Booking.created_at.desc()).all()
    return success_response("Buyer bookings", [b.to_dict() for b in bookings])


@buyer_bp.route("/bookings/<int:booking_id>", methods=["GET"])
@role_required("buyer")
def get_booking(user, booking_id):
    booking = Booking.query.filter_by(id=booking_id, buyer_id=user.id).first()
    if not booking:
        return error_response("Booking not found", status_code=404)
    return success_response("Booking fetched", booking.to_dict())


@buyer_bp.route("/bookings", methods=["POST"])
@role_required("buyer")
def book_product(user):
    data = request.get_json(silent=True) or {}
    booking, err = create_booking(
        user,
        data.get("product_id"),
        data.get("start_date"),
        data.get("end_date"),
    )
    if err:
        return error_response(err, status_code=400)
    return success_response("Booking created successfully", booking.to_dict(), 201)


@buyer_bp.route("/bookings/<int:booking_id>/cancel", methods=["POST"])
@role_required("buyer")
def cancel_booking(user, booking_id):
    booking = Booking.query.filter_by(id=booking_id, buyer_id=user.id).first()
    if not booking:
        return error_response("Booking not found", status_code=404)
    if booking.booking_status in ("active", "completed"):
        return error_response("Cannot cancel an active or completed booking", status_code=400)
    booking.booking_status = "cancelled"
    db.session.commit()
    return success_response("Booking cancelled", booking.to_dict())


@buyer_bp.route("/profile", methods=["GET", "PUT"])
@role_required("buyer")
def buyer_profile(user):
    if request.method == "GET":
        return success_response("Buyer profile", user.to_dict())
    data = request.get_json(silent=True) or {}
    for f in ["full_name", "city", "area", "address"]:
        if f in data:
            setattr(user, f, data[f])
    db.session.commit()
    return success_response("Buyer profile updated", user.to_dict())
