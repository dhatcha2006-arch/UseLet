import os
from flask import Flask
from flask_sqlalchemy import SQLAlchemy
from flask_wtf.csrf import CSRFProtect
from flask_cors import CORS

db = SQLAlchemy()
csrf = CSRFProtect()


def create_app(config_class="config.Config"):
    app = Flask(__name__, instance_relative_config=True)
    app.config.from_object(config_class)

    os.makedirs(app.instance_path, exist_ok=True)
    os.makedirs(app.config["UPLOAD_FOLDER"], exist_ok=True)

    db.init_app(app)
    csrf.init_app(app)
    CORS(app, supports_credentials=True, origins=app.config["CORS_ORIGINS"])

    # Register blueprints
    from app.routes.auth import auth_bp
    from app.routes.public import public_bp
    from app.routes.seller import seller_bp
    from app.routes.buyer import buyer_bp
    from app.routes.booking import booking_bp
    from app.routes.payment import payment_bp
    from app.routes.review import review_bp
    from app.routes.admin import admin_bp

    for bp in [auth_bp, public_bp, seller_bp, buyer_bp, booking_bp, payment_bp, review_bp, admin_bp]:
        app.register_blueprint(bp)
        csrf.exempt(bp)  # REST API JSON endpoints; CSRF token endpoint available if needed

    with app.app_context():
        db.create_all()

    return app
