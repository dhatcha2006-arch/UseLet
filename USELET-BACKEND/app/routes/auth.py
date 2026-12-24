from flask import Blueprint, request, session
from app import db
from app.models.user import User
from app.utils.decorators import login_required
from app.utils.responses import success_response, error_response
from app.utils.validators import is_valid_email, is_valid_phone

auth_bp = Blueprint("auth", __name__, url_prefix="/api/auth")


def _register_user(role):
    data = request.get_json(silent=True) or {}
    full_name = (data.get("full_name") or "").strip()
    email = (data.get("email") or "").strip().lower()
    phone = (data.get("phone") or "").strip()
    password = data.get("password") or ""

    if not full_name:
        return error_response("Full name is required", status_code=400)
    if not is_valid_email(email):
        return error_response("Invalid email address", status_code=400)
    if not is_valid_phone(phone):
        return error_response("Invalid Indian phone number", status_code=400)
    if len(password) < 6:
        return error_response("Password must be at least 6 characters", status_code=400)
    if User.query.filter_by(email=email).first():
        return error_response("An account with this email already exists", status_code=409)

    user = User(
        full_name=full_name,
        email=email,
        phone=phone,
        role=role,
        city=(data.get("city") or "").strip(),
        area=(data.get("area") or "").strip(),
        address=(data.get("address") or "").strip(),
    )
    user.set_password(password)
    db.session.add(user)
    db.session.commit()
    session["user_id"] = user.id
    return success_response(f"{role.capitalize()} registered successfully", user.to_dict(), 201)


@auth_bp.route("/seller/register", methods=["POST"])
def register_seller():
    return _register_user("seller")


@auth_bp.route("/buyer/register", methods=["POST"])
def register_buyer():
    return _register_user("buyer")


@auth_bp.route("/login", methods=["POST"])
def login():
    data = request.get_json(silent=True) or {}
    email = (data.get("email") or "").strip().lower()
    password = data.get("password") or ""

    user = User.query.filter_by(email=email).first()
    if not user or not user.check_password(password):
        return error_response("Invalid email or password", status_code=401)
    if user.account_status != "active":
        return error_response("Account is suspended or inactive", status_code=403)

    session["user_id"] = user.id
    return success_response("Login successful", user.to_dict())


@auth_bp.route("/logout", methods=["POST"])
def logout():
    session.clear()
    return success_response("Logged out successfully")


@auth_bp.route("/me", methods=["GET"])
@login_required
def me(user):
    return success_response("Current user", user.to_dict())


@auth_bp.route("/profile", methods=["PUT"])
@login_required
def update_profile(user):
    data = request.get_json(silent=True) or {}
    for field in ["full_name", "city", "area", "address"]:
        if field in data:
            setattr(user, field, (data[field] or "").strip())
    if "phone" in data:
        if not is_valid_phone(data["phone"]):
            return error_response("Invalid phone number", status_code=400)
        user.phone = data["phone"].strip()
    db.session.commit()
    return success_response("Profile updated", user.to_dict())


@auth_bp.route("/change-password", methods=["PUT"])
@login_required
def change_password(user):
    data = request.get_json(silent=True) or {}
    if not user.check_password(data.get("current_password") or ""):
        return error_response("Current password is incorrect", status_code=400)
    new_pw = data.get("new_password") or ""
    if len(new_pw) < 6:
        return error_response("New password must be at least 6 characters", status_code=400)
    user.set_password(new_pw)
    db.session.commit()
    return success_response("Password changed successfully")
