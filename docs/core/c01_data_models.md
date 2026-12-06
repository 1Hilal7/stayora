# C01 — Veri modelleri ve nesne yönelimli programlama

## Sınıflar ve nesneler

Bir sınıf, nesnelerin hangi verileri taşıdığını ve hangi işlemleri sunduğunu tanımlar. `Room`, bir otel odasını temsil eder. Her oda nesnesi kendi oda numarasını (`room_number`), tipini (`room_type`), kapasitesini (`capacity`) ve gecelik fiyatını (`nightly_price`) taşır.

`Reservation`, bir rezervasyon kaydını temsil eder. Her rezervasyon nesnesi kimliğini (`reservation_id`), müşterinin adını, soyadını ve telefonunu (`first_name`, `last_name`, `phone`), oda numarasını ve tipini (`room_number`, `room_type`), giriş ve çıkış tarihlerini (`check_in`, `check_out`), misafir ve gece sayısını (`guest_count`, `nights`), gecelik ve toplam fiyatı (`nightly_price`, `total_price`) ve durumunu (`status`) taşır. Durum, sözleşmede `active` veya `cancelled` olarak saklanır.

Bu değerler örnek öznitelikleridir. Örneğin `room.capacity` yalnızca `room` nesnesinin kapasitesini verir. `@dataclass`, alan tanımlarından `__init__` metodunu üretir. `Room("007", "double", 2, 1500.50)` çağrısında bu metot verilen değerleri yeni nesnenin özniteliklerine atar. `@dataclass` ayrıca aynı sınıftaki nesnelerin alanları üzerinden karşılaştırılmasını sağlayan `__eq__` metodunu üretir. Tür açıklamaları beklenen türleri gösterir. Çalışma zamanında geçerli veri sağlamak çağıran kodun sorumluluğundadır.

## Sözlük dönüşümü

```python
room = Room("007", "double", 2, 1500.50)
data = room.to_dict()
restored = Room.from_dict(data)
```

`to_dict()`, standart kütüphanedeki `dataclasses.asdict()` ile her çağrıda yeni bir sözlük üretir. Anahtarlar doğrudan modelin alan adlarından gelir ve ortak JSON şemasıyla eşleşir. Örneğin `data["room_number"] = "008"` ataması `room.room_number` değerini değiştirmez.

`from_dict()` bir sınıf metodudur. `cls(**data)` ifadesi sözlük anahtarlarını adlandırılmış kurucu argümanlarına dönüştürür. Kurucu bütün alanları zorunlu tuttuğundan bir anahtar eksikse Python `TypeError` üretir. Bilinmeyen anahtarlar da kurucu argümanı hatası üretir. Dönüşüm değerleri yeniden biçimlendirmediği için `"007"` ve `"05550000000"` gibi metinlerde baştaki sıfırlar korunur. JSON uyumluluğu, sözleşmeye uygun değerlerle bellekte sınanır.

## Oda ve rezervasyon ilişkisi

Rezervasyon odayı `room_number` ile tanımlar. Aynı oda numarasına bağlı birden fazla rezervasyon kaydı olabilir. Her rezervasyon oda tipini, gecelik fiyatı ve toplam tutarı kendi alanlarında saklar. Örneğin bir oda rezervasyon sırasında `double` ve gecelik 1.500,50 TL ise, oda daha sonra `suite` olarak güncellendiğinde ve fiyatı 2.400 TL olduğunda önceki kayıttaki tip ve fiyat korunur. Bu kayıt, iptal edilmiş bir rezervasyonun odası daha sonra silinse bile geçmişi görüntülemek için gerekli bilgileri taşır. Değerleri rezervasyon oluşturulurken sağlamak ve güncelleme kurallarını uygulamak servis katmanının sorumluluğundadır.

## Testler ve sonuç

```sh
PYTHONDONTWRITEBYTECODE=1 python3 -m unittest discover -s tests -v
```

Ortamda `python3` kullanılabildiği için test paketi bu komutla çalıştırıldı. Toplam 15 test geçti. Sonuç, mevcut 8 iskelet testini ve eklenen 7 model testini kapsar.

- Oda ve rezervasyon oluşturma, sözlükteki tam alan adları ve örnek değerler doğrulandı.
- İki model sözlük ve bellek içi JSON üzerinden yeniden oluşturuldu. Alan değerleri ile oda ve telefon numaralarındaki baştaki sıfırlar korundu.
- Girdi ve çıktı sözlüklerindeki değişikliklerin modelden ve diğer sözlük kopyalarından bağımsız olduğu doğrulandı.
- Odanın tipi ve fiyatı değiştikten sonra rezervasyonun kayıtlı tipi, gecelik fiyatı ve toplam tutarı korundu.
- Her zorunlu alan tek tek çıkarıldığında `TypeError` oluştu. `active` ve `cancelled` değerleri dönüşümde korundu.

C01 model davranışlarını kapsar. Dosya işlemleri, kapsamlı girdi doğrulama, rezervasyon kuralları ve fiyat hesaplama ayrı aşamaların konusudur. Görünür GUI ve klavye gezinmesi bu model çalışmasında denenmedi.
