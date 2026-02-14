from flask import Flask
from app.extensions import db, jwt
from app.routes.orders import orders_bp
from app.routes.auth import auth_bp
from app.routes.categories import categories_bp
from app.routes.products import products_bp
from app.routes.cart import cart_bp

def create_app():
    app = Flask(__name__)

    # Config
    app.config["SQLALCHEMY_DATABASE_URI"] = "postgresql://postgres:password@localhost/ecommerce_db"
    app.config["SQLALCHEMY_TRACK_MODIFICATIONS"] = False
    app.config["JWT_SECRET_KEY"] = "super-secret-key"

    # Initialize extensions
    db.init_app(app)
    jwt.init_app(app)

    # Register Blueprints
    app.register_blueprint(auth_bp, url_prefix="/auth")
    app.register_blueprint(categories_bp)
    app.register_blueprint(products_bp)
    app.register_blueprint(cart_bp)
    app.register_blueprint(orders_bp)   # 🚨 THIS IS IMPORTANT

    return app


app = create_app()

if __name__ == "__main__":
    app.run(debug=True)
