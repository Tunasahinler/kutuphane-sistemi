"""library.py fonksiyonlarının testleri.

Testler gerçek "kutuphane" veritabanında çalışır ama her test bir işlem (transaction)
içinde yapılır ve sonunda geri alınır (rollback). Yani testler veritabanında iz bırakmaz.

Çalıştırmak için:
    .venv\\Scripts\\python.exe -m pytest
"""

import os

import psycopg
import pytest
from dotenv import load_dotenv
from psycopg import errors
from psycopg.rows import dict_row

import library


@pytest.fixture
def conn():
    load_dotenv()
    with psycopg.connect(dbname=os.getenv("PGDATABASE", "kutuphane"), row_factory=dict_row) as c:
        with c.transaction(force_rollback=True):  # test bitince her şeyi geri al
            yield c


@pytest.fixture
def book_id(conn):
    return library.add_book(conn, "Test Kitabı", "Test Yazarı", 2020)


@pytest.fixture
def member_id(conn):
    return library.add_member(conn, "Test Üye", "test.uye@example.com")


def find_book(conn, book_id):
    return next(b for b in library.list_books(conn) if b["id"] == book_id)


def test_added_book_can_be_found_by_search(conn, book_id):
    results = library.search_books(conn, "test yaz")  # büyük/küçük harf fark etmemeli
    assert book_id in [b["id"] for b in results]


def test_lend_and_return_book(conn, book_id, member_id):
    library.lend_book(conn, book_id, member_id)
    assert find_book(conn, book_id)["borrower"] == "Test Üye"

    assert library.return_book(conn, book_id) is True
    assert find_book(conn, book_id)["borrower"] is None


def test_return_book_that_is_not_lent(conn, book_id):
    assert library.return_book(conn, book_id) is False


def test_book_cannot_be_lent_twice(conn, book_id, member_id):
    library.lend_book(conn, book_id, member_id)
    with pytest.raises(errors.UniqueViolation):
        with conn.transaction():  # hatayı kendi içinde tutan alt işlem (savepoint)
            library.lend_book(conn, book_id, member_id)


def test_lent_book_can_be_lent_again_after_return(conn, book_id, member_id):
    library.lend_book(conn, book_id, member_id)
    library.return_book(conn, book_id)
    library.lend_book(conn, book_id, member_id)  # hata vermemeli
    assert find_book(conn, book_id)["borrower"] == "Test Üye"


def test_cannot_lend_missing_book(conn, member_id):
    with pytest.raises(errors.ForeignKeyViolation):
        with conn.transaction():
            library.lend_book(conn, 999_999, member_id)


def test_duplicate_email_is_rejected(conn, member_id):
    with pytest.raises(errors.UniqueViolation):
        with conn.transaction():
            library.add_member(conn, "Başka Biri", "TEST.UYE@example.com")  # büyük harfle de aynı sayılmalı


def test_overdue_loans(conn, book_id, member_id):
    conn.execute(
        """
        INSERT INTO loans (book_id, member_id, loaned_at, due_date)
        VALUES (%s, %s, CURRENT_DATE - 20, CURRENT_DATE - 6)
        """,
        (book_id, member_id),
    )
    overdue = [r for r in library.overdue_loans(conn) if r["title"] == "Test Kitabı"]
    assert len(overdue) == 1
    assert overdue[0]["days_late"] == 6
