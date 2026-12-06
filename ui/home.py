from tkinter import Canvas, ttk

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
        brand.rowconfigure((0, 5), weight=1)

        self._hotel_logo(brand).grid(row=1, column=0)
        ttk.Label(brand, text="STAYORA", style="HomeBrand.TLabel").grid(
            row=2, column=0, pady=(16, 0)
        )
        ttk.Label(
            brand, text="Otel rezervasyon ve yönetim sistemi",
            style="BrandSubtitle.TLabel", wraplength=240, justify="center",
        ).grid(row=3, column=0, pady=(8, 8))
        ttk.Label(
            brand, text="Konaklamanızı planlayın veya otelinizi yönetin.",
            style="HomeBrandBody.TLabel", wraplength=240, justify="center",
        ).grid(row=4, column=0)

        access = ttk.Frame(self, padding=24)
        access.grid(row=0, column=1, sticky="nsew")
        access.columnconfigure((0, 2), weight=1, uniform="access_margin")
        access.columnconfigure(1, weight=2, minsize=480)
        access.rowconfigure((0, 2), weight=1)

        content = ttk.Frame(access)
        content.grid(row=1, column=1, sticky="ew")
        content.columnconfigure(0, weight=1)
        ttk.Label(content, text="Hoş geldiniz", style="HomeTitle.TLabel").grid(
            row=0, column=0, sticky="w"
        )
        ttk.Label(
            content, text="Devam etmek için bir panel seçin.",
            style="Subtitle.TLabel",
        ).grid(row=1, column=0, sticky="w", pady=(4, 16))

        self._entry_card(
            content, 2, "Müşteri paneli", "Oda arayın ve rezervasyonunuzu yönetin.",
            "Müşteri panelini aç", app.show_customer, "Primary.TButton",
        )
        self._entry_card(
            content, 3, "Yönetici paneli", "Oda, rezervasyon ve otel raporlarını yönetin.",
            "Yönetici girişi", app.show_admin_login, "Secondary.TButton",
        )

        ttk.Label(content, text="Stayora", style="Subtitle.TLabel").grid(
            row=4, column=0, sticky="e", pady=(12, 0)
        )

    @staticmethod
    def _hotel_logo(parent):
        logo = Canvas(
            parent, width=88, height=88, background=COLORS["navy"],
            highlightthickness=0, borderwidth=0, takefocus=False,
        )
        gold = COLORS["accent"]
        logo.create_rectangle(2, 2, 86, 86, outline=gold, width=1)
        logo.create_line(22, 37, 44, 20, 66, 37, fill=gold, width=2)
        logo.create_line(27, 38, 27, 66, 61, 66, 61, 38, fill=gold, width=2)
        logo.create_rectangle(40, 52, 48, 66, outline=gold, width=2)
        for x in (35, 44, 53):
            logo.create_rectangle(x - 1, 42, x + 1, 44, fill=gold, outline="")
        logo.create_line(17, 67, 71, 67, fill=gold, width=2)
        return logo

    @staticmethod
    def _entry_card(parent, row, title, description, action, command, style):
        card = ttk.Frame(parent, style="Card.TFrame", padding=(20, 16))
        card.grid(row=row, column=0, sticky="ew", pady=(0, 12) if row == 2 else 0)
        ttk.Label(card, text=title, style="Section.TLabel").grid(
            row=0, column=0, sticky="w"
        )
        ttk.Label(card, text=description, style="CardBody.TLabel").grid(
            row=1, column=0, sticky="w", pady=(4, 12)
        )
        ttk.Button(card, text=action, command=command, style=style, width=24).grid(
            row=2, column=0, sticky="w"
        )
