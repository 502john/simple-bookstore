"""Bookstore web app: a small JSON API over bookstore.db, plus the static website.

Start it with:  python app/app.py   then open http://127.0.0.1:8000
"""

import sqlite3
from contextlib import contextmanager
from pathlib import Path

import uvicorn
from fastapi import FastAPI, HTTPException
from fastapi.responses import JSONResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, Field

from queries import QUERIES

APP_FOLDER = Path(__file__).parent
DB_PATH = APP_FOLDER.parent / "bookstore.db"  # built by db_lab.ipynb; tests point this at a copy

app = FastAPI(title="CS331 Bookstore")


# ---------------------------------------------------------------- database helpers

@contextmanager
def open_db():
    """Open the database, save changes if everything worked, and always close it."""
    if not DB_PATH.exists():
        raise RuntimeError(f"{DB_PATH} not found. Run db_lab.ipynb first to build it.")
    db = sqlite3.connect(DB_PATH)
    db.row_factory = sqlite3.Row  # rows act like dicts: row["title"]
    db.execute("PRAGMA foreign_keys = ON")
    try:
        with db:  # commits on success, rolls back on error
            yield db
    finally:
        db.close()


def read_all(sql, params=()):
    with open_db() as db:
        return [dict(row) for row in db.execute(sql, params)]


def read_one(sql, params=()):
    rows = read_all(sql, params)
    return rows[0] if rows else None


@app.middleware("http")
async def always_check_for_new_files(request, call_next):
    """Make the browser ask for the latest HTML, CSS and JS every time, so code changes show up on refresh."""
    response = await call_next(request)
    response.headers["Cache-Control"] = "no-cache"
    return response


@app.exception_handler(sqlite3.IntegrityError)
def bad_data(request, error):
    """A CHECK, NOT NULL or foreign key rule in the schema rejected the data."""
    return JSONResponse(status_code=400, content={"detail": f"The database rejected this: {error}"})


# ---------------------------------------------------------------- books

BOOK_SELECT = "SELECT ISBN, title, price, publicationYear, stockQuantity FROM BOOK"


def add_authors_and_categories(book):
    """Attach the book's authors and categories as lists.

    WRITTEN_BY and BOOK_CATEGORY store one row per pair, so a book can have several of each.
    """
    book["authors"] = read_all("""
        SELECT a.authorID, a.authorName
        FROM WRITTEN_BY AS w JOIN AUTHOR AS a ON a.authorID = w.authorID
        WHERE w.ISBN = ? ORDER BY a.authorName
    """, (book["ISBN"],))
    book["categories"] = read_all("""
        SELECT c.categoryID, c.categoryName
        FROM BOOK_CATEGORY AS bc JOIN CATEGORY AS c ON c.categoryID = bc.categoryID
        WHERE bc.ISBN = ? ORDER BY c.categoryName
    """, (book["ISBN"],))
    return book


class BookForm(BaseModel):
    """What the Add / Edit form sends."""
    title: str
    authorIDs: list[int] = Field(min_length=1)
    categoryIDs: list[int] = Field(min_length=1)
    publicationYear: int
    price: float
    stockQuantity: int


class NewBook(BookForm):
    ISBN: str


@app.get("/api/books")
def list_books():
    return [add_authors_and_categories(book) for book in read_all(BOOK_SELECT + " ORDER BY title")]


@app.get("/api/books/{isbn}")
def get_book(isbn: str):
    book = read_one(BOOK_SELECT + " WHERE ISBN = ?", (isbn,))
    if book is None:
        raise HTTPException(404, "Book not found")
    add_authors_and_categories(book)
    book["reviews"] = read_all("""
        SELECT cu.name, r.userComment
        FROM REVIEW AS r
        JOIN CUSTOMER AS cu ON cu.customerID = r.customerID
        WHERE r.ISBN = ?
        ORDER BY cu.name
    """, (isbn,))
    return book


def save_authors_and_categories(db, isbn, book):
    """Replace the book's WRITTEN_BY and BOOK_CATEGORY rows with one row per checked box."""
    db.execute("DELETE FROM WRITTEN_BY WHERE ISBN = ?", (isbn,))
    db.execute("DELETE FROM BOOK_CATEGORY WHERE ISBN = ?", (isbn,))
    for author_id in book.authorIDs:
        db.execute("INSERT INTO WRITTEN_BY (authorID, ISBN) VALUES (?, ?)", (author_id, isbn))
    for category_id in book.categoryIDs:
        db.execute("INSERT INTO BOOK_CATEGORY (categoryID, ISBN) VALUES (?, ?)", (category_id, isbn))


@app.post("/api/books", status_code=201)
def create_book(book: NewBook):
    if read_one("SELECT ISBN FROM BOOK WHERE ISBN = ?", (book.ISBN,)):
        raise HTTPException(409, "A book with this ISBN already exists")
    with open_db() as db:
        db.execute(
            "INSERT INTO BOOK (ISBN, title, publicationYear, price, stockQuantity) VALUES (?, ?, ?, ?, ?)",
            (book.ISBN, book.title, book.publicationYear, book.price, book.stockQuantity),
        )
        save_authors_and_categories(db, book.ISBN, book)
    return get_book(book.ISBN)


@app.put("/api/books/{isbn}")
def update_book(isbn: str, book: BookForm):
    get_book(isbn)  # 404 if it doesn't exist
    with open_db() as db:
        db.execute(
            "UPDATE BOOK SET title = ?, publicationYear = ?, price = ?, stockQuantity = ? WHERE ISBN = ?",
            (book.title, book.publicationYear, book.price, book.stockQuantity, isbn),
        )
        save_authors_and_categories(db, isbn, book)
    return get_book(isbn)


@app.delete("/api/books/{isbn}", status_code=204)
def delete_book(isbn: str):
    get_book(isbn)  # 404 if it doesn't exist
    # ON DELETE CASCADE would silently remove this book's orders and reviews, so refuse instead.
    if read_one("SELECT 1 FROM CONTAINS WHERE ISBN = ? UNION SELECT 1 FROM REVIEW WHERE ISBN = ?", (isbn, isbn)):
        raise HTTPException(409, "This book has orders or reviews, so it can't be deleted.")
    with open_db() as db:
        # Its WRITTEN_BY, BOOK_CATEGORY and MANAGES_BOOKS rows go too (ON DELETE CASCADE).
        db.execute("DELETE FROM BOOK WHERE ISBN = ?", (isbn,))


# ---------------------------------------------------------------- dropdown lists

@app.get("/api/authors")
def list_authors():
    return read_all("SELECT authorID, authorName FROM AUTHOR ORDER BY authorName")


@app.get("/api/categories")
def list_categories():
    return read_all("SELECT categoryID, categoryName FROM CATEGORY ORDER BY categoryName")


# ---------------------------------------------------------------- Admin FAQ (the 10 report queries)

@app.get("/api/reports")
def list_reports():
    return [{"id": number, "question": q["question"]} for number, q in enumerate(QUERIES, start=1)]


def as_table(cursor):
    """Turn query results into {"columns": [...], "rows": [[...], ...]} for the website."""
    return {"columns": [column[0] for column in cursor.description], "rows": [list(row) for row in cursor]}


@app.get("/api/reports/{number}")
def run_report(number: int):
    if not 1 <= number <= len(QUERIES):
        raise HTTPException(404, "No question with that number")
    query = QUERIES[number - 1]
    with open_db() as db:
        table = as_table(db.execute(query["sql"]))
    return {"question": query["question"], "sql": query["sql"].strip(), **table}


# ---------------------------------------------------------------- Admin 2 · Database (view any table)

@app.get("/api/tables")
def list_tables():
    rows = read_all("SELECT name FROM sqlite_master WHERE type = 'table' AND name NOT LIKE 'sqlite_%' ORDER BY name")
    return [row["name"] for row in rows]


@app.get("/api/tables/{name}")
def get_table(name: str):
    # Only real table names are allowed, so the name is safe to put into the SQL.
    if name not in list_tables():
        raise HTTPException(404, "No table with that name")
    with open_db() as db:
        return as_table(db.execute(f"SELECT * FROM {name}"))


# ---------------------------------------------------------------- website (registered last so /api wins)

app.mount("/", StaticFiles(directory=APP_FOLDER / "static", html=True), name="static")


if __name__ == "__main__":
    uvicorn.run(app, host="127.0.0.1", port=8000)
