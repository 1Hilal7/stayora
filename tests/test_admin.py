import unittest
import tkinter as tk

from decimal import Decimal
from tkinter import ttk
from unittest.mock import Mock, patch

from core.hotel_service import HotelService
from core.repository import JsonRepository
from ui.components import ScrollableFrame
from ui.theme import apply_theme
from ui.admin.login import AdminLoginPage
from ui.admin.panel import AdminPanel
from ui.admin.rooms import RoomsPage
from ui.admin.reservations import ReservationsPage
from ui.admin.customers import CustomersPage
from ui.admin.dashboard import DashboardPage
from ui.admin.reports import DailyStatusPage, ReportsPage
from ui.admin.utils import format_money


class AdminBootstrapTests(unittest.TestCase):

    def test_admin_pages_are_frames(self):
        self.assertTrue(issubclass(AdminLoginPage, ttk.Frame))
        self.assertTrue(issubclass(AdminPanel, ttk.Frame))

    def test_money_format(self):
        self.assertEqual(format_money(1500), "1.500,00 TL")
        self.assertEqual(format_money(0), "0,00 TL")
        self.assertEqual(
            format_money(Decimal("12500.50")),
            "12.500,50 TL"
        )


class AdminTouchpadTests(unittest.TestCase):
    def setUp(self):
        from pathlib import Path
        from shutil import copyfile
        from tempfile import TemporaryDirectory

        try:
            self.root = tk.Tk()
        except tk.TclError as error:
            self.skipTest(str(error))
        self.addCleanup(self.root.destroy)
        if self.root.tk.call("tk", "windowingsystem") != "aqua" or tk.TkVersion < 9:
            self.skipTest("Aqua Tk 9 gerekli")
        apply_theme(self.root)
        self.root.geometry("960x640")
        path = Path(self.enterContext(TemporaryDirectory())) / "hotel.json"
        copyfile(Path(__file__).resolve().parents[1] / "data/hotel.json", path)
        service = HotelService(JsonRepository(path))
        service.login("admin", "Stayora123!")
        self.panel = AdminPanel(self.root, Mock(), service)
        self.panel.pack(fill="both", expand=True)
        self.root.update()

    def send_scroll(self, target, dy, source=None):
        source = source or target
        x, y = target.winfo_rootx() + 6, target.winfo_rooty() + 6
        self.assertIs(self.root.winfo_containing(x, y), target)
        source.event_generate("<TouchpadScroll>", delta=dy & 0xffff, serial=5,
                              x=x - source.winfo_rootx(), y=y - source.winfo_rooty())
        self.root.update()

    def test_dashboard_follows_pointer_and_scrolls_once(self):
        page = self.panel.page
        page.date_entry.focus_force()
        self.root.update()
        canvas = page.scroller.canvas
        page.refresh()
        self.root.update()
        tile = page.room_map.winfo_children()[0].winfo_children()[0]
        for target in (page.values["total_rooms"], page.weekly_chart, page.donut_chart, tile):
            with self.subTest(widget=target):
                y = target.winfo_rooty() - page.body.winfo_rooty()
                canvas.yview_moveto(max(0, y - 60) / page.body.winfo_height())
                self.root.update()
                before = canvas.canvasy(0)
                self.send_scroll(target, -12, page.date_entry)
                self.assertEqual(canvas.canvasy(0), before)
                self.send_scroll(target, -12)
                self.assertEqual(canvas.canvasy(0), before + 24)
                self.assertIs(self.root.focus_get(), page.date_entry)

    def test_nested_area_scrolls_without_moving_dashboard(self):
        page = self.panel.page
        outer = page.scroller.canvas
        inner = ScrollableFrame(page.body)
        inner.grid(row=10, column=0, sticky="ew")
        inner.canvas.configure(height=100)
        for i in range(30):
            ttk.Label(inner.content, text=str(i)).pack(fill="x")
        self.root.update()
        outer.yview_moveto(1)
        self.root.update()
        before = outer.yview()
        self.send_scroll(inner.content.winfo_children()[1], -24)
        self.assertGreater(inner.canvas.yview()[0], 0)
        self.assertEqual(outer.yview(), before)

    def test_routes_scroll_tables_and_release_panel_binding(self):
        binding = self.root.bind("<TouchpadScroll>")
        for name in self.panel.pages:
            self.panel.show_page(name)
            self.root.update()
            self.assertEqual(self.root.bind("<TouchpadScroll>"), binding)
            page = self.panel.page
            if hasattr(page, "table"):
                table = page.table
                self.send_scroll(table, -32)
                self.assertAlmostEqual(table.yview()[0], 1 / len(table.get_children()))
            if hasattr(page, "controls"):
                self.send_scroll(page.total_card.title_label, -24)
                self.assertGreater(page.controls.canvas.yview()[0], 0)
            if name == "Gelir ve İstatistikler":
                self.send_scroll(page.cards["total_reservations"].title_label, -24)
                self.assertGreater(page.scroller.canvas.yview()[0], 0)
        self.panel.destroy()
        self.root.update()
        self.assertFalse(self.root.bind("<TouchpadScroll>"))


class AdminTests(unittest.TestCase):

    def setUp(self):
        # Test penceresi
        try:
            self.root = tk.Tk()
        except tk.TclError:
            self.skipTest("Grafik ortamı bulunamadı.")

        self.root.withdraw()
        self.addCleanup(self.root.destroy)

        # Gerçek veriler yerine test servisi
        self.app = Mock()
        self.service = Mock()

        self.service.is_admin.return_value = True
        self.service.list_rooms.return_value = []
        self.service.list_reservations.return_value = []
        self.service.list_customers.return_value = []

        self.service.get_dashboard.return_value = {
            "total_rooms": 10,
            "occupied_rooms": 2,
            "available_rooms": 8,
            "active_reservations": 2,
            "total_customers": 2,
            "total_revenue": 1500,
            "occupancy_rate": 20
        }

        self.service.get_daily_status.return_value = {
            "occupied_rooms": [],
            "available_rooms": [],
            "guests": [],
            "occupancy_rate": 0
        }

        self.service.get_statistics.return_value = {
            "total_reservations": 3,
            "active_reservations": 2,
            "cancelled_reservations": 1,
            "total_revenue": 1500
        }

    # Entry alanına değer yazma
    def set_entry(self, entry, value):
        entry.delete(0, "end")
        entry.insert(0, str(value))

    # Yönetici giriş formu
    def login_page(self, username, password):
        page = AdminLoginPage(
            self.root, self.app, self.service
        )

        self.set_entry(page.username, username)
        self.set_entry(page.password, password)

        return page

    def test_successful_login(self):
        self.service.login.return_value = True

        page = self.login_page("admin", "test-password")
        page._login()

        self.service.login.assert_called_once_with(
            username="admin",
            password="test-password"
        )

        self.app.show_admin.assert_called_once()

    @patch("ui.admin.login.messagebox.showerror")
    def test_wrong_username(self, error):
        self.service.login.return_value = False

        page = self.login_page("wrong", "test-password")
        page._login()

        error.assert_called_once()
        self.app.show_admin.assert_not_called()

    @patch("ui.admin.login.messagebox.showerror")
    def test_wrong_password(self, error):
        self.service.login.return_value = False

        page = self.login_page("admin", "wrong")
        page._login()

        error.assert_called_once()
        self.assertEqual(page.password.get(), "")
        self.app.show_admin.assert_not_called()

    def test_unauthorized_access(self):
        self.service.is_admin.return_value = False

        AdminPanel(self.root, self.app, self.service)
        self.root.update_idletasks()

        self.app.show_admin_login.assert_called_once()

    def test_logout(self):
        panel = AdminPanel(
            self.root, self.app, self.service
        )

        for widget in panel.sidebar.winfo_children():
            if isinstance(widget, ttk.Button):
                if widget.cget("text") == "Oturumu Kapat":
                    widget.invoke()
                    break

        self.app.logout.assert_called_once()

    def test_access_after_logout(self):
        panel = AdminPanel(
            self.root, self.app, self.service
        )

        self.service.is_admin.return_value = False
        panel.show_page("Oda Yönetimi")

        self.app.show_admin_login.assert_called_once()

    # Oda formu
    def room_page(self, price="1500,50"):
        page = RoomsPage(self.root, self.service)

        self.set_entry(page.room_number, "101")
        page.room_type.set("Tek Kişilik")
        self.set_entry(page.capacity, "1")
        self.set_entry(page.price, price)

        return page

    @patch("ui.admin.rooms.messagebox.showinfo")
    def test_add_room(self, info):
        page = self.room_page()
        page.add_room()

        self.service.add_room.assert_called_once_with(
            room_number="101",
            room_type="single",
            capacity=1,
            nightly_price=Decimal("1500.50")
        )

    @patch("ui.admin.rooms.messagebox.showinfo")
    def test_update_room(self, info):
        page = self.room_page("2000,00")
        page.selected_room = "101"
        page.update_room()

        self.service.update_room.assert_called_once_with(
            room_number="101",
            room_type="single",
            capacity=1,
            nightly_price=Decimal("2000.00")
        )

    @patch("ui.admin.rooms.messagebox.showinfo")
    @patch("ui.admin.rooms.messagebox.askyesno",
           return_value=True)
    def test_delete_room(self, confirm, info):
        page = self.room_page()
        page.selected_room = "101"
        page.delete_room()

        self.service.delete_room.assert_called_once_with(
            room_number="101"
        )

    @patch("ui.admin.rooms.messagebox.showerror")
    def test_invalid_price(self, error):
        page = self.room_page("abc")
        page.add_room()

        error.assert_called_once()
        self.service.add_room.assert_not_called()

    @patch("ui.admin.rooms.messagebox.showinfo")
    def test_price_precision(self, info):
        page = self.room_page("1000000000000000,01")
        page.add_room()

        price = self.service.add_room.call_args.kwargs[
            "nightly_price"
        ]

        self.assertIsInstance(price, Decimal)
        self.assertEqual(
            price, Decimal("1000000000000000.01")
        )

    @patch("ui.admin.rooms.messagebox.showerror")
    def test_unrepresentable_price_error(self, error):
        self.service.add_room.side_effect = ValueError(
            "Fiyat güvenli şekilde saklanamıyor."
        )

        page = self.room_page("1000000000000000,01")
        page.add_room()

        error.assert_called_once()
        self.assertIn(
            "Fiyat güvenli",
            error.call_args.args[1]
        )

    @patch("ui.admin.rooms.messagebox.showerror")
    def test_room_service_error(self, error):
        self.service.add_room.side_effect = ValueError(
            "Oda zaten mevcut."
        )

        page = self.room_page()
        page.add_room()

        error.assert_called_once()
        self.assertIn(
            "Oda zaten mevcut",
            error.call_args.args[1]
        )

    # Örnek rezervasyon
    def reservation_record(self):
        return {
            "reservation_id": "R001",
            "first_name": "Deniz",
            "last_name": "Yılmaz",
            "phone": "05550000001",
            "room_number": "101",
            "check_in": "2026-12-10",
            "check_out": "2026-12-12",
            "guest_count": 1,
            "total_price": 3000,
            "status": "active"
        }

    def reservation_page(self):
        self.service.list_reservations.return_value = [
            self.reservation_record()
        ]

        page = ReservationsPage(
            self.root, self.service
        )

        page.table.selection_set("R001")
        page.select()

        return page

    def test_reservation_search(self):
        page = self.reservation_page()

        self.set_entry(page.search_entry, "Deniz")
        page.refresh()

        self.service.list_reservations.assert_called_with(
            query="Deniz"
        )

        self.assertEqual(
            len(page.table.get_children()), 1
        )

    @patch("ui.admin.reservations.messagebox.showinfo")
    def test_update_reservation(self, info):
        page = self.reservation_page()

        self.set_entry(
            page.entries["first_name"], "Ece"
        )

        page.update_reservation()

        self.service.update_reservation.assert_called_once()

        data = self.service.update_reservation.call_args.kwargs

        self.assertEqual(data["reservation_id"], "R001")
        self.assertEqual(data["first_name"], "Ece")
        self.assertEqual(data["guest_count"], 1)

    @patch("ui.admin.reservations.messagebox.askyesno",
           return_value=True)
    def test_cancel_reservation(self, confirm):
        page = self.reservation_page()
        page.cancel()

        self.service.cancel_reservation.assert_called_once_with(
            reservation_id="R001"
        )

    def test_customer_search(self):
        self.service.list_customers.return_value = [
            self.reservation_record()
        ]

        page = CustomersPage(self.root, self.service)

        self.set_entry(page.search_entry, "Deniz")
        page.refresh()

        self.service.list_customers.assert_called_with(
            query="Deniz"
        )

        self.assertEqual(
            len(page.table.get_children()), 1
        )

        self.assertEqual(
            page.result_label.cget("text"), "1"
        )

    def test_dashboard_refresh(self):
        page = DashboardPage(self.root, self.service)
        page.refresh()

        self.assertEqual(
            page.values["total_rooms"].cget("text"),
            "10"
        )

        self.assertEqual(
            page.values["total_revenue"].cget("text"),
            "1.500,00 TL"
        )

        self.assertEqual(
            page.occupancy_label.cget("text"), "%20,0"
        )

    def test_daily_status_refresh(self):
        page = DailyStatusPage(self.root, self.service)
        page.refresh()

        self.assertIn(
            "Doluluk: %0,0",
            page.summary.cget("text")
        )

    def test_reports_refresh(self):
        page = ReportsPage(self.root, self.service)
        page.refresh()

        self.assertEqual(
            page.labels["total_revenue"].cget("text"),
            "1.500,00 TL"
        )

    @patch("ui.admin.dashboard.messagebox.showerror")
    def test_dashboard_error(self, error):
        page = DashboardPage(self.root, self.service)

        self.service.get_dashboard.side_effect = ValueError(
            "Geçersiz tarih."
        )

        page.refresh()

        error.assert_called_once()
        self.assertEqual(
            page.values["total_rooms"].cget("text"), "—"
        )

    @patch("ui.admin.reports.messagebox.showerror")
    def test_reports_error(self, error):
        page = ReportsPage(self.root, self.service)

        self.service.get_statistics.side_effect = ValueError(
            "Bilgiler alınamadı."
        )

        page.refresh()

        error.assert_called_once()



class PremiumDashboardTests(unittest.TestCase):
    setUp = AdminTests.setUp
    set_entry = AdminTests.set_entry
    reservation_record = AdminTests.reservation_record


    def test_premium_weekly_dates(self):
        page = DashboardPage(self.root, self.service)
        self.set_entry(page.date_entry, "2026-12-07")

        self.service.get_daily_status.reset_mock()
        page.refresh()

        dates = [
            call.kwargs["date"]
            for call in self.service.get_daily_status.call_args_list
        ]

        self.assertEqual(len(dates), 7)
        self.assertEqual(sorted(dates), [
            "2026-12-04",
            "2026-12-05",
            "2026-12-06",
            "2026-12-07",
            "2026-12-08",
            "2026-12-09",
            "2026-12-10"
        ])

    def test_premium_zero_rooms(self):
        self.service.get_dashboard.return_value = {
            "total_rooms": 0,
            "occupied_rooms": 0,
            "available_rooms": 0,
            "active_reservations": 0,
            "total_customers": 0,
            "total_revenue": 0,
            "occupancy_rate": 0
        }

        page = DashboardPage(self.root, self.service)

        self.assertEqual(
            page.values["total_rooms"].cget("text"), "0"
        )
        self.assertEqual(
            page.occupancy_label.cget("text"), "%0,0"
        )
        self.assertEqual(
            page.donut_note.cget("text"), "Oda kaydı yok."
        )

    def test_premium_many_rooms(self):
        rooms = [
            {
                "room_number": f"{i:03d}",
                "room_type": "single",
                "capacity": 1,
                "nightly_price": 1500
            }
            for i in range(1, 66)
        ]

        self.service.get_daily_status.return_value = {
            "occupied_rooms": [],
            "available_rooms": rooms,
            "guests": [],
            "occupancy_rate": 0
        }

        page = DashboardPage(self.root, self.service)
        tiles = page.room_map.winfo_children()

        self.assertEqual(len(tiles), 65)

        numbers = [
            tile.winfo_children()[0].cget("text")
            for tile in tiles
        ]

        self.assertIn("007", numbers)

    def test_dashboard_distinguishes_people_from_stays(self):
        self.service.get_daily_status.return_value["guests"] = [
            dict(self.reservation_record(), guest_count=3),
            dict(self.reservation_record(), guest_count=2),
        ]
        page = DashboardPage(self.root, self.service)
        text = page.movement_label.cget("text")
        self.assertIn("Konaklayan kişi: 5", text)
        self.assertIn("Konaklayan rezervasyon: 2", text)

    def test_premium_daily_movements(self):
        records = [
            dict(self.reservation_record(),
                 reservation_id="R001",
                 check_in="2026-12-07",
                 check_out="2026-12-09"),
            dict(self.reservation_record(),
                 reservation_id="R002",
                 check_in="2026-12-05",
                 check_out="2026-12-07"),
            dict(self.reservation_record(),
                 reservation_id="R003",
                 check_in="2026-12-07",
                 check_out="2026-12-09",
                 status="cancelled")
        ]

        self.service.list_reservations.return_value = records

        page = DashboardPage(self.root, self.service)
        self.set_entry(page.date_entry, "2026-12-07")
        page.refresh()

        result = page.movement_label.cget("text")

        self.assertIn("Giriş: 1", result)
        self.assertIn("Çıkış: 1", result)

    def test_premium_upcoming_order(self):
        records = [
            dict(self.reservation_record(),
                 reservation_id="R003",
                 check_in="2026-12-10"),
            dict(self.reservation_record(),
                 reservation_id="R002",
                 check_in="2026-12-08"),
            dict(self.reservation_record(),
                 reservation_id="R001",
                 check_in="2026-12-08")
        ]

        self.service.list_reservations.return_value = records

        page = DashboardPage(self.root, self.service)
        self.set_entry(page.date_entry, "2026-12-07")
        page.refresh()

        labels = [
            widget.cget("text")
            for widget in page.upcoming_frame.winfo_children()
        ]

        ids = [
            label.split(" | ")[-1]
            for label in labels
            if " | " in label
        ]

        self.assertEqual(ids, ["R001", "R002", "R003"])

    @patch("ui.admin.dashboard.messagebox.showerror")
    def test_premium_invalid_date(self, error):
        page = DashboardPage(self.root, self.service)

        self.set_entry(page.date_entry, "gecersiz")
        page.refresh()

        error.assert_called_once()

        self.assertEqual(
            page.values["total_rooms"].cget("text"), "—"
        )

        self.assertEqual(
            page.movement_label.cget("text"),
            "Veri alınamadı."
        )


class PremiumRoomsTests(unittest.TestCase):

    setUp = AdminTests.setUp
    set_entry = AdminTests.set_entry
    room_page = AdminTests.room_page

    def prepare_rooms(self):
        self.service.list_rooms.return_value = [
            {
                "room_number": "007",
                "room_type": "single",
                "capacity": 1,
                "nightly_price": 399.90
            },
            {
                "room_number": "104",
                "room_type": "family",
                "capacity": 4,
                "nightly_price": 2450
            }
        ]

        return RoomsPage(self.root, self.service)

    def test_premium_room_metrics(self):
        page = self.prepare_rooms()

        self.assertEqual(
            str(page.total_card.value_label.cget("text")), "2"
        )
        self.assertEqual(
            str(page.capacity_card.value_label.cget("text")), "5"
        )

    def test_premium_room_number_filter(self):
        page = self.prepare_rooms()

        self.set_entry(page.search_entry, "007")
        page.apply_filters()

        self.assertEqual(
            page.table.get_children(), ("room:007",)
        )

    def test_premium_room_type_filter(self):
        page = self.prepare_rooms()

        page.type_filter.set("Aile")
        page.apply_filters()

        self.assertEqual(
            page.table.get_children(), ("room:104",)
        )

        page.show_all()

        self.assertEqual(
            len(page.table.get_children()), 2
        )

    def test_premium_room_selection(self):
        page = self.prepare_rooms()

        page.table.selection_set("room:007")
        page.select_room()

        self.assertEqual(page.room_number.get(), "007")
        self.assertEqual(
            str(page.room_number.cget("state")), "readonly"
        )
        self.assertTrue(
            page.add_button.instate(["disabled"])
        )

        page.clear_form()

        self.assertIsNone(page.selected_room)
        self.assertEqual(page.room_number.get(), "")
        self.assertTrue(
            page.add_button.instate(["!disabled"])
        )

    def test_premium_selection_removed_by_filter(self):
        page = self.prepare_rooms()

        page.table.selection_set("room:007")
        page.select_room()

        page.type_filter.set("Aile")
        page.apply_filters()

        self.assertIsNone(page.selected_room)
        self.assertTrue(
            page.update_button.instate(["disabled"])
        )
        self.assertTrue(
            page.delete_button.instate(["disabled"])
        )

    @patch("ui.admin.rooms.messagebox.askyesno",
           return_value=False)
    def test_premium_delete_rejected(self, confirm):
        page = self.prepare_rooms()

        page.table.selection_set("room:007")
        page.select_room()
        page.delete_room()

        self.service.delete_room.assert_not_called()
        self.assertEqual(
            confirm.call_args.kwargs["default"], "no"
        )

    @patch("ui.admin.rooms.messagebox.showinfo")
    def test_premium_decimal_price(self, info):
        page = self.room_page("399,90")
        page.add_room()

        price = self.service.add_room.call_args.kwargs[
            "nightly_price"
        ]

        self.assertIsInstance(price, Decimal)
        self.assertEqual(price, Decimal("399.90"))
        self.assertEqual(
            format_money(price), "399,90 TL"
        )


class PremiumReservationsTests(unittest.TestCase):

    setUp = AdminTests.setUp
    set_entry = AdminTests.set_entry
    reservation_record = AdminTests.reservation_record

    def prepare_reservations(self):
        active = dict(
            self.reservation_record(),
            room_type="single",
            nights=2,
            nightly_price=1500
        )

        cancelled = dict(
            active,
            reservation_id="R002",
            status="cancelled"
        )

        self.service.list_reservations.return_value = [
            active, cancelled
        ]

        self.service.get_statistics.return_value = {
            "total_reservations": 2,
            "active_reservations": 1,
            "cancelled_reservations": 1,
            "total_revenue": 3000
        }

        return ReservationsPage(self.root, self.service)

    def test_premium_reservation_metrics(self):
        page = self.prepare_reservations()

        self.assertEqual(
            str(page.total_card.value_label.cget("text")), "2"
        )
        self.assertEqual(
            str(page.active_card.value_label.cget("text")), "1"
        )
        self.assertEqual(
            str(page.cancelled_card.value_label.cget("text")), "1"
        )

    def test_premium_active_filter(self):
        page = self.prepare_reservations()

        page.status_filter.set("Aktif")
        page.refresh()

        self.assertEqual(
            page.table.get_children(), ("R001",)
        )

    def test_premium_cancelled_filter(self):
        page = self.prepare_reservations()

        page.status_filter.set("İptal Edildi")
        page.refresh()

        self.assertEqual(
            page.table.get_children(), ("R002",)
        )

        page.show_all()

        self.assertEqual(
            len(page.table.get_children()), 2
        )

    def test_premium_reservation_details(self):
        page = self.prepare_reservations()

        page.table.selection_set("R001")
        page.select()

        details = page.detail_label.cget("text")

        self.assertIn("R001", details)
        self.assertIn("Deniz", details)
        self.assertIn("2 gece", details)
        self.assertIn("3.000,00 TL", details)

    def test_premium_cancelled_readonly(self):
        page = self.prepare_reservations()

        page.table.selection_set("R002")
        page.select()

        self.assertTrue(
            page.update_button.instate(["disabled"])
        )
        self.assertTrue(
            page.cancel_button.instate(["disabled"])
        )

        for entry in page.entries.values():
            self.assertEqual(
                str(entry.cget("state")), "readonly"
            )

    def test_premium_clear_reservation(self):
        page = self.prepare_reservations()

        page.table.selection_set("R001")
        page.select()
        page.clear()

        self.assertIsNone(page.selected_id)
        self.assertEqual(page.table.selection(), ())

        self.assertTrue(
            page.update_button.instate(["disabled"])
        )

        for entry in page.entries.values():
            self.assertEqual(entry.get(), "")

    @patch("ui.admin.reservations.messagebox.askyesno",
           return_value=False)
    def test_premium_cancel_confirmation(self, confirm):
        page = self.prepare_reservations()

        page.table.selection_set("R001")
        page.select()
        page.cancel()

        self.service.cancel_reservation.assert_not_called()

        self.assertEqual(
            confirm.call_args.kwargs["default"], "no"
        )

    @patch("ui.admin.reservations.messagebox.showerror")
    def test_premium_update_error_preserves_form(self, error):
        page = self.prepare_reservations()

        page.table.selection_set("R001")
        page.select()

        self.set_entry(
            page.entries["first_name"], "Ece"
        )

        self.service.update_reservation.side_effect = ValueError(
            "Oda seçilen tarihlerde uygun değil."
        )

        page.update_reservation()

        error.assert_called_once()

        self.assertEqual(
            page.entries["first_name"].get(), "Ece"
        )
        self.assertEqual(page.selected_id, "R001")


class PremiumCustomersTests(unittest.TestCase):

    setUp = AdminTests.setUp
    set_entry = AdminTests.set_entry
    reservation_record = AdminTests.reservation_record

    def prepare_customers(self):
        active = self.reservation_record()

        records = [
            active,
            dict(active,
                 reservation_id="R002",
                 check_in="2026-12-15",
                 check_out="2026-12-18"),
            dict(active,
                 reservation_id="R003",
                 phone="05550000002",
                 status="cancelled")
        ]

        self.service.list_customers.return_value = records

        page = CustomersPage(self.root, self.service)
        self.set_entry(page.date_entry, "2026-12-10")
        page.refresh()

        return page

    def test_premium_unique_customers(self):
        page = self.prepare_customers()

        self.assertEqual(
            str(page.total_label.cget("text")), "2"
        )
        self.assertEqual(
            str(page.result_label.cget("text")), "3"
        )

    def test_premium_customer_date_boundaries(self):
        from ui.admin.customers import customer_status

        record = self.reservation_record()

        for day, expected in [
            ("2026-12-09", "upcoming"),
            ("2026-12-10", "staying"),
            ("2026-12-11", "staying"),
            ("2026-12-12", "completed")
        ]:
            with self.subTest(day=day):
                self.assertEqual(
                    customer_status(record, day),
                    expected
                )

    def test_premium_cancelled_customer(self):
        from ui.admin.customers import customer_status

        record = dict(
            self.reservation_record(),
            status="cancelled"
        )

        self.assertEqual(
            customer_status(record, "2026-12-10"),
            "cancelled"
        )

    def test_premium_customer_filters(self):
        page = self.prepare_customers()

        for name, expected in [
            ("Konaklıyor", ("R001",)),
            ("Gelecek", ("R002",)),
            ("İptal Edildi", ("R003",))
        ]:
            page.status_filter.set(name)
            page.refresh()

            self.assertEqual(
                page.table.get_children(), expected
            )

        page.show_all()

        self.assertEqual(
            len(page.table.get_children()), 3
        )

    def test_premium_customer_metrics(self):
        page = self.prepare_customers()

        self.assertEqual(
            str(page.staying_card.value_label.cget("text")),
            "1"
        )
        self.assertEqual(
            str(page.upcoming_card.value_label.cget("text")),
            "1"
        )

    def test_premium_customer_details(self):
        page = self.prepare_customers()

        page.table.selection_set("R001")
        page.select_customer()

        details = page.detail_label.cget("text")

        self.assertIn("Deniz", details)
        self.assertIn("R001", details)

        page.clear_selection()

        self.assertIsNone(page.selected_id)
        self.assertEqual(page.table.selection(), ())

    @patch("ui.admin.customers.messagebox.showerror")
    def test_premium_customer_invalid_date(self, error):
        page = self.prepare_customers()

        self.set_entry(page.date_entry, "gecersiz")
        page.refresh()

        error.assert_called_once()

        self.assertEqual(
            str(page.total_label.cget("text")), "—"
        )
        self.assertEqual(page.table.get_children(), ())


class PremiumReportsTests(unittest.TestCase):

    setUp = AdminTests.setUp
    set_entry = AdminTests.set_entry
    reservation_record = AdminTests.reservation_record

    def test_premium_daily_metrics(self):
        room = {
            "room_number": "101",
            "room_type": "double",
            "capacity": 2,
            "nightly_price": 1500
        }

        available = dict(
            room, room_number="102"
        )

        guest = dict(
            self.reservation_record(),
            guest_count=2
        )

        self.service.get_daily_status.return_value = {
            "occupied_rooms": [room],
            "available_rooms": [available],
            "guests": [guest],
            "occupancy_rate": 50
        }

        page = DailyStatusPage(
            self.root, self.service
        )

        for card, expected in [
            (page.occupied_card, "1"),
            (page.available_card, "1"),
            (page.rate_card, "%50,0"),
            (page.guests_card, "2")
        ]:
            self.assertEqual(
                str(card.value_label.cget("text")),
                expected
            )

        self.assertEqual(
            len(page.table.get_children()), 2
        )

    def test_premium_daily_date_refresh(self):
        page = DailyStatusPage(
            self.root, self.service
        )

        self.set_entry(
            page.date_entry, "2026-12-07"
        )
        page.refresh()

        self.service.get_daily_status.assert_called_with(
            date="2026-12-07"
        )

    def test_premium_daily_empty(self):
        page = DailyStatusPage(
            self.root, self.service
        )

        self.assertEqual(
            page.chart_note.cget("text"),
            "Oda kaydı yok."
        )
        self.assertEqual(
            page.table.get_children(), ()
        )

    @patch("ui.admin.reports.messagebox.showerror")
    def test_premium_daily_error(self, error):
        page = DailyStatusPage(
            self.root, self.service
        )

        self.set_entry(
            page.date_entry, "gecersiz"
        )

        page.refresh()

        error.assert_called_once()

        self.assertEqual(
            page.summary.cget("text"),
            "Bilgiler alınamadı."
        )

        self.assertEqual(
            str(page.rate_card.value_label.cget("text")),
            "—"
        )

    def test_premium_reports_metrics(self):
        page = ReportsPage(
            self.root, self.service
        )

        self.assertEqual(
            str(page.labels["total_reservations"].cget("text")),
            "3"
        )

        self.assertEqual(
            str(page.labels["active_reservations"].cget("text")),
            "2"
        )

        self.assertEqual(
            str(page.labels["cancelled_reservations"].cget("text")),
            "1"
        )

        self.assertEqual(
            page.labels["total_revenue"].cget("text"),
            "1.500,00 TL"
        )

    def test_premium_reports_refresh(self):
        page = ReportsPage(
            self.root, self.service
        )

        self.service.get_statistics.return_value = {
            "total_reservations": 4,
            "active_reservations": 3,
            "cancelled_reservations": 1,
            "total_revenue": 4500
        }

        page.refresh()

        self.assertEqual(
            page.labels["total_revenue"].cget("text"),
            "4.500,00 TL"
        )

        self.assertEqual(
            str(page.labels["total_reservations"].cget("text")),
            "4"
        )

    def test_premium_reports_empty(self):
        self.service.get_statistics.return_value = {
            "total_reservations": 0,
            "active_reservations": 0,
            "cancelled_reservations": 0,
            "total_revenue": 0
        }

        page = ReportsPage(
            self.root, self.service
        )

        self.assertEqual(
            page.chart_note.cget("text"),
            "Rezervasyon kaydı yok."
        )

        self.assertEqual(
            page.labels["total_revenue"].cget("text"),
            "0,00 TL"
        )

    @patch("ui.admin.reports.messagebox.showerror")
    def test_premium_reports_error(self, error):
        page = ReportsPage(
            self.root, self.service
        )

        self.service.get_statistics.side_effect = ValueError(
            "Servis hatasi"
        )

        page.refresh()

        error.assert_called_once()

        self.assertEqual(
            page.chart_note.cget("text"),
            "Veri alınamadı."
        )

        for label in page.labels.values():
            self.assertEqual(
                str(label.cget("text")), "—"
            )

from decimal import Decimal

class PremiumAdminAcceptanceTests(unittest.TestCase):

    def setUp(self):
        from pathlib import Path
        from tempfile import TemporaryDirectory
        from core.repository import JsonRepository
        from core.hotel_service import HotelService

        directory = self.enterContext(TemporaryDirectory())
        self.path = Path(directory) / "hotel.json"

        self.repository = JsonRepository(self.path)
        self.repository.save([], [])

        self.service = HotelService(self.repository)
        self.service.login("admin", "Stayora123!")

        self.service.add_room(
            room_number="007",
            room_type="double",
            capacity=2,
            nightly_price=Decimal("399.90")
        )

        self.service.add_room(
            room_number="102",
            room_type="family",
            capacity=4,
            nightly_price=Decimal("800.00")
        )

    def create_booking(self, room="007"):
        self.service.create_reservation(
            first_name="Deniz",
            last_name="Yilmaz",
            phone="05550000001",
            room_number=room,
            check_in="2026-12-10",
            check_out="2026-12-12",
            guest_count=2
        )

        return self.service.list_reservations()[0]

    def test_acceptance_room_crud(self):
        self.service.add_room(
            room_number="103",
            room_type="single",
            capacity=1,
            nightly_price=Decimal("500.00")
        )

        self.service.update_room(
            room_number="103",
            room_type="double",
            capacity=2,
            nightly_price=Decimal("750.00")
        )

        rooms = {
            room["room_number"]: room
            for room in self.service.list_rooms()
        }

        self.assertEqual(rooms["103"]["capacity"], 2)

        self.service.delete_room(room_number="103")

        self.assertEqual(len(self.service.list_rooms()), 2)

    def test_acceptance_duplicate_room(self):
        before = self.path.read_bytes()

        with self.assertRaises(ValueError):
            self.service.add_room(
                room_number="007",
                room_type="double",
                capacity=2,
                nightly_price=Decimal("500.00")
            )

        self.assertEqual(self.path.read_bytes(), before)

    def test_acceptance_decimal_price(self):
        from decimal import Decimal

        room = next(
            room for room in self.service.list_rooms()
            if room["room_number"] == "007"
        )

        self.assertEqual(
            Decimal(str(room["nightly_price"])),
            Decimal("399.90")
        )

        record = self.create_booking()

        self.assertEqual(
            Decimal(str(record["total_price"])),
            Decimal("799.80")
        )

    def test_acceptance_occupied_room_delete(self):
        self.create_booking()
        before = self.path.read_bytes()

        with self.assertRaises(ValueError):
            self.service.delete_room(room_number="007")

        self.assertEqual(self.path.read_bytes(), before)

    def test_acceptance_capacity_reduction(self):
        self.create_booking()
        before = self.path.read_bytes()

        with self.assertRaises(ValueError):
            self.service.update_room(
                room_number="007",
                room_type="single",
                capacity=1,
                nightly_price=Decimal("399.90")
            )

        self.assertEqual(self.path.read_bytes(), before)

    def test_acceptance_reservation_conflict(self):
        self.create_booking()
        before = self.path.read_bytes()

        with self.assertRaises(ValueError):
            self.create_booking()

        self.assertEqual(self.path.read_bytes(), before)

    def test_acceptance_reservation_update(self):
        from decimal import Decimal

        record = self.create_booking()

        self.service.update_reservation(
            reservation_id=record["reservation_id"],
            first_name="Ece",
            last_name="Yilmaz",
            phone="05550000001",
            room_number="102",
            check_in="2026-12-10",
            check_out="2026-12-13",
            guest_count=3
        )

        updated = self.service.list_reservations()[0]

        self.assertEqual(updated["first_name"], "Ece")
        self.assertEqual(updated["room_number"], "102")

        self.assertEqual(
            Decimal(str(updated["total_price"])),
            Decimal("2400.00")
        )

    def test_acceptance_cancel_and_revenue(self):
        from decimal import Decimal

        record = self.create_booking()

        before = self.service.get_statistics()

        self.assertEqual(
            Decimal(str(before["total_revenue"])),
            Decimal("799.80")
        )

        self.service.cancel_reservation(
            reservation_id=record["reservation_id"]
        )

        after = self.service.get_statistics()

        self.assertEqual(after["total_reservations"], 1)
        self.assertEqual(after["active_reservations"], 0)
        self.assertEqual(after["cancelled_reservations"], 1)
        self.assertEqual(after["total_revenue"], 0)

        records = self.service.list_reservations()

        self.assertEqual(len(records), 1)
        self.assertEqual(records[0]["status"], "cancelled")

    def test_acceptance_json_persistence(self):
        from core.repository import JsonRepository
        from core.hotel_service import HotelService

        self.create_booking()

        restarted = HotelService(JsonRepository(self.path))
        restarted.login("admin", "Stayora123!")

        self.assertEqual(len(restarted.list_rooms()), 2)
        self.assertEqual(len(restarted.list_reservations()), 1)

    def test_acceptance_admin_authorization(self):
        self.service.logout()
        before = self.path.read_bytes()

        with self.assertRaises(ValueError):
            self.service.delete_room(room_number="007")

        with self.assertRaises(ValueError):
            self.service.list_reservations()

        self.assertEqual(self.path.read_bytes(), before)
if __name__ == "__main__":
    unittest.main()