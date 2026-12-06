# Stayora birleşik final raporu taslağı

Yazım tabanı [proje sözleşmesi](../../PROJECT_SPEC.md) ve [kabul matrisi](requirements-matrix.md). Son raporda her ekran ve test için kullanılan dal veya birleşik commit belirtilir.

## 1. Kapak

STAYORA — Otel Rezervasyon ve Yönetim Sistemi. Ders ve öğretim elemanı, okul, ekip üyeleri ve öğrenci numaraları, teslim tarihi ve sürüm bilgisi ekip tarafından doldurulacak.

## 2. Proje amacı ve kapsamı

Müşteri oda uygunluğunu sorgular, teklif alır, rezervasyon oluşturur ve geçmiş kaydını sorgular. Yönetici, lokal otel verisini yönetir ve günlük durumu izler. Varsayımlar, kurgusal örnek veri ve kapsam dışındaki ödeme/çevrimiçi hizmetler açıklanır.

## 3. Teknolojiler

Python 3.11 ve üzeri, Tkinter/ttk, UTF-8 JSON ve standart kütüphane. Windows ve macOS komutları ile Tkinter doğrulaması [README](../../README.md) üzerinden verilir. Laboratuvar makinesindeki Python/Tk sürümü teslimden önce kaydedilecek.

## 4. İşlevsel gereksinimler

Müşteri ve yönetici görevlerini ayrı alt başlıklarda listele. Her işlevi ilgili servis ve kabul satırıyla ilişkilendir. Core kanıtını, son panel kabulüyle birlikte raporla. [Kabul matrisi](requirements-matrix.md)

## 5. Yazılım mimarisi

Tek pencere, tek olay döngüsü ve tek servis. Arayüz → servis → repository bağımlılığını mimari şemayla göster. Yetki kontrolünü ve arayüzün bağımsız sözlüklerle çalışmasını açıkla. [Mimari](../core/architecture.md) · [Ortak arayüz](../core/c06_shared_ui.md)

## 6. Veri modelleri ve OOP

Oda ve rezervasyon alanlarını, listeleri/sözlükleri, benzersiz kimlik kümelerini ve tarih/para türü kararlarını açıkla. `dataclass`, `ttk.Frame` kalıtımı, bileşim, repository enjeksiyonu ve kopya döndürme örneklerini kullan. [C01 veri modelleri](../core/c01_data_models.md)

## 7. Müşteri modülü

Oda listesi → uygun oda arama → form ön doldurma → teklif ve onay → numarayla sorgu ve iptal. Müşteri dalındaki raporu ve demo verisini temel al. Son revizyonun akışını ve görüntülerini birleşik commit üzerinde güncelle. [Müşteri modül raporu](https://github.com/1Hilal7/stayora/blob/5bcefd8e5fb0a4941d32d8eb329444dd85b97241/docs/customer/report.md)

## 8. Yönetim modülü

Giriş/çıkış ve yetki, dashboard, oda işlemleri, rezervasyon düzenleme, müşteri arama, günlük durum ve istatistik. Seçilen günün doluluğu ile tüm dönem rezervasyon toplamını ayır. Son ekranlar ve test kanıtları ekipten bekleniyor. [Yönetim dalı kaynakları](https://github.com/1Hilal7/stayora/tree/80d8f0456b9834697d19f10bf2b623790e5828c7/ui/admin) · [C05 yönetim servisleri](../core/c05_hotel_management.md)

## 9. Algoritmalar ve altı akış şeması

| Şema | Rapora eklenecek görsel | Düzenlenebilir kaynak |
| --- | --- | --- |
| 01 · Başlangıç ve rol seçimi | [SVG](../flowcharts/01_system_flow.svg) | [DOT](../flowcharts/01_system_flow.dot) |
| 02 · Uygun oda arama | [SVG](../flowcharts/02_room_search.svg) | [DOT](../flowcharts/02_room_search.dot) |
| 03 · Rezervasyon oluşturma | [SVG](../flowcharts/03_reservation_creation.svg) | [DOT](../flowcharts/03_reservation_creation.dot) |
| 04 · Tarih çakışması | [SVG](../flowcharts/04_date_overlap.svg) | [DOT](../flowcharts/04_date_overlap.dot) |
| 05 · Rezervasyon iptali | [SVG](../flowcharts/05_reservation_cancellation.svg) | [DOT](../flowcharts/05_reservation_cancellation.dot) |
| 06 · Yönetici girişi | [SVG](../flowcharts/06_admin_login.svg) | [DOT](../flowcharts/06_admin_login.dot) |

Lacivert oval başlangıç ve bitişi, altın elmas kararı, açık dikdörtgen işlemi gösterir. DOT dosyalarından yeniden dışa aktarmak için Graphviz bulunan bir ortamda örneğin `dot -Tsvg docs/flowcharts/04_date_overlap.dot -o docs/flowcharts/04_date_overlap.svg` çalıştırılır. Uygulamayı çalıştırmak ya da hazır SVG'leri görüntülemek için Graphviz gerekmez.

02, 03 ve 05'in üst düzey akışı müşteri raporundaki şemalara dayanır. Bu sürümler gerçek form davranışı, `HotelService` kararları ve dosya yazma hatalarıyla ayrıntılandırılmıştır. Panel entegrasyonu tamamlanınca şemalar son UI revizyonuyla karşılaştırılır. [Müşteri raporu ve özgün üç şema](https://github.com/1Hilal7/stayora/blob/5bcefd8e5fb0a4941d32d8eb329444dd85b97241/docs/customer/report.md)

Örnek aralık olarak `[2027-01-10, 2027-01-12)` ile `[2027-01-12, 2027-01-14)` kullan. Çıkış tarihi eşitliğinde çakışma yoktur. Aynı oda ve aktif durum koşullarını ekle. Gece sayısı, fiyat saklama ve günlük doluluk formüllerini yaz. [C04 rezervasyon motoru](../core/c04_reservation_engine.md)

## 10. JSON kalıcılığı

Varsayılan dosya konumu, `rooms` ve `reservations` listeleri, ilk yükleme, bozuk dosya bildirimi, geçici dosya ve atomik değiştirme. Başarısız yazmada önceki belleğin korunmasını göster. [C02 repository](../core/c02_json_repository.md)

## 11. Arayüz ekran görüntüleri

**Bekliyor — birleşik teslim sürümünden görüntüler.** Ana ekran, oda listesi/arama, fiyat onayı, iptal, yönetici girişi, dashboard, oda yönetimi, rezervasyonlar, müşteriler ve rapor ekranlarını kaydet. Açıklamada ekranı, gösterilen davranışı ve kullanılan örnek veriyi belirt. Önceki dört müşteri görüntüsü kaynak olarak kullanılabilir. [Önceki müşteri görüntüleri](https://github.com/1Hilal7/stayora/tree/5bcefd8e5fb0a4941d32d8eb329444dd85b97241/docs/customer)

## 12. Hata yönetimi

Geçersiz tarih, kapasite, telefon, fiyat ve kimlik; boş arama, ikinci iptal, yetkisiz çağrı ve bozuk JSON örneklerini ele al. Form uyarısı, `HotelError` ve yazma başarısızlığındaki bellek/dosya davranışını açıkla. [C03 doğrulama](../core/c03_validation.md)

## 13. Test vakaları, beklenen ve gerçekleşen sonuçlar

| Vaka | Beklenen | Gerçekleşen / kanıt |
| --- | --- | --- |
| Mevcut yerel regresyon | Test paketi hatasız çalışır | C06.2, Python 3.14.0a7, **91 test geçti** |
| Kapasite ve bitişik tarihler | Kapasite fazlası elenir; çıkış günü yeni giriş mümkündür | Core testleri geçti |
| İptal ve yeniden açılış | Kayıt iptal halinde sorgulanır; oda tekrar uygun olur | Core testi geçti; müşteri dalında önceki manuel senaryo kayıtlı |
| Atomik yazma hatası | Eski dosya ve servis durumu korunur | Core hata senaryoları geçti |
| Son birleşik regresyon ve gerçek UI turu | İki panel aynı servisle çalışır; giriş, onay, yeniden başlatma ve gezinti başarıyla sonuçlanır | **Bekliyor — son revizyonlar ve birleşik commit gerekli** |
| Laboratuvar kurulumu ve minimum pencere | Tk açılır; eylemler ve geri bildirimler 960×640 boyutunda kullanılabilir | **Bekliyor — hedef ortam ve son panel kontrolleri gerekli** |

Nihai test kaydında komut, ortam, commit, gerçek çıktı ve açık hatalar yer alacak. [Core son denetimi](../core/c05_final_review.md) · [Müşteri dalı test kaydı](https://github.com/1Hilal7/stayora/blob/5bcefd8e5fb0a4941d32d8eb329444dd85b97241/docs/customer/test-results.md)

## 14. Sınırlar

Demo yetkilendirmesi, açık JSON, tek süreç varsayımı ve eşzamanlı süreçler arası kilit olmaması. Yönetim küçük pencere sorunu ve son kabul durumları matristen güncellenecek. [Mimari sınırlar](../core/architecture.md#güvenlik-ve-kalıcılık-sınırları)

## 15. Sonuç ve ekip sorumlulukları

Kişi 1 Core, ortak arayüz ve teslimi, Kişi 2 müşteri modülünü, Kişi 3 yönetim modülünü özetler. Nihai rapor ve sunum için son birleşik kabul sonucunu, güncel ekran görüntülerini ve ekip demosunu ekle. Öğretmenin özgün dosyası erişildiğinde teslim paketiyle karşılaştır.
