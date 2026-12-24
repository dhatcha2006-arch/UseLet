from app.models.booking import Booking


def is_product_available(product_id, start_date, end_date):
    """
    Start date is inclusive, end date is exclusive.
    Two intervals [s1, e1) and [s2, e2) overlap iff s1 < e2 and s2 < e1.
    """
    overlapping = Booking.query.filter(
        Booking.product_id == product_id,
        Booking.booking_status.in_(["confirmed", "active"]),
        Booking.start_date < end_date,
        Booking.end_date > start_date,
    ).first()
    return overlapping is None
