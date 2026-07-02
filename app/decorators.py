from functools import wraps

from flask import abort, current_app
from flask_login import current_user


def role_required(*roles):
    """Restrict a view to users whose role is in `roles`.

    Unauthenticated users are redirected to the login page (SEC-01).
    Authenticated users of the wrong role get HTTP 403 (SEC-02).
    """

    def decorator(view_func):
        @wraps(view_func)
        def wrapped(*args, **kwargs):
            if not current_user.is_authenticated:
                return current_app.login_manager.unauthorized()
            if current_user.role not in roles:
                abort(403)
            return view_func(*args, **kwargs)

        return wrapped

    return decorator
