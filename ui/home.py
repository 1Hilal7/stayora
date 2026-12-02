from tkinter import ttk


class HomePage(ttk.Frame):
    def __init__(self, parent, app, service):
        super().__init__(parent, padding=24)
        self.columnconfigure((0, 1), weight=1, uniform="entry")
        self.rowconfigure(1, weight=1)

        banner = ttk.Frame(self, style="Sidebar.TFrame", padding=24)
        banner.grid(row=0, column=0, columnspan=2, sticky="ew", pady=(0, 24))
        ttk.Label(banner, text="STAYORA", style="Brand.TLabel").grid(sticky="w")
        ttk.Label(
            banner, text="Hotel Reservation & Management System",
            style="BrandSubtitle.TLabel",
        ).grid(sticky="w", pady=(8, 0))

        entries = (
            ("Müşteri", "Oda arama ve rezervasyon işlemleri",
             "Müşteri panelini aç", app.show_customer, "Primary.TButton"),
            ("Yönetici", "Otel yönetimi için oturum açın",
             "Yönetici girişi", app.show_admin_login, "Secondary.TButton"),
        )
        for column, (title, description, label, command, style) in enumerate(entries):
            card = ttk.Frame(self, style="Card.TFrame", padding=24)
            gap = (0, 8) if column == 0 else (8, 0)
            card.grid(row=1, column=column, sticky="new", padx=gap)
            ttk.Label(card, text=title, style="Section.TLabel").grid(sticky="w")
            ttk.Label(card, text=description, style="CardBody.TLabel").grid(
                sticky="w", pady=(8, 24)
            )
            ttk.Button(card, text=label, command=command, style=style).grid(sticky="w")
