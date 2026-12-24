from decimal import Decimal, ROUND_HALF_UP
from datetime import date, datetime
from app import db
from app.models.booking import Booking, DepositRecord, ReturnRecord
from app.models.product import Product
from app.models.settings import PlatformSettings
from app.services.availability_service import is_product_available


def get_platform_settings():
    settings = PlatformSettings.query.first()
    if not settings:
        settings = PlatformSettings(commission_percentage=Decimal("10.00"))
        db.session.add(settings)
        db.session.commit()
    return settings


def create_booking(buyer, product_id, start_date_str, end_date_str):
    product = Product.query.get(product_id)
    if not product:
        return None, "Product not found"
    if product.approval_status != "approved" or product.listing_status != "active":
        return None, "Product is not available for booking"
    if product.seller_id == buyer.id:
        return None, "Sellers cannot book their own products"

    try:
        start_date = datetime.strptime(start_date_str, "%Y-%m-%d").date()
        end_date = datetime.strptime(end_date_str, "%Y-%m-%d").date()
    except (ValueError, TypeError):
        return None, "Invalid date format. Use YYYY-MM-DD"

    if start_date < date.today():
        return None, "Start date cannot be in the past"
    if end_date <= start_date:
        return None, "End date must be after start date"

    rental_days = (end_date - start_date).days
    if rental_days <= 0:
        return None, "Rental duration must be greater than zero"

    if not is_product_available(product.id, start_date, end_date):
        return None, "Product is not available for the selected dates"

    settings = get_platform_settings()
    daily_price = Decimal(str(product.rental_price_per_day))
    comm_pct = Decimal(str(settings.commission_percentage))
    deposit = Decimal(str(product.refundable_deposit))

    rental_subtotal = (daily_price * rental_days).quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)
    commission_amount = (rental_subtotal * comm_pct / Decimal("100")).quantize(
        Decimal("0.01"), rounding=ROUND_HALF_UP
    )
    seller_earnings = (rental_subtotal - commission_amount).quantize(
        Decimal("0.01"), rounding=ROUND_HALF_UP
    )
    total_payable = (rental_subtotal + deposit).quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)

    count = Booking.query.count() + 1
    booking_ref = f"USELET-{count:06d}"

    booking = Booking(
        booking_reference=booking_ref,
        product_id=product.id,
        buyer_id=buyer.id,
        seller_id=product.seller_id,
        start_date=start_date,
        end_date=end_date,
        rental_days=rental_days,
        daily_price_snapshot=daily_price,
        rental_subtotal=rental_subtotal,
        commission_percentage=comm_pct,
        commission_amount=commission_amount,
        seller_earnings=seller_earnings,
        refundable_deposit=deposit,
        total_payable=total_payable,
        booking_status="pending",
        payment_status="pending",
    )
    db.session.add(booking)
    db.session.flush()

    db.session.add(ReturnRecord(booking_id=booking.id))
    db.session.add(
        DepositRecord(
            booking_id=booking.id,
            deposit_amount=deposit,
            refund_amount=Decimal("0.00"),
            deposit_status="held",
        )
    )
    db.session.commit()
    return booking, None
