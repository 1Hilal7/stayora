from tkinter import Canvas, ttk

from ui.components import _enable_enter
from ui.illustrations import draw_icon, draw_logo
from ui.theme import COLORS


class HomePage(ttk.Frame):
    def __init__(self, parent, app, service):
        super().__init__(parent)
        self.columnconfigure(0, weight=2, uniform="home")
        self.columnconfigure(1, weight=3, uniform="home")
        self.rowconfigure(0, weight=1)
        self._build_brand()
        self._build_access(app)

    def _build_brand(self):
        brand = ttk.Frame(self, style="Sidebar.TFrame")
        brand.grid(row=0, column=0, sticky="nsew")
        brand.columnconfigure(0, weight=1)
        brand.rowconfigure(1, weight=1)

        decoration = Canvas(brand, background=COLORS["navy"], highlightthickness=0,
                            borderwidth=0, takefocus=False)
        decoration.place(relwidth=1, relheight=1)
        decoration.bind("<Configure>", self._draw_border)

        ttk.Label(brand, text="KONAKLAMAYA ÖZEN", style="HomeSignature.TLabel").grid(
            row=0, column=0, pady=(48, 8)
        )
        identity = ttk.Frame(brand, style="Sidebar.TFrame")
        identity.grid(row=1, column=0, padx=32)
        self._hotel_logo(identity, size=152).pack()
        ttk.Label(identity, text="Stayora", style="HomeBrand.TLabel").pack(pady=(4, 12))

        divider = Canvas(identity, width=96, height=12, background=COLORS["navy"],
                         highlightthickness=0, borderwidth=0, takefocus=False)
        divider.create_line(2, 6, 41, 6, fill=COLORS["accent"])
        divider.create_polygon(44, 6, 48, 2, 52, 6, 48, 10, fill=COLORS["accent"])
        divider.create_line(55, 6, 94, 6, fill=COLORS["accent"])
        divider.pack()
        ttk.Label(
            identity, text="Otel rezervasyon ve yönetim sistemi",
            style="HomeBrandBody.TLabel", wraplength=240, justify="center",
        ).pack(pady=(16, 0))
        ttk.Label(brand, text="STAYORA  /  OTELCİLİK PROJESİ",
                  style="HomeSignature.TLabel").grid(row=2, column=0, pady=(8, 48))

    @staticmethod
    def _hotel_logo(parent, *, size=88):
        # The existing admin login also uses this Canvas factory.
        logo = Canvas(parent, width=size, height=size, background=COLORS["navy"],
                      highlightthickness=0, borderwidth=0, takefocus=False)
        draw_logo(logo, 0, 0, size)
        return logo

    @staticmethod
    def _draw_border(event):
        canvas = event.widget
        canvas.delete("all")
        inset = 20
        right, bottom = event.width - inset, event.height - inset
        if right - inset < 72 or bottom - inset < 72:
            return
        gold = COLORS["accent"]
        canvas.create_rectangle(inset, inset, right, bottom, outline=gold)
        for x, dx in ((inset, 1), (right, -1)):
            for y, dy in ((inset, 1), (bottom, -1)):
                canvas.create_line(x + 6 * dx, y + 26 * dy,
                                   x + 6 * dx, y + 6 * dy,
                                   x + 26 * dx, y + 6 * dy, fill=gold)
                canvas.create_polygon(x, y - 3, x + 3, y, x, y + 3, x - 3, y,
                                      fill=gold)

    def _build_access(self, app):
        access = ttk.Frame(self, padding=(32, 24))
        access.grid(row=0, column=1, sticky="nsew")
        access.columnconfigure((0, 2), weight=1, uniform="access_margin")
        access.columnconfigure(1, weight=8, minsize=440)
        access.rowconfigure((0, 2), weight=1)

        content = ttk.Frame(access)
        content.grid(row=1, column=1, sticky="ew")
        content.columnconfigure(0, weight=1)
        content.rowconfigure((3, 4), weight=1, uniform="entry_cards")
        ttk.Label(content, text="STAYORA’YA HOŞ GELDİNİZ", style="HomeEyebrow.TLabel").grid(
            row=0, column=0, sticky="w"
        )
        ttk.Label(content, text="Konaklamanın\nyeni deneyimi.", style="HomeTitle.TLabel",
                  justify="left").grid(row=1, column=0, sticky="w", pady=(8, 8))
        ttk.Label(content, text="Devam etmek için erişmek istediğiniz paneli seçin.",
                  style="Subtitle.TLabel", wraplength=400, justify="left").grid(
            row=2, column=0, sticky="w", pady=(0, 4)
        )

        self._entry_card(
            content, 3, "room", "Müşteri paneli",
            "Odaları keşfedin ve rezervasyonunuzu oluşturun.",
            "Müşteri panelini aç", app.show_customer, "Primary.TButton",
        )
        self._entry_card(
            content, 4, "admin", "Yönetim merkezi",
            "Odaları, rezervasyonları ve otel operasyonlarını yönetin.",
            "Yönetici girişi", app.show_admin_login, "Secondary.TButton",
        )

    @staticmethod
    def _entry_card(parent, row, icon, title, description, action, command, style):
        card = ttk.Frame(parent, style="Card.TFrame", padding=16)
        card.grid(row=row, column=0, sticky="nsew", pady=(16, 0))
        card.columnconfigure(1, weight=1)
        card.rowconfigure(1, weight=1)
        symbol = Canvas(card, width=44, height=44, background=COLORS["accent-soft"],
                        highlightthickness=0, takefocus=False)
        draw_icon(symbol, icon, 10, 10)
        symbol.grid(row=0, column=0, rowspan=2, sticky="nw", padx=(0, 12))
        ttk.Label(card, text=title, style="Section.TLabel").grid(
            row=0, column=1, sticky="w"
        )
        ttk.Label(card, text=description, style="CardBody.TLabel", wraplength=320,
                  justify="left").grid(row=1, column=1, sticky="w", pady=(4, 12))
        button = ttk.Button(card, text=action, command=command, style=style, takefocus=True)
        _enable_enter(button)
        button.grid(row=2, column=0, columnspan=2, sticky="ew")
