-- Kütüphane veritabanının tabloları.
-- setup_db.py bu dosyayı çalıştırır. "IF NOT EXISTS" sayesinde
-- dosyayı tekrar tekrar çalıştırmak güvenlidir: tablo varsa dokunmaz.

CREATE TABLE IF NOT EXISTS books (
    id         SERIAL PRIMARY KEY,           -- her kitabın numarası, otomatik artar (1, 2, 3...)
    title      VARCHAR(200) NOT NULL,        -- kitabın adı, boş olamaz
    author     VARCHAR(100) NOT NULL,        -- yazarın adı, boş olamaz
    year       INTEGER CHECK (year BETWEEN 0 AND 2100),  -- basım yılı, bilinmeyebilir
    created_at TIMESTAMP NOT NULL DEFAULT NOW()          -- kaydın eklendiği an, otomatik
);
