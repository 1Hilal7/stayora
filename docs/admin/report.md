STAYORA – Yönetici Paneli Proje Raporu

1. Projenin Amacı

Stayora, otel rezervasyonlarının ve otel yönetim işlemlerinin gerçekleştirildiği Python tabanlı bir masaüstü uygulamasıdır.

Yönetici panelinin amacı, oteldeki odaların, rezervasyonların, müşteri bilgilerinin, günlük doluluk durumunun ve gelir bilgilerinin merkezi bir arayüz üzerinden yönetilmesini sağlamaktır.

2. Kullanılan Teknolojiler

* Python 3.13
* Tkinter ve ttk
* Nesne yönelimli programlama (OOP)
* JSON veri saklama sistemi
* Decimal kütüphanesi
* Unittest ve Mock
* Git ve GitHub

3. Panel Mimarisi

Yönetici paneli modüler bir yapıda geliştirilmiştir. Her yönetim ekranı ayrı bir Python dosyasında ve ayrı bir sınıf içerisinde bulunmaktadır.

Arayüz, veri işlemlerini doğrudan JSON dosyası üzerinde gerçekleştirmez. Bütün veri işlemleri ortak HotelService sınıfı üzerinden yürütülür.

Bu yapı kodun okunabilirliğini, bakımını ve ekip üyelerinin birbirinden bağımsız çalışabilmesini kolaylaştırır.

4. Kullanılan Sınıflar

Sınıf	Görevi
AdminLoginPage	Yönetici giriş kontrolü
AdminPanel	Yönetim menüsü ve sayfalar arası geçiş
DashboardPage	Genel otel istatistikleri
RoomsPage	Oda ekleme, güncelleme ve silme
ReservationsPage	Rezervasyon arama, güncelleme ve iptal
CustomersPage	Müşteri bilgilerini listeleme ve arama
DailyStatusPage	Günlük oda doluluk durumunu görüntüleme
ReportsPage	Gelir ve rezervasyon istatistikleri

Bütün yönetim ekranları ttk.Frame sınıfından türetilmiştir.

5. Kullanılan Servis Fonksiyonları

* login(): Yönetici giriş kontrolü.
* is_admin(): Yönetici yetkisinin kontrol edilmesi.
* list_rooms(): Odaların listelenmesi.
* add_room(): Yeni oda eklenmesi.
* update_room(): Oda bilgilerinin güncellenmesi.
* delete_room(): Oda silinmesi.
* list_reservations(): Rezervasyonların listelenmesi ve aranması.
* update_reservation(): Rezervasyon güncellenmesi.
* cancel_reservation(): Rezervasyon iptali.
* list_customers(): Müşteri bilgilerinin aranması ve listelenmesi.
* get_dashboard(): Genel istatistiklerin alınması.
* get_daily_status(): Günlük doluluk bilgilerinin alınması.
* get_statistics(): Gelir ve rezervasyon istatistiklerinin alınması.

Oturum kapatma işlemi ortak uygulamanın logout() metodu üzerinden gerçekleştirilir.

6. Algoritmalar

6.1 Yönetici Giriş Algoritması

1. Kullanıcı adı ve şifre alınır.
2. Bilgiler ortak servise gönderilir.
3. Bilgiler doğruysa yönetici paneli açılır.
4. Bilgiler yanlışsa hata mesajı gösterilir.
5. Şifre alanı temizlenir.

6.2 Oda Yönetimi Algoritması

1. Form üzerinden oda bilgileri alınır.
2. Kapasite tam sayıya dönüştürülür.
3. Fiyat Decimal türüne dönüştürülür.
4. Bilgiler ortak servise gönderilir.
5. İşlem başarılıysa tablo yenilenir.
6. İşlem başarısızsa hata mesajı gösterilir.

6.3 Rezervasyon Yönetimi Algoritması

1. Arama bilgisi alınır.
2. Rezervasyonlar ortak servis üzerinden listelenir.
3. Seçilen rezervasyonun bilgileri forma aktarılır.
4. Rezervasyon güncellenebilir veya iptal edilebilir.
5. İşlem sonrasında liste yenilenir.

6.4 Günlük Doluluk Algoritması

Seçilen tarihe ait dolu ve boş odalar ortak servisten alınır. Oda numaraları müşteri kayıtlarıyla eşleştirilir ve bilgiler tabloya aktarılır.

Doluluk oranı Core sistemi tarafından hesaplanır ve yönetici ekranında gösterilir.

6.5 Gelir Algoritması

İptal edilmemiş rezervasyonların toplam tutarı ortak servis üzerinden alınır ve Türkçe para biçiminde gösterilir.

7. Hata Kontrolleri

* Hatalı kullanıcı adı veya şifre.
* Yetkisiz yönetici paneli erişimi.
* Geçersiz oda kapasitesi.
* Geçersiz oda fiyatı.
* Temsil edilemeyen ondalık fiyatlar.
* Oda seçilmeden güncelleme veya silme işlemi.
* Rezervasyon seçilmeden işlem yapılması.
* İptal edilmiş rezervasyonun yeniden güncellenmesi veya iptal edilmesi.
* Ortak servis tarafından bildirilen hatalar.

8. Son Revizyonlar

Fiyat girişinde float yerine Decimal kullanılarak hassasiyet kaybı önlenmiştir. Fiyatın güvenli şekilde saklanıp saklanamayacağına Core sistemi karar vermektedir.

Ortak format_money() fonksiyonu oluşturularak yönetim ekranlarında Türkçe para gösterimi sağlanmıştır.

Tablolarda App.Treeview stili kullanılmış, yatay ve dikey kaydırma çubukları düzenlenmiştir.

Dashboard ve oda yönetimi ekranlarında durum etiketlerinin görünürlüğü için pencere yerleşimleri iyileştirilmiştir.

Mevcut lacivert ve altın tasarım dili korunmuştur.

9. Test Sonuçları

* 24 yönetici paneli testi başarılıdır.
* Önceki dal çalıştırmasında 112 genel proje testi başarılıdır. Son birleşik sonuç test kaydında yer alır.
* 8 ek Core fiyat doğrulama kontrolü başarılıdır.
* Oda yönetimi ekranında Tab sırası kontrol edilmiştir.

960×640 pencere kontrolü ve 5 gerçek Core kayıt testi başarıyla tamamlanmıştır.

10. Yönetici Paneli Ekran Görüntüleri

### Yönetici girişi

Maskeli parola alanı, giriş düğmesi ve ana ekrana dönüş.

![Yönetici girişi ekranı](screenshots/login.png)

### Genel bakış

Seçilen günün doluluğu, oda ve müşteri sayıları ile toplam rezervasyon tutarı.

![Genel bakış ekranı](screenshots/dashboard.png)

### Oda yönetimi

Oda listesi, fiyat ve kapasite alanları ile ekleme, düzenleme ve silme düğmeleri.

![Oda yönetimi ekranı](screenshots/rooms.png)

### Rezervasyonlar

Rezervasyon araması, düzenleme formu ve sonuç tablosu.

![Rezervasyonlar ekranı](screenshots/reservations.png)

### Müşteriler

Müşteri araması, kayıt sayıları ve sonuç tablosu.

![Müşteriler ekranı](screenshots/customers.png)

### Günlük durum

Tarihe göre dolu ve boş odalar ile günlük doluluk özeti.

![Günlük durum ekranı](screenshots/daily-status.png)

### Gelir ve istatistikler

Aktif ve iptal edilmiş rezervasyon sayıları ile aktif rezervasyonların toplam tutarı.

![Gelir ve istatistikler ekranı](screenshots/reports.png)

11. Sonuç

Stayora yönetici paneli, nesne yönelimli programlama yaklaşımıyla modüler olarak geliştirilmiştir. Ortak Core sistemi kullanılarak oda, rezervasyon, müşteri ve istatistik işlemleri yönetici arayüzüne aktarılmıştır.

Geliştirme sürecinde veri güvenliği, fiyat hassasiyeti, kullanıcı deneyimi ve hata yönetimi dikkate alınmıştır. Son entegrasyon ve CI kontrollerinin ardından yönetici panelinin ana projeyle birleştirilmesi hedeflenmektedir.

[Son kabul ve test sonuçları](test-results.md)
