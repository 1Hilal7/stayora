# C05 · Otel yönetim servisi

Yönetim ve müşteri işlemleri `App` tarafından oluşturulan aynı `HotelService` örneğinin oda ve rezervasyon kayıtlarını kullanır. Dokuz yönetim metodu veri yüklemeden veya girdi doğrulamadan önce `_require_admin()` çağırır. Geçerli oturum yoksa Türkçe `HotelError` yükselir. Başarılı giriş yetkiyi açar. Yanlış giriş ve `logout()` yetkiyi kaldırır. Müşteri metotları yönetici oturumuna ihtiyaç duymaz.

## Yönetim arayüzü

| Metot imzası | Girdiler ve dönüş |
| --- | --- |
| `add_room(room_number, room_type, capacity, nightly_price)` | Oda numarası, sözleşmedeki oda tipi, pozitif tam sayı kapasite ve pozitif fiyat alır. Yeni oda sözlüğünü döndürür. |
| `update_room(room_number, room_type, capacity, nightly_price)` | Aynı alanları alır. Oda numarası, güncellenecek kaydı seçer. Güncel oda sözlüğünü döndürür. |
| `delete_room(room_number)` | Silinecek oda numarasını alır. Başarıda `None` döndürür. |
| `list_reservations(query="")` | İsteğe bağlı arama metni alır. Rezervasyon sözlükleri listesi döndürür. |
| `update_reservation(reservation_id, first_name, last_name, phone, room_number, check_in, check_out, guest_count)` | Kimlik, müşteri bilgileri, oda seçimi, ISO tarih aralığı ve pozitif tam sayı misafir sayısı alır. Güncel rezervasyon sözlüğünü döndürür. |
| `list_customers(query="")` | İsteğe bağlı arama metni alır. Rezervasyon başına bir müşteri satırı döndürür. |
| `get_daily_status(date)` | `YYYY-MM-DD` tarih metni alır. Seçilen günün oda ve misafir ayrıntılarını döndürür. |
| `get_statistics()` | Parametre almaz. Rezervasyon sayılarını ve toplam tutarı döndürür. |
| `get_dashboard(date)` | `YYYY-MM-DD` tarih metni alır. Seçilen günün doluluğunu ve tüm geçmişe ait özetleri döndürür. |

| Dönüş | Anahtarlar |
| --- | --- |
| Oda | `room_number`, `room_type`, `capacity`, `nightly_price` |
| Rezervasyon ve müşteri satırı | `reservation_id`, `first_name`, `last_name`, `phone`, `room_number`, `room_type`, `check_in`, `check_out`, `guest_count`, `nights`, `nightly_price`, `total_price`, `status` |
| Günlük durum | `date` (ISO metni), `occupied_rooms` ve `available_rooms` (oda sözlüğü listeleri), `guests` (rezervasyon sözlüğü listesi), `occupancy_rate` (float) |
| İstatistik | `total_reservations`, `active_reservations`, `cancelled_reservations` (int), `total_revenue` (JSON sayısı) |
| Dashboard | `total_rooms`, `occupied_rooms`, `available_rooms`, `active_reservations`, `total_customers` (int), `total_revenue` (JSON sayısı), `occupancy_rate` (float) |

Sözleşme müşteri listesinde rezervasyon başına bir satır ister. Yönetim ekranı iskeletinde ayrı bir müşteri alan şeması belirtilmediği için her satır mevcut rezervasyon sözlüğünün bağımsız kopyasıdır. Arayüz tablo sütunları için ihtiyaç duyduğu alanları bu sözlükten seçebilir.

## Oda işlemleri

Oda ekleme ve güncellemede numara, tip, kapasite ve fiyat C03 ile doğrulanır. Fiyatın sonlu JSON sayısına güvenli dönüşümü C04'ün `_json_price()` denetiminden geçer. Eklemede aday listeye yeni oda eklenir ve numara benzersizliği denetlenir. Okuma için ortak `list_rooms()` kullanılır. Güncelleme mevcut numarayla bulunan odayı aday listede değiştirir. Ortak aday doğrulaması, yeni kapasitenin o odadaki her aktif rezervasyonun misafir sayısını karşılamasını sağlar.

Silme sırasında varsa odanın aktif rezervasyonları kontrol edilir. Geçmiş tarihli iptal edilmemiş kayıt da aktiftir ve silmeyi engeller. İptal edilmiş kayıtlar müşteri, oda ve fiyat geçmişini kendi alanlarında taşımaya devam eder.

## Rezervasyon güncelleme

1. Kimlik, müşteri bilgileri, oda numarası ve tarih aralığı doğrulanır. Kaydın varlığı ve aktif durumu kontrol edilir.
2. Seçilen odanın kapasitesi ve uygunluğu C04 ile ortak `_available_room()` üzerinden doğrulanır. `exclude_id` güncellenen kaydı çakışma taramasından çıkarır. Diğer aktif rezervasyonlar aynı kurala tabidir.
3. Gece sayısı `(end - start).days` ile hesaplanır. Oda değişirse yeni odanın güncel oda tipi ve gecelik fiyatı alınır. Oda aynı kalırsa rezervasyonun kayıtlı tipi ve gecelik fiyatı korunur.
4. Tarihler veya oda değişirse toplam yeni gece sayısıyla hesaplanır. Yalnız müşteri alanları ya da misafir sayısı değiştiğinde önceki finansal alanlar korunur.
5. `dataclasses.replace()` güncellenmiş yeni nesneyi üretir. Kimlik ve aktif durum aynı kalır. Aday liste doğrulanıp kaydedildikten sonra güncel sözlük döner.

```python
room = self._available_room(
    rooms, reservations, room_number, start, end, guest_count,
    exclude_id=reservation_id,
)
# Oda aynı kaldığında tarih değişikliği eski gecelik fiyatla hesaplanır.
price = validators.validate_nightly_price(current.nightly_price)
total = self._json_price(self._total_price(price, (end - start).days))
```

## Arama, doluluk ve raporlama

Arama, kimlik, tam ad, telefon ve oda numarası üzerinde alt metin eşleşmesi yapar. Sorgu ve karşılaştırma metnindeki boşluk dizileri tek boşluğa indirilir. Unicode `casefold()` uygulanır. Türkçe I/İ/ı/i biçimleri arama için ortaklaştırılır. Kayıtlı ad ve soyadlar özgün haliyle döner. Boş sorgu tüm satırları, eşleşmesiz sorgu boş listeyi verir. İptal kayıtları arama kapsamındadır.

Günlük durum, `check_in <= selected_date < check_out` koşulunu karşılayan aktif rezervasyonları misafir listesine alır. Giriş günü kapsanır. Çıkış günü boşalır. `set`, rezervasyon sayısından bağımsız biçimde oda numaralarını benzersiz tutar. Oda listesi bu kümeye göre ikiye ayrılır. Doluluk yüzdesi `dolu oda / toplam oda * 100` formülüyle, boş otelde `0.0` olarak hesaplanır.

İstatistik, bütün aktif kayıtları tarih sınırı olmadan sayar. Gelir alanı, bu kayıtların saklanmış `total_price` alanlarının toplamıdır ve rezervasyon tutarını ifade eder. Her fiyat C03 ile doğrulanır. `Decimal.as_integer_ratio()` tam kesri verir. İki ondalık sınırı sayesinde `numerator * 100 // denominator` kayıpsız kuruş üretir. Kuruşlar Python tam sayılarıyla toplanır ve sonuç güvenli JSON sayı dönüşümünden geçer.

Dashboard aynı günlük durum ve istatistik hesaplarından yararlanır. Seçilen tarih günlük doluluğu belirler. `total_customers` için tüm aktif ve iptal edilmiş rezervasyonların normalize telefonları bir kümeye alınır. Müşteri tablosunda her rezervasyon kendi satırında kalır. Dashboard göstergesi benzersiz telefon sayısını verir.

## Kalıcılık ve panel kullanımı

İlk yetkili veri çağrısı repository'den yüklemeyi başlatabilir. Bütün yönetim yazmaları C04'ün `RLock` ve aday doğrulama akışını kullanır. Aday liste ile mevcut liste ayrı tutulur. `JsonRepository.save()` atomik dosya değiştirmeyi tamamlayınca servis yeni durumu belleğe alır. Doğrulama veya yazma başarısızsa önceki bellek durumu ve mevcut dosya korunur. Arama ve rapor çağrıları kayıt yazmaz. Eksik dosyanın ilk kullanımda oluşturulması C02 davranışıdır.

- Oda ekranı listeyi `list_rooms()` ile doldurabilir. Ekleme, düzenleme ve onaylı silme işleminden sonra tablo yenilenir.
- Rezervasyon ekranı arama metnini `list_reservations(query=...)` ile gönderir. Form onayında mevcut kimlik ve güncel alanlar `update_reservation()` çağrısına verilir.
- Müşteri tablosu `list_customers()` sonuçlarından sütunlarını seçebilir. Dashboard için `get_dashboard()`, günlük ayrıntı için `get_daily_status()`, genel rapor için `get_statistics()` kullanılır.
- Paneller aynı `app.service` örneğini kullanmalı. Sayı girdileri uygun türlere çevrilmeli, tarih metni ISO biçiminde gönderilmeli ve `HotelError` kullanıcının form bilgileri korunarak gösterilmeli.

## Doğrulama ve sınırlar

`python3 -m unittest discover -s tests -v` başlangıçta 66, C05 sonunda 84 başarılı test verdi. Geçici JSON dosyalarıyla 18 yeni test eklendi. Eski yönetim iskeleti testindeki `NotImplementedError` beklentisi, yetkisiz çağrıların dosya yüklememesi ve yetkili dashboard çağrısının gerçek veriyi okuması ile değiştirildi. Dört yazma işleminde değiştirme hatası simüle edildi. `git diff --check` başarılı oldu. Üretim JSON dosyasının Git özeti `HEAD` ile eşleşti.

Aynı servis örneği dosyayı belleğe aldıktan sonra dış düzenlemeleri otomatik yüklemez. Eşzamanlı ayrı süreçler arasında kilitleme bulunmaz. Para dönüşümü, mevcut JSON sayı gösteriminde hassasiyet kaybına uğrayan tutarı reddeder. Görünür panel ve klavye kontrolleri bu aşamada çalıştırılmadı.

## Olası sözlü sınav soruları

1. Yetki kontrolü neden repository yüklemesinden önce yapılır?
2. Geçmişte konaklaması biten aktif bir kayıt neden oda silmeyi engelleyebilir?
3. Aynı rezervasyon güncellenirken kendi kimliği neden çakışma taramasından çıkarılır?
4. Oda tipi veya fiyatı değiştiğinde önceki rezervasyon hangi değerleri korur?
5. Çıkış günü doluluğa neden dahil edilmez ve benzersiz oda sayısı nasıl hesaplanır?
6. Aynı telefon numarasıyla iki rezervasyon hangi tablolarda bir ve hangi tablolarda iki satır olarak sayılır?
7. Toplam tutar neden tam sayı kuruşlarla hesaplanır?
8. Atomik değiştirme başarısız olduğunda önceki dosya ve bellek durumu nasıl korunur?
