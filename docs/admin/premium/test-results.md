# Premium Admin - Test Sonuçları

## Ortam

macOS, Python 3.13 ve Tkinter.

## Doğrulanan testler

70 Admin testi başarılı olarak bildirildi. Bunların 10 tanesi geçici JSON dosyalarıyla gerçek HotelService üzerinde çalışmaktadır.

- Oda ekleme, güncelleme ve silme
- Tekrarlanan oda numarası kontrolü
- Decimal fiyat doğruluğu
- Kapasite azaltma ve dolu oda silme engelleri
- Rezervasyon çakışması, güncelleme ve iptal
- İptal sonrası tutar değişimi
- JSON kalıcılığı ve yönetici yetkisi

## Genel testler

Son doğrulanan genel çalıştırma: 170 test, 168 başarılı, 2 pencere boyutu hatası. Bu çalıştırma 10 yeni kabul testinden önce yapılmıştır. Nihai genel test sonucu: 180 test, 178 başarılı, 2 önceden mevcut pencere boyutu hatası. Son ölçüm: 1440x827.

## Bilinen sorunlar ve sınırlar

1440x900 hedef pencere boyutu macOS ortamında 1440x826 olarak ölçülmüştür. Aynı iki hata geliştirme öncesinde de bulunuyordu. Ortak bileşen testlerine müdahale edilmemiştir.

Manuel gezinme, küçültme, büyütme ve klavye kontrolleri öğrenci tarafından başarılı olarak bildirilmiştir. Üç hedef boyutun tamamı ayrı ayrı ölçülmemiştir. Gerçek servis testleri bütün arayüz kabul senaryolarını tek başına kapsamamaktadır.

A-T16: Uygulanamaz; isteğe bağlı aylık grafik geliştirilmedi.
