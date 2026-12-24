from flask import Blueprint, request
from sqlalchemy import func
from app.models.category import Category
from app.models.product import Product
from app.models.review import Review
from app.utils.responses import success_response, error_response

public_bp = Blueprint("public", __name__, url_prefix="/api")


@public_bp.route("/categories/", methods=["GET"])
def get_categories():
    cats = Category.query.filter_by(status="active").all()
    return success_response("Categories fetched", [c.to_dict() for c in cats])


@public_bp.route("/products/", methods=["GET"])
def list_products():
    query = Product.query.filter_by(approval_status="approved", listing_status="active")

    if cat_id := request.args.get("category", type=int):
        query = query.filter(Product.category_id == cat_id)
    if city := request.args.get("city"):
        query = query.filter(Product.city.ilike(f"%{city}%"))
    if area := request.args.get("area"):
        query = query.filter(Product.area.ilike(f"%{area}%"))
    if min_p := request.args.get("min_price", type=float):
        query = query.filter(Product.rental_price_per_day >= min_p)
    if max_p := request.args.get("max_price", type=float):
        query = query.filter(Product.rental_price_per_day <= max_p)
    if cond := request.args.get("condition"):
        query = query.filter(Product.condition.ilike(cond))

    sort = request.args.get("sort", "newest")
    if sort == "price_asc":
        query = query.order_by(Product.rental_price_per_day.asc())
    elif sort == "price_desc":
        query = query.order_by(Product.rental_price_per_day.desc())
    elif sort == "highest_rated":
        avg_sub = (
            Review.query.with_entities(Review.product_id, func.avg(Review.product_rating).label("avg_r"))
            .group_by(Review.product_id)
            .subquery()
        )
        query = query.outerjoin(avg_sub, Product.id == avg_sub.c.product_id).order_by(avg_sub.c.avg_r.desc())
    else:
        query = query.order_by(Product.created_at.desc())

    page = request.args.get("page", 1, type=int)
    per_page = request.args.get("per_page", 12, type=int)
    paginated = query.paginate(page=page, per_page=per_page, error_out=False)

    return success_response(
        "Products fetched",
        {
            "items": [p.to_dict() for p in paginated.items],
            "total": paginated.total,
            "page": paginated.page,
            "pages": paginated.pages,
        },
    )


@public_bp.route("/products/<int:product_id>", methods=["GET"])
def get_product(product_id):
    product = Product.query.filter_by(
        id=product_id, approval_status="approved", listing_status="active"
    ).first()
    if not product:
        return error_response("Product not found", status_code=404)
    return success_response("Product fetched", product.to_dict())


@public_bp.route("/products/featured", methods=["GET"])
def featured_products():
    items = (
        Product.query.filter_by(approval_status="approved", listing_status="active")
        .order_by(Product.created_at.desc())
        .limit(6)
        .all()
    )
    return success_response("Featured products", [p.to_dict() for p in items])


@public_bp.route("/products/recent", methods=["GET"])
def recent_products():
    items = (
        Product.query.filter_by(approval_status="approved", listing_status="active")
        .order_by(Product.created_at.desc())
        .limit(8)
        .all()
    )
    return success_response("Recent products", [p.to_dict() for p in items])
