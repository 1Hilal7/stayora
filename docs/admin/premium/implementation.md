# Stayora Premium - Yönetici Paneli

## Geliştirme kapsamı

Dal: feature/premium-admin

Python 3.13, Tkinter/ttk, OOP ve JSON tabanlı mevcut mimari korunmuştur.

## Geliştirilen ekranlar

- Yönetici girişi: parola maskeleme, klavye erişimi ve oturum kontrolü.
- Genel Bakış: KPI kartları, doluluk grafikleri, oda haritası ve günlük hareketler.
- Oda Yönetimi: arama, filtreleme, ekleme, güncelleme ve silme.
- Rezervasyonlar: özet kartları, durum filtresi, detay, güncelleme ve onaylı iptal.
- Müşteriler: benzersiz telefon sayımı, tarih bazlı durumlar ve arama.
- Günlük Durum: dolu ve müsait odalar, konaklayan kişiler ve doluluk grafiği.
- Gelir ve İstatistikler: aktif ve iptal edilen rezervasyonların dağılımı ve aktif rezervasyon tutarı.

## Mimari

Arayüz HotelService üzerinden çalışır. JSON erişimi Core katmanına aittir. Ortak tema ve bileşenler korunmuştur. Yeni harici kütüphane eklenmemiştir.

## Ekran görüntüleri

Görüntüler screenshots klasöründedir. Başarı bildirimi reports.png içinde, hata bildirimi error.png içinde belgelenmiştir.

## Kapsam dışı

İsteğe bağlı aylık gelir grafiği, rezervasyon tarih aralığı filtresi ve ayrı müşteri geçmişi ekranı eklenmemiştir.
