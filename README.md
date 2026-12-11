# STAYORA

Stayora, otel rezervasyonunu ve günlük otel yönetimini modelleyen üç kişilik bir üniversite projesidir. Müşteriler uygun oda arar ve rezervasyonlarını yönetir. Yöneticiler oda, rezervasyon, müşteri ve doluluk bilgilerini inceler. Uygulama yerel çalışır. Ödeme, çevrimiçi rezervasyon ve gerçek kullanıcı kimlik doğrulaması kapsam dışıdır.

## Proje durumu

Premium müşteri ve yönetici ekranları aynı servis ve veri dosyasıyla çalışır. Kaynak kodu çalıştırmak için bağımsız bir uygulama paketi gerekmez.

## Kurulum ve çalıştırma

Premium geliştirme için Python **3.12 veya 3.13** ve çalışan Tkinter desteği kullanın. CI, Ubuntu üzerinde Python 3.12 ve `python3-tk` kullanacak şekilde yapılandırılmıştır. Uygulama Python standart kütüphanesi, Tkinter/ttk ve JSON kullanır.

Teslim arşivini yazma izniniz olan bir klasöre çıkarın. Terminalde `main.py` dosyasının bulunduğu proje klasörüne geçin. `core/`, `ui/` ve `data/hotel.json` aynı dizin yapısında kalmalıdır. Aşağıdaki komutları işletim sisteminize göre sırayla çalıştırın. Uygulamayı kapattıktan sonra son komutla testleri çalıştırabilirsiniz.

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

`_tkinter` bulunamıyorsa Tk desteği olan Python kurulumunu seçin ve komutların aynı yorumlayıcıyı kullandığını kontrol edin. Test paketi gerçek Tk kontrolleri için pencere açabilir. Görüntü sunucusu bulunmadığında Tk testleri atlanabilir. [Python Tkinter belgesi](https://docs.python.org/3/library/tkinter.html) · [Windows yükleyicileri](https://www.python.org/downloads/windows/) · [macOS yükleyicileri](https://www.python.org/downloads/macos/)

**Demo yönetici hesabı** — Kullanıcı adı `admin`, parola `Stayora123!`. Giriş yetkisi uygulama oturumunun belleğinde tutulur.

Aynı otel dosyasını birden fazla pencerede düzenlemekten kaçının. Başka bir oturum kaydettiğinde eski verilerle yapılan yazma reddedilir. Sayfayı yeniden açıp güncel bilgileri kontrol edin ve işlemi yeniden deneyin.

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
docs/core/              Core ve mimari belgeleri
docs/premium/           Premium sözleşmesi, bileşen API'leri ve entegrasyon
docs/flowcharts/        Altı akış şemasının DOT ve SVG dosyaları
docs/report/            Kabul matrisi ve birleşik rapor taslağı
```

### JSON kalıcılığı

Kaynak koddan çalıştırılan uygulama veriyi proje kökündeki UTF-8 `data/hotel.json` dosyasında `rooms` ve `reservations` listeleriyle saklar. Müşteri bilgileri rezervasyonlara aittir. Dosya ilk veri erişiminde eksikse örnek oda ile oluşturulur. Bozuk dosya hata üretir ve korunur. Başarılı yazmada repository aynı dizindeki geçici dosyayı `os.replace()` ile hedefe taşır. İptal edilen kayıt geçmişte kalır ve uygunluk hesabına girmez.

## Ekip ve teslim belgeleri

| Geliştirici | Dal | Sorumluluk |
| --- | --- | --- |
| Kişi 1 | `feature/premium-core` | Servisler, kalıcılık, uygulama kabuğu, ortak tema ve teslim entegrasyonu |
| Kişi 2 | `feature/premium-customer` | Müşteri ekranları, testleri ve modül belgeleri |
| Kişi 3 | `feature/premium-admin` | Yönetim ekranları, testleri ve modül belgeleri |

[Proje sözleşmesi](PROJECT_SPEC.md) · [Premium bileşenleri](docs/premium/COMPONENTS.md) · [Premium entegrasyonu](docs/premium/IMPLEMENTATION.md) · [Kabul matrisi](docs/report/requirements-matrix.md) · [Birleşik rapor taslağı ve altı şema](docs/report/report-outline.md)

## Bilinen sınırlar

- Demo hesap kaynak kodundadır. Rezervasyon kimliğiyle yapılan müşteri sorgusu ve iptali ek kimlik doğrulaması istemez. Veri dosyasında erişim kontrolü veya şifreleme uygulanmaz.
- Tek yerel JSON dosyası kullanılır. Ayrı uygulama süreçleri arasında yazma kilidi yoktur. Çalışan servis dışarıdan yapılan dosya değişikliklerini otomatik yüklemez.
- Rapordaki toplam gelir, iptal edilmemiş rezervasyon tutarlarının toplamıdır. Geçmiş tarihli iptal edilmemiş kayıtlar aktif kalır ve doluluğa yalnızca kendi tarih aralıklarında katılır.
