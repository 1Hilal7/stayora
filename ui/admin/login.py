from tkinter import messagebox, ttk

from ui.home import HomePage


class AdminLoginPage(ttk.Frame):

    def __init__(self, parent, app, service):
        super().__init__(parent)
        self.app = app
        self.service = service
        self.columnconfigure(0, weight=1)
        self.rowconfigure(0, weight=1)

        brand = ttk.Frame(self, style="Sidebar.TFrame", padding=(36, 24))
        brand.grid(row=0, column=0, sticky="nsew")
        brand.columnconfigure(0, weight=1)
        brand.rowconfigure((0, 4), weight=1)
        HomePage._hotel_logo(brand).grid(row=1, column=0)
        ttk.Label(brand, text="STAYORA", style="Brand.TLabel").grid(
            row=2, column=0, pady=(12, 4)
        )
        ttk.Label(brand, text="Yönetim Merkezi", style="BrandSubtitle.TLabel").grid(
            row=3, column=0
        )

        self.columnconfigure(1, weight=2)
        access = ttk.Frame(self, padding=24)
        access.grid(row=0, column=1, sticky="nsew")
        access.columnconfigure(0, weight=1)
        access.rowconfigure(0, weight=1)
        card = ttk.Frame(access, padding=24, style="Card.TFrame")
        card.grid(row=0, column=0)
        card.columnconfigure(0, weight=1)
        ttk.Label(card, text="Yönetici girişi", style="Section.TLabel").grid(
            row=0, column=0, sticky="w"
        )
        ttk.Label(
            card, text="Yönetim paneline erişmek için oturum açın.", style="CardMuted.TLabel"
        ).grid(row=1, column=0, sticky="w", pady=(4, 16))

        ttk.Label(card, text="Kullanıcı adı", style="CardBody.TLabel").grid(
            row=2, column=0, sticky="w"
        )
        self.username = ttk.Entry(card, width=32)
        self.username.grid(row=3, column=0, sticky="ew", pady=(4, 12))
        ttk.Label(card, text="Parola", style="CardBody.TLabel").grid(
            row=4, column=0, sticky="w"
        )
        self.password = ttk.Entry(card, width=32, show="*")
        self.password.grid(row=5, column=0, sticky="ew", pady=(4, 16))
        ttk.Button(card, text="Giriş Yap", command=self._login, style="Primary.TButton").grid(
            row=6, column=0, sticky="ew"
        )
        ttk.Button(
            card, text="Ana Sayfaya Dön", command=self.app.show_home, style="Secondary.TButton"
        ).grid(row=7, column=0, sticky="ew", pady=(8, 0))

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
