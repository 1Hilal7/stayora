# Stayora yazılım mimarisi

Stayora, tek süreçte çalışan bir Python/Tkinter masaüstü uygulamasıdır. Sunum katmanı kullanıcı olaylarını işler, servis iş kurallarını uygular ve repository dosya erişimini üstlenir.

```mermaid
flowchart TD
    A["main.py ve App · tek Tk, tek olay döngüsü"]
    C["Müşteri ekranları"]
    D["Yönetim ekranları"]
    S["Tek HotelService · iş kuralları ve oturum"]
    V["Doğrulayıcılar ve HotelError"]
    R["JsonRepository"]
    M["Room ve Reservation"]
    J["data/hotel.json"]
    A --> C & D
    C & D --> S
    S --> V & M & R
    R --> M & J
```

## Katmanlar ve nesneler

| Bileşen | Sorumluluk |
| --- | --- |
| [`main.py`](../../main.py) ve [`App`](../../app.py) | Pencereyi ve ortak temayı kurar, ana ekranı açar ve tek `mainloop()` çalıştırır. Geçişte önceki frame yok edilir. `show_admin()` panelden önce `is_admin()` çağırır. |
| [Sunum katmanı](../../ui/) | `HomePage`, `CustomerPanel`, `AdminLoginPage` ve `AdminPanel` sınıfları `ttk.Frame` türevleridir. Ortak kurucu imzası `(parent, app, service)`. Panel dallarında formlar, onaylar, tablolar ve kullanıcıya gösterilen hatalar bu katmandadır. |
| [`HotelService`](../../core/hotel_service.py) | Tek örneği `App` oluşturur. İlk veri çağrısında yüklenen oda ve rezervasyon listelerini bellekte tutar. Müşteri işlemlerini, yönetim yetkisini, oda yönetimini ve raporları 18 açık metotla sunar. |
| [`Room` ve `Reservation`](../../core/models.py) | `dataclass` nesneleri. `Room` oda numarası, tip, kapasite ve fiyatı taşır. `Reservation` müşteri, tarih, oda, gece, fiyat ve durum alanlarını taşır. `from_dict()` nesne üretir, `to_dict()` bağımsız sözlük döndürür. |
| [Doğrulayıcılar](../../core/validators.py) ve [`HotelError`](../../core/exceptions.py) | ISO takvim tarihlerini, aralıkları, pozitif tamsayıları, sonlu iki ondalıklı fiyatları ve kimlikleri kontrol eder. Telefonun ayraçlarını temizler, baştaki sıfırı ve varsa `+` işaretini korur. `HotelError`, `ValueError` alt sınıfıdır. |
| [`JsonRepository`](../../core/repository.py) | UTF-8 dosyayı okur, kök yapıyı ve model alanlarının türlerini doğrular. Yinelenen JSON anahtarlarını ve hassasiyet kaybına yol açan fiyatları reddeder. Bütün dosya yazmaları buradan geçer. |

## Paneller arasında veri akışı

Müşteri arama formu tarihleri ve misafir sayısını servise iletir. Servis tablo için oda sözlükleri döndürür. Form fiyatı gösterir ve ancak onaydan sonra oluşturma çağrısını yapar. Yönetici ekranı aynı servisten oda ve rezervasyon listelerini alır. Örneğin yönetici bir odayı ekledikten sonra müşteri araması aynı servis durumundan yeni odayı görebilir. Müşteri iptali de yönetim sorgusunda güncel durumuyla görünür. Panel verileri yeniden okuduğunda güncellemeleri görür. Yetkili işlemler için servis, route kontrolüne ek olarak `_require_admin()` çağırır.

Nesne yöneliminde kalıtım `ttk.Frame` ve `HotelError` sınıflarında, bileşim `App → HotelService → JsonRepository` zincirinde kullanılır. Testler servise geçici dosyayla çalışan bir repository verebilir. Servisin özel durum alanları ve bağımsız dönüş sözlükleri, ekranların kayıt listelerini doğrudan değiştirmesini önler. Güncelleme ve iptalde `dataclasses.replace()` yeni model örneği üretir.

## Algoritmalar ve kararlar

- **Uygunluk.** Geçerli tarih aralığı ve pozitif misafir sayısıyla başlar. Kapasitesi yeterli her oda için aynı odanın aktif kayıtları taranır. Yarı açık aralıkta çakışma koşulu `yeni_giriş < eski_çıkış and eski_giriş < yeni_çıkış` biçimindedir. Güncellemede kaydın kendi kimliği atlanır. Çıkış günü yeni konaklama başlayabilir.
- **Teklif ve kayıt.** Gece sayısı tarih farkıdır. Gecelik fiyatla çarpım `Decimal` ile yapılır. Oluşturma kilit içinde teklifi tekrar hesaplar, uygunluğu yeniden denetler ve geçmiş kimliklerle çakışmayan `ST-` önekli kimlik üretir. Fiyat ve oda tipi kayıt anındaki değerleriyle saklanır. Aynı odada tarih değişikliği kayıtlı fiyatla hesaplanır. Oda değişiminde yeni odanın tipi ve fiyatı alınır.
- **İptal ve oda silme.** İptal durum alanını `cancelled` yapar. Kimlik ve ayrıntılar korunur. İptal edilmemiş kaydı olan oda silinemez. Odanın kapasitesi mevcut aktif rezervasyonu geçersiz kılacak kadar düşürülemez.
- **Raporlar.** `giriş <= gün < çıkış` koşulundaki aktif kayıtlar günlük misafir listesini oluşturur. Benzersiz oda numaraları doluluk oranına girer. Oda yoksa oran sıfırdır. Aktif tutarlar tam sayı kuruşlarla toplanır. Dashboard müşteri sayısı tüm rezervasyonlardaki benzersiz normalize telefonlara dayanır. Müşteri listesi rezervasyon başına bir satır içerir.

## Atomik kalıcılık

1. Servis `RLock` içinde yeni aday listeleri hazırlar. Adayın alanlarını, benzersiz kimliklerini, oda ilişkilerini ve aktif tarih çakışmalarını doğrular.
2. Repository, varsa mevcut dosyanın okunabilir ve şemaya uygun olduğunu kontrol eder. Aday UTF-8 JSON aynı dizinde geçici bir dosyaya yazılır ve dosya kapatılır.
3. `os.replace()` ile hedef dosya değiştirilir. Hata halinde geçici dosya temizlenir ve servis belleğindeki eski durum korunur. Yeni durum ancak başarılı kayıt sonrasında belleğe alınır.

Varsayılan yol proje köküne bağlıdır. Dosya eksikse ilk erişim kurgusal örnek oda oluşturabilir. Geçerli mevcut dosyada teklif rezervasyon yazmaz. Bozuk veri için Türkçe `HotelError` döner. Eski çakışmalı aktif kayıtlar raporlama için okunabilir, ancak çakışma içeren aday durum kaydedilemez.

## Güvenlik ve kalıcılık sınırları

Demo parola kaynakta açık, yetki süreç belleğindedir ve çıkışta veya yanlış girişte kapanır. Giriş alanının maskelenmesi yalnızca ekrandaki karakterleri gizler. Rezervasyon numarasını bilen kullanıcı müşteri üzerinden sorgulama ve iptal yapabilir. JSON düz metindir. Bir servis içindeki kilit, ayrı süreçlerin birbirinin yazmasını engellemez. Otomatik dış değişiklik yükleme, yedekleme ve güç kaybına karşı ek disk senkronizasyonu yoktur.

[Model notları](c01_data_models.md) · [Repository](c02_json_repository.md) · [Doğrulama](c03_validation.md) · [Rezervasyon motoru](c04_reservation_engine.md) · [Yönetim servisleri](c05_hotel_management.md) · [Core son denetimi](c05_final_review.md)
