# Stayora müşteri paneli sunum notları

## Açılış

Müşteri paneli dört işlemi bir araya getiriyor: odaları görüntüleme, uygun oda
arama, rezervasyon oluşturma ve rezervasyon numarasıyla sorgulama ve iptal.

## Canlı demo

1. **Odalar** ekranını aç. 101 numaralı odanın kapasitesini ve gecelik fiyatını
   göster.
2. **Uygun Oda Ara** ekranında 10–12 Ocak 2027 tarihleri ve 2 kişi için ara.
   101 numaralı odayı seç ve **Seçilen Odayla Devam Et** düğmesine bas.
3. **Rezervasyon Yap** ekranında oda numarası, tarihler ve kişi sayısının
   aramadan geldiğini göster. Örnek ad, soyad ve telefon bilgilerini gir.
   **Fiyatı Gör** düğmesine bas. İki gecenin toplamı 3.000,00 TL.
4. Rezervasyonu onayla. Oluşan numarayı **Kopyala** düğmesiyle al ve
   **Rezervasyon Sorgula** ekranında kaydın Aktif olduğunu göster.
5. Rezervasyonu iptal et. Kaydın İptal Edildi durumuyla sorgulanabildiğini
   göster. Aynı tarihlerle yeniden arayıp 101 numaralı odayı sonuçta göster.

Demoyu geçici proje kopyasında ve örnek müşteri bilgileriyle yap.

## Teknik sorulara kısa yanıtlar

- **Frame ve Treeview ne işe yarıyor?** `ttk.Frame`, ekran bileşenlerini bir
  arada tutuyor. `Treeview`, oda kayıtlarını dört sütunlu tabloda gösteriyor.
- **Düğmeye basınca kod nasıl çalışıyor?** Düğmenin `command` ayarına bir metot
  veriyoruz. Tkinter bu metodu tıklama anında çağırıyor. Buna callback denir.
- **Uygunluğu ve fiyatı hangi bölüm belirliyor?** Panel form verisini topluyor
  ve `HotelService` metodunu çağırıyor. Core tarih çakışmasını ve kapasiteyi
  kontrol edip fiyatı hesaplıyor. Panel sonucu gösteriyor.
- **Kullanıcı onayı niçin ayrı bir adım?** Ön izleme fiyatı gösteriyor.
  `create_reservation()` yalnızca kullanıcı onay verdiğinde çağrılıyor.
- **İptal kaydı neden görünmeye devam ediyor?** Core kaydın durumunu
  `cancelled` olarak güncelliyor. Böylece rezervasyon numarasıyla geçmiş
  kayıt görülebiliyor ve oda yeniden aramaya dahil edilebiliyor.
- **Kalıcılığı nasıl doğruladın?** Uygulamayı kapatıp açtıktan sonra aynı
  numarayı sorguladım. Aktif kayıt ve daha sonra iptal durumu korunmuştu.