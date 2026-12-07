# Stayora yönetim paneli test sonuçları

## Önceki geliştirici kontrolleri

`feature/admin` dalındaki macOS ve Python 3.13.17 çalıştırmasında 24 yönetim testi ve bunları içeren 112 proje testi başarılı olarak kaydedildi. Ek olarak sekiz Core fiyat kontrolü ve geçici JSON ile beş kalıcılık kontrolü başarılı olarak kaydedildi. Oda yönetiminde Tab sırası kontrol edildi.

## Bağımsız kabul incelemesi

İncelenen PR ucu `3c9591a`, birleşik taban `main` üzerindeki `2a7a745`. Gerçek Tk oturumu macOS üzerinde çalıştırıldı. İş akışı doğrulamasında geçici JSON kullanıldı, onay ve bildirim pencereleri otomatik yanıtlandı.

| Kontrol | Gözlenen sonuç |
| --- | --- |
| Birleşik otomatik testler | 121/121 geçti. Atlanan test yok. 24 yönetim testi bu sayıya dahil. |
| Fiyat girişi | Sekiz senaryo geçti. `1500,50` ve `0,01` kabul edildi. Sıfır, negatif, NaN, sonsuz, üç ondalıklı ve kayıpsız temsil edilemeyen fiyatlar reddedildi. Reddedilen girişler dosyayı değiştirmedi. |
| Yerleşim | 960×640 ve 1200×760 boyutlarında giriş ve altı yönetim ekranı açıldı. Dashboard ve oda ekranının durum etiketleri görünür kaldı. |
| Dolu tablolar | Rezervasyon tablosu iki eksende, günlük durum tablosu dikeyde kaydırıldı. Günlük durum sütunları minimum genişliğe sığdı. Dört yönetim tablosu `App.Treeview` stilini kullandı. |
| Müşteri ve yönetim entegrasyonu | Giriş, çıkış, yetki engeli, oda işlemleri, müşteri rezervasyonu, yönetimden güncelleme ve iptal ile müşteri sorgusunun güncellenmesi geçti. |
| Doluluk, gelir ve kalıcılık | Doluluk ve toplam tutar işlemlerle güncellendi. Yeniden başlatma sonrasında iptal durumu ve kayıtlı tutar korundu. |
| GitHub CI | `3c9591a` için iki kontrol de başarılı. İncelenen iş günlüğünde grafik ortamı olmadığı için 22 Tk testi atlandı. |

[PR #4](https://github.com/1Hilal7/stayora/pull/4) · [Birleşik CI günlüğü](https://github.com/1Hilal7/stayora/actions/runs/47790564244/job/146531491454)

Tüm ekranlarda ayrıntılı klavye odak kabulü açık. Yerel temizlik değişiklikleri için yeni CI sonucu, değişiklikler PR’a gönderildikten sonra oluşacak.
