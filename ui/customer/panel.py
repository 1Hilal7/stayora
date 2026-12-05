from tkinter import ttk
from ui.customer.rooms import RoomsPage, RoomSearchPage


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

        self.columnconfigure(0, weight=1)
        self.rowconfigure(3, weight=1)

        self.rooms_page = RoomsPage(self, service)
        self.room_search_page = RoomSearchPage(self, service)
        self.placeholder = ttk.Label(
            self, text="Bu bölüm geliştirme aşamasında."
        )
        self.show_page("Odalar")

    def show_page(self, title):
        self.page_title.configure(text=title)
        self.rooms_page.grid_remove()
        self.room_search_page.grid_remove()
        self.placeholder.grid_remove()

        if title == "Odalar":
            self.rooms_page.grid(row=3, column=0, sticky="nsew", pady=(8, 0))
            self.rooms_page.refresh()
        elif title == "Uygun Oda Ara":
            self.room_search_page.grid(row=3, column=0, sticky="nsew", pady=(8, 0))
        else:
            self.placeholder.grid(row=3, column=0, sticky="nw", pady=(8, 0))