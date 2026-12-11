# Premium Admin - Sunum Notları

## Görevim

Yönetici panelinin Premium tasarımı ve operasyon ekranlarının geliştirilmesi.

## Sınıflar

- AdminPanel: yönetici sayfaları ve navigasyon.
- DashboardPage: genel otel göstergeleri ve grafikler.
- RoomsPage: oda yönetimi.
- ReservationsPage: rezervasyon yönetimi.
- CustomersPage: müşteri arama ve durum hesaplama.
- DailyStatusPage: seçilen tarihteki oda ve misafir durumu.
- ReportsPage: rezervasyon ve tutar istatistikleri.

## Önemli teknik konular

- self: nesnenin kendi özellik ve metotlarına erişim sağlar.
- ttk.Frame kalıtımı: ekranları bağımsız bileşenlere ayırır.
- HotelService: iş kurallarını yönetir ve arayüzü veri katmanından ayırır.
- Decimal: parasal değerlerde hassasiyet sağlar.
- set: aynı telefon numarasını bir kez sayar.
- Treeview: kayıtları tablo olarak gösterir.
- Scrollbar: taşan tablo içeriğine erişim sağlar.
- refresh: servis verilerini yeniden getirir.

## İş kuralları

Giriş tarihi dahil, çıkış tarihi hariçtir. Aktif rezervasyon her zaman bugün konaklayan rezervasyon anlamına gelmez. İptal edilen kayıt silinmez, geçmişte korunur. Aktif rezervasyon tutarı tahsil edilmiş ödeme veya net kâr değildir. Rezervasyon fiyatı mevcut kayıt anındaki fiyat bilgisini koruyabilir.

## Sunum sırası

Yönetici girişi, Genel Bakış, Oda Yönetimi, Rezervasyonlar, Müşteriler, Günlük Durum, Gelir ve İstatistikler, testler ve oturum kapatma.
