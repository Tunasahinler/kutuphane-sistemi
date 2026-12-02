"""Kütüphane sisteminin terminal menüsü.

Çalıştırmak için proje klasöründe:
    .venv\\Scripts\\python.exe app.py

Önce setup_db.py bir kez çalıştırılmış olmalı.
"""

import psycopg
from psycopg import errors

import library

MENU = """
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
==============================="""


# ---------- Kullanıcıdan bilgi alma ----------

def ask_text(prompt: str, required: bool = True) -> str:
    """Kullanıcıdan yazı ister. required=True ise boş bırakılmasına izin vermez."""
    while True:
        value = input(prompt).strip()
        if value or not required:
            return value
        print("  Bu alan boş bırakılamaz.")


def ask_int(prompt: str, required: bool = True) -> int | None:
    """Kullanıcıdan tam sayı ister. Sayı yazılmazsa tekrar sorar."""
    while True:
        value = input(prompt).strip()
        if not value and not required:
            return None
        if value.isdigit():
            return int(value)
        print("  Lütfen bir sayı yaz.")


# ---------- Menü seçenekleri ----------

def show_books(conn):
    books = library.list_books(conn)
    if not books:
        print("  Henüz kitap yok.")
    for b in books:
        status = f"ödünçte: {b['borrower']}" if b["borrower"] else "rafta"
        year = b["year"] or "?"
        print(f"  {b['id']:>3}. {b['title']} - {b['author']} ({year})  [{status}]")


def add_book(conn):
    title = ask_text("  Kitap adı: ")
    author = ask_text("  Yazar: ")
    year = ask_int("  Basım yılı (bilmiyorsan boş bırak): ", required=False)
    book_id = library.add_book(conn, title, author, year)
    print(f"  Eklendi. Kitap numarası: {book_id}")


def search_books(conn):
    text = ask_text("  Aranacak kelime (kitap adı veya yazar): ")
    results = library.search_books(conn, text)
    if not results:
        print("  Sonuç bulunamadı.")
    for b in results:
        print(f"  {b['id']:>3}. {b['title']} - {b['author']} ({b['year'] or '?'})")


def show_members(conn):
    members = library.list_members(conn)
    if not members:
        print("  Henüz üye yok.")
    for m in members:
        print(f"  {m['id']:>3}. {m['full_name']} <{m['email']}>  üyelik: {m['joined_at']:%d.%m.%Y}")


def add_member(conn):
    full_name = ask_text("  Ad soyad: ")
    email = ask_text("  E-posta: ")
    member_id = library.add_member(conn, full_name, email)
    print(f"  Eklendi. Üye numarası: {member_id}")


def lend_book(conn):
    book_id = ask_int("  Kitap numarası: ")
    member_id = ask_int("  Üye numarası: ")
    due_date = library.lend_book(conn, book_id, member_id)
    print(f"  Ödünç verildi. Son iade tarihi: {due_date:%d.%m.%Y}")


def return_book(conn):
    book_id = ask_int("  İade edilen kitabın numarası: ")
    if library.return_book(conn, book_id):
        print("  İade alındı, kitap rafta.")
    else:
        print("  Bu kitap zaten ödünçte değil.")


def show_overdue(conn):
    rows = library.overdue_loans(conn)
    if not rows:
        print("  Gecikmiş kitap yok.")
    for r in rows:
        print(
            f"  {r['title']} -> {r['full_name']} <{r['email']}>, "
            f"son iade {r['due_date']:%d.%m.%Y}, {r['days_late']} gün gecikti"
        )


ACTIONS = {
    "1": show_books,
    "2": add_book,
    "3": search_books,
    "4": show_members,
    "5": add_member,
    "6": lend_book,
    "7": return_book,
    "8": show_overdue,
}


def run_action(conn, action) -> None:
    """Seçilen işlemi çalıştırır; veritabanı kurallarına takılırsa anlaşılır bir mesaj yazar."""
    try:
        action(conn)
    except errors.UniqueViolation as e:
        if e.diag.constraint_name == "one_open_loan_per_book":
            print("  Bu kitap şu an başka birinde, önce iade edilmesi gerekiyor.")
        else:
            print("  Bu e-postayla kayıtlı bir üye zaten var.")
    except errors.ForeignKeyViolation:
        print("  Bu numarada bir kitap ya da üye yok. Listeden numarayı kontrol et.")
    except errors.CheckViolation:
        print("  Girilen değer kurallara uymuyor (örneğin basım yılı 0-2100 arasında olmalı).")
    except errors.NumericValueOutOfRange:
        print("  Sayı çok büyük.")


def main() -> None:
    try:
        conn = library.get_connection()
    except psycopg.OperationalError:
        raise SystemExit("Veritabanına bağlanılamadı. PostgreSQL çalışıyor mu, .env doğru mu?")

    with conn:
        while True:
            print(MENU)
            choice = input("Seçimin: ").strip()
            if choice == "0":
                print("Görüşürüz!")
                break
            action = ACTIONS.get(choice)
            if action is None:
                print("  Geçersiz seçim, 0-8 arası bir sayı yaz.")
                continue
            print()
            run_action(conn, action)


if __name__ == "__main__":
    main()
