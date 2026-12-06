STAYORA – Yönetici Paneli Sunum Notları

1. Görev Tanımım

Stayora projesinde üçüncü ekip üyesi olarak yönetici panelinin geliştirilmesinden sorumluyum.

Yönetici giriş ekranını, oda yönetimini, rezervasyon yönetimini, müşteri ekranını, günlük doluluk ekranını ve gelir istatistiklerini geliştirdim.

2. Sunum Konuşması

Yönetici panelimizi Python ve Tkinter kullanarak geliştirdim. Her yönetim ekranını ayrı bir sınıf ve dosya içerisinde oluşturdum.

Nesne yönelimli programlama sayesinde kodlarımızı modüler hale getirdim. Bütün yönetim ekranları ttk.Frame sınıfından türetilmektedir.

Veri işlemlerini doğrudan JSON dosyasına yazmak yerine ortak HotelService sınıfını kullandım. Böylece müşteri ve yönetici panellerinin ortak veriler üzerinden çalışabilmesi hedeflendi.

Yönetici panelinde oda ekleme, güncelleme, silme, rezervasyon arama, rezervasyon güncelleme, iptal etme ve müşteri görüntüleme işlemleri yapılabilmektedir.

Son revizyonda fiyat hassasiyeti sorununu Decimal kullanarak düzelttim. Ayrıca pencere yerleşimlerini, kaydırma çubuklarını ve Türkçe para biçimlendirmesini iyileştirdim.

24 Admin testi ve toplam 112 proje testi başarıyla çalıştırıldı. Ek olarak 8 Core fiyat kontrolü gerçekleştirildi.

3. Hocanın Sorabileceği Sorular

Neden class kullandınız?

Her ekranın kendi özellikleri ve fonksiyonları bulunmaktadır. Class kullanımı kodun düzenli ve modüler olmasını sağlar.

Kalıtımı nerede kullandınız?

Yönetim ekranlarımız ttk.Frame sınıfından türetilmektedir.

self ne işe yarar?

Oluşturulan nesnenin kendi değişkenlerine ve metotlarına erişmesini sağlar.

super().init() neden kullanılır?

Üst sınıfın kurucu metodunu çalıştırarak Frame nesnesini hazırlar.

Neden her ekran ayrı dosyada?

Kodun okunabilirliğini artırmak ve bakımını kolaylaştırmak için.

HotelService neden kullanıldı?

Veri işlemlerinin tek bir ortak katman üzerinden yapılmasını sağlamak için.

Neden doğrudan JSON dosyasına yazmadınız?

Veri tutarlılığını korumak ve ortak doğrulama kurallarını kullanmak için.

Decimal neden kullanıldı?

Ondalıklı fiyat bilgilerinde float kaynaklı hassasiyet kaybını önlemek için.

Treeview ne işe yarar?

Oda, müşteri ve rezervasyon bilgilerini tablo halinde görüntüler.

try-except neden kullanıldı?

Oluşabilecek hataları yakalayarak uygulamanın kapanmasını önlemek ve kullanıcıya açıklayıcı hata mesajları göstermek için.

bind() ne işe yarar?

Klavye veya fare olaylarını ilgili fonksiyonlara bağlar.

Mock nedir?

Testlerde gerçek servis yerine kontrollü bir taklit nesne kullanılmasını sağlar.

pack ve grid arasındaki fark nedir?

pack bileşenleri belirli yönlerde yerleştirir. grid ise satır ve sütun yapısına göre yerleştirir.

GitHub’da neden ayrı branch kullandınız?

Ekip üyelerinin birbirlerinin kodlarını bozmadan bağımsız geliştirme yapabilmesi için.

4. Uygulama Gösterim Sırası

1. Yönetici giriş ekranı.
2. Genel Bakış.
3. Oda ekleme ve güncelleme.
4. Rezervasyon yönetimi.
5. Müşteri arama.
6. Günlük doluluk durumu.
7. Gelir ve istatistikler.
8. Oturum kapatma.
9. Otomatik test sonuçlarının gösterilmesi.