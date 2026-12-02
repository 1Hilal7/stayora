from tkinter import messagebox, ttk


class AdminLoginPage(ttk.Frame):
    """Temporary login page using the shared service's authentication."""

    def __init__(self, parent, app, service):
        super().__init__(parent, padding=24)
        self.app = app
        self.service = service
        ttk.Label(self, text="Yönetici girişi", style="Title.TLabel").grid(sticky="w")
        ttk.Label(self, text="Geçici geliştirme ekranı.",
                  style="Subtitle.TLabel").grid(sticky="w", pady=(8, 24))
        ttk.Label(self, text="Kullanıcı adı").grid(sticky="w")
        self.username = ttk.Entry(self)
        self.username.grid(sticky="ew", pady=(8, 16))
        ttk.Label(self, text="Şifre").grid(sticky="w")
        self.password = ttk.Entry(self, show="*")
        self.password.grid(sticky="ew", pady=(8, 16))
        self.password.bind("<Return>", self._login)
        ttk.Button(self, text="Giriş yap", command=self._login,
                   style="Primary.TButton").grid(sticky="w")
        ttk.Button(self, text="Ana sayfa", command=app.show_home,
                   style="Secondary.TButton").grid(sticky="w", pady=(16, 0))
        self.username.focus_set()

    def _login(self, event=None):
        if self.service.login(username=self.username.get(), password=self.password.get()):
            self.app.show_admin()
        else:
            messagebox.showerror(
                "Giriş başarısız", "Kullanıcı adı veya şifre hatalı.", parent=self
            )
            self.password.focus_set()
