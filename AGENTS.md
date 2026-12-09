# Stayora AI çalışma kuralları

Her görevden önce PROJECT_SPEC.md dosyasının tamamını, mevcut dalı ve çalışma ağacını incele. Değişiklik planını, dosyaları ve bağımlılıkları belirt. Sözleşmede belirsizlik veya çelişki varsa ilgili kısmı raporla ve o konuda ekip kararı al. Sözleşme ancak ekip lideri ve diğer iki geliştiricinin onayıyla değişir.

| Geliştirici | Dal | Düzenleyebileceği dosyalar |
| --- | --- | --- |
| 1 | `feature/premium-core` | `main.py`, `app.py`, `core/*.py`, `ui/` altındaki ortak Python dosyaları, `data/hotel.json`, `tests/test_core.py`, `tests/test_premium_components.py`, `docs/core/`, `docs/premium/`, `README.md`, `PROJECT_SPEC.md`, `AGENTS.md`, `CONTRIBUTING.md`, `.gitignore`, `.github/` yapılandırması |
| 2 | `feature/premium-customer` | `ui/customer/*.py`, `tests/test_customer.py`, `docs/customer/` |
| 3 | `feature/premium-admin` | `ui/admin/*.py`, `tests/test_admin.py`, `docs/admin/` |

Premium ortak altyapıyı Kişi 1 hazırlar. Her geliştirici yalnızca tablodaki dosyaları ve proje sözleşmesinde belirtilen kendi numaralı belgelerini düzenler. Başka bir geliştiricinin dosyasını düzenleme, silme veya taşıma. Ortak bir değişiklik gerekiyorsa issue aç ve dosyayı, fonksiyonu, gerekçeyi ve etkilenen tarafları belirt.

Tüm Premium PR'ları `feature/premium-ui` dalını hedefler. Yalnız ekip lideri entegrasyon PR'larını birleştirir, onaylanan ortak commit SHA'sını duyurur ve kabulden sonra güvenli teslim dalı `main` için nihai birleştirmeyi yapar. Uygulama ve bileşen sözleşmeleri [Premium ortak belgelerinde](docs/premium/COMMON_SPEC.md), Git adımları [CONTRIBUTING.md](CONTRIBUTING.md) dosyasındadır.

- Servis imzalarını, dönüş alanlarını, veri şemasını, route'ları veya tema sözleşmesini tek taraflı değiştirme. Eksik API için imzayı ve ihtiyacı Kişi 1'e bildir.
- UI, App'in oluşturduğu tek HotelService nesnesini kullanır. İş kuralları core'da kalır. JSON'a yalnız JsonRepository yazar. Mock nesneleri yalnız testte kullan.
- Tek Tk ve tek mainloop kullan. Yönetim ekranını servis yetki kontrolünden geçir. Kullanıcı metinlerini Türkçe, kod adlarını İngilizce yaz. Standart kütüphane dışı bağımlılık ekleme.
- Her değişiklikte `python -m unittest discover -s tests -v` çalıştır. JSON testlerinde geçici dizin kullan. Başarı testi yalnız tamamlanmış davranışı doğrulasın. GUI değişikliklerinde mümkünse görünür oturumda gezinmeyi ve klavye kullanımını kontrol et. Çalıştırılmayan kontrolleri belirt.
- Diff'i incele. Öğrenci onayından sonra her dosyayı açık yoluyla ayrı seçerek sahnele. Force push, yıkıcı Git komutları ve toplu sahneleme yasaktır. `main` dalına doğrudan push yapma. PR incelemesinden sonra birleştirmeyi Kişi 1 yapar ve ortak değişiklikleri duyurur.
- Teslim özetinde dosyaları, komutları, gerçek test sonuçlarını, açık sorunları ve sonraki adımı belirt. Öğrenciye işleyişi ve hata durumlarını açıkla.
