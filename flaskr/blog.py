from flask import Blueprint
from flask import flash
from flask import g
from flask import redirect
from flask import render_template
from flask import request
from flask import url_for
from werkzeug.exceptions import abort

from .auth import login_required
from .db import get_db

bp = Blueprint("blog", __name__)


@bp.route("/")
def index():
    """Show all the posts, most recent first. Optionally filter by category."""
    db = get_db()
    category_id = request.args.get("category", type=int)

    query = (
        "SELECT p.id, title, body, created, author_id, username,"
        " p.category_id, c.name AS category_name"
        " FROM post p"
        " JOIN user u ON p.author_id = u.id"
        " LEFT JOIN category c ON p.category_id = c.id"
    )
    params = ()

    if category_id is not None:
        query += " WHERE p.category_id = ?"
        params = (category_id,)

    query += " ORDER BY created DESC"

    posts = db.execute(query, params).fetchall()
    categories = db.execute("SELECT id, name FROM category ORDER BY name").fetchall()

    return render_template(
        "blog/index.html",
        posts=posts,
        categories=categories,
        selected_category=category_id,
    )


def get_post(id, check_author=True):
    """Get a post and its author by id.

    Checks that the id exists and optionally that the current user is
    the author.

    :param id: id of post to get
    :param check_author: require the current user to be the author
    :return: the post with author information
    :raise 404: if a post with the given id doesn't exist
    :raise 403: if the current user isn't the author
    """
    post = (
        get_db()
        .execute(
            "SELECT p.id, title, body, created, author_id, username,"
            " p.category_id, c.name AS category_name"
            " FROM post p"
            " JOIN user u ON p.author_id = u.id"
            " LEFT JOIN category c ON p.category_id = c.id"
            " WHERE p.id = ?",
            (id,),
        )
        .fetchone()
    )

    if post is None:
        abort(404, f"Post id {id} doesn't exist.")

    if check_author and post["author_id"] != g.user["id"]:
        abort(403)

    return post


def get_categories():
    """Return all categories ordered by name."""
    return get_db().execute("SELECT id, name FROM category ORDER BY name").fetchall()


@bp.route("/create", methods=("GET", "POST"))
@login_required
def create():
    """Create a new post for the current user."""
    categories = get_categories()

    if request.method == "POST":
        title = request.form["title"]
        body = request.form["body"]
        category_id = request.form.get("category_id") or None
        error = None

        if not title:
            error = "Title is required."

        if category_id is not None:
            try:
                category_id = int(category_id)
            except ValueError:
                error = "Invalid category."
                category_id = None

        if error is not None:
            flash(error)
        else:
            db = get_db()
            db.execute(
                "INSERT INTO post (title, body, author_id, category_id)"
                " VALUES (?, ?, ?, ?)",
                (title, body, g.user["id"], category_id),
            )
            db.commit()
            return redirect(url_for("blog.index"))

    return render_template("blog/create.html", categories=categories)


@bp.route("/<int:id>/update", methods=("GET", "POST"))
@login_required
def update(id):
    """Update a post if the current user is the author."""
    post = get_post(id)
    categories = get_categories()

    if request.method == "POST":
        title = request.form["title"]
        body = request.form["body"]
        category_id = request.form.get("category_id") or None
        error = None

        if not title:
            error = "Title is required."

        if category_id is not None:
            try:
                category_id = int(category_id)
            except ValueError:
                error = "Invalid category."
                category_id = None

        if error is not None:
            flash(error)
        else:
            db = get_db()
            db.execute(
                "UPDATE post SET title = ?, body = ?, category_id = ?"
                " WHERE id = ?",
                (title, body, category_id, id),
            )
            db.commit()
            return redirect(url_for("blog.index"))

    return render_template(
        "blog/update.html", post=post, categories=categories
    )


@bp.route("/<int:id>/delete", methods=("POST",))
@login_required
def delete(id):
    """Delete a post.

    Ensures that the post exists and that the logged in user is the
    author of the post.
    """
    get_post(id)
    db = get_db()
    db.execute("DELETE FROM post WHERE id = ?", (id,))
    db.commit()
    return redirect(url_for("blog.index"))
