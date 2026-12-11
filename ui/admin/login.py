import tkinter as tk
from tkinter import ttk, messagebox

from ui.components import Card, draw_logo
from ui.theme import COLORS


class AdminLoginPage(ttk.Frame):

    def __init__(self, parent, app, service):
        super().__init__(parent)

        self.app = app
        self.service = service
        self.submitting = False

        self.columnconfigure(0, weight=2, uniform="login")
        self.columnconfigure(1, weight=3, uniform="login")
        self.rowconfigure(0, weight=1)

        self.build_brand()
        self.build_form()

        self.username.focus_set()

    # Sol taraftaki marka alanı
    def build_brand(self):
        brand = ttk.Frame(self, style="Sidebar.TFrame")
        brand.grid(row=0, column=0, sticky="nsew")

        brand.columnconfigure(0, weight=1)
        brand.rowconfigure(1, weight=1)

        decoration = tk.Canvas(
            brand,
            background=COLORS["navy"],
            highlightthickness=0,
            takefocus=False
        )

        decoration.place(relwidth=1, relheight=1)
        decoration.bind("<Configure>", self.draw_border)

        ttk.Label(
            brand,
            text="YÖNETİM MERKEZİ",
            style="HomeSignature.TLabel"
        ).grid(row=0, column=0, pady=(48, 8))

        identity = ttk.Frame(
            brand,
            style="Sidebar.TFrame"
        )
        identity.grid(row=1, column=0, padx=24)

        logo = tk.Canvas(
            identity,
            width=152,
            height=152,
            background=COLORS["navy"],
            highlightthickness=0,
            takefocus=False
        )
        logo.pack()

        draw_logo(logo, 0, 0, 152)

        ttk.Label(
            identity,
            text="Stayora",
            style="HomeBrand.TLabel"
        ).pack(pady=(8, 16))

        divider = tk.Canvas(
            identity,
            width=96,
            height=12,
            background=COLORS["navy"],
            highlightthickness=0,
            takefocus=False
        )
        divider.pack()

        divider.create_line(
            0, 6, 40, 6, fill=COLORS["accent"]
        )
        divider.create_polygon(
            44, 6, 48, 2, 52, 6, 48, 10,
            fill=COLORS["accent"]
        )
        divider.create_line(
            56, 6, 96, 6, fill=COLORS["accent"]
        )

        ttk.Label(
            identity,
            text="Otel yönetiminde\nzarafet ve düzen.",
            style="HomeBrandBody.TLabel",
            justify="center"
        ).pack(pady=16)

        ttk.Label(
            brand,
            text="STAYORA PREMIUM",
            style="HomeSignature.TLabel"
        ).grid(row=2, column=0, pady=(8, 48))

    # Marka alanındaki dekoratif çerçeve
    def draw_border(self, event):
        canvas = event.widget
        canvas.delete("all")

        if event.width < 60 or event.height < 60:
            return

        canvas.create_rectangle(
            20, 20,
            event.width - 20,
            event.height - 20,
            outline=COLORS["accent"]
        )

    # Sağ taraftaki giriş formu
    def build_form(self):
        access = ttk.Frame(self, padding=24)
        access.grid(row=0, column=1, sticky="nsew")

        access.columnconfigure(0, weight=1)
        access.rowconfigure(0, weight=1)

        content = ttk.Frame(access)
        content.grid(row=0, column=0)

        ttk.Label(
            content,
            text="YÖNETİCİ ERİŞİMİ",
            style="HomeEyebrow.TLabel"
        ).pack(anchor="w")

        ttk.Label(
            content,
            text="Hoş geldiniz.",
            style="HomeTitle.TLabel"
        ).pack(anchor="w", pady=(8, 4))

        ttk.Label(
            content,
            text="Otelinizi yönetmek için oturum açın.",
            style="Subtitle.TLabel"
        ).pack(anchor="w", pady=(0, 16))

        card = Card(content, "Yönetici girişi")
        card.pack(fill="x")

        form = card.content

        ttk.Label(
            form,
            text="Kullanıcı adı",
            style="CardBody.TLabel"
        ).pack(anchor="w", pady=(16, 4))

        self.username = ttk.Entry(form, width=32)
        self.username.pack(fill="x")

        ttk.Label(
            form,
            text="Parola",
            style="CardBody.TLabel"
        ).pack(anchor="w", pady=(12, 4))

        self.password = ttk.Entry(
            form,
            width=32,
            show="*"
        )
        self.password.pack(fill="x")

        self.error_label = ttk.Label(
            form,
            text="",
            style="Danger.CardBody.TLabel",
            wraplength=320
        )
        self.error_label.pack(anchor="w", pady=8)

        self.login_button = ttk.Button(
            form,
            text="Giriş Yap",
            command=self._login,
            style="Primary.TButton",
            takefocus=True
        )
        self.login_button.pack(fill="x")

        self.back_button = ttk.Button(
            form,
            text="Ana Sayfaya Dön",
            command=self.app.show_home,
            style="Secondary.TButton",
            takefocus=True
        )
        self.back_button.pack(fill="x", pady=(8, 0))

        self.username.bind("<Return>", self._login)
        self.password.bind("<Return>", self._login)

        self.login_button.bind(
            "<Return>", self._login
        )
        self.back_button.bind(
            "<Return>", self.return_home
        )

        ttk.Label(
            content,
            text="Stayora | Otel Rezervasyon ve Yönetim Sistemi",
            style="Subtitle.TLabel",
            wraplength=340,
            justify="center"
        ).pack(pady=(16, 0))

    def return_home(self, event=None):
        self.app.show_home()
        return "break"

    # Kullanıcı bilgilerini doğrula
    def _login(self, event=None):

        if self.submitting:
            return "break"

        self.submitting = True

        try:
            username = self.username.get()
            password = self.password.get()

            if self.service.login(
                username=username,
                password=password
            ):
                self.app.show_admin()

            else:
                self.error_label.config(
                    text="Kullanıcı adı veya parola hatalı."
                )

                self.password.delete(0, "end")

                messagebox.showerror(
                    "Giriş başarısız",
                    "Kullanıcı adı veya şifre hatalı.",
                    parent=self
                )

                self.password.focus_set()

        finally:
            self.submitting = False

        return "break"