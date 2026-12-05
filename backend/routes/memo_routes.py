from backend.services.memo_service import MemoService
from flask import Blueprint, redirect, render_template, request, url_for

memo_bp = Blueprint("memo", __name__)
memo_service = MemoService()


@memo_bp.route("/memos", methods=["GET"])
def memos_index():
  """메모 목록 및 작성 화면 렌더링"""
  memos = memo_service.get_all_memos()
  error_message = request.args.get("error")
  return render_template(
      "memos_index.html",
      project_name="python_web",
      memos=memos,
      error_message=error_message,
  )


@memo_bp.route("/memos", methods=["POST"])
def create_memo():
  """새 메모 등록 처리"""
  title = request.form.get("title", "")
  content = request.form.get("content", "")

  try:
    memo_service.create_memo(title, content)
    return redirect(url_for("memo.memos_index"))
  except ValueError as err:
    return redirect(url_for("memo.memos_index", error=str(err)))


@memo_bp.route("/memos/<int:memo_id>/edit", methods=["GET"])
def edit_memo_form(memo_id: int):
  """메모 수정 화면 렌더링"""
  try:
    memo = memo_service.get_memo(memo_id)
    return render_template("edit_memo.html", memo=memo)
  except ValueError as err:
    return redirect(url_for("memo.memos_index", error=str(err)))


@memo_bp.route("/memos/<int:memo_id>/edit", methods=["POST"])
def update_memo(memo_id: int):
  """메모 수정 저장 처리"""
  title = request.form.get("title", "")
  content = request.form.get("content", "")

  try:
    memo_service.update_memo(memo_id, title, content)
    return redirect(url_for("memo.memos_index"))
  except ValueError as err:
    return redirect(url_for("memo.memos_index", error=str(err)))


@memo_bp.route("/memos/<int:memo_id>/delete", methods=["POST"])
def delete_memo(memo_id: int):
  """메모 삭제 처리"""
  try:
    memo_service.delete_memo(memo_id)
    return redirect(url_for("memo.memos_index"))
  except ValueError as err:
    return redirect(url_for("memo.memos_index", error=str(err)))