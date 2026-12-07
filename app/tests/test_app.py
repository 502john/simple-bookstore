"""Tests for the bookstore API.

Each test gets its own fresh database, built from db_lab.ipynb by build_db.py.
The real bookstore.db is never touched.

Run from the repo root:  .venv/bin/pytest
"""

import re
import sqlite3

import pytest
from fastapi.testclient import TestClient

import app as bookstore
import build_db


@pytest.fixture
def client(tmp_path):
    test_db = tmp_path / "test.db"
    build_db.build(test_db)
    bookstore.DB_PATH = test_db
    return TestClient(bookstore.app)


NEW_BOOK = {
    "ISBN": "9780000000001",
    "title": "Test Book",
    "authorIDs": [2],
    "categoryIDs": [6],
    "publicationYear": 2025,
    "price": 9.99,
    "stockQuantity": 3,
}


def names(items, key):
    """['Mystery', 'Thriller'] from [{'categoryName': 'Mystery', ...}, ...]"""
    return [item[key] for item in items]


# ---------------------------------------------------------------- read

def test_list_books(client):
    books = client.get("/api/books").json()
    assert [b["title"] for b in books] == ["A Map of Nowhere", "Beyond the Pines", "Midnight Train", "The Last Lighthouse"]
    assert names(books[2]["authors"], "authorName") == ["Miles Bennett"]
    assert names(books[2]["categories"], "categoryName") == ["Mystery"]


def test_get_book_with_reviews(client):
    book = client.get("/api/books/9780306406158").json()
    assert book["title"] == "Midnight Train"
    assert book["reviews"] == [{"name": "Jordan Reed", "userComment": "fast read but i guessed the ending"}]


def test_missing_book_is_404(client):
    assert client.get("/api/books/nope").status_code == 404


def test_dropdown_lists(client):
    assert [a["authorName"] for a in client.get("/api/authors").json()] == [
        "Clara Fraser", "Miles Bennett", "Rowan Hayes", "Sofia Marquez"]
    assert len(client.get("/api/categories").json()) == 6


# ---------------------------------------------------------------- create / update / delete

def test_create_book(client):
    response = client.post("/api/books", json=NEW_BOOK)
    assert response.status_code == 201
    book = client.get("/api/books/9780000000001").json()
    assert names(book["authors"], "authorName") == ["Miles Bennett"]
    assert names(book["categories"], "categoryName") == ["Romance"]


def test_create_duplicate_isbn_is_409(client):
    assert client.post("/api/books", json={**NEW_BOOK, "ISBN": "9780306406158"}).status_code == 409


def test_create_rejects_bad_price(client):
    response = client.post("/api/books", json={**NEW_BOOK, "price": 0})
    assert response.status_code == 400
    assert client.get("/api/books/9780000000001").status_code == 404  # nothing half-saved


def test_create_rejects_unknown_author(client):
    assert client.post("/api/books", json={**NEW_BOOK, "authorIDs": [999]}).status_code == 400
    assert client.get("/api/books/9780000000001").status_code == 404


def test_update_book(client):
    changes = {**NEW_BOOK, "title": "Midnight Train (Revised)", "authorIDs": [3], "categoryIDs": [7], "price": 21.5}
    del changes["ISBN"]
    assert client.put("/api/books/9780306406158", json=changes).status_code == 200
    book = client.get("/api/books/9780306406158").json()
    assert book["title"] == "Midnight Train (Revised)"
    assert names(book["authors"], "authorName") == ["Clara Fraser"]
    assert names(book["categories"], "categoryName") == ["Biography"]
    assert book["price"] == 21.5


def test_book_with_two_categories_and_two_authors_is_listed_once(client):
    """The junction tables allow many per book; the app shows the book once with all of them."""
    client.post("/api/books", json={**NEW_BOOK, "authorIDs": [2, 3], "categoryIDs": [2, 4]})
    books = [b for b in client.get("/api/books").json() if b["ISBN"] == "9780000000001"]
    assert len(books) == 1
    assert names(books[0]["authors"], "authorName") == ["Clara Fraser", "Miles Bennett"]
    assert names(books[0]["categories"], "categoryName") == ["Mystery", "Thriller"]


def test_update_keeps_every_checked_category(client):
    changes = {**NEW_BOOK, "title": "Midnight Train", "categoryIDs": [2, 4]}
    del changes["ISBN"]
    client.put("/api/books/9780306406158", json=changes)
    book = client.get("/api/books/9780306406158").json()
    assert names(book["categories"], "categoryName") == ["Mystery", "Thriller"]


def test_book_needs_at_least_one_author_and_category(client):
    assert client.post("/api/books", json={**NEW_BOOK, "authorIDs": []}).status_code == 422
    assert client.post("/api/books", json={**NEW_BOOK, "categoryIDs": []}).status_code == 422
    assert client.get("/api/books/9780000000001").status_code == 404


def test_delete_book_without_orders_or_reviews(client):
    assert client.delete("/api/books/9780306406161").status_code == 204  # A Map of Nowhere
    assert client.get("/api/books/9780306406161").status_code == 404


def test_delete_book_with_orders_is_409(client):
    response = client.delete("/api/books/9780306406158")  # Midnight Train
    assert response.status_code == 409
    assert response.json()["detail"] == "This book has orders or reviews, so it can't be deleted."
    assert client.get("/api/books/9780306406158").status_code == 200


def test_delete_book_with_reviews_only_is_409(client):
    client.post("/api/books", json=NEW_BOOK)
    db = sqlite3.connect(bookstore.DB_PATH)
    db.execute("INSERT INTO REVIEW (customerID, ISBN, userComment, rating) VALUES (2, '9780000000001', 'ok', 3)")
    db.commit()
    db.close()
    response = client.delete("/api/books/9780000000001")
    assert response.status_code == 409
    assert response.json()["detail"] == "This book has orders or reviews, so it can't be deleted."


# ---------------------------------------------------------------- Admin FAQ (the 10 report queries)

EXPECTED_ANSWERS = {
    1: [["delivered", 1], ["pending", 1], ["shipped", 2]],
    2: [["shipped", 2]],
    3: [["9780306406159", "The Last Lighthouse", 2022], ["9780306406160", "Beyond the Pines", 2023],
        ["9780306406161", "A Map of Nowhere", 2024]],
    4: [[1, "Maya Chen"], [2, "Jordan Reed"]],
    5: [[1, "Maya Chen", "maya.chen@example.com", "Midnight Train", 1, 14.99],
        [2, "Jordan Reed", "jordan.reed@example.com", "Midnight Train", 1, 19.99],
        [3, "Priya Patel", "priya.patel@example.com", "The Last Lighthouse", 1, 24.99],
        [4, "Luis Rivera", "luis.rivera@example.com", "Beyond the Pines", 1, 12.99]],
    6: [["Midnight Train", 2, 34.98], ["The Last Lighthouse", 1, 24.99], ["Beyond the Pines", 1, 12.99]],
    7: [["9780306406161", "A Map of Nowhere"]],
    8: [[4, "admin_4"], [5, "admin_5"]],
    9: [["Historical Fiction", 1, 5.0], ["Thriller", 1, 4.0], ["Mystery", 1, 3.5]],
    10: [[2, "Jordan Reed", "123 Sesame Street", "PO Box 210"], [4, "Luis Rivera", "123 Sesame Street", "500 Broad Street"]],
}


def test_report_list_has_10_questions(client):
    reports = client.get("/api/reports").json()
    assert [r["id"] for r in reports] == list(range(1, 11))
    assert all(r["question"].endswith("?") for r in reports)


@pytest.mark.parametrize("number", range(1, 11))
def test_report_answers(client, number):
    assert client.get(f"/api/reports/{number}").json()["rows"] == EXPECTED_ANSWERS[number]


def test_queries_match_the_notebook():
    """queries.py must use the same SQL as the notebook's QUERIES section."""
    notebook_queries = re.findall(r'show\("""(.*?)"""\)', build_db.notebook_code(), re.DOTALL)
    flatten = lambda sql: " ".join(sql.split())
    notebook_queries = [flatten(q) for q in notebook_queries]
    for query in bookstore.QUERIES:
        assert flatten(query["sql"]) in notebook_queries, query["question"]


def test_missing_report_is_404(client):
    assert client.get("/api/reports/11").status_code == 404


# ---------------------------------------------------------------- Admin 2 · Database (view any table)

def test_list_tables(client):
    assert client.get("/api/tables").json() == [
        "ADMINISTRATOR", "AUTHOR", "BOOK", "BOOK_CATEGORY", "CATEGORY", "CONTAINS", "CUSTOMER",
        "CUSTOMER_ORDER", "MANAGES_BOOKS", "MANAGES_ORDERS", "PAYMENT_RECORD", "REVIEW", "WRITTEN_BY"]


def test_get_table(client):
    table = client.get("/api/tables/CONTAINS").json()
    assert table["columns"] == ["orderID", "ISBN", "quantity", "unitPriceAtPurchase"]
    assert len(table["rows"]) == 4


@pytest.mark.parametrize("name", ["NOPE", "BOOK; DROP TABLE BOOK", "sqlite_master"])
def test_only_real_tables_can_be_viewed(client, name):
    assert client.get(f"/api/tables/{name}").status_code == 404
    assert len(client.get("/api/books").json()) == 4


# ---------------------------------------------------------------- website

def test_home_page_is_served(client):
    response = client.get("/")
    assert response.status_code == 200
    assert "CS331 Bookstore" in response.text
