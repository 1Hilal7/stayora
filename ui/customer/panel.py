from tkinter import ttk


class CustomerPanel(ttk.Frame):
    """Temporary customer entry page for shared development."""

    def __init__(self, parent, app, service):
        super().__init__(parent, padding=24)
        ttk.Label(
            self,
            text="Stayora — Müşteri Paneli",
            style="Title.TLabel",
        ).grid(sticky="w")
        navigation = ttk.Frame(self)
        navigation.grid(row=1, column=0, sticky="w", pady=16)

        ttk.Button(
            navigation, text="Odalar",
            command=lambda: self.show_page("Odalar"),
            style="Secondary.TButton",
        ).grid(row=0, column=0, padx=(0, 8))

        ttk.Button(
            navigation, text="Uygun Oda Ara",
            command=lambda: self.show_page("Uygun Oda Ara"),
            style="Secondary.TButton",
        ).grid(row=0, column=1, padx=(0, 8))

        ttk.Button(
            navigation, text="Rezervasyon Sorgula",
            command=lambda: self.show_page("Rezervasyon Sorgula"),
            style="Secondary.TButton",
        ).grid(row=0, column=2, padx=(0, 8))

        ttk.Button(
            navigation, text="Ana Sayfa",
            command=app.show_home,
            style="Secondary.TButton",
        ).grid(row=0, column=3)

        self.page_title = ttk.Label(self, style="Subtitle.TLabel")
        self.page_title.grid(row=2, column=0, sticky="w")

        ttk.Label(self, text="Bu bölüm geliştirme aşamasında.").grid(
            row=3, column=0, sticky="w", pady=(8, 0)
        )
        self.show_page("Odalar")

    def show_page(self, title):
        self.page_title.configure(text=title)
