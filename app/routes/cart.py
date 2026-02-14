from flask import Blueprint, request
from flask_jwt_extended import jwt_required, get_jwt_identity
from app.extensions import db
from app.models.cart import CartItem
from app.models.product import Product

cart_bp = Blueprint("cart", __name__)

@cart_bp.route("/add", methods=["POST"])
@jwt_required()
def add_to_cart():
    user_id = get_jwt_identity()
    data = request.get_json()

    product = Product.query.get_or_404(data["product_id"])

    if data["quantity"] <= 0:
        return {"error": "Invalid quantity"}, 400

    cart_item = CartItem.query.filter_by(
        user_id=user_id,
        product_id=product.id
    ).first()

    if cart_item:
        cart_item.quantity += data["quantity"]
    else:
        cart_item = CartItem(
            user_id=user_id,
            product_id=product.id,
            quantity=data["quantity"]
        )
        db.session.add(cart_item)

    db.session.commit()

    return {"message": "Added to cart"}, 200


@cart_bp.route("/", methods=["GET"])
@jwt_required()
def view_cart():
    user_id = get_jwt_identity()

    cart_items = CartItem.query.filter_by(user_id=user_id).all()

    return [
        {
            "product_id": item.product.id,
            "name": item.product.name,
            "price": item.product.price,
            "quantity": item.quantity
        }
        for item in cart_items
    ], 200
