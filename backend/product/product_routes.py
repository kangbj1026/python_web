from flask import Blueprint, render_template
from backend.product.product_service import ProductService

product_bp = Blueprint("product", __name__, url_prefix="/products")
product_service = ProductService()


@product_bp.route("/", methods=["GET"])
def product_list():
	products = product_service.get_all_products()
	return render_template("products.html", products=products)


@product_bp.route("/<int:product_id>", methods=["GET"])
def product_detail(product_id: int):
	product = product_service.get_product_detail(product_id)
	return render_template("product_detail.html", product=product)