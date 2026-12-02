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

Example output:

```
Şu an ödünçte olanlar:
  Clean Code -> Zeynep Demir, son iade: 16.11.2026  <-- GECİKMİŞ
  Kürk Mantolu Madonna -> Ayşe Yılmaz, son iade: 11.12.2026
```

## Project structure

```
setup_db.py            creates the database and prints a summary
sql/schema.sql         table definitions
sql/sample_*.sql       sample books, members and loans
.env.example           connection settings template (the real .env is not committed)
```

## Next steps

- Command-line menu: add a book, register a member, lend and return a book
- Search books by title or author
- Report of overdue loans
