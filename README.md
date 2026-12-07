# CS331 Bookstore

![The bookshelf](report/screenshots/1-bookshelf.png)

An online bookstore on top of a 13-table SQLite database. Shoppers browse a shelf of books and open each one to read its reviews.
Admins add, edit and delete books, look through any table read-only, and run the 10 report queries.

## Setup

```bash
python3 run.py       # then open http://127.0.0.1:8000
```

The first run creates `.venv`, installs `requirements.txt`, and builds `bookstore.db` from the SQL in `db_lab.ipynb`.
Delete `bookstore.db` to start over with the original data.

```bash
.venv/bin/pytest     # tests run on a throwaway copy of the database
```

## Architecture

```
  db_lab.ipynb             the 13 tables and their data, as SQL
        |
        |  app/build_db.py runs that SQL (or: Run All in the notebook)
        v
  bookstore.db             one SQLite file
        ^
        |  sqlite3
  app/app.py               FastAPI, one Python function per /api route
        ^        +------   app/queries.py   the 10 report questions + their SQL
        |  fetch("/api/...") -> JSON
  app/static/js/           one file per screen; main.js reads the URL and picks the screen
        ^
        |  URL hash picks the screen:  #shelf, #book/ISBN, #admin, #add, #edit/ISBN
  app/static/index.html    the page every screen is drawn into
```

Each trace below reads left to right: **what you click -> JavaScript function -> API route -> Python function -> SQL**.

### Shelf (`#shelf`, `js/shelf.js`)

```
 Shelf -> showShelf() -> GET /api/books -> list_books()
                                            SELECT title, price, ... FROM BOOK
                                            + each book's authors    (WRITTEN_BY    -> AUTHOR)
                                            + each book's categories (BOOK_CATEGORY -> CATEGORY)
                                            as lists, so a book with 2 categories is shown once

 Category pills filter the same list in the browser. No new query.
```

### Book (`#book/ISBN`, `js/book.js`)

```
 a book -> showBook(isbn) -> GET /api/books/{isbn} -> get_book()
                                                       same SELECT ... WHERE ISBN = ?
                                                       SELECT name, userComment
                                                       FROM REVIEW JOIN CUSTOMER
```

### Admin (`#admin`, `js/admin/`)

One page, three sections, loaded together by `showAdmin()` in `js/admin/admin.js`.
The Add / Edit form lives in `js/form.js`.

```
 +- 1  Manage books (js/admin/manage.js) ----------------------------------------------------+
 |                                                                                           |
 |  table     loadManageBooks() -> GET    /api/books        -> list_books()                  |
 |                                                                                           |
 |  + Add     showForm("")      -> GET    /api/authors      -> list_authors()    checkboxes  |
 |  Edit      showForm(isbn)       GET    /api/categories   -> list_categories()             |
 |                                                                                           |
 |  Save      saveForm()        -> POST   /api/books        -> create_book()                 |
 |                                   INSERT INTO BOOK + one WRITTEN_BY / BOOK_CATEGORY row   |
 |                                     per checked author / category                         |
 |                              -> PUT    /api/books/{isbn} -> update_book()                 |
 |                                   UPDATE BOOK, replace its WRITTEN_BY + BOOK_CATEGORY     |
 |                                                                                           |
 |  Delete    askDelete()  ->  confirmDelete()                                               |
 |                              -> DELETE /api/books/{isbn} -> delete_book()                 |
 |                                   in CONTAINS or REVIEW?  yes -> 409, book is kept        |
 |                                                           no  -> DELETE FROM BOOK         |
 +-------------------------------------------------------------------------------------------+

 +- 2  Database (js/admin/explore.js) -------------------------------------------------------+
 |                                                                                           |
 |  tables    loadExplore()     -> GET    /api/tables       -> list_tables()                 |
 |  pick one  showTable(name)   -> GET    /api/tables/{name} -> get_table()                  |
 |                                   SELECT * FROM {name}   (only the 13 real table names)   |
 |  sort      click a column name  -> sortBy()     in the browser, no new query              |
 |  filter    column dropdowns     -> filterBy()   in the browser, no new query              |
 +-------------------------------------------------------------------------------------------+

 +- 3  Admin FAQ (js/admin/faq.js) ----------------------------------------------------------+
 |                                                                                           |
 |  questions loadFaq()         -> GET    /api/reports      -> list_reports()                |
 |  answer    showAnswer(n)     -> GET    /api/reports/{n}  -> run_report()                  |
 |                                   runs question n from app/queries.py                     |
 +-------------------------------------------------------------------------------------------+
```
