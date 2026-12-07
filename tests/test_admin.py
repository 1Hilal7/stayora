import unittest
import tkinter as tk

from decimal import Decimal
from tkinter import ttk
from unittest.mock import Mock, patch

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


if __name__ == "__main__":
    unittest.main()