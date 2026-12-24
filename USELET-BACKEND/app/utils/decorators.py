from functools import wraps
from flask import session
from app.models.user import User
from app.utils.responses import error_response


def login_required(f):
    @wraps(f)
    def decorated(*args, **kwargs):
        user_id = session.get("user_id")
        if not user_id:
            return error_response("Authentication required", status_code=401)
        user = User.query.get(user_id)
        if not user or user.account_status != "active":
            return error_response("Invalid or inactive account", status_code=401)
        return f(user, *args, **kwargs)

    return decorated


def role_required(*roles):
    def wrapper(f):
        @wraps(f)
        def decorated(*args, **kwargs):
            user_id = session.get("user_id")
            if not user_id:
                return error_response("Authentication required", status_code=401)
            user = User.query.get(user_id)
            if not user or user.account_status != "active":
                return error_response("Invalid or inactive account", status_code=401)
            if user.role not in roles:
                return error_response("Forbidden: insufficient permissions", status_code=403)
            return f(user, *args, **kwargs)

        return decorated

    return wrapper
