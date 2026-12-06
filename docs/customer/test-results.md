# Stayora müşteri paneli test sonuçları

## Otomatik testler

- Dal: `feature/customer`
- Ortam: Windows, Python 3.13.12
- Komut: `py -3.13 -m unittest discover -s tests -v`
- Sonuç: Core güncellemesi alındıktan sonra 96 test geçti.
- Müşteri arayüzü testlerinde servis veya pencere davranışı gerektiğinde
  `unittest.mock` ile temsil edildi.

## Gerçek Core ile uygulama kontrolleri

Kontroller, deneme rezervasyonunu proje verisinden ayrı tutmak için geçici
bir Stayora kopyasında yapıldı.

| Senaryo | Gözlenen sonuç |
| --- | --- |
| Oda listeleme | 101 numaralı çift kişilik oda, 2 kişi kapasite ve 1.500,00 TL gecelik fiyatla listelendi. |
| Uygun oda arama ve seçim | 10–12 Ocak 2027 için 101 numaralı oda bulundu. Oda, tarihler ve kişi sayısı rezervasyon formuna aktarıldı. |
| Fiyat ön izlemesi ve kayıt | İki gece için toplam 3.000,00 TL gösterildi. Onaydan sonra rezervasyon numarası oluştu. |
| Kopyalama ve sorgulama | Rezervasyon numarası panoya kopyalandı ve numarayla aktif rezervasyon bulundu. |
| Kayıt kalıcılığı | Uygulama yeniden açıldığında rezervasyon Aktif görünüyordu. |
| Tarih çakışması | Aktif rezervasyon varken 101 numaralı oda aynı tarih aralığında listelenmedi. |
| İptal ve yeniden uygunluk | İptalden sonra oda aynı tarihler için tekrar listelendi. Uygulama yeniden açıldığında kayıt İptal Edildi durumundaydı. |
| Bulunmayan rezervasyon | Geçersiz bir rezervasyon numarasıyla sorguda kayıt bulunamadığı bildirildi. |
| Kapasite sınırı | İki kişilik oda için üç kişi girildiğinde kapasite uyarısı gösterildi. |

## Son inceleme kontrolleri

| Senaryo | Gözlenen sonuç |
| --- | --- |
| Rezervasyondan sonra aramaya dönüş | Önceki tablo ve seçim düğmesi gizlendi. Arama alanları dolu kaldı. |
| İptalden sonra aramaya dönüş | Önceki sonuç gizlendi. Yeniden arandığında 101 numaralı oda listelendi. |
| HotelError gösterimi | Bulunmayan rezervasyonun servis mesajı ayrı bir hata penceresinde göründü. |
| Regresyon testi | Geçersiz kılınan sonuç ekran yeniden açıldığında geri gelmedi. |
| Tab ve odak | Rezervasyon formunda Tab geçişi çalıştı. Fiyatı Gör düğmesinde odak çerçevesi görüldü. |
| Küçük pencere | Arama alanları, sonuç tablosu ve oda seçim düğmesi erişilebilir kaldı. |
