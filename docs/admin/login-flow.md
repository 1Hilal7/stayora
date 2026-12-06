# STAYORA – Yönetici Giriş Akış Şeması

```mermaid
flowchart TD
    A([Başla]) --> B[Yönetici giriş ekranını aç]
    B --> C[Kullanıcı adı ve şifreyi al]
    C --> D[HotelService.login metodunu çağır]
    D --> E{Giriş başarılı mı?}
    E -- Hayır --> F[Hata mesajı göster]
    F --> G[Şifre alanını temizle]
    G --> C
    E -- Evet --> H[Admin panelini aç]
    H --> I{Yönetici yetkisi var mı?}
    I -- Hayır --> B
    I -- Evet --> J[Genel Bakış ekranını göster]
    J --> K[Yönetim işlemlerini gerçekleştir]
    K --> L{Oturum kapatıldı mı?}
    L -- Hayır --> K
    L -- Evet --> M[Oturumu kapat]
    M --> N([Bitiş])
```