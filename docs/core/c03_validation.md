# C03 · Doğrulama ve hata yönetimi

`core/validators.py`, hizmet katmanına verilen alan değerlerini kontrol eder ve gerektiğinde normalize eder. İşlevler doğrudan çağrılabilir ve dosya veya GUI erişimi gerektirmez.

## İşlevler

| İmza | Sorumluluk |
| --- | --- |
| `parse_date(value: object, field_name: str = "Tarih") -> date` | `YYYY-MM-DD` metnini ayrıştırır ve takvimde geçerli bir gün olduğunu doğrular. |
| `validate_date_range(check_in: object, check_out: object) -> tuple[date, date]` | Giriş ve çıkış tarihlerini ayrıştırır. Çıkış girişten sonra olmalıdır. |
| `validate_guest_count(value: object) -> int` | Misafir sayısını pozitif tam sayı olarak doğrular. |
| `validate_room_capacity(value: object) -> int` | Oda kapasitesini pozitif tam sayı olarak doğrular. |
| `validate_nightly_price(value: object) -> Decimal` | Pozitif, sonlu ve kuruş hassasiyetindeki fiyatı doğrular. |
| `validate_guest_capacity(guest_count: object, capacity: object) -> None` | İki değeri doğrular ve misafir sayısının kapasiteyi aşması durumunda hata üretir. Eşitlik geçerlidir. |
| `validate_room_number(value: object) -> str` | Dış boşlukları temizlenmiş, dolu oda numarasını döndürür. Baştaki sıfırlar ve harfler korunur. |
| `validate_room_type(value: object) -> str` | `single`, `double`, `family` ve `suite` değerlerini kabul eder. |
| `validate_reservation_id(value: object) -> str` | `ST-` önekini ve ardından sekiz büyük onaltılık karakteri doğrular. |
| `validate_first_name(value: object) -> str` | Adın dolu bir metin olmasını sağlar. |
| `validate_last_name(value: object) -> str` | Soyadın dolu bir metin olmasını sağlar. |
| `normalize_phone(value: object) -> str` | Boşluk, tire ve parantezleri çıkarır. İsteğe bağlı baştaki `+` ile 10–15 ASCII rakamı kabul eder. |
| `validate_reservation_status(value: object) -> str` | `active` ve `cancelled` değerlerini kabul eder. |
| `_required_text(value: object, field_name: str) -> str` | Modül içi yardımcı işlev. `str.strip()` ile dış boşlukları temizler ve boş ya da metin dışı değeri reddeder. |
| `_positive_integer(value: object, field_name: str) -> int` | Modül içi yardımcı işlev. Tam tür ve pozitiflik kontrolünü ortaklaştırır. |

## Biçim, tür ve hassasiyet

- `re.fullmatch()` metnin tamamını denetler. Tarih biçimi doğrulandıktan sonra `date.fromisoformat()` ay ve gün sınırlarını, artık yıllar dahil, kontrol eder. Açıkça tanımlanmış kurala göre geçmiş tarihler kabul edilir.
- `bool`, Python'da `int` alt sınıfıdır. `type(value) is int` kontrolü bu yüzden `True` ve `False` değerlerini dışarıda bırakır. `2.0` ve `"2"` de tam sayı alanlarında reddedilir. Tkinter formundan gelen sayısal metni çağıran katman dönüştürür.
- Fiyat, `int`, `float` veya `Decimal` olarak alınır. `Decimal(str(value))` bir float'ın ondalık metin gösteriminden dönüşüm yapar. `is_finite()` hem NaN hem sonsuz değerleri karşılaştırmadan önce eler. `as_tuple()` basamakları ve üssü verir. Sondaki sıfırlar basamak hesabından çıkarıldığı için `Decimal("1500.0100")` kabul edilir. `1500.001` hata üretir ve değer yuvarlanmaz. Kontrol, etkin Decimal bağlamının hassasiyetinden bağımsızdır.
- Metin alanlarının dış boşlukları temizlenir. Ad ve soyadda Türkçe karakterler, iç boşluklar ve noktalama korunur. Oda numarası sayıya çevrilmez. Oda tipi, durum ve kimlikte büyük-küçük harf sözleşmeye göre kontrol edilir. Telefon kontrolü yalnızca biçim ve rakam sayısını kapsar.

```python
start, end = validate_date_range("2024-02-29", "2024-03-02")
nights = (end - start).days  # 2
nightly_price = validate_nightly_price(1500.01)  # Decimal("1500.01")
phone = normalize_phone("0 (555) 000-00-00")  # "05550000000"
validate_guest_capacity(2, 2)  # Başarılı, dönüş değeri None
```

## Hata yönetimi

`HotelError`, `ValueError` alt sınıfıdır. Ek istisna sınıfı kullanılmaz. Örneğin `parse_date("2023-02-29")` takvim hatasını Türkçe bir `HotelError` olarak yükseltir. `raise ... from error` özgün hatayı `__cause__` alanında saklar. Tkinter çağıranı aynı `HotelError` türünü yakalayarak mesajı gösterebilir. C02 repository hata sözleşmesi korunur.

## C04 ve C05 entegrasyonu

1. **C04 · Oda arama.** `find_available_rooms()` tarih aralığını ve misafir sayısını bir kez doğrulamalı. Odaları kapasiteye göre filtrelemeli, ardından tarih çakışması kuralını uygulamalı. Tek bir odanın yetersiz kapasitesi aramanın tamamını hata ile kesmemeli.
2. **C04 · Teklif ve kayıt.** `quote_reservation()` ve `create_reservation()` oda numarası, tarih aralığı ve misafir sayısını doğrulamalı. Seçilen oda bulunduğunda `validate_guest_capacity()` çağrılmalı. Oluşturma ayrıca ad, soyad ve telefonu doğrulamalı ve uygunluğu tekrar kontrol etmeli. Gece hesabında `date`, fiyat hesabında `Decimal` kullanılmalı. Mevcut şema için tarihleri `isoformat()` ile metne, para alanlarını JSON sayılarına dönüştürürken sonluluk ve hassasiyet korunmalı. Yeni kimliğin benzersizliği iptal edilmiş kayıtlar dahil repository kayıtları üzerinden kontrol edilmeli.
3. **C04 · Sorgulama ve iptal.** `get_reservation()` ve `cancel_reservation()` arama öncesinde `validate_reservation_id()` çağırmalı. Kaydın bulunması ve yeniden iptalin engellenmesi servis sorumluluğudur. `list_rooms()` parametre almaz ve model kayıtlarını bağımsız sözlük olarak döndürür.
4. **C05 · Yönetim.** Oda ekleme ve düzenleme akışında numara, tip, kapasite ve fiyat doğrulayıcıları kullanılabilir. Rezervasyon düzenleme müşteri akışıyla aynı doğrulayıcıları kullanabilir. Günlük durum ve dashboard için `parse_date()` çağrılabilir. Yönetici yetkisi, oda numarası benzersizliği, kapasite değişikliğinin mevcut rezervasyonlara etkisi ve durum geçişleri servis düzeyinde kontrol edilir. Durum doğrulayıcısı bir değerin sözleşmedeki iki durumdan biri olduğunu kontrol eder.

C03 alan doğrulamasıyla sınırlıdır. Kayıtlar arası kurallar ve servis akışları C04 ve C05 kapsamındadır. Fiyat doğrulayıcısı büyüklük üst sınırı koymaz. Çok büyük tutarların ve hesaplanan toplamın mevcut sayı temsiline güvenli dönüşümü servis entegrasyonunda ele alınmalıdır.

## Test sonuçları

`python3 -m unittest discover -s tests -v` başlangıçta 28, C03 sonunda 42 başarılı test verdi. Eklenen 14 test tarih aralıklarını, artık yılları, hatalı sayı ve metin türlerini, fiyat hassasiyetini, kapasite sınırını, telefon ve kimlik biçimini, izin verilen değerleri ve istisna uyumluluğunu kapsar. `git diff --check` başarılı oldu.

## Olası sözlü sınav soruları

1. Tarih için hem düzenli ifade hem `date.fromisoformat()` kullanmanın amacı nedir?
2. 1900 ve 2000 yıllarının 29 Şubat için farklı sonuç vermesinin nedeni nedir?
3. `isinstance(True, int)` neden doğrudur ve proje bu değeri nasıl reddeder?
4. `Decimal(1500.01)` ile `Decimal(str(1500.01))` nasıl farklı sonuç verebilir?
5. İki ondalık basamak sınırı neden yuvarlama yapmadan kontrol edilir?
6. Oda numarası ve telefonun metin olarak kalması hangi verileri korur?
7. Rezervasyon kimliğinin biçim kontrolü ile benzersizlik kontrolü nerede yapılır?
8. Hata zinciri `HotelError` mesajı gösterilirken hata ayıklamaya nasıl yardımcı olur?
