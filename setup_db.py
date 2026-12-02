"""Kütüphane veritabanını hazırlar.

Yaptıkları:
  1. "kutuphane" veritabanı yoksa oluşturur.
  2. sql/schema.sql dosyasındaki tabloları (books, members, loans) oluşturur.
  3. Boş olan her tabloya sql/sample_*.sql dosyasından örnek veri ekler.
  4. Özet olarak kitapları ve şu an ödünçte olanları yazdırır.

Bağlantı bilgileri (şifre dahil) .env dosyasından okunur, kodun içinde şifre yoktur.

Çalıştırmak için proje klasöründe:
    .venv\\Scripts\\python.exe setup_db.py
"""

import os
from pathlib import Path

import psycopg
from dotenv import load_dotenv
from psycopg import sql

SQL_DIR = Path(__file__).parent / "sql"

# Örnek veri dosyaları. Sıra önemli: loans, books ve members'a bağlı olduğu için en sonda.
SAMPLE_FILES = {
    "books": "sample_books.sql",
    "members": "sample_members.sql",
    "loans": "sample_loans.sql",
}

# Şu an ödünçte olan kitaplar: üç tabloyu JOIN ile birleştiriyoruz.
OPEN_LOANS_QUERY = """
    SELECT b.title, m.full_name, l.due_date, l.due_date < CURRENT_DATE AS is_overdue
    FROM loans l
    JOIN books   b ON b.id = l.book_id
    JOIN members m ON m.id = l.member_id
    WHERE l.returned_at IS NULL
    ORDER BY l.due_date
"""


def create_database(db_name: str) -> None:
    """Veritabanı yoksa oluşturur."""
    # Önce her kurulumda bulunan "postgres" veritabanına bağlanıyoruz.
    # CREATE DATABASE bir işlem (transaction) içinde çalışamaz, bu yüzden autocommit=True.
    with psycopg.connect(dbname="postgres", autocommit=True) as conn:
        exists = conn.execute("SELECT 1 FROM pg_database WHERE datname = %s", (db_name,)).fetchone()
        if exists:
            print(f"'{db_name}' veritabanı zaten var.")
        else:
            conn.execute(sql.SQL("CREATE DATABASE {}").format(sql.Identifier(db_name)))
            print(f"'{db_name}' veritabanı oluşturuldu.")


def load_sample_data(conn: psycopg.Connection) -> None:
    """Boş olan tablolara örnek veri ekler."""
    for table, file_name in SAMPLE_FILES.items():
        count_query = sql.SQL("SELECT COUNT(*) FROM {}").format(sql.Identifier(table))
        if conn.execute(count_query).fetchone()[0] == 0:
            conn.execute((SQL_DIR / file_name).read_text(encoding="utf-8"))
            print(f"  {table}: örnek veri eklendi.")


def print_summary(conn: psycopg.Connection) -> None:
    print("\nKitaplar:")
    for book_id, title, author, year in conn.execute(
        "SELECT id, title, author, year FROM books ORDER BY id"
    ):
        print(f"  {book_id}. {title} - {author} ({year})")

    print("\nŞu an ödünçte olanlar:")
    for title, member, due_date, is_overdue in conn.execute(OPEN_LOANS_QUERY):
        note = "  <-- GECİKMİŞ" if is_overdue else ""
        print(f"  {title} -> {member}, son iade: {due_date:%d.%m.%Y}{note}")


def main() -> None:
    load_dotenv()  # .env içindeki satırları ortam değişkeni (environment variable) yapar
    if not os.getenv("PGPASSWORD"):
        raise SystemExit(".env dosyasında PGPASSWORD boş. Şifreni yazıp kaydet.")

    db_name = os.getenv("PGDATABASE", "kutuphane")
    create_database(db_name)

    with psycopg.connect(dbname=db_name) as conn:
        conn.execute((SQL_DIR / "schema.sql").read_text(encoding="utf-8"))
        print("Tablolar hazır: books, members, loans")
        load_sample_data(conn)
        print_summary(conn)
    # "with" bloğu bitince değişiklikler kaydedilir (commit) ve bağlantı kapanır.


if __name__ == "__main__":
    main()
