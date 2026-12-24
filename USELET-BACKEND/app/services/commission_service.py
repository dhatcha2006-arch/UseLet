from app import db
from app.models.commission import Commission


def record_commission_for_booking(booking):
    """Record commission only when rental is successfully completed."""
    existing = Commission.query.filter_by(booking_id=booking.id).first()
    if existing:
        return existing

    commission = Commission(
        booking_id=booking.id,
        seller_id=booking.seller_id,
        commission_percentage=booking.commission_percentage,
        rental_subtotal=booking.rental_subtotal,
        commission_amount=booking.commission_amount,
        seller_earnings=booking.seller_earnings,
        commission_status="recorded",
    )
    db.session.add(commission)
    db.session.commit()
    return commission
