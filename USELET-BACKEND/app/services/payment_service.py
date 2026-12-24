import uuid
from app import db
from app.models.payment import Payment


SUPPORTED_METHODS = {"UPI", "Card", "Wallet"}


def create_demo_payment(booking, method):
    if method not in SUPPORTED_METHODS:
        return None, "Unsupported payment method. Use UPI, Card, or Wallet"

    tx_ref = f"TXN-{uuid.uuid4().hex[:12].upper()}"
    payment = Payment(
        booking_id=booking.id,
        transaction_reference=tx_ref,
        payment_method=method,
        payment_amount=booking.total_payable,
        payment_status="pending",
        payment_type="booking",
    )
    db.session.add(payment)
    db.session.commit()
    return payment, None


def simulate_payment_success(payment):
    payment.payment_status = "success"
    payment.booking.payment_status = "paid"
    payment.booking.booking_status = "confirmed"
    db.session.commit()
    return payment


def simulate_payment_failure(payment):
    payment.payment_status = "failed"
    payment.booking.payment_status = "failed"
    db.session.commit()
    return payment
