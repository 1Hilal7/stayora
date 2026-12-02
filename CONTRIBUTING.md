# Stayora'ya katkı

Önce ekip liderinin ilk iskeleti `main` dalına PR ile birleştirmesini bekleyin. Ardından [ortak sözleşmeyi](PROJECT_SPEC.md) ve [dosya sahipliğini](AGENTS.md) okuyun.

İlk iskeleti hazırlayan ekip lideri, bootstrap commit'inde `PROJECT_SPEC.md` dosyasını açık yoluyla sahneler ve commit öncesi `git diff --cached --name-only` çıktısında bu dosyayı kontrol eder.

## İlk kurulum ve dal seçimi

```bash
git clone https://github.com/1Hilal7/stayora.git
cd stayora
git switch main
git pull --ff-only origin main
```

Kişi 1 için `feature/core`, Kişi 2 için `feature/customer`, Kişi 3 için `feature/admin` kullanılır. Aşağıdaki örnekte `feature/customer` yerine kendi dalınızı yazın.

```bash
# Dalı ilk kez oluşturuyorsanız
git switch -c feature/customer

# Yerel dalınız varsa
git switch feature/customer

# Dal GitHub'da varsa ve yerel dalınız henüz yoksa
git fetch origin
git switch --track origin/feature/customer
```

Bu üç seçenekten durumunuza uyan komutu kullanın. Başka bir bilgisayardan kendi dalınıza değişiklik gönderdiyseniz o dala geçip `git pull --ff-only` ile güncelleyin. Ortak bir güncelleme duyurulduğunda temiz bir çalışma ağacında kendi dalınıza geçin, `git fetch origin` ve `git merge origin/main` çalıştırın. Çakışma başka bir kişinin dosyasındaysa ekip lideriyle görüşün.

## Değişikliği kaydetme ve gönderme

```bash
git status --short --branch
git diff
python -m unittest discover -s tests -v
git add -- ui/customer/panel.py
git diff --cached
git status --short
git commit -m "Müşteri paneli girişini düzenle"
git push -u origin feature/customer
```

Örnek dosya ve mesajı kendi değişikliğinize göre uyarlayın. Yeni, izlenmeyen dosyaların içeriğini editörde inceleyin. Yalnızca görevinizle ilgili dosyaları açık yollarıyla sahneleyin. Sonraki gönderimlerde `git push` yeterlidir. Push reddedilirse force push kullanmadan nedeni inceleyin. Yıkıcı Git komutları ve kapsamı seçmeden toplu sahneleme yasaktır.

## Pull request

GitHub'da **Pull requests → New pull request** yolunu açın. Hedef dalı `main`, karşılaştırma dalını kendi dalınız olarak seçin. Dosya listesini kontrol edin, şablonu gerçek test sonuçlarıyla doldurun ve ekip liderinden inceleme isteyin. İnceleme düzeltmelerini aynı dala gönderin. Son birleştirmeyi ekip lideri yapar.

## Panel testleri

Kişi 2, `python -m unittest discover -s tests -p 'test_customer.py' -v` komutunu kullanabilir. Kişi 3, `python -m unittest discover -s tests -p 'test_admin.py' -v` komutunu kullanabilir.

Panelin `(parent, app, service)` parametreleri testte bir gezinme nesnesi ve `unittest.mock.create_autospec(HotelService, instance=True, spec_set=True)` ile hazırlanmış servis taklidi alabilir. Taklidin dönüş değerini test içinde belirleyin ve çağrılan metodu doğrulayın. Başsız testlerde widget çağrılarını test içinde taklit edin veya ekran oluşturmayan geri çağrıları test edin. `core/` dosyaları ve `data/hotel.json` üzerinde değişiklik gerekmez.
