from flask import Blueprint, request
from flask_jwt_extended import jwt_required, get_jwt_identity, get_jwt
from app.extensions import db
from app.models.order import Order
from app.models.order_item import OrderItem
from app.models.cart import CartItem
from app.models.product import Product
from app.services.payment_service import process_payment
from app.utils.decorators import role_required
from app.utils.constants import VALID_TRANSITIONS
import logging

orders_bp = Blueprint("orders", __name__, url_prefix="/orders")



# 🧾 Create Order from Cart
@orders_bp.route("/", methods=["POST"])
@jwt_required()
def create_order():
    user_id = get_jwt_identity()
    data = request.get_json()

    # Duplicate order protection
    if Order.query.filter_by(idempotency_key=data["idempotency_key"]).first():
        return {"message": "Order already processed"}, 200

    cart_items = CartItem.query.filter_by(user_id=user_id).all()

    if not cart_items:
        return {"error": "Cart is empty"}, 400

    try:
        order = Order(
            user_id=user_id,
            status="Pending",
            idempotency_key=data["idempotency_key"]
        )

        db.session.add(order)
        db.session.flush()

        total = 0

        for item in cart_items:
            total += item.product.price * item.quantity

            order_item = OrderItem(
                order_id=order.id,
                product_id=item.product.id,
                quantity=item.quantity
            )
            db.session.add(order_item)

        order.total_amount = total

        # Clear cart
        for item in cart_items:
            db.session.delete(item)

        db.session.commit()

        logging.info(f"Order {order.id} created")

        return {"message": "Order created", "order_id": order.id}, 201

    except Exception as e:
        db.session.rollback()
        return {"error": str(e)}, 400
@orders_bp.route("/<int:order_id>/pay", methods=["POST"])
@jwt_required()
def pay_order(order_id):
    user_id = int(get_jwt_identity())   # ensure int
    order = Order.query.get_or_404(order_id)

    if order.user_id != user_id:
        return {"error": "Unauthorized"}, 403

    if order.status != "Pending":
        return {"error": "Invalid state transition"}, 400

    try:
        # Check stock
        for item in order.items:
            if item.product.stock < item.quantity:
                return {"error": "Insufficient stock"}, 400

        # Reduce stock
        for item in order.items:
            item.product.stock -= item.quantity

        payment = process_payment(order.id, order.total_amount)

        if payment["status"] == "success":
            order.status = "Paid"
            db.session.commit()
            logging.info(f"Order {order.id} paid successfully")
            return {"message": "Payment successful"}, 200
        else:
            db.session.rollback()
            return {"error": "Payment failed"}, 400

    except Exception as e:
        db.session.rollback()
        return {"error": str(e)}, 400

@orders_bp.route("/<int:order_id>/status", methods=["PUT"])
@jwt_required()
@role_required("Admin", "Seller")
def update_status(order_id):
    order = Order.query.get_or_404(order_id)
    data = request.get_json()
    new_status = data["status"]

    if new_status not in VALID_TRANSITIONS.get(order.status, []):
        return {"error": "Invalid state transition"}, 400

    order.status = new_status
    db.session.commit()

    logging.info(f"Order {order.id} updated to {new_status}")

    return {"message": "Status updated"}, 200
@orders_bp.route("/", methods=["GET"])
@jwt_required()
def order_history():
    user_id = get_jwt_identity()
    claims = get_jwt()

    if claims["role"] == "Customer":
        orders = Order.query.filter_by(user_id=user_id).all()
    else:
        orders = Order.query.all()

    return [
        {
            "order_id": o.id,
            "status": o.status,
            "total": o.total_amount
        }
        for o in orders
    ], 200
