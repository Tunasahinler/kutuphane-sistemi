"""Kütüphane veritabanı işlemleri.

Bu dosyada sadece veritabanıyla konuşan fonksiyonlar var; ekrana yazı yazmazlar,
kullanıcıdan bilgi istemezler. Menü (app.py) bu fonksiyonları çağırır.
Böylece aynı fonksiyonları testlerde de kullanabiliyoruz.

Bütün sorgularda değerler %s ile ayrı gönderilir, SQL metninin içine yapıştırılmaz.
Bu, SQL injection (kullanıcının yazdığı metinle sorguyu bozma saldırısı) riskini önler.
"""

import os
from datetime import date

import psycopg
from dotenv import load_dotenv
from psycopg.rows import dict_row

LOAN_DAYS = 14  # bir kitap kaç günlüğüne ödünç verilir


def get_connection() -> psycopg.Connection:
    """.env dosyasındaki bilgilerle veritabanına bağlanır.

    autocommit=True: her komut çalıştığı anda kaydedilir.
    row_factory=dict_row: sonuçlar {"title": ..., "author": ...} gibi sözlük olarak gelir.
    """
    load_dotenv()
    return psycopg.connect(
        dbname=os.getenv("PGDATABASE", "kutuphane"),
        autocommit=True,
        row_factory=dict_row,
    )


# ---------- Kitaplar ----------

def list_books(conn: psycopg.Connection) -> list[dict]:
    """Bütün kitapları, şu an ödünçte olup olmadıklarıyla birlikte döndürür."""
    return conn.execute(
        """
        SELECT b.id, b.title, b.author, b.year,
               m.full_name AS borrower        -- ödünçteyse kimde, değilse NULL
        FROM books b
        LEFT JOIN loans l   ON l.book_id = b.id AND l.returned_at IS NULL
        LEFT JOIN members m ON m.id = l.member_id
        ORDER BY b.id
        """
    ).fetchall()


def add_book(conn: psycopg.Connection, title: str, author: str, year: int | None) -> int:
    """Yeni kitap ekler ve numarasını (id) döndürür."""
    row = conn.execute(
        "INSERT INTO books (title, author, year) VALUES (%s, %s, %s) RETURNING id",
        (title, author, year),
    ).fetchone()
    return row["id"]


def search_books(conn: psycopg.Connection, text: str) -> list[dict]:
    """Kitap adında veya yazar adında geçen kelimeye göre arar (büyük/küçük harf fark etmez)."""
    pattern = f"%{text}%"
    return conn.execute(
        """
        SELECT id, title, author, year
        FROM books
        WHERE title ILIKE %s OR author ILIKE %s
        ORDER BY title
        """,
        (pattern, pattern),
    ).fetchall()


# ---------- Üyeler ----------

def list_members(conn: psycopg.Connection) -> list[dict]:
    return conn.execute(
        "SELECT id, full_name, email, joined_at FROM members ORDER BY id"
    ).fetchall()


def add_member(conn: psycopg.Connection, full_name: str, email: str) -> int:
    """Yeni üye ekler ve numarasını döndürür. E-posta zaten varsa UniqueViolation hatası verir."""
    row = conn.execute(
        "INSERT INTO members (full_name, email) VALUES (%s, %s) RETURNING id",
        (full_name, email.lower()),
    ).fetchone()
    return row["id"]


# ---------- Ödünç / iade ----------

def lend_book(conn: psycopg.Connection, book_id: int, member_id: int) -> date:
    """Kitabı üyeye ödünç verir ve son iade tarihini döndürür.

    Kitap zaten ödünçteyse veritabanı UniqueViolation,
    kitap ya da üye yoksa ForeignKeyViolation hatası verir.
    """
    row = conn.execute(
        """
        INSERT INTO loans (book_id, member_id, due_date)
        VALUES (%s, %s, CURRENT_DATE + %s)
        RETURNING due_date
        """,
        (book_id, member_id, LOAN_DAYS),
    ).fetchone()
    return row["due_date"]


def return_book(conn: psycopg.Connection, book_id: int) -> bool:
    """Kitabın açık ödünç kaydını kapatır. Kitap ödünçte değilse False döndürür."""
    cur = conn.execute(
        """
        UPDATE loans SET returned_at = CURRENT_DATE
        WHERE book_id = %s AND returned_at IS NULL
        """,
        (book_id,),
    )
    return cur.rowcount == 1  # kaç satır güncellendi


def overdue_loans(conn: psycopg.Connection) -> list[dict]:
    """Son iade tarihi geçmiş ve hâlâ getirilmemiş kitaplar."""
    return conn.execute(
        """
        SELECT b.title, m.full_name, m.email, l.due_date,
               CURRENT_DATE - l.due_date AS days_late
        FROM loans l
        JOIN books b   ON b.id = l.book_id
        JOIN members m ON m.id = l.member_id
        WHERE l.returned_at IS NULL AND l.due_date < CURRENT_DATE
        ORDER BY l.due_date
        """
    ).fetchall()
