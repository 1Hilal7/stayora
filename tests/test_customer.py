import unittest
from tkinter import ttk
from types import SimpleNamespace
from unittest.mock import Mock, create_autospec

from core.hotel_service import HotelService
from ui.customer.rooms import RoomsPage, RoomSearchPage

from ui.customer.panel import CustomerPanel


class CustomerBootstrapTests(unittest.TestCase):
    def test_customer_panel_is_a_frame(self):
        self.assertTrue(issubclass(CustomerPanel, ttk.Frame))
class RoomSearchTests(unittest.TestCase):
    def test_search_passes_dates_and_guest_count_to_service(self):
        service = create_autospec(HotelService, instance=True, spec_set=True)
        service.find_available_rooms.return_value = []

        page = SimpleNamespace(
            service=service,
            check_in_entry=Mock(**{"get.return_value": "2026-12-10"}),
            check_out_entry=Mock(**{"get.return_value": "2026-12-12"}),
            guest_count_entry=Mock(**{"get.return_value": "2"}),
            search_status=Mock(),
            results=Mock(),
        )
        page.results.table.get_children.return_value = ()

        RoomSearchPage.search(page)

        service.find_available_rooms.assert_called_once_with(
            check_in="2026-12-10",
            check_out="2026-12-12",
            guest_count=2,
        )
        page.results.show_rooms.assert_called_once_with(
            [], empty_message="Uygun oda bulunamadı."
        )
    def test_show_rooms_inserts_a_formatted_room_row(self):
        page = SimpleNamespace(table=Mock(), status=Mock())
        rooms = [
            {
                "room_number": "101",
                "room_type": "double",
                "capacity": 2,
                "nightly_price": 1500.0,
            }
        ]

        RoomsPage.show_rooms(page, rooms)

        page.table.insert.assert_called_once_with(
            "",
            "end",
            values=("101", "Çift Kişilik", 2, "1.500,00 TL"),
        )
