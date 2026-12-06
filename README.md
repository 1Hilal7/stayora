# STAYORA

Stayora, otel rezervasyonunu ve günlük otel yönetimini modelleyen üç kişilik bir üniversite projesidir. Müşteriler uygun oda arar ve rezervasyonlarını yönetir. Yöneticiler oda, rezervasyon, müşteri ve doluluk bilgilerini inceler. Uygulama yerel çalışır. Ödeme, çevrimiçi rezervasyon ve gerçek kullanıcı kimlik doğrulaması kapsam dışıdır.

## Proje durumu

| Dal | Mevcut içerik |
| --- | --- |
| `main` (`335db24`) | İlk uygulama iskeleti ve birleştirilmiş Core. 18 servis metodu kullanılabilir. Müşteri ve yönetim iş ekranları bu sürümde geçici sayfalardır. |
| `feature/core` (`e81028b` uygulama revizyonu) | Core ile birlikte C06.1 ortak tema ve tamamlanmış ana ekran. C06.2 teslim belgeleri bu dal için hazırlanmıştır. |
| `feature/customer` (`5bcefd8`) | Oda listesi, tarih ve kişi sayısıyla uygunluk araması, seçimin rezervasyon formuna aktarılması, fiyat ön izlemesi, onaylı kayıt, numarayla sorgulama ve iptal. Son revizyon ve entegrasyon bekleniyor. |
| `feature/admin` (`80d8f04`) | Yönetici girişi, özet paneli, oda ekleme/düzenleme/silme, rezervasyon arama ve güncelleme, müşteri listesi, günlük durum ve istatistik. Son revizyon ve entegrasyon bekleniyor. |

Uzak dal uçları C06.2 incelemesinde GitHub üzerinden doğrulandı. Aşağıdaki çalıştırma komutları Core ve ortak arayüz sürümünü açar. Nihai panel kabulü birleşik sürümde yapılacaktır.

## Kurulum ve çalıştırma

Python **3.11 veya üzeri** ve çalışan Tkinter desteği kullanın. CI, Ubuntu üzerinde Python 3.12 ve `python3-tk` kullanacak şekilde yapılandırılmıştır. Uygulama Python standart kütüphanesi, Tkinter/ttk ve JSON kullanır.

```sh
git clone --branch feature/core https://github.com/1Hilal7/stayora.git
cd stayora
```

### Windows

Python kurulumunda **Tcl/Tk and IDLE** bileşenini etkin bırakın. Tkinter örnek penceresi açıldıktan sonra kapatıp uygulamayı başlatın.

```powershell
py -3 --version
py -3 -m tkinter
py -3 main.py
py -3 -m unittest discover -s tests -v
```

Birden fazla Python varsa `py -3` yerine kurduğunuz sürümü belirtebilirsiniz. Örneğin `py -3.12`.

### macOS

Python.org macOS yükleyicisiyle gelen Tk desteğini seçtiğiniz yorumlayıcıyla doğrulayın. Örnek pencereyi kapattıktan sonra uygulamayı başlatın.

```sh
python3 --version
python3 -m tkinter
python3 main.py
python3 -m unittest discover -s tests -v
```

`_tkinter` bulunamıyorsa Tk desteği olan Python kurulumunu seçin ve komutların aynı yorumlayıcıyı kullandığını kontrol edin. Birim testleri görünür pencere açmaz, ancak Tkinter modülünü içe aktarır. [Python Tkinter belgesi](https://docs.python.org/3/library/tkinter.html) · [Windows yükleyicileri](https://www.python.org/downloads/windows/) · [macOS yükleyicileri](https://www.python.org/downloads/macos/)

**Demo yönetici hesabı** — Kullanıcı adı `admin`, parola `Stayora123!`. Giriş yetkisi uygulama oturumunun belleğinde tutulur.

## Mimari ve dizin yapısı

`main.py` olay döngüsünü başlatır. `App` tek Tk penceresini ve tek `HotelService` örneğini oluşturur. Ekranlar aynı servisi çağırır. Servis doğrulama, yetki, çakışma, fiyat ve rapor kurallarını yürütür. `JsonRepository` model kayıtlarını JSON ile eşler. Ayrıntılar [mimari belgesinde](docs/core/architecture.md).

```text
main.py, app.py          Başlangıç, pencere ve ekran yönlendirmesi
core/                   Servis, veri modelleri, doğrulama, JSON erişimi
ui/                     Ana ekran ve ortak ttk teması
ui/customer/            Müşteri ekranları
ui/admin/               Yönetim ekranları ve giriş
data/hotel.json         Kurgusal otel verisi
tests/                  Core ve panel testleri
docs/core/              Core, ortak arayüz ve mimari belgeleri
docs/flowcharts/        Altı akış şemasının DOT ve SVG dosyaları
docs/report/            Kabul matrisi ve birleşik rapor taslağı
```

### JSON kalıcılığı

Uygulama veriyi proje kökündeki UTF-8 `data/hotel.json` dosyasında `rooms` ve `reservations` listeleriyle saklar. Müşteri bilgileri rezervasyonlara aittir. Dosya ilk veri erişiminde eksikse örnek oda ile oluşturulur. Bozuk dosya hata üretir ve korunur. Başarılı yazmada repository aynı dizindeki geçici dosyayı `os.replace()` ile hedefe taşır. İptal edilen kayıt geçmişte kalır ve uygunluk hesabına girmez.

## Ekip ve teslim belgeleri

| Geliştirici | Dal | Sorumluluk |
| --- | --- | --- |
| Kişi 1 | `feature/core` | Servisler, kalıcılık, uygulama kabuğu, ortak tema ve teslim entegrasyonu |
| Kişi 2 | `feature/customer` | Müşteri ekranları, testleri ve modül belgeleri |
| Kişi 3 | `feature/admin` | Yönetim ekranları, testleri ve modül belgeleri |

[Proje sözleşmesi](PROJECT_SPEC.md) · [Ortak arayüz doğrulaması](docs/core/c06_shared_ui.md) · [Kabul matrisi](docs/report/requirements-matrix.md) · [Birleşik rapor taslağı ve altı şema](docs/report/report-outline.md)

## Bilinen sınırlar

- Demo hesap kaynak kodundadır. Rezervasyon kimliğiyle yapılan müşteri sorgusu ve iptali ek kimlik doğrulaması istemez. Veri dosyasında erişim kontrolü veya şifreleme uygulanmaz.
- Tek yerel JSON dosyası kullanılır. Ayrı uygulama süreçleri arasında yazma kilidi yoktur. Çalışan servis dışarıdan yapılan dosya değişikliklerini otomatik yüklemez.
- Rapordaki toplam gelir, iptal edilmemiş rezervasyon tutarlarının toplamıdır. Geçmiş tarihli iptal edilmemiş kayıtlar aktif kalır ve doluluğa yalnızca kendi tarih aralıklarında katılır.
- Son müşteri ve yönetim revizyonlarının birleşik testleri, laboratuvar makinesinde açılış ve güncel ekran görüntüleri teslim öncesinde bekleniyor.
