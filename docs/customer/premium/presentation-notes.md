# Stayora Premium — Müşteri Paneli Sunum Notları

## Demo sırası — yaklaşık 3 dakika

**0:00–0:30 · Görevim**
Stayora'nın Premium müşteri panelinden sorumluydum. Müşteri oda listesini inceleyebiliyor, tarih ve kişi sayısına göre uygun oda arayabiliyor, fiyat teklifi alabiliyor ve rezervasyonunu sorgulayıp iptal edebiliyor. Ekranlar ortak temayı ve App'in oluşturduğu HotelService nesnesini kullanıyor.

**0:30–1:15 · Odalar ve arama**
Odalarımız sayfasında aynı oda listesini kart veya tablo görünümünde gösterebiliyorum. Uygun Oda Ara ekranında tarih ve kişi sayısını servise gönderiyorum. Servisin döndürdüğü uygun odalara oda türü ve fiyat filtrelerini uyguluyorum. Bir kriteri değiştirince eski sonuç ve seçim kayboluyor. Karttan seçtiğim odayı tabloya, oradan da rezervasyon formuna aktarabiliyorum.

**1:15–2:00 · Fiyat teklifi ve onay**
Fiyatı Gör düğmesi Core'dan güncel teklif alıyor. Özette oda türü, tarihler, gece sayısı ve toplam tutar yer alıyor. Formda bir alan değişirse eski teklif temizleniyor. Onay verildiğinde servis rezervasyonu oluşturuyor ve ekranda kopyalanabilir bir numara gösteriliyor.

**2:00–3:00 · Sorgu, iptal ve testler**
Rezervasyon numarasıyla kaydı sorguluyorum. İptal onayında Hayır'ı seçince kayıt aktif kalıyor. Evet'i seçince durum İptal Edildi olarak güncelleniyor. Geçici JSON dosyasıyla uygulamayı yeniden açıp hem rezervasyonun hem iptal durumunun korunduğunu doğruladım. Windows'ta 136 testten 134'ü geçti. İki pencere boyutu testi 1440×900 bekliyordu, Tk ise 1440×845 açabildi. Bu iki kontrol uygun ekran ortamında tekrarlanacak.

## Hocanın sorabileceği teknik sorular

**Uygun odaya hangi katman karar veriyor?**
`HotelService.find_available_rooms()` tarihleri ve kapasiteyi değerlendiriyor. Müşteri ekranı dönen listeyi fiyat ve oda türüne göre daraltıyor.

**Arama alanı değişince eski sonuçlar nasıl temizleniyor?**
Form alanları `StringVar` kullanıyor. `trace_add("write", ...)` değişikliği yakalıyor ve `invalidate_results()` eski satırları ve seçimi temizliyor.

**`ttk.Frame` kullanmanın amacı ne?**
Her ekranı kendi bileşenlerini ve metotlarını taşıyan bir sınıf olarak tanımlıyorum. Örneğin `RoomSearchPage` arama formuyla ilgileniyor. `CustomerPanel` ise hangi sayfanın gösterileceğini yönetiyor. Hepsi App'in açtığı tek Tk penceresinde çalışıyor.

**Fiyat karşılaştırmasında neden `Decimal` kullandın?**
Ondalık fiyat sınırlarını tam ondalık değerler olarak karşılaştırmak için. Örneğin `1500,00` girdisi sayıya çevrilir ve tam bu fiyattaki oda üst sınıra dâhil edilir.

**Kullanıcı fiyatı görünce rezervasyon hemen oluşuyor mu?**
Fiyatı Gör önce `quote_reservation()` çağırıyor. Kayıt ancak açık onaydan sonra `create_reservation()` ile oluşuyor. Core kayıt sırasında oda uygunluğunu tekrar kontrol ediyor.

**Veri kalıcılığını nasıl doğruladın?**
Geçici bir `hotel.json` kopyasıyla kayıt oluşturdum. Uygulamayı kapatıp aynı dosyayla açtım ve aynı numarayı sorguladım. İptalden sonra aynı işlemi tekrarladım.
