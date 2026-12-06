# C05.1 · Core son incelemesi ve entegrasyon hazırlığı

İnceleme temiz `feature/core` dalında, `e884319` commit'i üzerinde başladı. Başlangıçta 84 test geçti. Kapsam servis sözleşmesi, rezervasyon ve yönetim kuralları, kalıcılık, yetki ve panel giriş noktalarıydı.

## Servis envanteri

Ortak sözleşmedeki 18 metot adı, parametre sırası, adları ve varsayılan argümanlar kaynakla karşılaştırıldı. Ayrıca güncel imzalar başlangıç revizyonu ile Python AST düzeyinde eşleştirildi. Her metodun davranışı sözleşme ve test sonuçlarıyla kontrol edildi.

| Metot | Yetki | Başarı dönüşü ve kabul sonucu |
| --- | --- | --- |
| `list_rooms()` | Herkes | Oda sözlüğü listesi, boş liste kabul edilir. PASS |
| `find_available_rooms(check_in, check_out, guest_count)` | Herkes | Kapasite ve tarihe uyan oda sözlükleri. PASS |
| `quote_reservation(room_number, check_in, check_out, guest_count)` | Herkes | Kayıt oluşturmadan teklif sözlüğü. PASS |
| `create_reservation(first_name, last_name, phone, room_number, check_in, check_out, guest_count)` | Herkes | Benzersiz kimlikli aktif rezervasyon sözlüğü. PASS |
| `get_reservation(reservation_id)` | Herkes | Aktif veya iptal edilmiş rezervasyon sözlüğü. PASS |
| `cancel_reservation(reservation_id)` | Herkes | Geçmiş alanları korunan iptal edilmiş rezervasyon sözlüğü. PASS |
| `login(username, password)` | Herkes | `bool`, başarısız girişte önceki yetki kapanır. PASS |
| `logout()` | Herkes | `None`, yetki kapanır. PASS |
| `is_admin()` | Herkes | Oturumun yetkisini gösteren `bool`. PASS |
| `add_room(room_number, room_type, capacity, nightly_price)` | Yönetici | Yeni oda sözlüğü. PASS |
| `update_room(room_number, room_type, capacity, nightly_price)` | Yönetici | Aynı numaralı güncel oda sözlüğü. PASS |
| `delete_room(room_number)` | Yönetici | `None`, iptal edilmiş tarihçe korunur. PASS |
| `list_reservations(query="")` | Yönetici | Arama alanlarına uyan rezervasyon sözlükleri. PASS |
| `update_reservation(reservation_id, first_name, last_name, phone, room_number, check_in, check_out, guest_count)` | Yönetici | Aynı kimlikle güncellenmiş aktif rezervasyon sözlüğü. PASS |
| `list_customers(query="")` | Yönetici | Rezervasyon başına bir bağımsız rezervasyon sözlüğü. PASS |
| `get_dashboard(date)` | Yönetici | Günlük oda adetleri ve tüm geçmişi kapsayan özet. PASS |
| `get_daily_status(date)` | Yönetici | Seçilen günün oda ve misafir listeleri. PASS |
| `get_statistics()` | Yönetici | Rezervasyon adetleri ve aktif kayıtların toplam tutarı. PASS |

| Kayıt türü | Tam alan kümesi |
| --- | --- |
| Oda | `room_number`, `room_type`, `capacity`, `nightly_price` |
| Teklif | `room_number`, `room_type`, `check_in`, `check_out`, `guest_count`, `nights`, `nightly_price`, `total_price` |
| Rezervasyon ve müşteri satırı | `reservation_id`, `first_name`, `last_name`, `phone`, `room_number`, `room_type`, `check_in`, `check_out`, `guest_count`, `nights`, `nightly_price`, `total_price`, `status` |
| Günlük durum | `date`, `occupied_rooms`, `available_rooms`, `guests`, `occupancy_rate` |
| İstatistik | `total_reservations`, `active_reservations`, `cancelled_reservations`, `total_revenue` |
| Dashboard | `total_rooms`, `occupied_rooms`, `available_rooms`, `active_reservations`, `total_customers`, `total_revenue`, `occupancy_rate` |

Kimlikler `ST-` ve sekiz büyük onaltılık karakterden oluşur. Tarih metni `YYYY-MM-DD` biçimindedir. Oda numarası ile telefon metindir, adetler tam sayıdır ve doluluk oranı `float` değeridir. Günlük durumdaki oda alanları liste, dashboard'daki oda alanları adettir. Para alanları pozitif ve en fazla iki ondalıklı JSON sayısıdır. Boş rapor toplamı `0.0` olabilir. Oda tipleri `single`, `double`, `family`, `suite`, rezervasyon durumları `active` ve `cancelled` ile sınırlıdır. Beklenen iş kuralı hataları `HotelError` ile bildirilir. Yanlış giriş `False` döndürür. Yönetim paneli iskeletinde ayrı müşteri alanları tanımlanmadığından müşteri satırında C05 rezervasyon sözlüğü korunur.

## Bulgular ve düzeltmeler

1. **Anlamsal doğrulama ilk okumada eksikti.** Var olmayan odaya bağlı ve kayıtlı gecelik tutarla uyuşmayan aktif kayıt dashboard'da gelir olarak görünebildi. Yükleme artık mevcut aday durum doğrulamasını paylaşır. Kimlik, oda bağlantısı, kapasite, takvim, durum, snapshot toplamı ve benzersizlik kontrolünden geçmeyen veri belleğe alınmaz. Hata dosyayı değiştirmez. Geçmiş çakışmalı kayıtlar mevcut günlük rapor davranışı gereği okunabilir ve oda bir kez sayılır. Yazmadan önce aday durumun aktif çakışma denetimi uygulanır.
2. **Yinelenen JSON anahtarı önceki değeri sessizce kaybettiriyordu.** Ayrıştırıcı artık kök ve iç nesnelerde yinelenen alanları `HotelError` ile reddeder. Kaydetme de mevcut bozuk dosyanın üzerine yazmaz.
3. **Ondalık fiyat ayrıştırılırken kuruş kaybolabiliyordu.** Örneğin `1000000000000000.01` daha önce `1000000000000000.0` olarak teklif edilebiliyordu. Repository, sonlu ondalık değerlerin metin gösterimini `Decimal` ile karşılaştırır ve kayıplı dönüşümü reddeder. Çıkış şemasındaki sayı türleri korunur.

## Kabul matrisi

| Alan | Denetlenen durumlar | Sonuç |
| --- | --- | --- |
| Ortak sözleşme | 18 imza, varsayılan sorgu, dönüş alanları ve tipler, yetki ve hata davranışı | PASS |
| Müşteri ve yönetim işlevleri | Liste, arama, teklif, oluşturma, sorgu, iptal, oda işlemleri, rezervasyon düzenleme ve raporlar | PASS |
| Sınır durumları ve algoritmalar | Kısmi ve tam çakışma, bitişik günler, artık yıl, geçersiz tarihler, kapasite, kendi kimliğinin hariç tutulması, oda/kimlik benzersizliği, iptal ve snapshot kuralları | PASS |
| Para ve raporlar | Sonlu ve hassas tutarlar, boş otel, giriş/çıkış sınırları, benzersiz telefon, iptal hariç toplam | PASS |
| Kalıcılık ve bellek | Yeniden açma, farklı çalışma dizini, bozuk dosya koruması, başarısız kayıtta disk ve bellek, bağımsız sözlükler | PASS |
| Yetki ve gezinme | Dokuz yetkisiz çağrı, başarılı/başarısız giriş, çıkış, ortak servis örneği ve yönetim route guard | PASS |
| Uçtan uca servis | Geçici repository ile tam rezervasyon yaşam döngüsü | PASS |
| Müşteri paneli, başsız | Güncel uzak kaynak, ortak Core ile 95 test ve gerçek servisle arama/teklif/kayıt/sorgu/iptal geri çağrıları | PASS |
| Yönetim paneli ve görünür GUI | Uzak yönetim dalında iş ekranları iskelet. Görünür oturum, klavye ve iki panelin ekran seviyesinde birlikte kullanımı | NOT VERIFIED |
| Yerel Python 3.12 tam paket | Sözdizimi ve bağımsız Core yaşam döngüsü geçti. Tam paket yerel `_tkinter` yokluğu nedeniyle başlayamadı. Ubuntu GitHub Actions çalışması gözlemlenmedi. | NOT VERIFIED |

### Uçtan uca servis senaryosu

Geçici JSON'a kurgusal oda eklendi. Yönetici girişinden sonra eklenen `015` numaralı oda müşteri aramasında bulundu. 28 Şubat–2 Mart 2028 için üç gecelik **599,85 TL** teklif kaydedilmeden döndü. Oluşturulan rezervasyonla aynı aralığa ikinci kayıt reddedildi. Yönetici kimlikle kaydı buldu. 29 Şubat doluluğu iki odadan biri için **%50**, aktif tutar **599,85 TL** oldu. Bir gece uzatma sonrası müşteri sorgusu yeni kaydı ve **799,80 TL** tutarı gösterdi. İptalden sonra oda tekrar bulundu ve toplam **0,00 TL** oldu. Yeni servis örneği iptal kaydını ve odayı yükledi. Çıkış sonrası yönetim raporu yetki hatası verdi. Test, göreli repository yolunu nesne kurulumundan sonra çalışma dizinini değiştirerek de denedi.

### Çalıştırılan kontroller

- `python3 -m unittest discover -s tests -v` — Python 3.14.0a7 ile başlangıçta **84**, son durumda **89** başarılı test.
- Aynı komut geçici birleşik kaynak kopyasında — güncel müşteri dalı testleriyle **95** başarılı test. Gerçek Core ve geçici JSON ile müşteri geri çağrıları ayrıca çalıştırıldı. Testte widget ve mesaj kutusu bileşenleri taklit edildi.
- `python3.12 -m unittest discover -s tests -v` — yerel Python 3.12.15 üzerinde `_tkinter` eksikliği nedeniyle üç test modülü içe aktarılamadı.
- `python3.12` ile `compile()` — **28 Python dosyası** doğrulandı. Aynı yorumlayıcıda Tkinter gerektirmeyen bağımsız Core rezervasyon senaryosu başarıyla çalıştı. GitHub Actions, Ubuntu 24.04'te Python 3.12 için Tkinter kurulumunu tanımlıyor.
- `git diff --check` — geçti. `git hash-object data/hotel.json` ve `git rev-parse HEAD:data/hotel.json` için sonuç `9a780d8482f95d42c9b185f91902c1a0870e9854`.

## Panel entegrasyonu

`App._show()`, panelleri `(parent, app, service)` imzasıyla kurar ve tek `HotelService` örneğini geçirir. Başsız route testi nesne kimliğini ve yetkisiz kullanıcı için yönetim paneli yerine giriş ekranının çağrıldığını doğruladı. Salt okunur uzak sorguda `feature/customer` ucu `808ef41`, `feature/admin` ucu `3debb5d` idi. Müşteri kaynakları geçici depodan incelendi. Yönetim dalı `main` ile aynı iskelet revizyonundadır.

Formlar tarihleri ISO metni, misafir sayısı ve kapasiteyi `int`, fiyatı sayı veya `Decimal` olarak göndermeli. Oda numarası ve telefon metin tutulmalı. Sonuç sözlükleri ttk tabloları için biçimlendirilebilir. `HotelError` mesajları form girdileri korunarak gösterilebilir. Panel geliştiricileri paylaşılan servise mevcut kurucu imzalarıyla bağlanabilir. Yönetim iş ekranlarının ve görünür GUI akışının kabulü sonraki entegrasyonda yapılmalıdır.

## Mimari, çalışma konuları ve PR kararı

Bağımlılık yönü `App/panel → HotelService → JsonRepository, modeller ve doğrulayıcılar` şeklindedir. Repository JSON okur ve yazar. Servis iş kurallarını, yetkiyi ve aday durumun yayınlanmasını yürütür. İncelemede döngüsel Core içe aktarma ve kullanılmayan yeni bağımlılık bulunmadı. Oda uygunluğu aynı çakışma kuralını, raporlar ortak hesapları kullanır.

Daha sonra incelenecek Python konuları `dataclass` ve bağımsız `to_dict()` kopyaları, bileşim yoluyla repository enjeksiyonu, `date` karşılaştırmaları, yarı açık aralıklar, `Decimal` ve tam sayı kuruşları, kümelerle benzersizlik, istisna zinciri, `RLock` ve aday durumun atomik dosya değişiminden sonra belleğe alınmasıdır.

Tek servis örneğinin belleğe aldığı dosya dış düzenlemelerden sonra otomatik yenilenmez. Süreçler arası yazma kilidi ve güç kaybına karşı ek disk senkronizasyonu bulunmaz. `total_revenue`, tahsil edilmiş ödeme yerine iptal edilmemiş rezervasyon tutarlarının toplamını gösterir.

**Karar · Core PR incelemesine hazır.** UI kabulü ve Ubuntu üzerinde GitHub Actions sonucu ayrıca doğrulanmalıdır. İnceleme değişiklikleri çalışma ağacındadır.
