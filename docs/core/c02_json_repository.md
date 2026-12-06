# C02 · JSON repository ve veri kalıcılığı

`JsonRepository`, oda ve rezervasyonları tek UTF-8 JSON dosyasında saklar. Varsayılan dosya proje kökündeki `data/hotel.json` dosyasıdır. Kök nesne iki liste içerir. `rooms` listesi `Room` alanlarını, `reservations` listesi `Reservation` alanlarını taşır. Testler geçici dizinlerde kendi dosyalarını oluşturur.

## Metotlar

| Metot | İşlev |
| --- | --- |
| `__init__(self, path: str \| Path \| None = None)` | Dosya yolunu hazırlar. Göreli özel yol, nesne oluşturulduğu andaki çalışma dizinine bağlanır. Kurulum sırasında dosya açılmaz. |
| `load(self) -> tuple[list[Room], list[Reservation]]` | Dosyayı okur ve iki model listesi döndürür. Dosya eksikse kurgusal örnek oda ve boş rezervasyon listesi oluşturur. |
| `save(self, rooms: list[Room], reservations: list[Reservation]) -> None` | Varsa mevcut dosyanın okunabilir ve geçerli olduğunu kontrol eder. Verilen modelleri JSON olarak kaydeder ve başarısızlıkta `HotelError` yükseltir. |
| `_read(self) -> tuple[list[Room], list[Reservation]]` | UTF-8 metni ayrıştırır ve `_decode` çağırır. Eksik dosya durumunu çağırana iletir. |
| `_decode(data)` | Kök alanlarını denetler ve iki listeyi `_decode_records` ile dönüştürür. |
| `_decode_records(records, model, collection)` | Listeyi, her kaydın alan kümesini ve temel alan türlerini kontrol eder. `from_dict()` ile model nesnelerini üretir. |
| `_write(self, data: dict) -> None` | Üst dizinleri oluşturur, JSON'u geçici dosyaya yazar, dosyayı kapatır ve hedefe taşır. |

## Okuma ve model dönüşümleri

`Path(__file__).resolve().parents[1]` ifadesinde `__file__` repository modülünün yoludur. `resolve()` mutlak yolu verir ve `parents[1]` proje kökünü seçer. Bu nedenle farklı bir dizinden başlatıldığında varsayılan hedef aynı kalır.

```python
content = self.path.read_text(encoding="utf-8")
return self._decode(json.loads(content))
```

`json.loads()` metinden Python sözlük, liste ve değerlerini üretir. `dataclasses.fields()` modelde tanımlı alan adlarını ve türlerini verir. Dataclass tür açıklamaları kendi başına çalışma zamanında doğrulama yapmadığından repository türleri denetler. Para alanlarında JSON tamsayısı veya ondalıklı sayı kabul edilir. Bir `bool` Python'da `int` alt sınıfıdır. Tam tür kontrolü sayesinde `true` bir kapasite değeri olarak kabul edilmez.

`from_dict()` her kayıttan yeni bir model üretir. Kaydetme yönünde `to_dict()` çağrısı modelin alanlarını JSON'a uygun anahtar ve değerlere dönüştürür. Okuma ve yazma sırasında aynı şema denetimi uygulanır. `"007"` ve `"05550000000"` metin olarak kalır. Rezervasyonun durumu, oda tipi ve kayıtlı fiyatları kendi alanlarından okunur. Örneğin odanın güncel gecelik fiyatı 2400 TL iken eski rezervasyon 1500,50 TL gecelik fiyatını ve 3001 TL toplamını koruyabilir.

## Atomik kaydetme

Önce mevcut dosya okunarak bozuk içeriğin korunması sağlanır. Yeni veriler doğrulamadan geçtikten sonra `Path.mkdir(parents=True, exist_ok=True)` gerekli dizinleri oluşturur. `NamedTemporaryFile`, geçici dosyayı hedefle aynı dizinde açar. `delete=False`, dosya kapatıldıktan sonra `os.replace()` çağrısına kadar geçici yolun var kalmasını sağlar.

```python
with NamedTemporaryFile(
    mode="w", encoding="utf-8", dir=self.path.parent, delete=False
) as temporary:
    temp_path = Path(temporary.name)
    json.dump(data, temporary, ensure_ascii=False, allow_nan=False, indent=2)
    temporary.write("\n")
os.replace(temp_path, self.path)
```

`with` bloğu dosyayı kapatır. `ensure_ascii=False` Türkçe harfleri UTF-8 metin olarak okunabilir tutar. `math.isfinite()` alan doğrulamasında sonlu olmayan fiyatları reddeder. `allow_nan=False` JSON yazıcısında da sonlu olmayan sayılara izin verilmemesini sağlar. `os.replace()` aynı dosya sistemi içinde tamamlanmış geçici dosyayı tek adımda hedefe taşır. Değiştirme öncesinde hata olursa mevcut dosya yerinde kalır. `finally` bloğu geçici yolu temizler.

## Hata durumları

- Eksik dosya, `load()` sırasında kurgusal 101 numaralı oda ve boş rezervasyon listesiyle oluşturulur. Doğrudan `save()` çağrısı eksik bir dosyaya verilen kayıtları yazar.
- Bozuk JSON, UTF-8 çözümleme hatası, eksik veya fazla alan, yanlış alan türü ve sonlu olmayan fiyat geçersiz veri olarak bildirilir. `save()` bu durumlarda mevcut dosyayı korur.
- Okuma izni, dizin oluşturma, yazma ve değiştirme hataları Türkçe açıklamalı `HotelError` olarak iletilir. `raise ... from error` hata zincirinde özgün istisnayı saklar.
- Başarısız yazma sırasında oluşturulmuş boş üst dizinler kalabilir. Dosya sistemi geçici dosyanın silinmesini de reddederse temizlik hatası çağırana iletilir.

## Doğrulama

`python -m unittest discover -s tests -v` ortamda `python` komutu bulunmadığı için başlatılamadı. `python3 -m unittest discover -s tests -v` ile başlangıçta 15 test, C02 sonrasında 28 test geçti. 13 yeni testin verileri `TemporaryDirectory` ile yalıtıldı.

| Senaryo | Testte doğrulanan sonuç |
| --- | --- |
| Geçerli dosya, ilk okuma ve eksik dizin | Modeller yüklenir, kurgusal başlangıç dosyası oluşur ve gerekli üst dizinler açılır. |
| Kaydetme ve yeniden yükleme | Türkçe karakterler, baştaki sıfırlar, iptal durumu, rezervasyon oda tipi ve kayıt anındaki fiyatlar korunur. |
| Bozuk içerik ve yanlış şema | Okuma ve kaydetme hatayı bildirir. Bozuk dosyanın baytları korunur. |
| Model alanları, sayı sınırları ve okuma hatası | Her eksik alan, sonsuz değerler ve dizin üzerinde dosya okuma girişimi hata üretir. |
| Atomik değiştirme | Aynı dizindeki geçici dosya tam içerik taşır ve değiştirme anına kadar özgün içerik okunabilir. |
| Yazma ve değiştirme hataları | Simüle edilen hatalardan sonra özgün baytlar korunur ve geçici dosya kalmaz. |
| Farklı çalışma dizini | Varsayılan dosya yolu proje köküne bağlı kalır. |

## Sınırlar ve entegrasyon

Repository dosyanın yapısını denetler. Kapasite ve fiyat aralığı, izin verilen durumlar, tarih sırası, telefon normalizasyonu, rezervasyon çakışmaları ve fiyat hesabı servis katmanındaki iş kurallarına aittir. Dosya bütün olarak belleğe alınır ve her kayıtta bütün olarak yazılır. Atomik değiştirme yarım dosya görünmesini önler. Birden fazla sürecin yazması için kilitleme veya çakışma denetimi bulunmadığından son başarılı yazma önceki değişikliği geçersiz kılabilir. Ani güç kaybı için ayrıca disk senkronizasyonu yapılmaz.

Servis entegrasyonunda önce yeni liste hazırlanmalı, ardından `save()` başarıyla döndüğünde servis belleğindeki durum güncellenmelidir. Dosya bozuksa çağıran katman `HotelError` mesajını kullanıcıya göstermelidir. GUI gezinmesi ve klavye kullanımı bu çalışmanın doğrulamasına dahil edilmedi.

## Olası sözlü sınav soruları

1. Varsayılan yol neden `Path.cwd()` üzerinden kurulmaz?
2. `Room.from_dict()` ve `Room.to_dict()` veri akışının hangi yönlerinde kullanılır?
3. Oda numarası ve telefon neden JSON metni olarak saklanır?
4. Dataclass tür açıklamaları varken repository neden tür kontrolü yapar?
5. Eksik dosya ile bozuk dosya uygulamada hangi farklı akışları başlatır?
6. Geçici dosya neden hedefle aynı dizinde oluşturulur ve değiştirmeden önce kapatılır?
7. Yazma sırasında hata oluşursa özgün dosya ve geçici dosya ne durumda kalır?
8. Oda fiyatı güncellendiğinde eski rezervasyonun tutarı nasıl korunur?
9. Atomik değiştirme eşzamanlı iki kaydetme işleminin hangi sorununu çözemez?
10. `patch()` ile değiştirme hatasını simüle etmek neyi doğrular?
