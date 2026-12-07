# STAYORA – Yönetici giriş akış şeması

```mermaid
flowchart TD
    A([Başla]) --> B["App.show_admin_login() yetkiyi kapatır ve giriş ekranını açar"]
    B --> C[Kullanıcı adı ve maskeli parolayı al]
    C --> D["HotelService.login() çağır"]
    D --> E{Giriş başarılı mı?}
    E -- Hayır --> F[Yetki kapalı kalır, hata gösterilir]
    F --> G[Parola alanını temizle ve odağı geri ver]
    G --> C
    E -- Evet --> H["App.show_admin() çağır"]
    H --> I{"service.is_admin() doğru mu?"}
    I -- Hayır --> B
    I -- Evet --> J[AdminPanel açılır ve Genel Bakış gösterilir]
    J --> K{Oturum kapatılıyor mu?}
    K -- Hayır --> L[Yönetim işlemlerine devam et]
    L --> K
    K -- Evet --> M["App.logout() → show_home() → service.logout()"]
    M --> N([Bitiş · ana ekran])
```

`App.show_admin()` paneli oluşturmadan önce yetkiyi denetler. Bu metoda doğrudan ve yetkisiz erişim de giriş ekranına yönlenir.
