from tkinter import ttk

from ui.customer.booking import BookingPage
from ui.customer.rooms import RoomSearchPage, RoomsPage
from ui.customer.reservations import ReservationLookupPage


class CustomerPanel(ttk.Frame):
    """Show customer pages and handle navigation between them."""

    def __init__(self, parent, app, service):
        super().__init__(parent, padding=24)
        self.columnconfigure(0, weight=1)
        self.rowconfigure(3, weight=1)

        ttk.Label(
            self,
            text="Stayora — Müşteri Paneli",
            style="Title.TLabel",
        ).grid(row=0, column=0, sticky="w")

        navigation = ttk.Frame(self)
        navigation.grid(row=1, column=0, sticky="w", pady=16)

        ttk.Button(
            navigation,
            text="Odalar",
            command=lambda: self.show_page("Odalar"),
            style="Secondary.TButton",
        ).grid(row=0, column=0, padx=(0, 8))

        ttk.Button(
            navigation,
            text="Uygun Oda Ara",
            command=lambda: self.show_page("Uygun Oda Ara"),
            style="Secondary.TButton",
        ).grid(row=0, column=1, padx=(0, 8))

        ttk.Button(
            navigation,
            text="Rezervasyon Sorgula",
            command=lambda: self.show_page("Rezervasyon Sorgula"),
            style="Secondary.TButton",
        ).grid(row=0, column=2, padx=(0, 8))

        ttk.Button(
            navigation,
            text="Rezervasyon Yap",
            command=lambda: self.show_page("Rezervasyon Yap"),
            style="Secondary.TButton",
        ).grid(row=0, column=3, padx=(0, 8))

        ttk.Button(
            navigation,
            text="Ana Sayfa",
            command=app.show_home,
            style="Secondary.TButton",
        ).grid(row=0, column=4)

        self.page_title = ttk.Label(self, style="Subtitle.TLabel")
        self.page_title.grid(row=2, column=0, sticky="w")

        self.rooms_page = RoomsPage(self, service)
        self.room_search_page = RoomSearchPage(
            self, service, self.open_booking_for_room
        )
        invalidate_search = self.room_search_page.invalidate_results
        self.booking_page = BookingPage(self, service, invalidate_search)
        self.reservation_lookup_page = ReservationLookupPage(
            self, service, invalidate_search
        )

        self.show_page("Odalar")

    def show_page(self, title):
        self.page_title.configure(text=title)
        self.rooms_page.grid_remove()
        self.room_search_page.grid_remove()
        self.booking_page.grid_remove()
        self.reservation_lookup_page.grid_remove()

        if title == "Odalar":
            self.rooms_page.grid(row=3, column=0, sticky="nsew", pady=(8, 0))
            self.rooms_page.refresh()
        elif title == "Uygun Oda Ara":
            self.room_search_page.grid(row=3, column=0, sticky="nsew", pady=(8, 0))
        elif title == "Rezervasyon Yap":
            self.booking_page.grid(row=3, column=0, sticky="nsew", pady=(8, 0))
        elif title == "Rezervasyon Sorgula":
            self.reservation_lookup_page.grid(
                row=3, column=0, sticky="nsew", pady=(8, 0)
            )

    def open_booking_for_room(self, room_number, check_in, check_out, guest_count):
        self.booking_page.prefill_stay(room_number, check_in, check_out, guest_count)
        self.show_page("Rezervasyon Yap")
