from flask import Blueprint, render_template, request
from backend.category.category_service import CategoryService

category_bp = Blueprint("category", __name__)
category_service = CategoryService()


@category_bp.route("/categories", methods=["GET"])
def categories():
	category_id = request.args.get("category_id", type=int)
	page_data = category_service.get_category_page_data(category_id)
	return render_template(
		"categories.html",
		project_name="STORE Place",
		categories=page_data["categories"],
		selected_category=page_data["selected_category"],
		products=page_data["products"],
	)