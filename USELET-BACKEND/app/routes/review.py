from flask import Blueprint, request
from app import db
from app.models.booking import Booking
from app.models.review import Review
from app.utils.decorators import role_required
from app.utils.responses import success_response, error_response

review_bp = Blueprint("review", __name__, url_prefix="/api")


@review_bp.route("/reviews/", methods=["POST"])
@role_required("buyer")
def submit_review(user):
    data = request.get_json(silent=True) or {}
    booking = Booking.query.filter_by(id=data.get("booking_id"), buyer_id=user.id).first()
    if not booking:
        return error_response("Booking not found", status_code=404)
    if booking.booking_status != "completed":
        return error_response("Only completed bookings can be reviewed", status_code=400)
    if Review.query.filter_by(booking_id=booking.id).first():
        return error_response("Review already submitted for this booking", status_code=409)

    p_rating = data.get("product_rating")
    s_rating = data.get("seller_rating")
    if not (1 <= int(p_rating or 0) <= 5 and 1 <= int(s_rating or 0) <= 5):
        return error_response("Ratings must be between 1 and 5", status_code=400)

    review = Review(
        booking_id=booking.id,
        product_id=booking.product_id,
        buyer_id=user.id,
        seller_id=booking.seller_id,
        product_rating=int(p_rating),
        seller_rating=int(s_rating),
        review_text=(data.get("review_text") or "").strip(),
    )
    db.session.add(review)
    db.session.commit()
    return success_response("Review submitted", review.to_dict(), 201)


@review_bp.route("/products/<int:product_id>/reviews", methods=["GET"])
def product_reviews(product_id):
    revs = Review.query.filter_by(product_id=product_id).order_by(Review.created_at.desc()).all()
    return success_response("Product reviews", [r.to_dict() for r in revs])


@review_bp.route("/sellers/<int:seller_id>/reviews", methods=["GET"])
def seller_reviews(seller_id):
    revs = Review.query.filter_by(seller_id=seller_id).order_by(Review.created_at.desc()).all()
    return success_response("Seller reviews", [r.to_dict() for r in revs])
