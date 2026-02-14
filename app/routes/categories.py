from flask import Blueprint, request, jsonify
from flask_jwt_extended import jwt_required
from app.extensions import db
from app.models.category import Category
from app.utils.decorators import role_required

categories_bp = Blueprint("categories", __name__, url_prefix="/categories")


# Create Category (Admin & Seller)
@categories_bp.route("/", methods=["POST"])
@jwt_required()
@role_required("Admin", "Seller")
def create_category():
    data = request.get_json()

    if not data or not data.get("name"):
        return jsonify({"error": "Category name is required"}), 400

    existing = Category.query.filter_by(name=data["name"]).first()
    if existing:
        return jsonify({"error": "Category already exists"}), 400

    category = Category(name=data["name"])
    db.session.add(category)
    db.session.commit()

    return jsonify({
        "message": "Category created successfully",
        "id": category.id,
        "name": category.name
    }), 201


# Get Categories
@categories_bp.route("/", methods=["GET"])
@jwt_required()
def get_categories():
    categories = Category.query.all()

    return jsonify([
        {"id": c.id, "name": c.name}
        for c in categories
    ]), 200


# Update Category (Admin only)
@categories_bp.route("/<int:id>", methods=["PUT"])
@jwt_required()
@role_required("Admin")
def update_category(id):
    category = Category.query.get_or_404(id)

    data = request.get_json()
    if not data or not data.get("name"):
        return jsonify({"error": "Category name is required"}), 400

    category.name = data["name"]
    db.session.commit()

    return jsonify({
        "message": "Category updated successfully",
        "id": category.id,
        "name": category.name
    }), 200


# Delete Category (Admin only)
@categories_bp.route("/<int:id>", methods=["DELETE"])
@jwt_required()
@role_required("Admin")
def delete_category(id):
    category = Category.query.get_or_404(id)

    db.session.delete(category)
    db.session.commit()

    return jsonify({"message": "Category deleted successfully"}), 200
