"""Tests for the categories module."""

import pytest
from flaskr.db import get_db


def test_category_index_requires_login(client):
    response = client.get("/category/")
    assert response.headers["Location"] == "/auth/login"


def test_create_category(client, auth, app):
    auth.login()
    assert client.get("/category/create").status_code == 200

    response = client.post("/category/create", data={"name": "News"})
    assert response.headers["Location"] == "/category/"

    with app.app_context():
        row = get_db().execute(
            "SELECT * FROM category WHERE name = 'News'"
        ).fetchone()
        assert row is not None


def test_create_rejects_empty_and_duplicate(client, auth, app):
    auth.login()
    client.post("/category/create", data={"name": "Tech"})

    # empty
    response = client.post("/category/create", data={"name": "  "})
    assert b"Name is required" in response.data

    # duplicate
    response = client.post("/category/create", data={"name": "Tech"})
    assert b"already exists" in response.data


def test_rename_category(client, auth, app):
    auth.login()
    client.post("/category/create", data={"name": "Old"})

    with app.app_context():
        cat_id = get_db().execute(
            "SELECT id FROM category WHERE name = 'Old'"
        ).fetchone()["id"]

    response = client.post(
        f"/category/{cat_id}/rename", data={"name": "New"}
    )
    assert response.headers["Location"] == "/category/"

    with app.app_context():
        row = get_db().execute(
            "SELECT name FROM category WHERE id = ?", (cat_id,)
        ).fetchone()
        assert row["name"] == "New"


def test_delete_blocked_when_posts_exist(client, auth, app):
    auth.login()
    client.post("/category/create", data={"name": "Science"})

    with app.app_context():
        db = get_db()
        cat_id = db.execute(
            "SELECT id FROM category WHERE name = 'Science'"
        ).fetchone()["id"]
        # create a post linked to this category
        db.execute(
            "INSERT INTO post (title, body, author_id, category_id)"
            " VALUES ('T', 'B', 1, ?)",
            (cat_id,),
        )
        db.commit()

    response = client.post(f"/category/{cat_id}/delete", follow_redirects=True)
    assert b"Cannot delete" in response.data

    with app.app_context():
        still_there = get_db().execute(
            "SELECT id FROM category WHERE id = ?", (cat_id,)
        ).fetchone()
        assert still_there is not None


def test_delete_allowed_when_empty(client, auth, app):
    auth.login()
    client.post("/category/create", data={"name": "EmptyCat"})

    with app.app_context():
        cat_id = get_db().execute(
            "SELECT id FROM category WHERE name = 'EmptyCat'"
        ).fetchone()["id"]

    response = client.post(f"/category/{cat_id}/delete")
    assert response.headers["Location"] == "/category/"

    with app.app_context():
        gone = get_db().execute(
            "SELECT id FROM category WHERE id = ?", (cat_id,)
        ).fetchone()
        assert gone is None


def test_post_with_category(client, auth, app):
    auth.login()
    client.post("/category/create", data={"name": "Sports"})

    with app.app_context():
        cat_id = get_db().execute(
            "SELECT id FROM category WHERE name = 'Sports'"
        ).fetchone()["id"]

    response = client.post(
        "/create",
        data={"title": "Match", "body": "…", "category_id": str(cat_id)},
    )
    assert response.headers["Location"] == "/"

    with app.app_context():
        post = get_db().execute(
            "SELECT category_id FROM post WHERE title = 'Match'"
        ).fetchone()
        assert post["category_id"] == cat_id


def test_index_filter_by_category(client, auth, app):
    auth.login()
    client.post("/category/create", data={"name": "A"})
    client.post("/category/create", data={"name": "B"})

    with app.app_context():
        db = get_db()
        a_id = db.execute(
            "SELECT id FROM category WHERE name = 'A'"
        ).fetchone()["id"]
        b_id = db.execute(
            "SELECT id FROM category WHERE name = 'B'"
        ).fetchone()["id"]
        db.execute(
            "INSERT INTO post (title, body, author_id, category_id)"
            " VALUES ('Post A', 'x', 1, ?)",
            (a_id,),
        )
        db.execute(
            "INSERT INTO post (title, body, author_id, category_id)"
            " VALUES ('Post B', 'y', 1, ?)",
            (b_id,),
        )
        db.commit()

    # filter A
    response = client.get(f"/?category={a_id}")
    assert b"Post A" in response.data
    assert b"Post B" not in response.data

    # all
    response = client.get("/")
    assert b"Post A" in response.data
    assert b"Post B" in response.data
