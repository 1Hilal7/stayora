# P01 Premium Core entegrasyonu

P01, `feature/premium-core` dalında ortak görsel altyapıyı ve ana giriş ekranını sağlar. Müşteri ve yönetici geliştiricileri, liderin `feature/premium-ui` dalına birleştirdiği ortak commit'i ve SHA duyurusunu temel alır. Her iki Premium panel PR'ı `feature/premium-ui` dalını hedefler. Nihai `main` birleştirmesi ekip liderine aittir.

## Dosyalar

| Dosya | Karar |
| --- | --- |
| `ui/theme.py` | Premium renk tokenları ve 4/8/12/16/24/32 spacing. Georgia veya sistemdeki serif başlıklar. Formlar, tablolar ve gövde sistem fontunu kullanır. Mevcut ttk stil adları korunur. |
| `ui/components.py` | Sidebar ve PageHeading uyumluluğu, Topbar, veri güncellenebilir Card ve KPICard, ScrollableFrame ve StatusBadge. Bileşenler gerçek ttk kontrollerini kullanır. Grafik ve çizim API'leri de bu modülden içe aktarılabilir. |
| `ui/charts.py`, `ui/illustrations.py` | Canvas grafikleri ve özgün yerel vektör çizimleri. Grafik güncellemesi önce tüm veriyi doğrular; Canvas çizimi güncelleme ve yeniden boyutlandırmada temizlenir. |
| `ui/home.py` | Lacivert marka bölümü, beş yıldızlı altın otel amblemi, fildişi giriş alanı, müşteri ve yönetici için ayrı kartlar. İki düğme mevcut App rotalarını çağırır. |
| `tests/test_core.py`, `tests/test_premium_components.py` | Tema beklentisinde Georgia başlık ve sistem gövde fontu. Yeni gerçek Tk kontrolleri ve mevcut ekranlar için geçici verili rota testi. |
| `AGENTS.md`, `CONTRIBUTING.md`, `PROJECT_SPEC.md`, `README.md` | Premium dal düzeni, kurulum ve ortak bileşen bağlantıları. |
| `docs/premium/` | Kullanıcı tarafından sağlanan ortak sözleşme, uygulanan API rehberi ve entegrasyon kaydı. |

## P01.1 marka ve ana ekran

`a68ddfa` sürümündeki ince kare çerçeve, mimari çizgiler ve merkezi giriş marka referansı olarak kullanıldı. Ortak amblem, simetrik cephe, kat çizgileri ve Canvas üzerinde beş altın yıldızla yeniden çizildi. Yıldızlar kurgusal Stayora kimliğinin parçasıdır. Ana ekranda amblem 152 piksel, Sidebar ve Topbar'da 40 piksel boyutunda gösterilir. `draw_logo(canvas, x, y, size)` öğe kimliklerini demet olarak döndürmeye devam eder.

Sol sütunun çerçevesi ve köşe süsleri pencere büyüdükçe yeniden çizilir. Sağ sütunda serif karşılama başlığı ve eş boyda iki giriş kartı bulunur. Altın müşteri düğmesi ile lacivert yönetim düğmesi kartların genişliğine yayılır. Constructor imzaları, menü sözlükleri, seçimi gösteren stiller ve App geri çağrıları P01 ile aynı sözleşmeyi kullanır.

## Müşteri paneli

`Topbar` öğelerine gerçek sayfa yönlendirmelerini verin ve açılan sayfayı `select(name)` ile işaretleyin. `exit_command` için `app.show_home` kullanın. Oda kartının başlığı ve metin alanları servis sözlüğünden, `RoomIllustration` girdisi `room_type` alanından gelir. Kartları `ScrollableFrame.content` içine yerleştirin. Tüm odalar listesinde uygunluk metnini ancak tarih araması sonucu biliniyorsa gösterin. Fiyat ön izlemesi, rezervasyon oluşturma, sorgulama ve iptal mevcut servis çağrılarıyla devam eder.

## Yönetici paneli ve veri akışı

`Sidebar` seçili yönetim ekranını, `KPICard` ilgili servis göstergesini sunar. Canvas grafiklerine panelin oluşturduğu etiket/değer satırları verilir. Grafikler veriyi her tarih veya rapor filtresi değişiminde panelden alır. Hesaplanan görsel durumlar `StatusBadge` için kullanılır. Çağrılar mevcut yetkili ve paylaşılan `HotelService` örneğinde yapılır.

| İhtiyaç | Mevcut servis ve eşleme |
| --- | --- |
| KPI ve günlük doluluk halkası | `get_dashboard(date=iso_date)` içinden `total_rooms`, `occupied_rooms`, `available_rooms` ve `occupancy_rate`. Halka, dolu ve müsait oda sayılarıyla beslenir. |
| 7 günlük doluluk çubukları | Seçilen haftanın yedi ISO günü için `get_daily_status(date=day)["occupancy_rate"]`. Etiket gün veya kısa tarih, değer doluluk yüzdesidir. |
| Oda durum haritası ve konaklayanlar | `get_daily_status(date=iso_date)` içindeki `occupied_rooms` ve `available_rooms` oda listeleri, `guests` o gün konaklayan rezervasyonlar. Oda numarası doğrudan metin olarak kullanılır. |
| Günlük giriş ve çıkış | `list_reservations()` içinden `status == "active"` kayıtları seçin. Giriş için `check_in == iso_date`, çıkış için `check_out == iso_date`. Ayrılış günü doluluğa dahil olmadığından çıkışlar yalnız `guests` üzerinden çıkarılamaz. |
| Rapor sayıları ve rezervasyon tutarı | `get_statistics()` toplam, aktif ve iptal sayıları ile aktif rezervasyon tutarlarının toplamını verir. İptal/aktif dağılımında yalnız bu iki kategori kullanılır. Tarihsel gelir grafiğinin hangi tarihe göre gruplanacağı seçilirse `list_reservations()` kayıtlarındaki `check_in`, `check_out`, `status` ve `total_price` alanları kullanılabilir. Ödeme ve kayıt oluşturma tarihi için geçerli bir veri alanı bulunmaz. |
| Müşteri listesi | `list_customers(query=...)` rezervasyon başına satır döndürür. Benzersiz müşteri KPI'sı `get_dashboard()` çıktısındaki `total_customers` alanıdır. |

18 mevcut servis metodu bu geliştirme için yeterlidir. Servis hata verirse panel `HotelError` mesajını gösterir ve hatalı bir sorguyu sıfır değerli grafik olarak sunmaz. Dolu oda ve konaklayan misafir seçimi Core'daki yarı açık tarih aralığını izler. Verilen örneklerin tam API imzaları [bileşen rehberindedir](COMPONENTS.md).

## Doğrulama

- Başlangıç testi macOS, Python 3.13.18 ve gerçek Tk ile 121 başarılı.
- P01 testleri mevcut 121 testi ve 12 yeni testi içerir. `python3 -m unittest discover -s tests -v` komutunda 133 başarılı, 0 başarısız, 0 atlanan.
- 960×640, 1200×760 ve 1440×900 boyutlarında gerçek Tk ana giriş düğmeleri, Tab sırası, Enter, mevcut müşteri sayfaları, yönetici giriş rotası ve yönetici sayfaları kontrol edildi. Gezinme testleri gerçek servis ve geçici otel JSON kopyası kullandı. Fare tekerleği gerçek Tk widget'ına üretilen olayla test edildi.
- Windows'ta gerçek pencere ve fiziksel fare tekerleği kontrolü bu turda çalıştırılmadı. P01 testi, henüz geliştirilmemiş Premium müşteri ve yönetici tasarımlarının birleşik kabulü yerine geçmez.
- Geçici demo kopyasında 7 Aralık 2026 için 12 dolu, 8 müsait oda, 4 giriş ve 0 çıkış doğrulandı. 7–13 Aralık doluluk serisi sırasıyla %60, %45, %30, %20, %10, %0 ve %15 çıktı. İstatistikler 25 rezervasyon, 20 aktif kayıt, 5 iptal ve 155.150,00 TL rezervasyon tutarı döndürdü. Müşteri sorgusu 25 rezervasyon satırı döndürdü.
- macOS ekran yakalaması ana Tk penceresini içeren bir görüntü vermedi. Teslime ekran görüntüsü eklenmedi.

### P01.1 doğrulaması

macOS ve Tk destekli Python 3.13.18 ile `/opt/homebrew/bin/python3.13 -m unittest discover -s tests -v` sonucunda 134 başarılı, 0 başarısız, 0 atlanan test. Ana ekranın 960×640, 1200×760 ve 1440×900 boyutlarında gerçek Tk widget sınırları, Canvas öğeleri, iki eş kart, odak sırası ve Enter eylemleri kontrol edildi. Ortak amblemin 40, 56 ve 152 piksel boyutlarındaki beş yıldızı ayrı doğrulandı. Ana ekran düğmeleri, geçici demo JSON kopyası ve gerçek servisle müşteri paneline ve yönetici girişine ulaştı. `git diff --check` temiz ve üretim JSON özeti `HEAD` ile aynı. Windows'ta P01.1 görsel kabulü çalıştırılmadı.
