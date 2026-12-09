# STAYORA — Ortak proje sözleşmesi v1.0

Bu belge, üç geliştiricinin ayrı AI oturumlarında aynı projeyi geliştirmesi için ortak sözleşmedir. Kaynak: hocanın “Python Proje 2026_2027.docx” dosyası. Aşağıdaki adlandırma, veri şeması, API ve iş akışı ekip için önerilen tasarım kararlarıdır; hocanın birebir zorunlu tuttuğu adlandırmalar değildir. Ekip lideri ve iki geliştirici onaylamadan sözleşme değiştirilmez.

## 1. Hedef ve sınırlar
- Python, Tkinter/ttk, JSON, OOP; varsayılan olarak yalnızca standart kütüphane. Premium geliştirmede Python 3.12 veya 3.13 önerilir. Laboratuvar bilgisayarında Tkinter ve sürüm doğrulanır. Flask, FastAPI, web arayüzü, SQLite, CustomTkinter ve dış paketler eklenmez.
- Tek Tk() ve tek mainloop(); App yönlendirmesi, Frame sayfaları ve gerektiğinde kontrollü Toplevel. GUI dışından input()/print() ile kullanıcı etkileşimi yok.
- İngilizce kod/dosya/fonksiyon isimleri; Türkçe kullanıcı arayüzü, anlaşılır hata mesajları. OOP: Room, Reservation, JsonRepository, HotelService, App ve panel sınıfları. Liste/sözlük, koşul, döngü, fonksiyon, hata yönetimi ders düzeyinde açıkça kullanılmalı. Gereksiz framework ve soyutlama yok.
- Önce tüm zorunlu gereksinimler, sonra ek özellikler. Ödeme, internet bağlantısı ve gerçek kimlik doğrulama altyapısı bu ders projesinin kapsamı dışındadır.

## 2. Dosya sahipliği ve git
```text
main.py, app.py                         Kişi 1
core/{__init__,models,repository,hotel_service,validators,exceptions}.py  Kişi 1
ui/ altındaki ortak Python dosyaları   Kişi 1
ui/customer/{__init__,panel,rooms,booking,reservations}.py  Kişi 2
ui/admin/{__init__,login,panel,dashboard,rooms,reservations,customers,reports}.py  Kişi 3
data/hotel.json, README.md, .gitignore, PROJECT_SPEC.md  Kişi 1
tests/test_core.py, tests/test_premium_components.py   Kişi 1
docs/premium/, AGENTS.md, CONTRIBUTING.md   Kişi 1
 tests/test_customer.py                 Kişi 2
 tests/test_admin.py                    Kişi 3
 docs/{report,flowcharts,screenshots,presentation}/     Her kişi kendi numaralı dosyaları
```
- Premium dalları: Kişi 1 `feature/premium-core`, Kişi 2 `feature/premium-customer`, Kişi 3 `feature/premium-admin`. Tüm Premium PR'lar `feature/premium-ui` dalına açılır. Yalnız ekip lideri entegrasyon PR'larını birleştirir. Müşteri ve yönetici geliştirmeleri liderin duyurduğu aynı onaylı entegrasyon commit'inden başlar. `main` güvenli teslim dalıdır; kabulden sonra nihai birleştirmeyi lider yapar. `main` dalına doğrudan push yapılmaz.
- Hiç kimse diğer kişinin dosyasını silmez, yeniden adlandırmaz veya düzenlemez. Dış modülde hata varsa issue/açık değişiklik talebi; değişiklik talebinde dosya, fonksiyon, neden, etkilenen taraflar.
- UI yalnızca paylaşılan service nesnesini çağırır. JSON'a yalnızca repository yazar; iş kuralları yalnızca core'da uygulanır. Demo/mock veriler sadece yerel testlerde, final uygulamada gerçek servis zorunlu.
- Git'e kişisel bilgiler, gerçek müşteri verisi, __pycache__, venv, geçici test JSON'ları eklenmez. `data/hotel.json` yalnızca kurgusal örnek veri; testler temp dizinde çalışır.

## 3. Ortak veri sözleşmesi
Tek dosya: `data/hotel.json`. UTF-8; kök nesne: `{"rooms": [...], "reservations": [...]}`. Müşteri bilgisi rezervasyon kayıtlarında tutulur; ayrı müşteri dosyası yok. Oda numarası ve telefon string (başındaki sıfır korunur), kişi sayısı int, para alanları JSON number (TL, en fazla iki ondalık), tarihler ISO `YYYY-MM-DD`. Telefon normalize edilir (boşluk/tire/parantez çıkarılır; baştaki + kabul edilir, 10–15 rakam; gerçek numara doğrulaması yapılmaz). Oda numarası benzersiz, boş olamaz. Oda tipi `single`, `double`, `family`, `suite`; UI'da Tek Kişilik, Çift Kişilik, Aile, Suit. Kapasite pozitif tamsayı; fiyat pozitif; NaN/Infinity kabul edilmez.

```json
{
  "rooms": [{"room_number":"101","room_type":"double","capacity":2,"nightly_price":1500.0}],
  "reservations": [{"reservation_id":"ST-AB12CD34","first_name":"Demo","last_name":"Müşteri","phone":"05550000000","room_number":"101","room_type":"double","check_in":"2026-12-10","check_out":"2026-12-15","guest_count":2,"nights":5,"nightly_price":1500.0,"total_price":7500.0,"status":"active"}]
}
```
- Kimlik `ST-` + 8 büyük hex karakter; benzersizlik repository kayıtlarında kontrol edilir, iptal edilse dahi yeniden kullanılmaz. UUID4 kullanılabilir.
- Durum: `active` (iptal edilmemiş) veya `cancelled`. Bu proje tamamlandı durumu eklemez; geçmişteki iptal edilmemiş rezervasyon da active statüsündedir, ancak yalnızca kendi tarih aralığında doluluk yaratır. Aktif rezervasyonu bulunan oda silinemez. İptal kayıtları silinmez.
- Rezervasyonda oda tipi ve fiyat snapshot olarak saklanır. Oda fiyatı sonradan değişse de eski rezervasyon ücreti değişmez; oda değişikliği varsa yeni oda fiyatı kullanılır; aynı odada tarih değişikliği varsa kayıtlı gecelik fiyatla yeniden hesaplanır. Oda numarası değiştirilemez, kapasite düşürme mevcut aktif rezervasyonları geçersiz kılıyorsa reddedilir. Yalnız iptal edilmiş kayıtları olan oda silinse bile rezervasyon geçmişi kendi snapshot'ı ile görüntülenir.
- Yazma: tüm doğrulamalar başarılı olduktan sonra geçici dosya + os.replace ile tek JSON güncellemesi; yazma başarısızsa bellekteki veri de değiştirilmez. Dosya yolu çalışma dizinine değil proje köküne bağlıdır. Eksik dosya ilk çalıştırmada örnek veri ile oluşturulur; bozuk JSON sessizce sıfırlanmaz, açıklayıcı hata verilir.

## 4. Sabit ortak servis arayüzü
`HotelService` tek örnek olarak App tarafından oluşturulur. UI'ya dönen Room/Reservation kayıtları yukarıdaki alanlarla bağımsız sözlük kopyalarıdır (UI belleği veya repository'yi değiştiremez). Servis GUI'den bağımsızdır. Girdiler keyword argument ile geçirilir. Hatalarda `HotelError` (exceptions.py; ValueError alt sınıfı) veya onun alt sınıfları; UI yakalayıp messagebox gösterir. Başarıda metotlar aşağıdaki değerleri döndürür; hata durumunda `False`/boş kayıt dönmek yerine açıklayıcı exception (yalnız login istisna). Tarih ve sayı girişlerini core da doğrular; UI form dönüşümleri aynı tür hataları kullanıcıya gösterir.

| Metot | Dönüş / davranış |
|---|---|
| `list_rooms()` | list[dict], tüm odalar |
| `find_available_rooms(check_in, check_out, guest_count)` | list[dict], kapasite ve çakışma filtresi |
| `quote_reservation(room_number, check_in, check_out, guest_count)` | dict: room_number, room_type, check_in, check_out, guest_count, nights, nightly_price, total_price; uygunluk doğrulanır, veri yazılmaz |
| `create_reservation(first_name, last_name, phone, room_number, check_in, check_out, guest_count)` | oluşturulan rezervasyon dict; uygunluk tekrar doğrulanır |
| `get_reservation(reservation_id)` | dict; yoksa HotelError |
| `cancel_reservation(reservation_id)` | güncel rezervasyon dict; tekrar iptal HotelError |
| `login(username, password)` | bool; başarısızsa admin yetkisi kaldırılır |
| `logout()` | None; admin yetkisi kaldırılır |
| `is_admin()` | bool |
| `add_room(room_number, room_type, capacity, nightly_price)` | yeni oda dict |
| `update_room(room_number, room_type, capacity, nightly_price)` | güncel oda dict |
| `delete_room(room_number)` | None; aktif kayıt engeli |
| `list_reservations(query="")` | list[dict]; admin, arama ID/ad-soyad/telefon/oda numarası; büyük-küçük harf duyarsız |
| `update_reservation(reservation_id, first_name, last_name, phone, room_number, check_in, check_out, guest_count)` | dict; admin, kendi rezervasyonunu çakışma kontrolünde hariç tutar; iptal kaydı güncellenemez |
| `list_customers(query="")` | list[dict]; rezervasyon başına müşteri satırı, aynı arama alanları |
| `get_dashboard(date)` | dict: total_rooms, occupied_rooms, available_rooms, active_reservations, total_customers, total_revenue, occupancy_rate |
| `get_daily_status(date)` | dict: date, occupied_rooms (list[room dict]), available_rooms (list[room dict]), guests (list[reservation dict]), occupancy_rate (float) |
| `get_statistics()` | dict: total_reservations, active_reservations, cancelled_reservations, total_revenue |

- `add_room` ile başlayan yönetim metotları (admin-only) yetki kontrolü yapar; panel ayrıca route guard uygular. Admin kimliği demo `admin` / `Stayora123!`; gerçek güvenlik iddiası yok. Yetki sadece oturum belleğinde, çıkışta veya yanlış girişte kapanır; şifre giriş alanı maskelenir. `list_rooms`, `get_reservation`, `cancel_reservation` müşteri için de kullanılabilir (hocanın ID ile sorgulama gereksinimi).
- Oda uygunluğu: `new_start < old_end and old_start < new_end`; aynı oda ve active kayıtlar, update sırasında kendi ID'si hariç. `check_in < check_out`, eşit tarih reddedilir; çıkış günü yeni rezervasyon kabul edilir. Geçmiş tarihleri yasaklamak hocanın şartı olmadığından bu sürümde geçerli tarih aralıkları kabul edilir.
- `nights = (check_out - check_in).days`. `total_price = nights * nightly_price`; Decimal/kurus yöntemiyle iki basamak doğruluğu. Rezervasyonun son adımında yeniden uygunluk kontrolü; onaydan önce veri yazılmaz.
- Seçilen gün doluluk: `check_in <= date < check_out` ve status active. Dolu oda sayısı benzersiz oda numaraları; oran = dolu/toplam*100; oda yoksa 0. Toplam gelir = iptal edilmemiş rezervasyon tutarlarının toplamı; ödeme veya muhasebe geliri değil, rezervasyon tutarı. Dashboard toplam müşteri = tüm geçmiş rezervasyonlardaki benzersiz normalize telefon sayısı (yaklaşık müşteri sayısı). Aktif rezervasyon sayısı tüm active kayıtlar; günlük doluluk ayrı gösterilir. Günlük misafir listesi seçilen gün konaklayan rezervasyonlar.

## 5. UI entegrasyon sözleşmesi
- `App` tek root (tk.Tk) ve `service` nesnesi; `show_home()`, `show_customer()`, `show_admin_login()`, `show_admin()` ve `logout()` metotları. `show_admin()` giriş kontrolü yapar, yetkisizse login. Ana ekrana dönüş logout yapar. Ekran değişirken önceki frame destroy edilir; kayıtlar servisten yeniden okunur.
- `HomePage`, `CustomerPanel`, `AdminLoginPage`, `AdminPanel` sınıfları `ttk.Frame` alt sınıfı; constructor `(parent, app, service)`; `app` navigasyon, `service` veri/iş mantığı. App bu sınıfları paket yollarından import eder. Alt ekranlar kendi paneli içinde Frame olarak düzenlenebilir; tek root. Alt panelde sayfa açıldığında `refresh()` ile veriler tekrar çekilir. Form başarılı mutasyondan sonra ilgili tablo yenilenir. Kullanıcıya iptal/silme öncesi onay sorulur; başarısız işlem form verisini kaybetmez.
- `ui/theme.py`: `COLORS` sözlüğü (`navy`, `accent`, `background`, `surface`, `text`, `muted`, `border`, `success`, `danger`, `success-soft`, `accent-soft`, `danger-soft`), `FONT_FAMILY`, `SPACING`, `apply_theme(root)`; ttk stilleri `Primary.TButton`, `Secondary.TButton`, `Danger.TButton`, `Title.TLabel`, `Subtitle.TLabel`, `Card.TFrame`, `Sidebar.TFrame`, `App.Treeview`. `ui/components.py` ortak bileşenleri kişi 1 yazar; ihtiyaç oldukça API ortak kararla eklenir, UI kendi tema kopyasını yazmaz.
- Premium palet ve bileşen kuralları [ortak sözleşmede](docs/premium/COMMON_SPEC.md#d-ortak-tasarım-stayora-premium), uygulanan API'ler [bileşen belgesinde](docs/premium/COMPONENTS.md). Altın zeminde lacivert yazı kullanılır. Başlıklar Georgia veya platform serifi, formlar, tablolar ve gövde metni TkDefaultFont kullanır. Boşluklar 4/8/12/16/24/32. Varsayılan pencere 1200×760, minimum 960×640; küçük ekranda scroll, tabloya yatay/dikey scrollbar. Grid ağırlıkları; mümkün olduğunca sabit koordinat yok.
- Türkçe etiketler, `YYYY-MM-DD` tarih yardım metni; fiyat `1.500,00 TL`, durum `Aktif`/`İptal Edildi`. Giriş alanlarında net etiket; butonlar gerçek fonksiyona bağlı; boş sonuç/başarı/hata durumları; klavye Tab sırası ve görünür focus. Renk tek başına durum göstergesi olmaz.
- Müşteri: üst marka barı, sade yatay navigasyon, oda arama alanı ve düzenli tablo, rezervasyon özeti sağda veya alt bölümde; admin: koyu sol menü, açık içerik, KPI kartları, tablolar, tarih filtresi ve özetler. Grafik için dış paket yok; gerekirse Tkinter Canvas ile çubuk grafik (temel işlevlerden sonra).

## 6. AI çalışma protokolü
1. Önce bu belgeyi ve repo iskeletini oku; yalnızca atanmış dosyaları listele, bağımlılıkları ve planı açıkla. Sözleşmeye aykırı bir varsayımı kendiliğinden uygulama.
2. Her küçük aşamada çalışan kod üret, var olan kodu topluca yeniden yazma. Diff, değişen dosyalar, çalıştırma komutu, test sonucu (gerçekten çalıştırılmadıysa açıkça belirt), açık hata ve sonraki adımı bildir.
3. Ortak API eksikse kişi 1'e metot imzası ve ihtiyaç ilet; başka modüle geçici alternatif iş mantığı yazma. UI prototipi için mock yalnız testte kullanılabilir, teslimde kaldırılır.
4. Her fonksiyonun mantığını öğrenciye kısa açıklat; AI çıktısını anlamadan merge etme. Öğrenciye örnek girdi/çıktı, OOP ilişkisi, algoritma ve hata durumlarını öğret. Gerçek test ve ekran görüntüsü olmadan rapora yapılmış gibi yazma.
5. Sınavda her öğrenci kendi bölümünü canlı gösterir; diğer modüllerin veri akışını da öğrenir. AI kullanımının ders kurallarına uygunluğunu öğretim elemanından teyit edin.

## 7. Teslim kapısı
Kaynak kod + tüm JSON/yardımcı dosyalar + README çalıştırma komutları + ayrıntılı rapor + ekran görüntülü sunum. Genel akış, uygun oda arama, rezervasyon oluşturma, tarih çakışması, iptal ve yönetici giriş akış şemaları zorunlu. Rapor: amaç, kapsam, roller, teknolojiler, gereksinim analizi, yazılım organizasyonu, veri yapıları, algoritmalar, dosya yönetimi, UI ekranları ve açıklamaları, hata kontrolleri, beklenen/gerçekleşen test sonuçları, sorunlar/sınırlılıklar/gelecek geliştirmeler. Her kişi kendi bölümünü yazar, kişi 1 tek rapor ve sunumu birleştirir. Temel gereksinim bitmeden ekstra özellik eklenmez.
