import unittest
from functools import partial
from tkinter import ttk
from types import SimpleNamespace
from unittest.mock import Mock, create_autospec, patch

from core.hotel_service import HotelService
from ui.customer.booking import BookingPage
from ui.customer.panel import CustomerPanel
from ui.customer.reservations import ReservationLookupPage
from ui.customer.rooms import RoomSearchPage, RoomsPage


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
            room_type_var=Mock(**{"get.return_value": "Tümü"}),
            min_price_var=Mock(**{"get.return_value": ""}),
            max_price_var=Mock(**{"get.return_value": ""}),
            search_status=Mock(),
            results=Mock(),
            select_room_from_card=Mock(),
            reserve_button=Mock(),
        )
        page.results.table.get_children.return_value = ()

        RoomSearchPage.search(page)

        service.find_available_rooms.assert_called_once_with(
            check_in="2026-12-10",
            check_out="2026-12-12",
            guest_count=2,
        )
        page.results.show_rooms.assert_called_once_with(
            [],
            empty_message=(
                "Bu tarihler ve kişi sayısı için uygun oda yok. "
                "Kriterleri değiştirip yeniden arayın."
            ),
        )
    def test_search_filters_available_rooms_by_type_and_price(self):
        service = create_autospec(HotelService, instance=True, spec_set=True)
        matching_room = {
            "room_number": "102",
            "room_type": "double",
            "nightly_price": 1500,
        }
        service.find_available_rooms.return_value = [
            matching_room,
            {"room_number": "103", "room_type": "double", "nightly_price": 1800},
            {"room_number": "202", "room_type": "family", "nightly_price": 1400},
        ]

        page = SimpleNamespace(
            service=service,
            check_in_entry=Mock(**{"get.return_value": "2027-12-10"}),
            check_out_entry=Mock(**{"get.return_value": "2027-12-12"}),
            guest_count_entry=Mock(**{"get.return_value": "2"}),
            room_type_var=Mock(**{"get.return_value": "Çift Kişilik"}),
            min_price_var=Mock(**{"get.return_value": "1000"}),
            max_price_var=Mock(**{"get.return_value": "1500,00"}),
            search_status=Mock(),
            results=Mock(),
            select_room_from_card=Mock(),
            reserve_button=Mock(),
        )
        page.results.table.get_children.return_value = ()

        RoomSearchPage.search(page)

        displayed_rooms = page.results.show_rooms.call_args.args[0]
        self.assertEqual(displayed_rooms, [matching_room])
        self.assertEqual(page.result_rooms, [matching_room])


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

    def test_selected_room_prefills_booking_and_opens_form(self):
        fields = (
            "room_number", "check_in", "check_out", "guest_count", "first_name"
        )
        booking = SimpleNamespace(entries={field: Mock() for field in fields})
        booking.prefill_stay = partial(BookingPage.prefill_stay, booking)
        panel = SimpleNamespace(booking_page=booking, show_page=Mock())

        table = Mock()
        table.selection.return_value = ("row-2",)
        table.index.return_value = 1
        search = SimpleNamespace(
            results=SimpleNamespace(table=table),
            result_rooms=[{"room_number": "101"}, {"room_number": "102"}],
            result_stay=("2026-12-10", "2026-12-12", 2),
            search_status=Mock(),
            on_room_selected=partial(CustomerPanel.open_booking_for_room, panel),
        )

        RoomSearchPage.reserve_selected_room(search)

        booking.entries["room_number"].insert.assert_called_once_with(0, "102")
        booking.entries["check_in"].insert.assert_called_once_with(0, "2026-12-10")
        booking.entries["check_out"].insert.assert_called_once_with(0, "2026-12-12")
        booking.entries["guest_count"].insert.assert_called_once_with(0, "2")
        booking.entries["first_name"].delete.assert_not_called()
        panel.show_page.assert_called_once_with("Rezervasyon Yap")

    def test_invalid_search_input_does_not_call_service(self):
        cases = (
            ("2026-02-30", "2026-03-02", "2", "Tarihleri YYYY-MM-DD"),
            ("2026-12-12", "2026-12-10", "2", "Çıkış tarihi"),
            ("2026-12-10", "2026-12-10", "2", "Çıkış tarihi"),
            ("2026-12-10", "2026-12-12", "iki", "Kişi sayısını"),
            ("2026-12-10", "2026-12-12", "0", "Kişi sayısını"),
        )

        for check_in, check_out, guests, expected_message in cases:
            with self.subTest(check_in=check_in, check_out=check_out, guests=guests):
                service = create_autospec(
                    HotelService, instance=True, spec_set=True
                )
                page = SimpleNamespace(
                    service=service,
                    check_in_entry=Mock(**{"get.return_value": check_in}),
                    check_out_entry=Mock(**{"get.return_value": check_out}),
                    guest_count_entry=Mock(**{"get.return_value": guests}),
                    search_status=Mock(),
                    results=Mock(),
                    reserve_button=Mock(),
                )

                RoomSearchPage.search(page)

                service.find_available_rooms.assert_not_called()
                message = page.search_status.configure.call_args.kwargs["text"]
                self.assertIn(expected_message, message)

    def test_reopening_search_does_not_restore_invalidated_results(self):
        search = SimpleNamespace(
            results=Mock(),
            reserve_button=Mock(),
            search_status=Mock(),
            result_rooms=[{"room_number": "101"}],
            result_stay=("2027-01-10", "2027-01-12", 2),
            check_in_entry=Mock(),
            check_out_entry=Mock(),
            guest_count_entry=Mock(),
            grid_remove=Mock(),
            grid=Mock(),
        )
        search.results.winfo_manager.return_value = "grid"
        search.results.table.get_children.return_value = ("room-row",)

        panel = SimpleNamespace(
            heading=Mock(),
            topbar=Mock(),
            descriptions={"Uygun Oda Ara": "Arama"},
            rooms_page=Mock(),
            room_search_page=search,
            booking_page=Mock(),
            reservation_lookup_page=Mock(),
        )

        RoomSearchPage.invalidate_results(search)
        CustomerPanel.show_page(panel, "Uygun Oda Ara")

        search.grid.assert_called_once()
        search.results.table.delete.assert_called_once_with("room-row")
        search.results.grid_remove.assert_called_once()
        search.reserve_button.grid_remove.assert_called_once()
        search.results.grid.assert_not_called()
        search.reserve_button.grid.assert_not_called()
        self.assertEqual(search.result_rooms, [])
        self.assertIsNone(search.result_stay)

        for entry in (
            search.check_in_entry, search.check_out_entry, search.guest_count_entry
        ):
            entry.delete.assert_not_called()


class BookingTests(unittest.TestCase):
    def test_clearing_quote_removes_price_and_preserves_reservation_number(self):
        page = SimpleNamespace(
            quote_details=Mock(),
            quote_breakdown=Mock(),
            quote_total=Mock(),
            status=Mock(),
            reservation_number=Mock(),
        )

        BookingPage.show_summary(
            page,
            "Oda numarası: 103\n"
            "Gece sayısı: 2\n"
            "Gecelik fiyat: 1.500,00 TL\n"
            "Toplam: 3.000,00 TL",
        )
        page.quote_total.configure.assert_called_once_with(text="Toplam: 3.000,00 TL")

        BookingPage.clear_quote_summary(page)

        page.quote_details.configure.assert_called_with(
            text="Güncel teklifi görmek için Fiyatı Gör düğmesini kullanın.",
            style="CardMuted.TLabel",
        )
        page.quote_breakdown.configure.assert_called_with(text="")
        page.quote_total.configure.assert_called_with(text="")
        page.reservation_number.set.assert_not_called()

    def test_only_confirmed_quote_creates_reservation(self):
        form_values = {
            "first_name": "Deniz",
            "last_name": "Örnek",
            "phone": "05550000000",
            "room_number": "101",
            "check_in": "2026-12-10",
            "check_out": "2026-12-12",
            "guest_count": "2",
        }
        reservation_details = {**form_values, "guest_count": 2}
        quote_details = {
            key: reservation_details[key]
            for key in ("room_number", "check_in", "check_out", "guest_count")
        }

        for confirmed in (False, True):
            with self.subTest(confirmed=confirmed):
                service = create_autospec(
                    HotelService, instance=True, spec_set=True
                )
                service.quote_reservation.return_value = {
                    **quote_details,
                    "room_type": "double",
                    "nights": 2,
                    "nightly_price": 1500.0,
                    "total_price": 3000.0,
                }
                service.create_reservation.return_value = {
                    "reservation_id": "ST-AB12CD34"
                }
                page = SimpleNamespace(
                    service=service,
                    on_availability_changed=Mock(),
                    entries={
                        key: Mock(**{"get.return_value": value})
                        for key, value in form_values.items()
                    },
                    status=Mock(),
                    show_reservation_result=Mock(),
                    show_summary=Mock(),
                    result=Mock(),
                )

                with patch(
                    "ui.customer.booking.messagebox.askyesno",
                    return_value=confirmed,
                ) as confirm:
                    BookingPage.show_quote(page)

                service.quote_reservation.assert_called_once_with(**quote_details)
                confirm.assert_called_once()
                page.show_summary.assert_called_once()

                if confirmed:
                    page.on_availability_changed.assert_called_once_with()
                    service.create_reservation.assert_called_once_with(
                        **reservation_details
                    )
                    page.status.configure.assert_called_with(
                        text="Rezervasyon numaranız: ST-AB12CD34"
                    )
                    page.show_reservation_result.assert_called_once()
                    result_id, summary = page.show_reservation_result.call_args.args
                    self.assertEqual(result_id, "ST-AB12CD34")
                    self.assertIn("Toplam: 3.000,00 TL", summary)
                else:
                    page.on_availability_changed.assert_not_called()
                    service.create_reservation.assert_not_called()
                    page.entries["room_number"].delete.assert_not_called()
                    page.show_reservation_result.assert_not_called()


class ReservationLookupTests(unittest.TestCase):
    def test_lookup_and_cancel_only_after_confirmation(self):
        reservation = {
            "reservation_id": "ST-AB12CD34",
            "first_name": "Deniz",
            "last_name": "Örnek",
            "phone": "05550000000",
            "room_number": "101",
            "room_type": "double",
            "check_in": "2026-12-10",
            "check_out": "2026-12-12",
            "guest_count": 2,
            "nights": 2,
            "nightly_price": 1500.0,
            "total_price": 3000.0,
            "status": "active",
        }

        for confirmed in (False, True):
            with self.subTest(confirmed=confirmed):
                service = create_autospec(
                    HotelService, instance=True, spec_set=True
                )
                service.get_reservation.return_value = reservation
                service.cancel_reservation.return_value = {
                    **reservation, "status": "cancelled"
                }
                page = SimpleNamespace(
                    service=service,
                    on_availability_changed=Mock(),
                    reservation_number_entry=Mock(
                        **{"get.return_value": " ST-AB12CD34 "}
                    ),
                    status=Mock(),
                    details=Mock(),
                    cancel_button=Mock(),
                    copy_button=Mock(),
                )
                page.show_reservation = partial(
                    ReservationLookupPage.show_reservation, page
                )

                ReservationLookupPage.lookup_reservation(page)

                service.get_reservation.assert_called_once_with(
                    reservation_id="ST-AB12CD34"
                )
                self.assertIn(
                    "Durum: Aktif", page.details.configure.call_args.kwargs["text"]
                )
                page.cancel_button.grid.assert_called_once()

                with patch(
                    "ui.customer.reservations.messagebox.askyesno",
                    return_value=confirmed,
                ):
                    ReservationLookupPage.cancel_reservation(page)

                if confirmed:
                    page.on_availability_changed.assert_called_once_with()
                    service.cancel_reservation.assert_called_once_with(
                        reservation_id="ST-AB12CD34"
                    )
                    details = page.details.configure.call_args.kwargs["text"]
                    self.assertIn("ST-AB12CD34", details)
                    self.assertIn("Durum: İptal Edildi", details)
                    self.assertIsNone(page.active_reservation_id)
                    self.assertEqual(page.cancel_button.grid_remove.call_count, 2)
                else:
                    page.on_availability_changed.assert_not_called()
                    service.cancel_reservation.assert_not_called()
                    self.assertEqual(page.active_reservation_id, "ST-AB12CD34")