from flask import Blueprint, request
from app.models.booking import Booking
from app.models.payment import Payment
from app.services.payment_service import (
    create_demo_payment,
    simulate_payment_success,
    simulate_payment_failure,
)
from app.utils.decorators import login_required
from app.utils.responses import success_response, error_response

payment_bp = Blueprint("payment", __name__, url_prefix="/api/payments")


@payment_bp.route("/demo", methods=["POST"])
@login_required
def create_payment(user):
    data = request.get_json(silent=True) or {}
    booking = Booking.query.filter_by(id=data.get("booking_id"), buyer_id=user.id).first()
    if not booking:
        return error_response("Booking not found", status_code=404)

    payment, err = create_demo_payment(booking, data.get("payment_method"))
    if err:
        return error_response(err, status_code=400)
    return success_response("Demo payment initialized", payment.to_dict(), 201)


@payment_bp.route("/<int:payment_id>", methods=["GET"])
@login_required
def get_payment(user, payment_id):
    payment = Payment.query.get(payment_id)
    if not payment or (payment.booking.buyer_id != user.id and user.role != "admin"):
        return error_response("Payment not found", status_code=404)
    return success_response("Payment fetched", payment.to_dict())


@payment_bp.route("/booking/<int:booking_id>", methods=["GET"])
@login_required
def get_booking_payments(user, booking_id):
    booking = Booking.query.get(booking_id)
    if not booking or (booking.buyer_id != user.id and user.role != "admin"):
        return error_response("Booking not found", status_code=404)
    return success_response("Booking payments", [p.to_dict() for p in booking.payments])


@payment_bp.route("/<int:payment_id>/simulate-success", methods=["POST"])
@login_required
def sim_success(user, payment_id):
    payment = Payment.query.get(payment_id)
    if not payment or payment.booking.buyer_id != user.id:
        return error_response("Payment not found", status_code=404)
    simulate_payment_success(payment)
    return success_response("Payment succeeded & booking confirmed", payment.to_dict())


@payment_bp.route("/<int:payment_id>/simulate-failure", methods=["POST"])
@login_required
def sim_failure(user, payment_id):
    payment = Payment.query.get(payment_id)
    if not payment or payment.booking.buyer_id != user.id:
        return error_response("Payment not found", status_code=404)
    simulate_payment_failure(payment)
    return success_response("Payment marked as failed", payment.to_dict())
