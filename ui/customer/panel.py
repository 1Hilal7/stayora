from tkinter import ttk

from ui.components import PageHeading, Topbar

from ui.customer.booking import BookingPage
from ui.customer.rooms import RoomSearchPage, RoomsPage
from ui.customer.reservations import ReservationLookupPage


class CustomerPanel(ttk.Frame):
    """Show customer pages and handle navigation between them."""

    def __init__(self, parent, app, service):
        super().__init__(parent)
        self.columnconfigure(0, weight=1)
        self.rowconfigure(1, weight=1)

        self.descriptions = {
            "Odalar": "Oda tiplerini, kapasiteleri ve gecelik fiyatları inceleyin.",
            "Uygun Oda Ara": "Konaklama tarihine ve kişi sayısına göre oda bulun.",
            "Rezervasyon Yap": "Konaklama bilgilerini girin ve fiyat teklifini inceleyin.",
            "Rezervasyon Sorgula": "Rezervasyon numaranızla kaydınızın durumunu görüntüleyin.",
        }
        menu_pages = (
            "Odalarımız",
            "Uygun Oda Ara",
            "Rezervasyon Yap",
            "Rezervasyon Sorgula",
        )
        self.topbar = Topbar(
            self, "Müşteri Paneli", menu_pages, self.show_page,
            "Ana Sayfa", app.show_home,
        )
        # Keep the existing navigation reference for integration callers.
        self.sidebar = self.topbar
        self.topbar.grid(row=0, column=0, sticky="ew")

        content = ttk.Frame(self, padding=(20, 16))
        content.grid(row=1, column=0, sticky="nsew")
        content.columnconfigure(0, weight=1)
        content.rowconfigure(3, weight=1)
        self.heading = PageHeading(content)
        self.heading.grid(row=0, column=0, sticky="ew", pady=(0, 12))

        self.rooms_page = RoomsPage(content, service)
        self.rooms_page.enable_catalog_cards()
        self.room_search_page = RoomSearchPage(
            content, service, self.open_booking_for_room
        )
        invalidate_search = self.room_search_page.invalidate_results
        self.booking_page = BookingPage(content, service, invalidate_search)
        self.reservation_lookup_page = ReservationLookupPage(
            content, service, invalidate_search
        )

        self.show_page("Odalar")

    def show_page(self, title):
        if title == "Odalarımız":
            title = "Odalar"

        menu_title = "Odalarımız" if title == "Odalar" else title
        self.heading.show(menu_title, self.descriptions[title])
        self.topbar.select(menu_title)
        self.rooms_page.grid_remove()
        self.room_search_page.grid_remove()
        self.booking_page.grid_remove()
        self.reservation_lookup_page.grid_remove()

        if title == "Odalar":
            self.rooms_page.grid(row=3, column=0, sticky="nsew")
            self.rooms_page.refresh()
        elif title == "Uygun Oda Ara":
            self.room_search_page.grid(row=3, column=0, sticky="nsew")
        elif title == "Rezervasyon Yap":
            self.booking_page.grid(row=3, column=0, sticky="nsew")
        elif title == "Rezervasyon Sorgula":
            self.reservation_lookup_page.grid(
                row=3, column=0, sticky="nsew"
            )

    def open_booking_for_room(self, room_number, check_in, check_out, guest_count):
        self.booking_page.prefill_stay(room_number, check_in, check_out, guest_count)
        self.show_page("Rezervasyon Yap")
