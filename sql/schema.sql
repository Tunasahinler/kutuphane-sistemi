-- Kütüphane veritabanının tabloları.
-- setup_db.py bu dosyayı çalıştırır. "IF NOT EXISTS" sayesinde
-- dosyayı tekrar tekrar çalıştırmak güvenlidir: tablo varsa dokunmaz.

-- Kitaplar
CREATE TABLE IF NOT EXISTS books (
    id         SERIAL PRIMARY KEY,           -- her kitabın numarası, otomatik artar (1, 2, 3...)
    title      VARCHAR(200) NOT NULL,        -- kitabın adı, boş olamaz
    author     VARCHAR(100) NOT NULL,        -- yazarın adı, boş olamaz
    year       INTEGER CHECK (year BETWEEN 0 AND 2100),  -- basım yılı, bilinmeyebilir
    created_at TIMESTAMP NOT NULL DEFAULT NOW()          -- kaydın eklendiği an, otomatik
);

-- Üyeler
CREATE TABLE IF NOT EXISTS members (
    id        SERIAL PRIMARY KEY,
    full_name VARCHAR(100) NOT NULL,
    email     VARCHAR(150) NOT NULL UNIQUE,  -- aynı e-postayla iki üye olamaz
    joined_at DATE NOT NULL DEFAULT CURRENT_DATE
);

-- Ödünç alma kayıtları: hangi üye, hangi kitabı, ne zaman aldı, ne zaman geri getirdi.
CREATE TABLE IF NOT EXISTS loans (
    id          SERIAL PRIMARY KEY,
    -- REFERENCES = yabancı anahtar (foreign key): sadece gerçekten var olan
    -- bir kitabın ve üyenin numarası yazılabilir.
    book_id     INTEGER NOT NULL REFERENCES books(id),
    member_id   INTEGER NOT NULL REFERENCES members(id),
    loaned_at   DATE NOT NULL DEFAULT CURRENT_DATE,
    due_date    DATE NOT NULL DEFAULT CURRENT_DATE + 14,   -- 14 gün içinde iade
    returned_at DATE,                                       -- boşsa kitap hâlâ üyede
    CHECK (due_date >= loaned_at),
    CHECK (returned_at IS NULL OR returned_at >= loaned_at)
);

-- Bir kitap aynı anda sadece bir kişide olabilir:
-- iade edilmemiş (returned_at boş) kayıtlar arasında her book_id en fazla bir kere geçer.
CREATE UNIQUE INDEX IF NOT EXISTS one_open_loan_per_book
    ON loans (book_id)
    WHERE returned_at IS NULL;
