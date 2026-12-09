# Ortak teknik ve tasarım sözleşmesi — Premium UI v1 (ekip onayına sunulan sürüm)

Tarih: 9 Aralık 2026. Referans: `Stayora-final-source.zip`, commit `a68ddfa0bcc321f218360f614fc6d6c18f97e23e`, 121 testli çalışan sürüm. Repo: https://github.com/1Hilal7/stayora (private). Bu belge yeni premium görevlerini tanımlar; henüz kodu yazılmış veya onaylanmış bir ortak bileşen API'si değildir. Repodaki güncel dosyalar ve ekip liderinin yayımladığı sözleşme uygulama sırasında esas alınır. Öğretmenin orijinal ödev belgesi ayrıca pakettedir ve değiştirilmeyecektir.

## A. Hedef ve korunacak sürüm

BLM2001 Bilgisayar Programlama II — Mini Otel Rezervasyon Sistemi. Python, Tkinter/ttk, OOP ve JSON. Mevcut sistem eksiksiz çalışıyordu; kaynak koddan macOS ve Windows açılışı bildirildi, bağımsız ARM64 macOS paketi oluşturuldu, Windows exe üretildi ancak Smart App Control engeli nedeniyle bağımsız exe açılışı doğrulanmadı. Bu görev bir sıfırdan yazım, web uygulamasına geçiş veya dağıtım güvenliği görevi değildir. Teslim tarihi yaklaşırken eski çalışan main ve hazırlanmış rapor/teslim paketi güvenli geri dönüş noktasıdır. Premium ancak birleşik kabul testleri geçerse teslim sürümüne alınır. Görsel ilham kalite seviyesidir, başka ekibin/uygulamanın tasarımını birebir kopyalama.

Ödevin üç zorunlu teslimi: tüm çalışır kaynak ve yardımcı dosyalar, detaylı rapor, sunum. Altı zorunlu şema: genel sistem, uygun oda arama, rezervasyon oluşturma, tarih çakışması, iptal, yönetici giriş kontrolü. Puanlar: OOP 15, müşteri 15, admin 15, algoritma 15, Tkinter 10, kalıcılık 10, hata doğrulama 5, rapor 5, kod hâkimiyeti 10. Bağımsız exe/app zorunlu değil. Ek özellikler temel gereksinimin yerine geçmez.

## B. Ekip ve Git sözleşmesi

| Rol | Dal | Sahiplik |
|---|---|---|
| Kişi 1 / Core ve entegrasyon | feature/premium-core | core/, app.py, main.py, ui/theme.py, ui/components.py, ui/home.py, ortak assets ve docs, test_core, repo kuralları ve paketleme |
| Kişi 2 / Müşteri | feature/premium-customer | ui/customer/, tests/test_customer.py, docs/customer/ |
| Kişi 3 / Yönetici | feature/premium-admin | ui/admin/, tests/test_admin.py, docs/admin/ |
| Entegrasyon | feature/premium-ui | Yalnız lider tarafından PR üzerinden birleştirilir |
| Teslim | main | Premium kabul edilene kadar mevcut sürüm korunur |

**Başlangıç kapısı:** Lider premium-core altyapısını premium-ui dalına merge edip hazır commit SHA'sını ve güncel ortak bileşen kullanımını duyurmalıdır. Referans arşivde AGENTS.md, CONTRIBUTING.md ve PROJECT_SPEC.md eski branch isimlerini içeriyor. Lider bunları yeni görev düzeniyle uyumlu hale getirmeden veya açık yazılı onayla çelişkiyi gidermeden kod değişikliği yapma. Ortak bileşenlerin henüz mevcut olmayan isimlerini varsayma. Bu paketi okuduktan sonra ortam incelemesi yapılabilir; geliştirme kapısı geçilmeden implementation yok. Liderin değişiklikleri sonrası çalışma dallarının ikisi de aynı onaylı premium-ui commit'inden türemelidir. Önceden var olan branch'i silme, yeniden yaratma veya sıfırlama; liderle uyumlandır.

Her aşamada `git status -sb`, `git branch --show-current`; temiz değilse değişiklikleri koru, raporla. Başkasının dosyasına müdahale, otomatik commit/push/merge, force push, reset --hard, clean -fd, rebase, branch silme, toplu `git add .`/`git add -A` yasak. Yalnızca öğrenci diff'i inceleyip onayladıktan sonra açık dosya yollarıyla stage/commit/push. PR base `feature/premium-ui`, head kendi dalın; main'e PR açma. Yeni ortak bileşen veya servis ihtiyacını liderle çöz; izinleri genişletme. Sonradan entegrasyon dalı güncellenirse fetch et, liderin yönlendirmesiyle temiz dalda normal merge; çatışmada dur. Gerçek parola, token, kişisel veri, venv, cache, derleme, yerel JSON değişikliklerini gönderme. Private repo erişimini öğrenci kendisi sağlar.

## C. Ortam ve başlangıç

Git, VS Code (veya yerel kodlama AI aracı), kararlı Python 3.12/3.13, Tkinter. CI arşivde Ubuntu 24.04, Python 3.12 ve python3-tk kullanıyor; headless testler Tk kontrollerini atlayabilir. Kod 3.12/3.13 ile çalışmalı, ön sürüme özel özellik kullanma. Normal çalışma için harici pip paketi yok. Windows `py -3.13` (veya mevcut `python`), macOS/Linux `python3` (Homebrew'da gerekiyorsa eşleşen python-tk; Tk destekli yorumlayıcı) kullan. Önce `git --version`, Python sürümü ve `python -m tkinter` eşdeğerini test et. Test penceresini kapat. Kullanıcının OS'si belli değilse önce öğren ve doğru komutu ver; terminal erişimin yoksa çalıştırdığını iddia etme. Repo varsa tekrar clone etme. Yoksa `git clone https://github.com/1Hilal7/stayora.git` ve `cd stayora`. Önce `git remote -v`, `git status -sb`, `git fetch origin`. Kendi dalına geçme komutu rol bölümünde. Testten önce ve sonra `git status --short`; demo JSON değiştiyse kaybetmeden yedekle ve liderle çöz.

Referans arşivdeki mevcut demo verisi: 20 oda, 25 rezervasyon, 15 benzersiz telefon, 20 active / 5 cancelled, aktif toplam 155.150,00 TL. **7 Aralık 2026** için 12 dolu, 8 müsait, %60. Bugünün doluluğu bu değerden farklı olabilir; bunlar yalnız sabit tarihli kabul doğrulaması, UI sabitleri değildir. Yerel gerçek kayıtları paylaşma. Demo giriş: `admin` / `Stayora123!` (ders projesi, gerçek kimlik doğrulama sistemi değil).

## D. Ortak tasarım: Stayora Premium

Görsel kimlik: lüks otel ve sade operasyon yazılımı; fildişi zemin, beyaz kartlar, lacivert navigasyon, şampanya vurgu, yeşil olumlu durum. Yönetici sol navigasyon, müşteri kompakt üst navigasyon; aynı logo/kelime markası, font, renk, boşluk ve buton dili. Marka: `Stayora` (dekoratif başlıkta Stayora. kullanılabilir); Türkçe ekran metinleri, İngilizce kod adları. Başlıklar kısa, açıklamalar yardımcı, placeholder yerine açık etiketler.

| Token | Renk |
|---|---|
| navy | #142C3D |
| accent | #C9A875 |
| background | #F7F4EE |
| surface | #FFFFFF |
| text | #242C35 |
| muted | #64748B |
| border | #E5DED3 |
| success | #34765E |
| danger | #B42318 |
| success-soft | #E2EEE6 |
| accent-soft | #F1E7D3 |
| danger-soft | #F8E3E3 |

Başlık serif (Georgia varsa, yoksa platformda kullanılabilen serif); gövde TkDefaultFont/sistem, mono yalnız ID gerekiyorsa. Öneri: sayfa 24–28 pt, bölüm 16–18, gövde 10–12, KPI 24–30; gerçek platformda okunabilirlik ve mevcut testler öncelikli. Boşluk 4/8/12/16/24/32; kart içi 12–16, bölümler arası 12–16, içerik kenarı 16–24. Birincil eylem altın üstü lacivert, ikincil lacivert üstü beyaz, silme/iptal kırmızı veya belirgin tehlike stili. Durum rengi yanında metin; sadece renk kullanma. Grafik dolu=yeşil, müsait=altın açık ton, iptal=kırmızı; lejant ve sayı bulunmalı. Odaların uygunluğu ancak tarih aramasıyla belirlenebilir; tüm odalar sayfasında yanlış müsait etiketi koyma.

Varsayılan 1200×760, minimum 960×640, ayrıca 1440×900. `grid` weight/sticky veya kontrollü pack; aynı parent içinde pack/grid karıştırma. Küçük pencerede sığmayan içerik dikey kaydırma, geniş tabloda yatay kaydırma; fare tekerleği bind'lerini global bırakma, yok edilen widget'a callback çalıştırma. Klavye Tab, görünür focus, Enter/Space davranışı, tutarlı hover/pressed/disabled, yeterli kontrast. Aynı formu iki kez submit etme, modal `parent` ver. Grafik ve kartlar resize sonrası yenilenmeli; sonsuz `<Configure>` döngüsü yaratma. Canvas dekorasyonları standart Tk kontrollerinin yerine geçerek erişilebilirliği bozmasın. Harici görsel gerekmiyor; basit özgün Canvas çizimleri, yerel kaynaklar yalnız lider onayıyla. İnternetten görüntü yükleme, telifli rastgele fotoğraf, emojiye bağımlı ikon, yeni runtime paketleri yok. Windows/macOS font ve DPI farkını kontrol et. Fotoğraftaki farklı tasarımın üst menülü admin, 60 oda ve demo rakamlarını kopyalama.

**Mevcut ortak API (a68ddfa referansı):** `COLORS`, `FONT_FAMILY`, `apply_theme(root)`; `Sidebar(parent, subtitle, pages, navigate, exit_label, exit_command)`, `.buttons`, `.select(active_page)`; `PageHeading(parent)`, `.show(title, description)`. Mevcut ttk stilleri: `Title.TLabel`, `Subtitle.TLabel`, `Card.TFrame`, `Card.TLabelframe`, `CardBody.TLabel`, `CardMuted.TLabel`, `Section.TLabel`, `Metric.TLabel`, `Status.TLabel`, `Success.Status.TLabel`, `Danger.Status.TLabel`, `Success.CardBody.TLabel`, `Danger.CardBody.TLabel`, `Quote.CardBody.TLabel`, `Primary.TButton`, `Secondary.TButton`, `Danger.TButton`, `Sidebar.TFrame`, `Sidebar.TButton`, `Active.Sidebar.TButton`, `Brand.TLabel`, `BrandSubtitle.TLabel`, `Occupancy.Horizontal.TProgressbar`, mevcut Treeview stilleri. Bunların uyumluluğu korunmalı. Yeni Topbar, kart, grafik veya durum bileşeni isimleri ancak liderin gerçek kodu ve dokümanı yayımlandığında kullanılabilir. Tema dosyası değişiklikleri liderindir; yerel rastgele stil paleti üretme.

## E. Gerçek veri ve servis sözleşmesi (referans koddan)

Tek `App.root`, tek mainloop, `App` tarafından oluşturulan tek `HotelService` örneği. `App.show_home()`, `.show_customer()`, `.show_admin_login()`, `.show_admin()`, `.logout()` mevcut; müşteri/ana ekran geçişinde logout, admin açılışında yetki kontrolü. `CustomerPanel(parent, app, service)` ve `AdminPanel(parent, app, service)` korunur. Alt sayfalar aynı service'i alır. UI doğrudan JSON okumaz/yazmaz, `_state`, `_admin`, `_load_state`, private repository alanlarını kullanmaz. Mock yalnız testte. Test için `HotelService(JsonRepository(gecici_yol))` kullan. Kalıcı uygulama verisi paketli Mac'te Application Support, Windows'ta LOCALAPPDATA; UI bu yolları değiştirmez. Kaynak sürümde proje `data/hotel.json`. Test fixture'ları temp dizinde; gerçek UI testinde geçici kopya ve gerçek service kullanılabilir.

Room sözlüğü tam alanları: `room_number` str (başındaki sıfırlar korunur), `room_type` str (`single`, `double`, `family`, `suite`), `capacity` int >0, `nightly_price` float (doğrulanmış pozitif, en çok iki anlamlı ondalık). Türkçe: Tek kişilik, Çift kişilik, Aile, Suit. Reservation: `reservation_id`, `first_name`, `last_name`, `phone`, `room_number`, `room_type`, `check_in`, `check_out`, `guest_count`, `nights`, `nightly_price`, `total_price`, `status`. ID `ST-[0-9A-F]{8}`. Tarih ISO `YYYY-MM-DD`, çıkış > giriş; Core geçmiş tarihi de kabul eder, UI yeni bir geçmiş yasaklama kuralı eklemez. `guest_count` pozitif int, oda kapasitesini aşamaz. `status` yalnız `active`/`cancelled`. Görsel konaklama durumu bu alanı değiştirmez. Telefon normalize edilmiş 10–15 rakam, başında isteğe bağlı +; boşluk, tire ve parantez normalizasyonu mevcut. JSON kökü tam olarak `rooms` ve `reservations`. Ayrı müşteri/kat/ödeme/created_at alanı yok.

| Metot | Dönüş / not |
|---|---|
| list_rooms() | list[Room sözlüğü] |
| find_available_rooms(check_in, check_out, guest_count) | list[Room sözlüğü], tarih+kapasite+çakışma |
| quote_reservation(room_number, check_in, check_out, guest_count) | room_number, room_type, check_in, check_out, guest_count, nights, nightly_price, total_price; yazma yok |
| create_reservation(first_name, last_name, phone, room_number, check_in, check_out, guest_count) | Reservation sözlüğü; yeniden doğrulayıp kaydeder |
| get_reservation(reservation_id) | Reservation sözlüğü |
| cancel_reservation(reservation_id) | güncellenmiş Reservation; geçmiş kalır, ikinci iptal hata |
| login(username, password) | bool; yanlış giriş yetkiyi kaldırır |
| logout() | None |
| is_admin() | bool |
| add_room(room_number, room_type, capacity, nightly_price) | yeni Room sözlüğü; admin |
| update_room(room_number, room_type, capacity, nightly_price) | güncel Room sözlüğü; admin, numara değişmez |
| delete_room(room_number) | admin, aktif kayıt varsa engel; dönüşü ekran için varsayma |
| list_reservations(query="") | list[Reservation sözlüğü]; admin |
| update_reservation(reservation_id, first_name, last_name, phone, room_number, check_in, check_out, guest_count) | güncel Reservation; admin |
| list_customers(query="") | list[Reservation sözlüğü], rezervasyon başına satır; admin |
| get_dashboard(date) | total_rooms, occupied_rooms, available_rooms (sayı), active_reservations, total_customers, total_revenue, occupancy_rate |
| get_daily_status(date) | date, occupied_rooms ve available_rooms (Room sözlükleri listesi), guests (Reservation sözlükleri listesi), occupancy_rate |
| get_statistics() | total_reservations, active_reservations, cancelled_reservations, total_revenue |

Servis çağrılarında kaynak kodu kontrol et; gerçek argüman adlarıyla çalış. `HotelError` ValueError alt sınıfı; anlaşılır Türkçe hata mesajı. Boş liste normal, hata durumunda sahte sıfır grafik yok. Tarih çakışması Core'da yarı açık aralık `new_start < existing_end and existing_start < new_end`; çıkış günü başka rezervasyon mümkün; iptal bloklamaz. Ücret gece × fiyat, Decimal hassasiyeti Core'da; rezervasyon anındaki oda tipi/fiyat snapshot saklanır, aynı oda tarih değişirse eski fiyat; oda değişirse yeni fiyat. Aktif geçmiş rezervasyon dahi oda silme/kapasite düşürme kurallarına dahil olabilir; UI kendi silme izni üretmez. Gelir tüm aktif kayıt tutarlarının toplamıdır, tahsilat veya yalnız seçili gün geliri değildir. Müşteri benzersiz telefonla sayılır (iptaller dahil tüm geçmiş). Grafik gibi sunum amaçlı hesaplar açık, küçük, test edilebilir yardımcı fonksiyonlar olabilir; temel iş kurallarını tekrar uygulama. Yeni Core ihtiyacında liderden talep.

## F. Kalite kapıları ve teslim standardı

Her aşamada önce kısa plan, sonra yalnız kendi dosyalarında değişiklik, test, öğrenciye öğretici Türkçe özet. Bir sonraki aşamaya öğrenci onayıyla geç. Her değişiklikte `python -m unittest discover -s tests -v` (uygun yorumlayıcı), `git diff --check`, `git status --short`, `git diff --stat`. Başlangıç 121 test, yeni testlerle artabilir; eski test davranışları kaldırılmaz, yalnız yeni bileşen yapısına gerekçeli uyarlama yapılabilir. Mock ve gerçek servis sonuçlarını ayrı raporla. Headless skip varsa sayısını belirt, gerçek Tk testi yerine geçmez. Testlere temp JSON, hatalı giriş, boş veri, sıfır oda, tarihi sınırlar, çok kayıt, Unicode, başında sıfırlı numara, fiyat hassasiyeti ve yetki (role göre) dahil et. GUI kontrolü 960×640, 1200×760, 1440×900; klavye, fare, seçim, scrollbar, hata, modal, resize. Windows/macOS üzerinde gerçek çalıştırma varsa ayrı belirt; olmayanı yapılmış sayma. Üretim JSON dosyasının byte'ları değişmemeli. Mock ile başarılı ekran görüntüsü final olarak sunulmaz; gerçek servis + geçici demo kopyası kullanılabilir ve etiketlenir.

Teslim: kendi `docs/<rol>/premium/` klasörüne `implementation.md` (dosya, sınıf, yöntem, veri kaynağı, kararlar), `test-results.md` (ID, senaryo, beklenen, gerçek, PASS/FAIL/SKIP, ortam ve komut), `presentation-notes.md` (2–4 dk kendi modül anlatımı + soru/cevap), `screenshots/` (gerçek yeni ekranlar, seçili tarih, boyut, açıklama). Mevcut tarihsel belgeleri silme. Gerekli akış değişmişse kendi rolündeki taslak akışı belgeye ekle; ortak flowcharts dosyalarını lider günceller. Git diff ve test çıktısı, açık sorunlar, gerekli ortak değişiklikler, tamamlanan/ertelenenler ile PR hazırla. Hız için çekirdek kapsamı önce; ekstra özellikler temel fonksiyon veya teslimi riske atıyorsa lider onayıyla ertelenir. Başarı garantisi verme; gerçek sonuç bildir. Kodun her eklenen sınıf ve fonksiyonunu öğrenciye öğret, kara kutu bırakma.
