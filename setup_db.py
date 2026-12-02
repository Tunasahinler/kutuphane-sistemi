"""Kütüphane veritabanını hazırlar.

Yaptıkları:
  1. "kutuphane" veritabanı yoksa oluşturur.
  2. sql/schema.sql dosyasındaki tabloları oluşturur.
  3. books tablosu boşsa sql/sample_data.sql ile örnek kitaplar ekler.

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


def main() -> None:
    load_dotenv()  # .env içindeki satırları ortam değişkeni (environment variable) yapar
    if not os.getenv("PGPASSWORD"):
        raise SystemExit(".env dosyasında PGPASSWORD boş. Şifreni yazıp kaydet.")

    db_name = os.getenv("PGDATABASE", "kutuphane")

    # 1) Veritabanını oluştur. Bunun için önce her kurulumda bulunan "postgres" veritabanına bağlanıyoruz.
    #    CREATE DATABASE bir işlem (transaction) içinde çalışamaz, bu yüzden autocommit=True.
    with psycopg.connect(dbname="postgres", autocommit=True) as conn:
        exists = conn.execute("SELECT 1 FROM pg_database WHERE datname = %s", (db_name,)).fetchone()
        if exists:
            print(f"'{db_name}' veritabanı zaten var.")
        else:
            conn.execute(sql.SQL("CREATE DATABASE {}").format(sql.Identifier(db_name)))
            print(f"'{db_name}' veritabanı oluşturuldu.")

    # 2) ve 3) Yeni veritabanına bağlan, tabloları ve örnek verileri ekle.
    with psycopg.connect(dbname=db_name) as conn:
        conn.execute((SQL_DIR / "schema.sql").read_text(encoding="utf-8"))
        print("Tablolar hazır.")

        book_count = conn.execute("SELECT COUNT(*) FROM books").fetchone()[0]
        if book_count == 0:
            conn.execute((SQL_DIR / "sample_data.sql").read_text(encoding="utf-8"))
            print("Örnek kitaplar eklendi.")

        print("\nbooks tablosundaki kitaplar:")
        for book_id, title, author, year in conn.execute(
            "SELECT id, title, author, year FROM books ORDER BY id"
        ):
            print(f"  {book_id}. {title} - {author} ({year})")
    # "with" bloğu bitince değişiklikler kaydedilir (commit) ve bağlantı kapanır.


if __name__ == "__main__":
    main()
