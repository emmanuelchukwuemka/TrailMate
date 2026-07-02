import os

from flask import Flask, render_template, jsonify
from whitenoise import WhiteNoise

from config import Config
from webapp.extensions import db, login_manager, csrf


def create_app(config_class=Config):
    app = Flask(__name__)
    app.config.from_object(config_class)

    db_uri = app.config["SQLALCHEMY_DATABASE_URI"]
    if db_uri.startswith("sqlite:///"):
        os.makedirs(os.path.dirname(db_uri.replace("sqlite:///", "")), exist_ok=True)
    os.makedirs(app.config["UPLOAD_FOLDER"], exist_ok=True)

    # Serve static assets (and user-uploaded images) directly from the WSGI
    # layer in production, so a separate static file server isn't needed on Render.
    # autorefresh=True is required because guide profile photos are uploaded to
    # static/uploads/ at runtime, after WhiteNoise's initial file scan.
    app.wsgi_app = WhiteNoise(
        app.wsgi_app, root=os.path.join(app.root_path, "static"), prefix="static/", autorefresh=True
    )

    db.init_app(app)
    login_manager.init_app(app)
    csrf.init_app(app)

    from webapp.models import User

    @login_manager.user_loader
    def load_user(user_id):
        return db.session.get(User, int(user_id))

    from webapp.main.routes import main_bp
    from webapp.auth.routes import auth_bp
    from webapp.guides.routes import guides_bp
    from webapp.bookings.routes import bookings_bp
    from webapp.admin_panel.routes import admin_bp

    app.register_blueprint(main_bp)
    app.register_blueprint(auth_bp)
    app.register_blueprint(guides_bp)
    app.register_blueprint(bookings_bp)
    app.register_blueprint(admin_bp)

    @app.route("/healthz")
    def healthz():
        return jsonify(status="ok"), 200

    @app.errorhandler(403)
    def forbidden(e):
        return render_template("errors/403.html"), 403

    @app.errorhandler(404)
    def not_found(e):
        return render_template("errors/404.html"), 404

    @app.template_filter("stars")
    def stars_filter(value):
        try:
            value = float(value)
        except (TypeError, ValueError):
            value = 0
        full = int(value)
        return "★" * full + "☆" * (5 - full)

    return app
