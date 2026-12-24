from datetime import datetime, timezone
from flask import Blueprint, request
from app import db
from app.models.booking import Booking
from app.services.commission_service import record_commission_for_booking
from app.utils.decorators import login_required
from app.utils.responses import success_response, error_response

booking_bp = Blueprint("booking", __name__, url_prefix="/api/bookings")


@booking_bp.route("/<int:booking_id>/seller-confirm-pickup", methods=["POST"])
@login_required
def seller_confirm_pickup(user, booking_id):
    booking = Booking.query.filter_by(id=booking_id, seller_id=user.id).first()
    if not booking:
        return error_response("Booking not found or unauthorized", status_code=404)
    rec = booking.return_record
    rec.pickup_confirmed_by_seller = True
    rec.condition_before = (request.get_json(silent=True) or {}).get("condition_before", "Good")
    if rec.pickup_confirmed_by_buyer:
        rec.pickup_timestamp = datetime.now(timezone.utc)
        booking.pickup_status = "confirmed"
        booking.booking_status = "active"
    db.session.commit()
    return success_response("Seller pickup confirmed", booking.to_dict())


@booking_bp.route("/<int:booking_id>/buyer-confirm-pickup", methods=["POST"])
@login_required
def buyer_confirm_pickup(user, booking_id):
    booking = Booking.query.filter_by(id=booking_id, buyer_id=user.id).first()
    if not booking:
        return error_response("Booking not found or unauthorized", status_code=404)
    rec = booking.return_record
    rec.pickup_confirmed_by_buyer = True
    if rec.pickup_confirmed_by_seller:
        rec.pickup_timestamp = datetime.now(timezone.utc)
        booking.pickup_status = "confirmed"
        booking.booking_status = "active"
    db.session.commit()
    return success_response("Buyer pickup confirmed", booking.to_dict())


@booking_bp.route("/<int:booking_id>/buyer-confirm-return", methods=["POST"])
@login_required
def buyer_confirm_return(user, booking_id):
    booking = Booking.query.filter_by(id=booking_id, buyer_id=user.id).first()
    if not booking:
        return error_response("Booking not found or unauthorized", status_code=404)
    rec = booking.return_record
    rec.return_confirmed_by_buyer = True
    if rec.return_confirmed_by_seller and booking.payment_status == "paid":
        _complete_booking(booking, rec)
    db.session.commit()
    return success_response("Buyer return confirmed", booking.to_dict())


@booking_bp.route("/<int:booking_id>/seller-confirm-return", methods=["POST"])
@login_required
def seller_confirm_return(user, booking_id):
    booking = Booking.query.filter_by(id=booking_id, seller_id=user.id).first()
    if not booking:
        return error_response("Booking not found or unauthorized", status_code=404)
    rec = booking.return_record
    rec.return_confirmed_by_seller = True
    rec.condition_after = (request.get_json(silent=True) or {}).get("condition_after", "Good")
    if rec.return_confirmed_by_buyer and booking.payment_status == "paid":
        _complete_booking(booking, rec)
    db.session.commit()
    return success_response("Seller return confirmed", booking.to_dict())


@booking_bp.route("/<int:booking_id>/report-damage", methods=["POST"])
@login_required
def report_damage(user, booking_id):
    booking = Booking.query.filter_by(id=booking_id, seller_id=user.id).first()
    if not booking:
        return error_response("Booking not found or unauthorized", status_code=404)
    data = request.get_json(silent=True) or {}
    rec = booking.return_record
    rec.damage_description = data.get("damage_description", "")
    rec.dispute_status = "open"
    db.session.commit()
    return success_response("Damage reported for admin review", booking.to_dict())


def _complete_booking(booking, rec):
    rec.return_timestamp = datetime.now(timezone.utc)
    booking.return_status = "confirmed"
    booking.booking_status = "completed"
    if booking.deposit_record:
        booking.deposit_record.refund_amount = booking.deposit_record.deposit_amount
        booking.deposit_record.deposit_status = "refunded"
        booking.deposit_record.refund_date = datetime.now(timezone.utc)
    record_commission_for_booking(booking)
