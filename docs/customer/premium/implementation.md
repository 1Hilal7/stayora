# Stayora Premium Müşteri Paneli

- Başlangıç commit'i `c7efa2a`
- Çalışma dalı `feature/premium-customer`
- Pull Request hedefi `feature/premium-ui`

## Uygulama özeti

| Dosya | Sorumluluk |
| --- | --- |
| `ui/customer/panel.py` | Ortak `Topbar` ile müşteri sayfaları arasında gezinir. Açık sayfayı işaretler ve ana sayfa bağlantısını sağlar. |
| `ui/customer/rooms.py` | `RoomsPage` oda kataloğunu kart ve tablo olarak gösterir. `RoomSearchPage`, tarihler ve kişi sayısıyla gerçek servise sorgu yapar, dönen odalara tür ve gecelik fiyat filtrelerini uygular. Seçilen oda ve konaklama bilgilerini rezervasyon formuna aktarır. |
| `ui/customer/booking.py` | `BookingPage`, fiyat teklifini Core servisinden alır ve Türkçe bir özet gösterir. Form değişirse eski özeti temizler. Kullanıcı onay verirse rezervasyon oluşturur ve numarayı kopyalamaya açar. |
| `ui/customer/reservations.py` | `ReservationLookupPage`, rezervasyon detayını ve durumunu gösterir. Numarayı kopyalar ve aktif rezervasyon için onaylı iptal sunar. |
| `tests/test_customer.py` | Arama, filtreler, eski sonuçların temizlenmesi, fiyat özeti, rezervasyon onayı ve iptal davranışlarını test eder. |

## Veri akışı ve doğrulama

Müşteri ekranları App'in sağladığı `HotelService` nesnesini kullanır. Tarihe ve kapasiteye göre uygunluğu Core belirler. Arayüz, servis yanıtına oda türü ve fiyat filtrelerini uygular. Kriter değiştiğinde ve başarılı rezervasyon veya iptal sonrasında önceki arama sonuçları geçersiz kılınır.

Rezervasyon oluşturma, sorgulama, iptal ve yeniden başlatma kontrolleri gerçek Core servisiyle geçici JSON kopyasında yapıldı. Windows'ta 136 testin 134'ü geçti. İki başarısızlık başlangıçtaki 1440×900 kontrolleriydi. Tk, 1440×845 boyutunda pencere açtı. Uygun ekran ortamında yeniden doğrulama ekip liderine bırakıldı. Ayrıntılar [test sonuçlarında](test-results.md).

## Ekran görüntüleri

- [Oda kartları](screenshots/01-oda-kartlari.png)
- [Oda tablosu](screenshots/02-oda-tablosu.png)
- [Uygun oda araması](screenshots/03-uygun-oda-arama.png)
- [Boş arama sonucu](screenshots/04-bos-arama-sonucu.png)
- [Fiyat teklifi](screenshots/05-fiyat-teklifi.png)
- [Rezervasyon onayı](screenshots/06-rezervasyon-onayi.png)
- [Aktif rezervasyon sorgusu](screenshots/07-aktif-rezervasyon-sorgusu.png)
- [İptal edilen rezervasyon](screenshots/08-iptal-edilen-rezervasyon.png)
- [Rezervasyon bulunamadı](screenshots/09-rezervasyon-bulunamadi.png)