import importlib
import json
import os
import unittest
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import Mock, patch

from app import App, AdminLoginPage, AdminPanel, HomePage
from core.exceptions import HotelError
from core.hotel_service import HotelService
from core.models import Reservation, Room
from core.repository import JsonRepository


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


class JsonRepositoryTests(unittest.TestCase):
    def setUp(self):
        directory = self.enterContext(TemporaryDirectory())
        self.root = Path(directory).resolve()
        self.path = self.root / "hotel.json"
        self.repository = JsonRepository(str(self.path))
        self.room = Room("007", "suite", 2, 2400.0)
        self.reservation = Reservation(
            "ST-AB12CD34", "Çağrı", "Öztürk", "05550000000", "007", "double",
            "2026-12-10", "2026-12-12", 2, 2, 1500.50, 3001.0, "cancelled",
        )

    def test_loads_existing_json_into_models(self):
        data = {
            "rooms": [self.room.to_dict()],
            "reservations": [self.reservation.to_dict()],
        }
        self.path.write_text(json.dumps(data), encoding="utf-8")

        self.assertEqual(self.repository.load(), ([self.room], [self.reservation]))

    def test_first_load_creates_fictional_seed(self):
        rooms, reservations = self.repository.load()

        self.assertTrue(rooms)
        self.assertTrue(all(isinstance(room, Room) for room in rooms))
        self.assertEqual(reservations, [])
        self.assertEqual(
            json.loads(self.path.read_text(encoding="utf-8")),
            {"rooms": [room.to_dict() for room in rooms], "reservations": []},
        )
        self.assertEqual(JsonRepository(self.path).load(), (rooms, reservations))

    def test_load_and_save_create_missing_parent_directories(self):
        initialization_path = self.root / "first" / "data" / "hotel.json"
        JsonRepository(initialization_path).load()
        self.assertTrue(initialization_path.is_file())

        save_path = self.root / "second" / "data" / "hotel.json"
        repository = JsonRepository(save_path)
        repository.save([self.room], [])
        self.assertEqual(repository.load(), ([self.room], []))

    def test_save_and_reload_preserve_unicode_zeros_status_and_snapshots(self):
        self.repository.save([self.room], [self.reservation])

        content = self.path.read_text(encoding="utf-8")
        self.assertIn("Çağrı", content)
        self.assertIn("Öztürk", content)
        self.assertEqual(
            json.loads(content),
            {"rooms": [self.room.to_dict()], "reservations": [self.reservation.to_dict()]},
        )
        rooms, reservations = JsonRepository(self.path).load()
        self.assertEqual(rooms, [self.room])
        self.assertEqual(reservations, [self.reservation])
        restored = reservations[0]
        self.assertEqual(restored.phone, "05550000000")
        self.assertEqual(restored.room_number, "007")
        self.assertEqual(restored.status, "cancelled")
        self.assertEqual((restored.room_type, restored.nightly_price, restored.total_price),
                         ("double", 1500.50, 3001.0))
        self.assertEqual((rooms[0].room_type, rooms[0].nightly_price), ("suite", 2400.0))

    def test_load_and_save_reject_corrupted_files_without_overwriting(self):
        invalid_data = (
            b'{"rooms":',
            b'\xff',
            b'[]',
            b'{"rooms": []}',
            b'{"rooms": [], "reservations": [], "extra": []}',
            b'{"rooms": {}, "reservations": []}',
            b'{"rooms": [], "reservations": [null]}',
            b'{"rooms":[{"room_number":7,"room_type":"double","capacity":true,'
            b'"nightly_price":1500}],"reservations":[]}',
        )
        for content in invalid_data:
            with self.subTest(content=content):
                self.path.write_bytes(content)
                with self.assertRaisesRegex(HotelError, "geçersiz"):
                    self.repository.load()
                with self.assertRaisesRegex(HotelError, "geçersiz"):
                    self.repository.save([self.room], [])
                self.assertEqual(self.path.read_bytes(), content)
                self.assertEqual(list(self.root.iterdir()), [self.path])

    def test_rejects_each_missing_model_field(self):
        for collection, model in (("rooms", self.room), ("reservations", self.reservation)):
            for field in model.to_dict():
                with self.subTest(collection=collection, field=field):
                    record = model.to_dict()
                    del record[field]
                    data = {"rooms": [], "reservations": []}
                    data[collection].append(record)
                    self.path.write_text(json.dumps(data), encoding="utf-8")
                    with self.assertRaisesRegex(HotelError, collection):
                        self.repository.load()

    def test_save_replaces_from_a_complete_file_in_the_same_directory(self):
        self.repository.save([self.room], [])
        original = self.path.read_bytes()

        def check_and_replace(source, destination):
            self.assertEqual(source.parent, self.path.parent)
            self.assertNotEqual(source, self.path)
            self.assertEqual(destination, self.path)
            self.assertEqual(self.path.read_bytes(), original)
            payload = json.loads(source.read_text(encoding="utf-8"))
            self.assertEqual(payload["reservations"], [self.reservation.to_dict()])
            real_replace(source, destination)

        real_replace = os.replace
        with patch("core.repository.os.replace", side_effect=check_and_replace) as replace:
            self.repository.save([self.room], [self.reservation])

        replace.assert_called_once()
        self.assertEqual(self.repository.load(), ([self.room], [self.reservation]))
        self.assertEqual(list(self.root.iterdir()), [self.path])

    def test_write_failure_preserves_original_and_cleans_partial_file(self):
        self.repository.save([self.room], [])
        original = self.path.read_bytes()

        def fail_during_write(data, stream, **options):
            stream.write('{"rooms":')
            raise OSError("disk full")

        with patch("core.repository.json.dump", side_effect=fail_during_write):
            with patch("core.repository.os.replace") as replace:
                with self.assertRaisesRegex(HotelError, "kaydedilemedi"):
                    self.repository.save([], [self.reservation])
                replace.assert_not_called()

        self.assertEqual(self.path.read_bytes(), original)
        self.assertEqual(list(self.root.iterdir()), [self.path])

    def test_replace_failure_preserves_original_and_cleans_temporary_file(self):
        self.repository.save([self.room], [])
        original = self.path.read_bytes()
        with patch("core.repository.os.replace", side_effect=PermissionError) as replace:
            with self.assertRaisesRegex(HotelError, "kaydedilemedi"):
                self.repository.save([], [self.reservation])

        replace.assert_called_once()
        self.assertEqual(self.path.read_bytes(), original)
        self.assertEqual(list(self.root.iterdir()), [self.path])

    def test_read_error_is_reported_without_attempting_initialization(self):
        self.path.mkdir()

        with self.assertRaisesRegex(HotelError, "okunamadı"):
            self.repository.load()

        self.assertTrue(self.path.is_dir())

    def test_rejects_non_finite_prices_without_changing_file(self):
        self.repository.save([self.room], [self.reservation])
        original = self.path.read_bytes()
        for number in (float("nan"), float("inf"), float("-inf")):
            with self.subTest(number=number):
                self.reservation.total_price = number
                with self.assertRaisesRegex(HotelError, "kaydedilemedi"):
                    self.repository.save([self.room], [self.reservation])
                self.assertEqual(self.path.read_bytes(), original)
                self.assertEqual(list(self.root.iterdir()), [self.path])

    def test_rejects_non_finite_numbers_when_loading(self):
        for number in ("NaN", "Infinity", "-Infinity", "1e999"):
            with self.subTest(number=number):
                content = (
                    '{"rooms":[{"room_number":"007","room_type":"double","capacity":2,'
                    f'"nightly_price":{number}}}],"reservations":[]}}'
                )
                self.path.write_text(content, encoding="utf-8")
                with self.assertRaisesRegex(HotelError, "nightly_price"):
                    self.repository.load()

    def test_default_path_is_independent_of_working_directory(self):
        project_root = Path(__file__).resolve().parents[1]
        self.addCleanup(os.chdir, Path.cwd())
        os.chdir(self.root)

        self.assertEqual(JsonRepository().path, project_root / "data" / "hotel.json")
