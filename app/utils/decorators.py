from functools import wraps
from flask_jwt_extended import verify_jwt_in_request, get_jwt
from flask import jsonify


def role_required(*roles):
    def wrapper(fn):
        @wraps(fn)
        def decorator(*args, **kwargs):
            verify_jwt_in_request()
            claims = get_jwt()
            user_role = claims.get("role")

            # 🔥 make role comparison case insensitive
            if user_role.lower() not in [r.lower() for r in roles]:
                return {"error": "Forbidden"}, 403

            return fn(*args, **kwargs)
        return decorator
    return wrapper
