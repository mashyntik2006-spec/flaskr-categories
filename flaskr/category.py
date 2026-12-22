"""Category management module.

Provides a directory of categories with create and rename operations.
Deletion is forbidden while any post is linked to the category.
"""

from flask import Blueprint
from flask import flash
from flask import redirect
from flask import render_template
from flask import request
from flask import url_for
from werkzeug.exceptions import abort

from .auth import login_required
from .db import get_db

bp = Blueprint("category", __name__, url_prefix="/category")


def get_category(id):
    """Return a category by id or abort with 404."""
    category = (
        get_db()
        .execute("SELECT id, name FROM category WHERE id = ?", (id,))
        .fetchone()
    )
    if category is None:
        abort(404, f"Category id {id} doesn't exist.")
    return category


def count_posts(category_id):
    """Return how many posts belong to the given category."""
    row = (
        get_db()
        .execute(
            "SELECT COUNT(*) AS cnt FROM post WHERE category_id = ?",
            (category_id,),
        )
        .fetchone()
    )
    return row["cnt"]


@bp.route("/")
@login_required
def index():
    """List all categories with post counts."""
    db = get_db()
    categories = db.execute(
        "SELECT c.id, c.name, COUNT(p.id) AS post_count"
        " FROM category c"
        " LEFT JOIN post p ON p.category_id = c.id"
        " GROUP BY c.id"
        " ORDER BY c.name"
    ).fetchall()
    return render_template("category/index.html", categories=categories)


@bp.route("/create", methods=("GET", "POST"))
@login_required
def create():
    """Create a new category."""
    if request.method == "POST":
        name = (request.form.get("name") or "").strip()
        error = None

        if not name:
            error = "Name is required."
        else:
            db = get_db()
            existing = db.execute(
                "SELECT id FROM category WHERE name = ?", (name,)
            ).fetchone()
            if existing is not None:
                error = f"Category «{name}» already exists."

        if error is not None:
            flash(error)
        else:
            db = get_db()
            db.execute("INSERT INTO category (name) VALUES (?)", (name,))
            db.commit()
            flash(f"Category «{name}» created.")
            return redirect(url_for("category.index"))

    return render_template("category/create.html")


@bp.route("/<int:id>/rename", methods=("GET", "POST"))
@login_required
def rename(id):
    """Rename an existing category."""
    category = get_category(id)

    if request.method == "POST":
        name = (request.form.get("name") or "").strip()
        error = None

        if not name:
            error = "Name is required."
        else:
            db = get_db()
            existing = db.execute(
                "SELECT id FROM category WHERE name = ? AND id != ?",
                (name, id),
            ).fetchone()
            if existing is not None:
                error = f"Category «{name}» already exists."

        if error is not None:
            flash(error)
        else:
            db = get_db()
            db.execute(
                "UPDATE category SET name = ? WHERE id = ?", (name, id)
            )
            db.commit()
            flash(f"Category renamed to «{name}».")
            return redirect(url_for("category.index"))

    return render_template("category/rename.html", category=category)


@bp.route("/<int:id>/delete", methods=("POST",))
@login_required
def delete(id):
    """Delete a category only if no posts are linked to it."""
    category = get_category(id)
    n = count_posts(id)

    if n > 0:
        flash(
            f"Cannot delete «{category['name']}»: "
            f"{n} post(s) still belong to it."
        )
        return redirect(url_for("category.index"))

    db = get_db()
    db.execute("DELETE FROM category WHERE id = ?", (id,))
    db.commit()
    flash(f"Category «{category['name']}» deleted.")
    return redirect(url_for("category.index"))
