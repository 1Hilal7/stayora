# Stayora'ya katkı

[Proje sözleşmesini](PROJECT_SPEC.md), [Premium ortak sözleşmesini](docs/premium/COMMON_SPEC.md) ve [dosya sahipliğini](AGENTS.md) okuyun.

## İlk kurulum ve dal seçimi

```bash
git clone https://github.com/1Hilal7/stayora.git
cd stayora
git status --short --branch
git branch --show-current
git fetch origin
```

| Dal | Rol |
| --- | --- |
| `feature/premium-core` | Kişi 1, ortak altyapı |
| `feature/premium-customer` | Kişi 2, müşteri paneli |
| `feature/premium-admin` | Kişi 3, yönetici paneli |
| `feature/premium-ui` | Tüm Premium PR'larının ortak entegrasyon hedefi |
| `main` | Güvenli teslim sürümü |

Müşteri ve yönetici dalları için liderin entegrasyon PR'ını birleştirmesini, onaylı commit SHA'sını ve güncel bileşen belgelerini duyurmasını bekleyin. Çalışma ağacınızı denetledikten sonra durumunuza uyan komutu kullanın. Örnekte `ONAYLI_SHA` yerine duyurulan gerçek SHA'yı girin.

```bash
# Yeni dal
git switch -c feature/premium-customer ONAYLI_SHA

# Mevcut yerel dal
git switch feature/premium-customer

# Dal yalnız GitHub'da varsa
git switch --track origin/feature/premium-customer
```

Mevcut dalınızı liderle birlikte onaylı commit'e uyumlandırın. Ortak bir güncelleme duyurulduğunda temiz çalışma ağacında kendi dalınıza geçin, `git fetch origin` ve liderin yönlendirmesiyle `git merge origin/feature/premium-ui` komutlarını kullanın. Çakışmada liderle görüşün.

## Değişikliği kaydetme ve gönderme

Test ve diff incelemesinden sonra sahneleme, commit ve push işlemleri için öğrenci onayı gerekir.

```bash
git status --short --branch
git diff
python -m unittest discover -s tests -v
git add -- ui/customer/panel.py
git diff --cached
git status --short
git commit -m "Müşteri paneli girişini düzenle"
git push -u origin feature/premium-customer
```

Örnek dosya ve mesajı kendi değişikliğinize göre uyarlayın. Yeni, izlenmeyen dosyaların içeriğini editörde inceleyin. Yalnızca görevinizle ilgili dosyaları açık yollarıyla sahneleyin. Sonraki gönderimlerde `git push` yeterlidir. Push reddedilirse force push kullanmadan nedeni inceleyin. Yıkıcı Git komutları ve kapsamı seçmeden toplu sahneleme yasaktır.

## Pull request

GitHub'da **Pull requests → New pull request** yolunu açın. Hedef dalı `feature/premium-ui`, karşılaştırma dalını kendi dalınız olarak seçin. Dosya listesini kontrol edin, şablonu gerçek test sonuçlarıyla doldurun ve ekip liderinden inceleme isteyin. İnceleme düzeltmelerini aynı dala gönderin. Entegrasyon PR'larını ve kabulden sonraki nihai `main` birleştirmesini yalnız ekip lideri yapar.

## Panel testleri

Kişi 2, `python -m unittest discover -s tests -p 'test_customer.py' -v` komutunu kullanabilir. Kişi 3, `python -m unittest discover -s tests -p 'test_admin.py' -v` komutunu kullanabilir.

Panelin `(parent, app, service)` parametreleri testte bir gezinme nesnesi ve `unittest.mock.create_autospec(HotelService, instance=True, spec_set=True)` ile hazırlanmış servis taklidi alabilir. Taklidin dönüş değerini test içinde belirleyin ve çağrılan metodu doğrulayın. Başsız testlerde widget çağrılarını test içinde taklit edin veya ekran oluşturmayan geri çağrıları test edin. `core/` dosyaları ve `data/hotel.json` üzerinde değişiklik gerekmez.
