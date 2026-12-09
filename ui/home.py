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

        brand = ttk.Frame(self, style="Sidebar.TFrame", padding=(24, 24))
        brand.grid(row=0, column=0, sticky="nsew")
        brand.columnconfigure(0, weight=1)
        brand.rowconfigure((0, 4), weight=1)

        self._hotel_logo(brand).grid(row=1, column=0)
        ttk.Label(brand, text="Stayora", style="HomeBrand.TLabel").grid(
            row=2, column=0, pady=(16, 0)
        )
        ttk.Label(
            brand, text="Otel rezervasyon ve yönetim sistemi",
            style="BrandSubtitle.TLabel", wraplength=240, justify="center",
        ).grid(row=3, column=0, pady=(8, 8))
        access = ttk.Frame(self, padding=24)
        access.grid(row=0, column=1, sticky="nsew")
        access.columnconfigure((0, 2), weight=1, uniform="access_margin")
        access.columnconfigure(1, weight=3, minsize=400)
        access.rowconfigure((0, 2), weight=1)

        content = ttk.Frame(access)
        content.grid(row=1, column=1, sticky="ew")
        content.columnconfigure(0, weight=1)
        ttk.Label(content, text="Hoş geldiniz", style="HomeTitle.TLabel").grid(
            row=0, column=0, sticky="w"
        )
        self._entry_card(
            content, 1, "room", "Müşteri paneli", "Oda arayın ve rezervasyonunuzu yönetin.",
            "Müşteri panelini aç", app.show_customer, "Primary.TButton",
        )
        self._entry_card(
            content, 2, "admin", "Yönetici paneli", "Oda, rezervasyon ve otel raporlarını yönetin.",
            "Yönetici girişi", app.show_admin_login, "Secondary.TButton",
        )

    @staticmethod
    def _hotel_logo(parent):
        logo = Canvas(
            parent, width=88, height=88, background=COLORS["navy"],
            highlightthickness=0, borderwidth=0, takefocus=False,
        )
        draw_logo(logo, 0, 0, 88)
        return logo

    @staticmethod
    def _entry_card(parent, row, icon, title, description, action, command, style):
        card = ttk.Frame(parent, style="Card.TFrame", padding=16)
        card.grid(row=row, column=0, sticky="ew", pady=(12, 0))
        card.columnconfigure(1, weight=1)
        symbol = Canvas(card, width=28, height=28, background=COLORS["surface"],
                        highlightthickness=0, takefocus=False)
        draw_icon(symbol, icon, 2, 2)
        symbol.grid(row=0, column=0, rowspan=2, sticky="nw", padx=(0, 12))
        ttk.Label(card, text=title, style="Section.TLabel").grid(
            row=0, column=1, sticky="w"
        )
        ttk.Label(card, text=description, style="CardBody.TLabel", wraplength=300,
                  justify="left").grid(row=1, column=1, sticky="w", pady=(4, 12))
        button = ttk.Button(card, text=action, command=command, style=style, takefocus=True)
        _enable_enter(button)
        button.grid(row=2, column=1, sticky="w")
