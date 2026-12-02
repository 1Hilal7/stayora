import importlib
import json
import unittest
from pathlib import Path
from unittest.mock import Mock

from app import App, AdminLoginPage, AdminPanel, HomePage
from core.exceptions import HotelError
from core.hotel_service import HotelService
from core.models import Reservation, Room


class CoreBootstrapTests(unittest.TestCase):
    def test_package_modules_import(self):
        modules = (
            "main", "app", "core", "core.models", "core.repository",
            "core.hotel_service", "core.validators", "core.exceptions",
            "ui", "ui.theme", "ui.components", "ui.home",
            "ui.customer", "ui.customer.panel", "ui.customer.rooms",
            "ui.customer.booking", "ui.customer.reservations",
            "ui.admin", "ui.admin.login", "ui.admin.panel", "ui.admin.dashboard",
            "ui.admin.rooms", "ui.admin.reservations", "ui.admin.customers",
            "ui.admin.reports",
        )
        for name in modules:
            with self.subTest(module=name):
                importlib.import_module(name)

    def test_documentation_directories_and_seed(self):
        root = Path(__file__).resolve().parents[1]
        for directory in ("report", "flowcharts", "screenshots", "presentation"):
            self.assertTrue((root / "docs" / directory).is_dir())
        path = HotelService().repository.path
        self.assertEqual(path, root / "data" / "hotel.json")
        seed = json.loads(path.read_text(encoding="utf-8"))
        self.assertEqual(set(seed), {"rooms", "reservations"})
        self.assertIsInstance(seed["rooms"], list)
        self.assertIsInstance(seed["reservations"], list)

    def test_failed_login_and_logout_revoke_access(self):
        service = HotelService()
        self.assertFalse(service.is_admin())
        self.assertTrue(service.login(username="admin", password="Stayora123!"))
        self.assertTrue(service.is_admin())
        self.assertFalse(service.login(username="admin", password="wrong"))
        self.assertFalse(service.is_admin())
        service.login(username="admin", password="Stayora123!")
        self.assertIsNone(service.logout())
        self.assertFalse(service.is_admin())

    def test_admin_service_rejects_unauthenticated_requests(self):
        service = HotelService()
        with self.assertRaises(HotelError):
            service.get_statistics()

    def test_admin_route_and_return_home(self):
        app = App.__new__(App)
        app.service = HotelService()
        app._show = Mock()
        app.show_admin()
        app._show.assert_called_once_with(AdminLoginPage)
        app.service.login(username="admin", password="Stayora123!")
        app.show_admin()
        app._show.assert_called_with(AdminPanel)
        app.show_home()
        app._show.assert_called_with(HomePage)
        self.assertFalse(app.service.is_admin())

    def test_page_replacement_destroys_previous_frame(self):
        app = App.__new__(App)
        app.container = Mock()
        app.service = HotelService()
        previous_page = Mock()
        app.page = previous_page
        page_class = Mock()
        app._show(page_class)
        previous_page.destroy.assert_called_once_with()
        page_class.assert_called_once_with(app.container, app, app.service)
        self.assertIs(app.page, page_class.return_value)
        app.page.grid.assert_called_once_with(sticky="nsew")


class CoreModelTests(unittest.TestCase):
    def setUp(self):
        self.room_data = {
            "room_number": "007",
            "room_type": "double",
            "capacity": 2,
            "nightly_price": 1500.50,
        }
        self.reservation_data = {
            "reservation_id": "ST-AB12CD34",
            "first_name": "Demo",
            "last_name": "Müşteri",
            "phone": "05550000000",
            "room_number": "007",
            "room_type": "double",
            "check_in": "2026-12-10",
            "check_out": "2026-12-12",
            "guest_count": 2,
            "nights": 2,
            "nightly_price": 1500.50,
            "total_price": 3001.0,
            "status": "active",
        }

    def test_room_creation_and_dictionary_fields(self):
        room = Room("007", "double", 2, 1500.50)

        self.assertEqual(room.room_number, "007")
        self.assertIsInstance(room.capacity, int)
        self.assertIsInstance(room.nightly_price, float)
        self.assertEqual(room.to_dict(), self.room_data)

    def test_reservation_creation_and_dictionary_fields(self):
        reservation = Reservation(**self.reservation_data)

        self.assertEqual(reservation.room_number, "007")
        self.assertEqual(reservation.phone, "05550000000")
        self.assertIsInstance(reservation.guest_count, int)
        self.assertIsInstance(reservation.nights, int)
        self.assertIsInstance(reservation.nightly_price, float)
        self.assertIsInstance(reservation.total_price, float)
        self.assertEqual(reservation.to_dict(), self.reservation_data)

    def test_models_round_trip_through_json_compatible_dictionaries(self):
        for model, data in (
            (Room, self.room_data),
            (Reservation, self.reservation_data),
        ):
            with self.subTest(model=model.__name__):
                original = model(**data)
                decoded = json.loads(json.dumps(original.to_dict(), allow_nan=False))
                restored = model.from_dict(decoded)

                self.assertEqual(decoded, data)
                self.assertEqual(restored, original)
                self.assertIsNot(restored, original)

    def test_dictionary_copies_are_independent(self):
        for model, data in (
            (Room, self.room_data),
            (Reservation, self.reservation_data),
        ):
            with self.subTest(model=model.__name__):
                source = data.copy()
                instance = model.from_dict(source)
                first = instance.to_dict()
                second = instance.to_dict()

                source["room_number"] = "008"
                first["room_number"] = "009"
                self.assertEqual(instance.room_number, "007")
                self.assertEqual(second, data)

                instance.room_number = "010"
                self.assertEqual(second, data)
                self.assertEqual(instance.to_dict()["room_number"], "010")

    def test_reservation_preserves_room_type_and_price_snapshot(self):
        room = Room.from_dict(self.room_data)
        reservation = Reservation.from_dict(self.reservation_data)
        self.assertEqual(reservation.room_number, room.room_number)
        self.assertEqual(reservation.room_type, room.room_type)
        self.assertEqual(reservation.nightly_price, room.nightly_price)

        room.room_type = "suite"
        room.nightly_price = 2400.0
        restored = Reservation.from_dict(reservation.to_dict())

        self.assertEqual(restored.room_type, "double")
        self.assertEqual(restored.nightly_price, 1500.50)
        self.assertEqual(restored.total_price, 3001.0)

    def test_missing_required_fields_raise_type_error(self):
        for model, data in (
            (Room, self.room_data),
            (Reservation, self.reservation_data),
        ):
            for field in data:
                with self.subTest(model=model.__name__, field=field):
                    incomplete = data.copy()
                    del incomplete[field]

                    with self.assertRaisesRegex(TypeError, field):
                        model.from_dict(incomplete)

    def test_reservation_preserves_active_and_cancelled_statuses(self):
        for status in ("active", "cancelled"):
            with self.subTest(status=status):
                data = dict(self.reservation_data, status=status)
                reservation = Reservation.from_dict(data)

                self.assertEqual(reservation.status, status)
                self.assertEqual(reservation.to_dict()["status"], status)
