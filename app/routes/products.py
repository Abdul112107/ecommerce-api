from flask import Blueprint, request
from flask_jwt_extended import jwt_required
from app.extensions import db
from app.models.product import Product
from app.utils.decorators import role_required

products_bp = Blueprint("products", __name__)

@products_bp.route("/", methods=["POST"])
@jwt_required()
@role_required("Admin", "Seller")
def create_product():
    data = request.get_json()

    product = Product(
        name=data["name"],
        price=data["price"],
        stock=data["stock"],
        category_id=data["category_id"]
    )

    db.session.add(product)
    db.session.commit()

    return {"message": "Product created"}, 201


@products_bp.route("/", methods=["GET"])
def list_products():
    page = request.args.get("page", 1, type=int)
    per_page = request.args.get("per_page", 10, type=int)

    products = Product.query.paginate(page=page, per_page=per_page)

    return {
        "total": products.total,
        "pages": products.pages,
        "current_page": products.page,
        "data": [
            {
                "id": p.id,
                "name": p.name,
                "price": p.price,
                "stock": p.stock
            }
            for p in products.items
        ]
    }, 200


@products_bp.route("/<int:id>", methods=["PUT"])
@jwt_required()
@role_required("Admin", "Seller")
def update_product(id):
    product = Product.query.get_or_404(id)
    data = request.get_json()

    product.name = data["name"]
    product.price = data["price"]
    product.stock = data["stock"]

    db.session.commit()

    return {"message": "Product updated"}, 200


@products_bp.route("/<int:id>", methods=["DELETE"])
@jwt_required()
@role_required("Admin")
def delete_product(id):
    product = Product.query.get_or_404(id)
    db.session.delete(product)
    db.session.commit()

    return {"message": "Product deleted"}, 200
