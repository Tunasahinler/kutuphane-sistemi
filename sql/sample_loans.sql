-- Denemek için örnek ödünç kayıtları.
-- setup_db.py bu dosyayı sadece loans tablosu boşsa çalıştırır.
-- Kitap ve üye numaraları, adlarına bakılarak bulunur. Böylece numaralar farklı olsa da doğru çalışır.

INSERT INTO loans (book_id, member_id, loaned_at, due_date, returned_at)
SELECT b.id, m.id, l.loaned_at, l.loaned_at + 14, l.returned_at
FROM (VALUES
    -- kitap adı,              üye e-postası,               alış tarihi,         iade tarihi
    ('Kürk Mantolu Madonna',   'ayse.yilmaz@example.com',   CURRENT_DATE - 5,    NULL::DATE),         -- hâlâ Ayşe'de
    ('İnce Memed',             'mehmet.kaya@example.com',   CURRENT_DATE - 40,   CURRENT_DATE - 30),  -- iade edildi
    ('Clean Code',             'zeynep.demir@example.com',  CURRENT_DATE - 30,   NULL::DATE)          -- gecikmiş!
) AS l(title, email, loaned_at, returned_at)
JOIN books   b ON b.title = l.title
JOIN members m ON m.email = l.email;
