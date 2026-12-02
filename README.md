# Library Management System (Python + PostgreSQL)

A small library database: books, members and loans. Built to practise relational
database design and talking to PostgreSQL from Python.

## Database design

```
books (id, title, author, year, created_at)
members (id, full_name, email UNIQUE, joined_at)
loans (id, book_id → books, member_id → members, loaned_at, due_date, returned_at)
```

Rules enforced by the database itself, not only by the Python code:

| Rule | How |
|---|---|
| A loan can only point to a real book and a real member | Foreign keys (`REFERENCES`) |
| Two members cannot share an e-mail address | `UNIQUE` constraint |
| A book can be lent to only one person at a time | Partial unique index on `loans(book_id) WHERE returned_at IS NULL` |
| Dates must make sense (return after loan, etc.) | `CHECK` constraints |

## Setup

Requirements: Python 3.11+, PostgreSQL 17.

```powershell
python -m venv .venv
.venv\Scripts\python.exe -m pip install -r requirements.txt
copy .env.example .env      # then write your PostgreSQL password into .env
.venv\Scripts\python.exe setup_db.py
```

`setup_db.py` creates the `kutuphane` database, the tables and some sample data.
It is safe to run more than once.

## Usage

```powershell
.venv\Scripts\python.exe app.py
```

```
========== KÜTÜPHANE ==========
 1. Kitapları listele
 2. Kitap ekle
 3. Kitap ara
 4. Üyeleri listele
 5. Üye ekle
 6. Kitap ödünç ver
 7. Kitap iade al
 8. Gecikmiş kitaplar
 0. Çıkış
===============================
Seçimin: 1
    1. Kürk Mantolu Madonna - Sabahattin Ali (1943)  [ödünçte: Ayşe Yılmaz]
    2. Saatleri Ayarlama Enstitüsü - Ahmet Hamdi Tanpınar (1961)  [rafta]
    ...
```

When a database rule is broken (for example lending a book that is already lent),
the menu shows a clear message instead of crashing.

## Tests

```powershell
.venv\Scripts\python.exe -m pytest
```

The tests run against the real database, but each test runs inside a transaction
that is rolled back at the end, so they leave no data behind.

## Project structure

```
app.py                 terminal menu (input and output only)
library.py             database functions (no input/output, easy to test)
setup_db.py            creates the database and prints a summary
sql/schema.sql         table definitions
sql/sample_*.sql       sample books, members and loans
tests/                 pytest tests for library.py
.env.example           connection settings template (the real .env is not committed)
```

All queries use parameters (`%s`), never string formatting, to prevent SQL injection.

## Ideas for later

- Limit how many books one member can borrow at the same time
- Late fee calculation
- A small web interface (Flask)
