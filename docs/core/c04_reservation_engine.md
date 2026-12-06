# C04 · Rezervasyon motoru ve müşteri servisleri

`HotelService`, müşteri panelinin oda arama, teklif, rezervasyon ve iptal işlemlerini yürütür. `HotelService()` varsayılan repository'yi kullanır. `HotelService(repository=JsonRepository(path))` test veya yalıtılmış kullanım için özel bir repository alabilir.

## Servis arayüzü

| İmza | Parametreler ve sonuç |
| --- | --- |
| `list_rooms()` | Parametre almaz. Tüm odaları oda sözlükleri listesi olarak döndürür. |
| `find_available_rooms(check_in, check_out, guest_count)` | ISO tarih aralığı ve pozitif tam sayı misafir sayısı alır. Uygun oda sözlüklerini döndürür. Sonuç boş olabilir. |
| `quote_reservation(room_number, check_in, check_out, guest_count)` | Oda numarası, tarih aralığı ve misafir sayısı alır. Seçim uygunsa teklif sözlüğü döndürür. |
| `create_reservation(first_name, last_name, phone, room_number, check_in, check_out, guest_count)` | Müşteri bilgileri ve oda seçimini alır. Kalıcı kayıttan sonra `active` rezervasyon sözlüğü döndürür. |
| `get_reservation(reservation_id)` | `ST-XXXXXXXX` biçimindeki kimliği alır. Aktif veya iptal edilmiş rezervasyon sözlüğünü döndürür. |
| `cancel_reservation(reservation_id)` | Kimliği alır. Başarılı kayıttan sonra `cancelled` rezervasyon sözlüğünü döndürür. |

| Sözlük | Anahtarlar |
| --- | --- |
| Oda | `room_number`, `room_type`, `capacity`, `nightly_price` |
| Teklif | `room_number`, `room_type`, `check_in`, `check_out`, `guest_count`, `nights`, `nightly_price`, `total_price` |
| Rezervasyon | `reservation_id`, `first_name`, `last_name`, `phone`, `room_number`, `room_type`, `check_in`, `check_out`, `guest_count`, `nights`, `nightly_price`, `total_price`, `status` |

Tarihler ve kimlikler metindir. Kapasite, misafir ve gece sayısı tam sayıdır. Para alanları JSON sayısıdır. Model sözlükleri `to_dict()` ile bağımsız kopya olarak oluşturulur. Teklif sözlüğü her çağrıda yeniden kurulur. Hatalar Türkçe `HotelError` mesajlarıyla iletilir.

## Tarih ve kapasite kuralları

C03 doğrulayıcıları tarih girdisini Python `date` nesnesine çevirir. Çıkış girişten sonra olmalıdır. `(end - start).days` gece sayısını, `isoformat()` kayıt ve arayüz için tarih metnini verir. Arama düşük kapasiteli odaları eler. Tek oda için teklif ve kayıt, kapasite yetersizse hata verir. Misafir sayısının kapasiteye eşit olması geçerlidir.

Oda doluluğu yarı açık aralıkla değerlendirilir. Giriş günü doluluğa dahildir ve çıkış günü oda başka bir rezervasyona açılır. İki aralığın çakışması için iki koşul da sağlanmalıdır.

```python
return start < existing_end and existing_start < end
```

| Var olan rezervasyon | Yeni istek | Sonuç |
| --- | --- | --- |
| 10–13 Aralık | 8–11 Aralık veya 12–15 Aralık | Kısmi çakışma |
| 10–13 Aralık | 11–12 Aralık | Var olan aralığın içinde |
| 10–13 Aralık | 10–13 Aralık | Tam çakışma |
| 10–13 Aralık | 8–15 Aralık | Yeni aralık eskisini kapsar |
| 10–13 Aralık | 8–10 Aralık veya 13–15 Aralık | Bitişik, uygun |

`_has_overlap()` aynı odadaki aktif kayıtları kontrol eder. `exclude_id` parametresi, C05'te bir rezervasyon güncellenirken kaydın kendi kimliğini taramadan çıkarmaya yarar.

## Para hesabı ve kayıt anındaki değerler

`validate_nightly_price()`, pozitif ve en fazla iki ondalık basamağı olan bir `Decimal` döndürür. `Context`, çarpımın katsayısına yetecek hassasiyeti seçer. Örneğin 0,29 TL × 3 gece tam olarak 0,87 TL'dir. `_json_price()` dönüşte sonlu `float` ve ondalık gidiş-dönüş eşitliği arar.

```python
precision = len(price.as_tuple().digits) + len(str(nights))
total = Context(prec=precision).multiply(price, nights)
number = float(total)
# Dönüş için isfinite(number) ve Decimal(str(number)) == total aranır.
```

Gidiş-dönüş kontrolü JSON'a yazılan ondalık değeri korur. Hesap veya dönüşüm mevcut gösterimde güvenli biçimde saklanamıyorsa `HotelError` yükseltilir. Rezervasyon, oluşturma anındaki oda tipini, gecelik fiyatı ve hesaplanan toplamı kendi alanlarında saklar. Sonraki oda değişiklikleri eski kaydın fiyatını etkilemez.

## Yaşam döngüsü ve atomik kayıt

1. İlk veri çağrısında repository oda ve rezervasyonları yükler. Eksik dosya C02 üzerinden örnek veriyle oluşturulabilir. Bozuk dosyanın hatası çağırana iletilir.
2. Teklif kapasite, tarih ve fiyat doğrulaması yapar. Teklif sonrasında oluşturma, servisin güncel durumu üzerinden aynı kontrolleri yeniden çalıştırır.
3. `uuid4().hex[:8].upper()` değerine `ST-` eklenir. `set` ile aktif ve iptal edilmiş bütün kimlikler kontrol edilir. Çakışmada yeni kimlik üretilir.
4. Oluşturma yeni bir kayıt listesi hazırlar. İptal, `dataclasses.replace()` ile hedef kaydın durumunu değiştiren ayrı bir nesne ve ayrı bir liste oluşturur. İptal kaydında tarihi, müşteri bilgileri ve fiyatı aynen kalır.
5. Servis aday odaları ve rezervasyonları doğrular. Kontroller benzersizlik, alanlar, kayıtlı tutarın tutarlılığı, aktif oda bağlantısı, kapasite ve aktif aralık çakışmalarını kapsar. Oda başına tarih aralıkları sıralanınca herhangi bir çakışmayı bulmak için komşu aralıkları karşılaştırmak yeterlidir. İptal edilmiş kaydın bağlı odası silinmiş olabilir.
6. `JsonRepository.save()` geçici dosyayı tamamlar ve hedefi atomik olarak değiştirir. Servis ancak başarılı dönüşten sonra bellekteki kayıtları değiştirir. Tek servis örneğindeki değişiklikler `RLock` ile sıralanır.

```python
self._validate_candidate(rooms, reservations)
self.repository.save(rooms, reservations)
self._state = rooms, reservations
```

## Akış şemaları

```text
Oda arama
Tarih aralığını ve misafir sayısını doğrula → odaları yükle
→ kapasite filtresi → aktif çakışma filtresi → oda sözlüklerini döndür

Tarih çakışması
Aynı oda + aktif kayıt + hariç tutulan kimlik dışında mı?
  Hayır → sonraki kayıt
  Evet → yeni başlangıç < mevcut bitiş VE mevcut başlangıç < yeni bitiş?
    Evet → oda uygun değil
    Hayır → sonraki kayıt
Tarama tamamlandı → çakışma yok

Oluşturma
Müşteriyi doğrula → güncel teklif ve uygunluk kontrolü → benzersiz kimlik üret
→ aktif kayıtla aday listeyi oluştur → doğrula → atomik kaydet
  Başarı → belleği güncelle → rezervasyonu döndür
  Hata → HotelError, önceki durum korunur

İptal
Kimliği doğrula → kaydı bul → aktif mi?
  Hayır → HotelError
  Evet → iptal durumuyla aday listeyi oluştur → doğrula → atomik kaydet
    Başarı → belleği güncelle → oda tekrar uygun → iptal kaydını döndür
    Hata → HotelError, önceki durum korunur
```

## Müşteri paneline bağlama

- **M02** paylaşılan `app.service` üzerinden oda listesini ve tarih aramasını çağırır. Boş arama sonucu kullanıcıya uygun oda bulunmadığı şeklinde gösterilir.
- **M03** seçilen oda için önce teklif alır, kullanıcı onayından sonra müşteri bilgileriyle oluşturmayı çağırır. Oluşturma dönüşündeki kimlik kullanıcıya gösterilir. Arayüz, önceki teklif sonrası uygunluğun değişebileceğini ve oluşturmanın hata döndürebileceğini hesaba katmalıdır.
- **M04** kimlikle sorgulama yapar ve kullanıcı onayı sonrasında iptal çağırır. Başarılı dönüşte ekrandaki durum ve uygunluk yenilenir.

Çağrılarda anahtar sözcük argümanları, `YYYY-MM-DD` metni ve tam sayı misafir sayısı kullanılmalı. Hata durumunda `HotelError` mesajı gösterilmeli ve form verileri korunmalı.

## Doğrulama ve sınırlar

`python3 -m unittest discover -s tests -v` başlangıçta 42, C04 sonunda 66 başarılı test verdi. 24 yeni servis testi geçici JSON dosyalarıyla çalıştı. Kapsam oda araması ve sınır tarihleri, kesin para hesabı, kimlik çakışması, yeniden yükleme, fiyat geçmişi, bozuk dosya, başarısız yazmada geri dönüş ve dokuz yönetim metodunun yetki kontrolünü içeriyor. `git diff --check` başarılı oldu. Görünür GUI ve klavye gezinmesi denenmedi.

Servis ilk yüklemeden sonra kayıtları bellekte tutar. Dış süreçlerin dosya düzenlemeleri otomatik yüklenmez. Birden fazla servis örneği veya süreç arasında kilitleme ve çakışma denetimi bulunmaz. JSON ondalıkları C02 repository'sinin mevcut ayrıştırma kurallarına tabidir. Aday doğrulaması, geçmişten gelen sözleşme dışı kayıtlar varsa yazmayı durdurabilir.

C05 için sonraki adım, yetki kontrolü altında yönetim işlemlerini aynı aday doğrulama ve kayıt akışına bağlamaktır. Rezervasyon güncellemesinde `exclude_id` kullanılmalı ve oda değişmediğinde kayıtlı fiyat esas alınmalıdır.

## Olası sözlü sınav soruları

1. Tarihler neden çakışma hesabında `date` nesnesi, dönüşte ISO metni olarak kullanılır?
2. Çıkış günü başka bir müşterinin girişine hangi karşılaştırma sayesinde izin verilir?
3. Teklif alındığı halde oluşturma neden tekrar uygunluk kontrolü yapar?
4. İptal edilmiş kimlikler neden benzersizlik kontrolünde tutulur?
5. Oda fiyatı değiştikten sonra eski rezervasyon tutarı nereden okunur?
6. `Decimal` çarpımından sonra JSON sayısına geçerken hangi değerler reddedilir?
7. Dosya kaydetme hatasında bellekteki kayıt nasıl korunur?
8. Uygunluk kontrolü C05'te bir kaydın kendisiyle çakışmasını nasıl engelleyebilir?
