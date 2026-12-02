-- Denemek için örnek üyeler (isimler ve e-postalar uydurmadır).
-- setup_db.py bu dosyayı sadece members tablosu boşsa çalıştırır.

INSERT INTO members (full_name, email, joined_at) VALUES
    ('Ayşe Yılmaz', 'ayse.yilmaz@example.com', CURRENT_DATE - 120),
    ('Mehmet Kaya', 'mehmet.kaya@example.com', CURRENT_DATE - 60),
    ('Zeynep Demir', 'zeynep.demir@example.com', CURRENT_DATE - 45);
