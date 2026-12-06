from tkinter import messagebox, ttk


class AdminLoginPage(ttk.Frame):

    def __init__(self, parent, app, service):
        super().__init__(parent, padding=24)

        self.app = app
        self.service = service

        self.columnconfigure(0, weight=1)
        self.rowconfigure(1, weight=1)

        
        header = ttk.Frame(self)
        header.grid(row=0, column=0, sticky="ew")

        ttk.Label(
            header,
            text="STAYORA",
            style="Title.TLabel"
        ).pack(pady=(10, 5))

        ttk.Label(
            header,
            text="Otel Rezervasyon ve Yönetim Sistemi",
            style="Subtitle.TLabel"
        ).pack(pady=(0, 20))

        # Yönetici giriş kartı
        card = ttk.Frame(
            self,
            padding=32,
            style="Card.TFrame"
        )
        card.grid(row=1, column=0)
        card.columnconfigure(0, weight=1)

        ttk.Label(
            card,
            text="Yönetici Girişi",
            style="Title.TLabel"
        ).grid(row=0, column=0, pady=(0, 10))

        ttk.Label(
            card,
            text="Yönetim paneline hoş geldiniz."
        ).grid(row=1, column=0, pady=(0, 24))

        # Kullanıcı adı
        ttk.Label(
            card,
            text="Kullanıcı adı"
        ).grid(row=2, column=0, sticky="w")

        self.username = ttk.Entry(card, width=35)
        self.username.grid(
            row=3, column=0,
            sticky="ew", pady=(6, 16)
        )

        # Şifre
        ttk.Label(
            card,
            text="Şifre"
        ).grid(row=4, column=0, sticky="w")

        self.password = ttk.Entry(
            card, width=35, show="*"
        )
        self.password.grid(
            row=5, column=0,
            sticky="ew", pady=(6, 20)
        )

        # Giriş butonu
        ttk.Button(
            card,
            text="Giriş Yap",
            command=self._login,
            style="Primary.TButton"
        ).grid(row=6, column=0, sticky="ew")

        # Ana sayfaya dönme butonu
        ttk.Button(
            card,
            text="Ana Sayfaya Dön",
            command=self.app.show_home,
            style="Secondary.TButton"
        ).grid(
            row=7, column=0,
            sticky="ew", pady=(12, 0)
        )

        ttk.Label(
            self,
            text="STAYORA | Yönetim Merkezi"
        ).grid(row=2, column=0, pady=16)

        self.password.bind("<Return>", self._login)
        self.username.focus_set()

    def _login(self, event=None):

        username = self.username.get()
        password = self.password.get()

        if self.service.login(
            username=username,
            password=password
        ):
            self.app.show_admin()

        else:
            messagebox.showerror(
                "Giriş başarısız",
                "Kullanıcı adı veya şifre hatalı.",
                parent=self
            )

            self.password.delete(0, "end")
            self.password.focus_set()

