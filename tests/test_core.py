import importlib
import json
import os
import unittest
from datetime import date
from decimal import Decimal, localcontext
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import Mock, patch
from uuid import UUID

from app import App, AdminLoginPage, AdminPanel, HomePage
from core import validators
from core.exceptions import HotelError
from core.hotel_service import HotelService
from core.models import Reservation, Room
from core.repository import JsonRepository
from ui.theme import COLORS, apply_theme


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


class SharedUiTests(unittest.TestCase):
    def test_home_builds_both_entry_actions_in_focus_order(self):
        app = Mock()
        with (
            patch("ui.home.ttk.Frame.__init__", return_value=None),
            patch.object(HomePage, "columnconfigure"),
            patch.object(HomePage, "rowconfigure"),
            patch("ui.home.ttk.Frame"),
            patch("ui.home.ttk.Label"),
            patch("ui.home.ttk.Button") as button,
            patch("ui.home.Canvas") as canvas,
        ):
            HomePage(Mock(), app, Mock())

        customer, admin = [call.kwargs for call in button.call_args_list]
        self.assertEqual(customer["text"], "Müşteri panelini aç")
        self.assertEqual(admin["text"], "Yönetici girişi")
        customer["command"]()
        admin["command"]()
        app.show_customer.assert_called_once_with()
        app.show_admin_login.assert_called_once_with()
        self.assertFalse(canvas.call_args.kwargs["takefocus"])
        canvas.return_value.create_line.assert_called()

    def test_theme_retains_panel_style_sizes_and_maps_focus(self):
        root = Mock()
        with (
            patch("ui.theme.ttk.Style") as create_style,
            patch("ui.theme.font.families", return_value=("Georgia", "Times")),
        ):
            apply_theme(root)

        style = create_style.return_value
        style.theme_use.assert_called_once_with("clam")
        settings = {call.args[0]: call.kwargs for call in style.configure.call_args_list}
        states = {call.args[0]: call.kwargs for call in style.map.call_args_list}
        self.assertEqual(settings["Title.TLabel"]["font"], ("Georgia", 26))
        self.assertEqual(settings["."]["font"], ("TkDefaultFont", 11))
        self.assertEqual(settings["App.Treeview"]["rowheight"], 32)
        for name in ("Primary.TButton", "Secondary.TButton", "Danger.TButton"):
            with self.subTest(style=name):
                self.assertEqual(settings[name]["padding"], (16, 8))
                self.assertEqual([state for state, _ in states[name]["background"]],
                                 ["disabled", "pressed", "active"])
                self.assertIn(("focus", settings[name]["focuscolor"]), states[name]["bordercolor"])
        self.assertEqual(states["App.Treeview"]["foreground"], [("selected", COLORS["surface"])])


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


class CoreValidationTests(unittest.TestCase):
    def test_parses_iso_dates_including_past_leap_days(self):
        self.assertEqual(validators.parse_date("2000-02-29"), date(2000, 2, 29))
        self.assertEqual(validators.parse_date(" 2024-02-29 "), date(2024, 2, 29))

    def test_rejects_invalid_date_formats_and_calendar_dates(self):
        invalid_dates = (
            None, "", "  ", date(2024, 2, 29), "20240229", "2024-W09-4",
            "2024/02/29", "2024-2-29", "2024-02-9", "2024-02-29T00:00",
            "1900-02-29", "2023-02-29", "2024-04-31", "2024-13-01",
            "2024-00-01", "2024-01-00", "0000-01-01",
        )
        for value in invalid_dates:
            with self.subTest(value=value), self.assertRaises(HotelError):
                validators.parse_date(value)

    def test_validates_date_range_and_reports_invalid_boundaries(self):
        self.assertEqual(
            validators.validate_date_range("2024-02-29", "2024-03-01"),
            (date(2024, 2, 29), date(2024, 3, 1)),
        )
        for end in ("2024-02-29", "2024-02-28"):
            with self.subTest(end=end):
                with self.assertRaisesRegex(HotelError, "sonra"):
                    validators.validate_date_range("2024-02-29", end)
        for start, end, field in (
            ("", "2024-03-01", "Giriş tarihi"),
            ("2024-02-29", "", "Çıkış tarihi"),
        ):
            with self.subTest(field=field), self.assertRaisesRegex(HotelError, field):
                validators.validate_date_range(start, end)

    def test_guest_count_and_capacity_require_positive_integers(self):
        invalid_counts = (
            None, "2", "", -1, 0, 1.5, 2.0, Decimal("2"), True, False,
            float("nan"), float("inf"), float("-inf"),
        )
        for validate in (validators.validate_guest_count, validators.validate_room_capacity):
            self.assertEqual(validate(1), 1)
            self.assertEqual(validate(25), 25)
            for value in invalid_counts:
                with self.subTest(validator=validate.__name__, value=value):
                    with self.assertRaises(HotelError):
                        validate(value)

    def test_price_preserves_decimal_precision_without_context_rounding(self):
        with localcontext() as context:
            context.prec = 2
            for value, expected in (
                (1500, "1500"), (1500.01, "1500.01"), (0.01, "0.01"),
                (Decimal("1500.0100"), "1500.01"), (Decimal("1E+3"), "1000"),
            ):
                with self.subTest(value=value):
                    price = validators.validate_nightly_price(value)
                    self.assertIsInstance(price, Decimal)
                    self.assertEqual(price, Decimal(expected))
            with self.assertRaises(HotelError):
                validators.validate_nightly_price(Decimal("1500.001"))

    def test_price_rejects_invalid_values_and_excess_fractional_digits(self):
        invalid_prices = (
            None, "", "1500.00", True, False, 0, -1, Decimal("-0"), 1.001,
            Decimal("0.00100"), float("nan"), float("inf"), float("-inf"),
            Decimal("sNaN"), Decimal("Infinity"), Decimal("-Infinity"),
        )
        for value in invalid_prices:
            with self.subTest(value=value), self.assertRaises(HotelError):
                validators.validate_nightly_price(value)

    def test_guest_capacity_checks_both_inputs_and_allows_exact_fit(self):
        self.assertIsNone(validators.validate_guest_capacity(1, 2))
        self.assertIsNone(validators.validate_guest_capacity(2, 2))
        for guests, capacity, message in (
            (3, 2, "aşamaz"), (0, 2, "Misafir sayısı"), (1, True, "Oda kapasitesi"),
        ):
            with self.subTest(guests=guests, capacity=capacity):
                with self.assertRaisesRegex(HotelError, message):
                    validators.validate_guest_capacity(guests, capacity)

    def test_required_text_rejects_missing_blank_and_non_text_values(self):
        for validate in (
            validators.validate_room_number, validators.validate_room_type,
            validators.validate_reservation_id, validators.validate_first_name,
            validators.validate_last_name, validators.normalize_phone,
            validators.validate_reservation_status,
        ):
            for value in (None, "", " \t\n", 7, True):
                with self.subTest(validator=validate.__name__, value=value):
                    with self.assertRaises(HotelError):
                        validate(value)

    def test_names_and_room_number_preserve_text(self):
        self.assertEqual(validators.validate_first_name(" Çağrı Deniz "), "Çağrı Deniz")
        self.assertEqual(validators.validate_last_name("Öztürk-Işık"), "Öztürk-Işık")
        self.assertEqual(validators.validate_room_number(" 007 "), "007")
        self.assertEqual(validators.validate_room_number("A-007"), "A-007")

    def test_phone_normalization_preserves_leading_zeros_and_optional_plus(self):
        for value, expected in (
            (" 0 (555) 000-00-00 ", "05550000000"),
            ("+90 (555) 000-00-00", "+905550000000"),
            ("0123456789", "0123456789"),
            ("+012345678901234", "+012345678901234"),
        ):
            with self.subTest(value=value):
                self.assertEqual(validators.normalize_phone(value), expected)

    def test_phone_rejects_wrong_digit_counts_and_unsupported_characters(self):
        for value in (
            "012345678", "0123456789012345", "0555.000.0000", "0+5550000000",
            "++905550000000", "0555abc0000", "０５５５０００００００",
        ):
            with self.subTest(value=value), self.assertRaises(HotelError):
                validators.normalize_phone(value)

    def test_room_types_and_reservation_statuses_use_contract_values(self):
        for validate, valid, invalid in (
            (validators.validate_room_type, ("single", "double", "family", "suite"),
             ("Double", "standard", "Çift Kişilik")),
            (validators.validate_reservation_status, ("active", "cancelled"),
             ("Active", "canceled", "completed")),
        ):
            for value in valid:
                with self.subTest(value=value):
                    self.assertEqual(validate(value), value)
            for value in invalid:
                with self.subTest(value=value), self.assertRaises(HotelError):
                    validate(value)

    def test_reservation_id_requires_exact_prefix_and_uppercase_hex(self):
        self.assertEqual(validators.validate_reservation_id(" ST-0000ABCD "), "ST-0000ABCD")
        for value in ("st-0000ABCD", "ST-0000abcd", "ST-1234567", "ST-123456789", "ST-ABCDEFGH"):
            with self.subTest(value=value), self.assertRaises(HotelError):
                validators.validate_reservation_id(value)

    def test_validation_error_is_compatible_with_hotel_error_and_value_error(self):
        with self.assertRaises(HotelError) as caught:
            validators.parse_date("2023-02-29")

        self.assertIsInstance(caught.exception, ValueError)
        self.assertIsInstance(caught.exception.__cause__, ValueError)
        self.assertIn("takvim tarihi", str(caught.exception))


class CustomerServiceTests(unittest.TestCase):
    def setUp(self):
        directory = self.enterContext(TemporaryDirectory())
        self.path = Path(directory) / "hotel.json"
        self.repository = JsonRepository(self.path)
        self.rooms = [
            Room("007", "double", 2, 0.29),
            Room("008", "family", 4, 900.0),
            Room("009", "single", 1, 600.0),
        ]
        self.repository.save(self.rooms, [])
        self.service = HotelService(repository=self.repository)
        self.customer = {
            "first_name": " Çağrı ",
            "last_name": " Öztürk ",
            "phone": "0 (555) 000-00-00",
            "room_number": "007",
            "check_in": "2026-12-10",
            "check_out": "2026-12-13",
            "guest_count": 2,
        }

    def create_reservation(self, **updates):
        return self.service.create_reservation(**(self.customer | updates))

    def quote_reservation(self, **updates):
        inputs = {
            field: self.customer[field]
            for field in ("room_number", "check_in", "check_out", "guest_count")
        }
        return self.service.quote_reservation(**(inputs | updates))

    def available_room_numbers(self, start, end, guests=2):
        return [
            room["room_number"]
            for room in self.service.find_available_rooms(
                check_in=start, check_out=end, guest_count=guests
            )
        ]

    def test_lists_rooms_as_independent_dicts_without_writing(self):
        original = self.path.read_bytes()
        with patch.object(self.repository, "save", wraps=self.repository.save) as save:
            result = self.service.list_rooms()
            self.assertEqual(result, [room.to_dict() for room in self.rooms])
            result[0]["room_type"] = "suite"
            result.clear()
            self.assertEqual(self.service.list_rooms(), [room.to_dict() for room in self.rooms])
            save.assert_not_called()
        self.assertFalse(self.service.is_admin())
        self.assertEqual(self.path.read_bytes(), original)

    def test_empty_room_collection(self):
        self.repository.save([], [])
        self.assertEqual(self.service.list_rooms(), [])
        self.assertEqual(self.available_room_numbers("2026-12-10", "2026-12-13"), [])

    def test_stale_reservation_cannot_overwrite_another_session(self):
        other = HotelService(JsonRepository(self.path))
        other.list_rooms()
        original = self.create_reservation()
        committed = self.path.read_bytes()
        with self.assertRaisesRegex(HotelError, "başka bir oturum"):
            other.create_reservation(**self.customer)
        self.assertEqual(self.path.read_bytes(), committed)
        with self.assertRaisesRegex(HotelError, "uygun değil"):
            other.create_reservation(**self.customer)
        self.assertEqual(other.get_reservation(original["reservation_id"]), original)

    def test_stale_room_change_can_be_retried_without_losing_either_room(self):
        other = HotelService(JsonRepository(self.path))
        for service in (self.service, other):
            service.login("admin", "Stayora123!")
            service.list_rooms()
        self.service.add_room("101", "single", 1, 500)
        with self.assertRaisesRegex(HotelError, "başka bir oturum"):
            other.add_room("102", "double", 2, 600)
        other.add_room("102", "double", 2, 600)
        rooms, _ = JsonRepository(self.path).load()
        self.assertEqual([room.room_number for room in rooms[-2:]], ["101", "102"])

    def test_busy_writer_rejects_save_and_releases_lock_after_error(self):
        before = self.path.read_bytes()
        with self.assertRaises(RuntimeError):
            with JsonRepository(self.path)._write_lock():
                with self.assertRaises(HotelError):
                    self.create_reservation()
                self.assertEqual(self.path.read_bytes(), before)
                raise RuntimeError("interrupted")
        self.create_reservation()
        self.assertEqual(len(self.repository.load()[1]), 1)

    def test_first_customer_read_initializes_missing_repository(self):
        path = self.path.parent / "first" / "hotel.json"
        repository = JsonRepository(path)
        service = HotelService(repository)
        self.assertFalse(path.exists())
        self.assertTrue(service.list_rooms())
        self.assertEqual(repository.load()[1], [])

    def test_corrupted_repository_is_reported_and_preserved(self):
        corrupt = b'{"rooms":'
        self.path.write_bytes(corrupt)
        with self.assertRaises(HotelError):
            self.service.list_rooms()
        self.assertEqual(self.path.read_bytes(), corrupt)

    def test_search_filters_by_capacity_and_returns_independent_room_records(self):
        original = self.path.read_bytes()
        start, end = "2026-12-10", "2026-12-13"
        with patch.object(self.repository, "save") as save:
            self.assertEqual(self.available_room_numbers(start, end, 2), ["007", "008"])
            self.assertEqual(self.available_room_numbers(start, end, 4), ["008"])
            self.assertEqual(self.available_room_numbers(start, end, 5), [])
            result = self.service.find_available_rooms(start, end, 1)
            result[0]["capacity"] = 99
            self.assertEqual(self.service.list_rooms()[0]["capacity"], 2)
            save.assert_not_called()
        self.assertEqual(self.path.read_bytes(), original)

    def test_search_rejects_invalid_dates_and_guest_counts(self):
        for start, end, guests in (
            ("2026-02-29", "2026-03-01", 1),
            ("2026-12-13", "2026-12-10", 1),
            ("2026-12-10", "2026-12-10", 1),
            ("2026-12-10", "2026-12-13", 0),
            ("2026-12-10", "2026-12-13", True),
        ):
            with self.subTest(start=start, end=end, guests=guests):
                with self.assertRaises(HotelError):
                    self.service.find_available_rooms(start, end, guests)

    def test_overlap_and_adjacency_on_both_sides(self):
        self.create_reservation()
        for start, end in (
            ("2026-12-08", "2026-12-11"),
            ("2026-12-12", "2026-12-15"),
            ("2026-12-11", "2026-12-12"),
            ("2026-12-10", "2026-12-13"),
            ("2026-12-08", "2026-12-15"),
        ):
            with self.subTest(start=start, end=end):
                self.assertEqual(self.available_room_numbers(start, end), ["008"])

        for start, end in (
            ("2026-12-08", "2026-12-10"),
            ("2026-12-13", "2026-12-15"),
        ):
            with self.subTest(start=start, end=end):
                self.assertEqual(self.available_room_numbers(start, end), ["007", "008"])

    def test_availability_is_per_room_and_ignores_cancelled_reservations(self):
        first = self.create_reservation()
        self.create_reservation(room_number="008", check_in="2026-12-11", check_out="2026-12-14")
        self.assertEqual(self.available_room_numbers("2026-12-10", "2026-12-11"), ["008"])
        self.assertEqual(self.available_room_numbers("2026-12-11", "2026-12-12"), [])
        self.assertEqual(self.available_room_numbers("2026-12-13", "2026-12-14"), ["007"])
        self.service.cancel_reservation(first["reservation_id"])
        self.assertEqual(self.available_room_numbers("2026-12-11", "2026-12-12"), ["007"])

    def test_quote_has_exact_schema_and_decimal_total_without_writing(self):
        original = self.path.read_bytes()
        with patch.object(self.repository, "save") as save, localcontext() as context:
            context.prec = 1
            quote = self.quote_reservation()
            save.assert_not_called()
        self.assertEqual(quote, {
            "room_number": "007",
            "room_type": "double",
            "check_in": "2026-12-10",
            "check_out": "2026-12-13",
            "guest_count": 2,
            "nights": 3,
            "nightly_price": 0.29,
            "total_price": 0.87,
        })
        self.assertEqual(json.loads(json.dumps(quote, allow_nan=False)), quote)
        self.assertEqual(self.path.read_bytes(), original)
        self.assertEqual(self.repository.load()[1], [])

    def test_quote_can_initialize_missing_file_without_creating_reservation(self):
        repository = JsonRepository(self.path.parent / "new" / "hotel.json")
        service = HotelService(repository)
        quote = service.quote_reservation("101", "2026-12-10", "2026-12-11", 1)
        self.assertEqual(quote["nights"], 1)
        self.assertEqual(repository.load()[1], [])

    def test_quote_rejects_missing_room_capacity_and_overlap(self):
        for update, message in (
            ({"room_number": "999"}, "Oda bulunamadı"),
            ({"guest_count": 3}, "kapasite"),
        ):
            with self.subTest(update=update), self.assertRaisesRegex(HotelError, message):
                self.quote_reservation(**update)
        self.create_reservation()
        with self.assertRaisesRegex(HotelError, "uygun değil"):
            self.quote_reservation()

    def test_create_normalizes_and_persists_complete_independent_record(self):
        result = self.create_reservation()
        reservation_id = result["reservation_id"]
        self.assertRegex(reservation_id, r"^ST-[0-9A-F]{8}$")
        expected = {
            "reservation_id": reservation_id,
            "first_name": "Çağrı",
            "last_name": "Öztürk",
            "phone": "05550000000",
            "room_number": "007",
            "room_type": "double",
            "check_in": "2026-12-10",
            "check_out": "2026-12-13",
            "guest_count": 2,
            "nights": 3,
            "nightly_price": 0.29,
            "total_price": 0.87,
            "status": "active",
        }
        self.assertEqual(result, expected)
        result["first_name"] = "Değiştirildi"
        lookup = self.service.get_reservation(reservation_id)
        self.assertEqual(lookup, expected)
        lookup["status"] = "cancelled"
        self.assertEqual(self.service.get_reservation(reservation_id), expected)
        restarted = HotelService(JsonRepository(self.path))
        self.assertEqual(restarted.get_reservation(reservation_id), expected)

    def test_create_retries_identifier_collision_with_cancelled_record(self):
        ids = [
            UUID("abcdef01-0000-4000-8000-000000000000"),
            UUID("abcdef01-0000-4000-8000-000000000001"),
            UUID("00000002-0000-4000-8000-000000000000"),
        ]
        with patch("core.hotel_service.uuid4", side_effect=ids) as make_uuid:
            first = self.create_reservation()
            self.service.cancel_reservation(first["reservation_id"])
            second = self.create_reservation()
        self.assertEqual(first["reservation_id"], "ST-ABCDEF01")
        self.assertEqual(second["reservation_id"], "ST-00000002")
        self.assertEqual(make_uuid.call_count, 3)
        self.assertEqual(len(self.repository.load()[1]), 2)

    def test_create_rechecks_availability_after_quote_and_prevents_duplicates(self):
        self.quote_reservation()
        original = self.create_reservation()
        with self.assertRaisesRegex(HotelError, "uygun değil"):
            self.create_reservation(first_name="Deniz")
        self.assertEqual([item.to_dict() for item in self.repository.load()[1]], [original])

    def test_create_rejects_each_invalid_customer_input_without_writing(self):
        original = self.path.read_bytes()
        for update in (
            {"first_name": " "}, {"last_name": None}, {"phone": "123"},
            {"room_number": ""}, {"room_number": "999"},
            {"check_in": "2026-02-29"}, {"check_out": "2026-12-10"},
            {"guest_count": False}, {"guest_count": 3},
        ):
            with self.subTest(update=update), self.assertRaises(HotelError):
                self.create_reservation(**update)
        self.assertEqual(self.path.read_bytes(), original)

    def test_reservation_keeps_snapshot_after_room_changes_and_new_quote(self):
        first = self.create_reservation()
        rooms, reservations = self.repository.load()
        rooms[0].room_type = "suite"
        rooms[0].nightly_price = 1750.25
        self.repository.save(rooms, reservations)
        self.service = HotelService(JsonRepository(self.path))

        next_dates = {"check_in": "2026-12-13", "check_out": "2026-12-15"}
        current_quote = self.quote_reservation(**next_dates)
        self.assertEqual(current_quote["nightly_price"], 1750.25)
        second = self.create_reservation(**next_dates)
        self.assertEqual(second["room_type"], "suite")
        self.assertEqual(second["total_price"], 3500.50)
        self.assertEqual(self.service.get_reservation(first["reservation_id"]), first)

    def test_lookup_and_cancel_reject_invalid_or_unknown_identifiers(self):
        for method in (self.service.get_reservation, self.service.cancel_reservation):
            with self.subTest(method=method.__name__):
                with self.assertRaisesRegex(HotelError, "kimliği"):
                    method("st-abcdef00")
                with self.assertRaisesRegex(HotelError, "bulunamadı"):
                    method("ST-ABCDEF00")

    def test_cancel_preserves_history_releases_room_and_persists_on_restart(self):
        active = self.create_reservation()
        reservation_id = active["reservation_id"]
        cancelled = self.service.cancel_reservation(reservation_id)
        expected = active | {"status": "cancelled"}
        self.assertEqual(cancelled, expected)
        cancelled["total_price"] = 0
        self.assertEqual(self.service.get_reservation(reservation_id), expected)
        self.assertEqual(self.available_room_numbers("2026-12-10", "2026-12-13"), ["007", "008"])
        restarted = HotelService(JsonRepository(self.path))
        self.assertEqual(restarted.get_reservation(reservation_id), expected)
        with self.assertRaisesRegex(HotelError, "zaten iptal"):
            restarted.cancel_reservation(reservation_id)
        self.assertEqual(len(self.repository.load()[1]), 1)

    def test_create_save_failure_preserves_disk_and_service_state(self):
        original = self.path.read_bytes()
        generated = UUID("abcdef01-0000-4000-8000-000000000000")
        with patch("core.hotel_service.uuid4", return_value=generated):
            with patch("core.repository.os.replace", side_effect=PermissionError("test")):
                with self.assertRaises(HotelError) as caught:
                    self.create_reservation()
            self.assertIsInstance(caught.exception, ValueError)
            self.assertEqual(self.path.read_bytes(), original)
            with self.assertRaisesRegex(HotelError, "bulunamadı"):
                self.service.get_reservation("ST-ABCDEF01")
            self.assertEqual(self.available_room_numbers("2026-12-10", "2026-12-13"), ["007", "008"])
            self.assertEqual(self.create_reservation()["reservation_id"], "ST-ABCDEF01")

    def test_cancel_save_failure_preserves_disk_and_service_state(self):
        active = self.create_reservation()
        original = self.path.read_bytes()
        with patch.object(self.repository, "save", side_effect=HotelError("Kayıt hatası.")):
            with self.assertRaisesRegex(HotelError, "Kayıt hatası"):
                self.service.cancel_reservation(active["reservation_id"])
        self.assertEqual(self.path.read_bytes(), original)
        self.assertEqual(self.service.get_reservation(active["reservation_id"]), active)
        self.assertEqual(self.available_room_numbers("2026-12-10", "2026-12-13"), ["008"])
        self.assertEqual(self.service.cancel_reservation(active["reservation_id"])["status"],
                         "cancelled")

    def test_candidate_validation_rejects_duplicate_room_numbers_before_writing(self):
        self.repository.save([*self.rooms, self.rooms[1]], [])
        original = self.path.read_bytes()
        with patch.object(self.repository, "save") as save:
            with self.assertRaisesRegex(HotelError, "benzersiz"):
                self.create_reservation()
            save.assert_not_called()
        self.assertEqual(self.path.read_bytes(), original)

    def test_quote_rejects_invalid_or_unrepresentable_prices(self):
        for price, message in (
            (0, "sıfırdan büyük"), (-1, "sıfırdan büyük"), (1.001, "ondalık"),
            (10**400, "güvenli"), (9007199254740993, "güvenli"),
            (1e308, "güvenli"), (1000000000000000.1, "güvenli"),
        ):
            with self.subTest(price=price):
                self.repository.save([Room("007", "double", 2, price)], [])
                self.service = HotelService(self.repository)
                original = self.path.read_bytes()
                with self.assertRaisesRegex(HotelError, message):
                    self.quote_reservation()
                with self.assertRaisesRegex(HotelError, message):
                    self.create_reservation()
                self.assertEqual(self.path.read_bytes(), original)

    def test_quote_reports_non_finite_repository_data_as_hotel_error(self):
        valid = self.path.read_text(encoding="utf-8")
        self.path.write_text(valid.replace("0.29", "NaN"), encoding="utf-8")
        original = self.path.read_bytes()
        with self.assertRaises(HotelError):
            self.quote_reservation()
        self.assertEqual(self.path.read_bytes(), original)

    def test_all_admin_methods_require_authorization_before_loading(self):
        calls = (
            (self.service.add_room, ("010", "single", 1, 300)),
            (self.service.update_room, ("007", "double", 2, 300)),
            (self.service.delete_room, ("007",)),
            (self.service.list_reservations, ()),
            (self.service.update_reservation,
             ("ST-ABCDEF00", "Can", "Öz", "05550000000", "007",
              "2026-12-10", "2026-12-13", 2)),
            (self.service.list_customers, ()),
            (self.service.get_dashboard, ("2026-12-10",)),
            (self.service.get_daily_status, ("2026-12-10",)),
            (self.service.get_statistics, ()),
        )
        with patch.object(self.repository, "load", wraps=self.repository.load) as load:
            for method, args in calls:
                with self.subTest(method=method.__name__):
                    with self.assertRaisesRegex(HotelError, "yönetici"):
                        method(*args)
            load.assert_not_called()
            self.assertTrue(self.service.login("admin", "Stayora123!"))
            self.assertEqual(self.service.get_dashboard("2026-12-10")["total_rooms"], 3)
            load.assert_called_once()


class AdminServiceTests(unittest.TestCase):
    def setUp(self):
        directory = self.enterContext(TemporaryDirectory())
        self.path = Path(directory) / "hotel.json"
        self.repository = JsonRepository(self.path)
        self.room = Room("007", "double", 2, 0.29)
        self.other_room = Room("008", "family", 4, 100.25)
        self.repository.save([self.room, self.other_room], [])
        self.service = HotelService(self.repository)
        self.assertTrue(self.service.login("admin", "Stayora123!"))

    def create_reservation(self, **changes):
        values = {
            "first_name": "Işıl",
            "last_name": "İnanç",
            "phone": "0 (555) 000-00-00",
            "room_number": "007",
            "check_in": "2026-12-10",
            "check_out": "2026-12-13",
            "guest_count": 2,
        }
        return self.service.create_reservation(**(values | changes))

    def update_reservation(self, record, **changes):
        values = {
            key: record[key]
            for key in ("reservation_id", "first_name", "last_name", "phone", "room_number",
                        "check_in", "check_out", "guest_count")
        }
        return self.service.update_reservation(**(values | changes))

    def restart(self):
        self.service = HotelService(JsonRepository(self.path))
        self.assertTrue(self.service.login("admin", "Stayora123!"))

    def test_logout_and_failed_login_revoke_session_but_customer_methods_work(self):
        self.assertIsNone(self.service.logout())
        self.assertFalse(self.service.is_admin())
        with self.assertRaisesRegex(HotelError, "yönetici"):
            self.service.list_customers()
        self.assertTrue(self.service.login("admin", "Stayora123!"))
        self.assertFalse(self.service.login("admin", "wrong"))
        self.assertFalse(self.service.is_admin())
        with self.assertRaisesRegex(HotelError, "yönetici"):
            self.service.get_statistics()
        self.assertEqual(len(self.service.list_rooms()), 2)
        self.assertEqual(len(self.service.find_available_rooms("2026-12-10", "2026-12-13", 2)), 2)
        self.assertEqual(self.service.quote_reservation("007", "2026-12-10", "2026-12-13", 2)
                         ["total_price"], 0.87)
        record = self.create_reservation()
        self.assertEqual(self.service.get_reservation(record["reservation_id"]), record)
        self.assertEqual(self.service.cancel_reservation(record["reservation_id"])["status"],
                         "cancelled")

    def test_room_add_update_delete_round_trip_preserves_leading_zeros(self):
        created = self.service.add_room(" 009 ", "single", 1, Decimal("10.25"))
        self.assertEqual(created, Room("009", "single", 1, 10.25).to_dict())
        created["capacity"] = 99
        updated = self.service.update_room("009", "suite", 3, 20)
        self.assertEqual(updated, Room("009", "suite", 3, 20.0).to_dict())
        self.restart()
        self.assertIn(updated, self.service.list_rooms())
        self.assertIsNone(self.service.delete_room("009"))
        self.restart()
        self.assertEqual(self.service.list_rooms(), [self.room.to_dict(), self.other_room.to_dict()])

    def test_room_mutations_reject_invalid_fields_duplicates_and_missing_rooms(self):
        original = self.path.read_bytes()
        for method, number in ((self.service.add_room, "009"), (self.service.update_room, "007")):
            for args in (
                ("", "single", 1, 10), (number, "invalid", 1, 10),
                (number, "single", True, 10), (number, "single", 0, 10),
                (number, "single", 1, 0), (number, "single", 1, float("inf")),
                (number, "single", 1, Decimal("0.001")), (number, "single", 1, 10**400),
            ):
                with self.subTest(method=method.__name__, args=args), self.assertRaises(HotelError):
                    method(*args)
        with self.assertRaisesRegex(HotelError, "benzersiz"):
            self.service.add_room(" 007 ", "single", 1, 10)
        with self.assertRaisesRegex(HotelError, "bulunamadı"):
            self.service.update_room("999", "single", 1, 10)
        with self.assertRaisesRegex(HotelError, "bulunamadı"):
            self.service.delete_room("999")
        self.assertEqual(self.path.read_bytes(), original)

    def test_past_active_reservation_blocks_deletion_and_capacity_reduction(self):
        record = self.create_reservation(check_in="2020-01-01", check_out="2020-01-04")
        original = self.path.read_bytes()
        with self.assertRaisesRegex(HotelError, "Aktif rezervasyonu"):
            self.service.delete_room("007")
        with self.assertRaisesRegex(HotelError, "kapasite"):
            self.service.update_room("007", "suite", 1, 500)
        self.assertEqual(self.path.read_bytes(), original)
        updated = self.service.update_room("007", "suite", 3, 500)
        self.assertEqual(updated["capacity"], 3)
        self.assertEqual(self.service.get_reservation(record["reservation_id"]), record)

    def test_room_deletion_preserves_cancelled_history(self):
        record = self.create_reservation()
        cancelled = self.service.cancel_reservation(record["reservation_id"])
        self.service.update_room("007", "single", 1, 50)
        self.assertIsNone(self.service.delete_room("007"))
        self.restart()
        self.assertEqual(self.service.list_rooms(), [self.other_room.to_dict()])
        self.assertEqual(self.service.get_reservation(record["reservation_id"]), cancelled)
        self.assertEqual(self.service.list_customers(), [cancelled])

    def test_reservation_and_customer_search_share_fields_and_keep_rows_independent(self):
        ids = (UUID("aaaaaaaa-0000-4000-8000-000000000000"),
               UUID("bbbbbbbb-0000-4000-8000-000000000000"))
        with patch("core.hotel_service.uuid4", side_effect=ids):
            active = self.create_reservation()
            second = self.create_reservation(room_number="008")
        cancelled = self.service.cancel_reservation(second["reservation_id"])
        previous = self.path.read_bytes()
        for method in (self.service.list_reservations, self.service.list_customers):
            with self.subTest(method=method.__name__):
                rows = method("  ")
                self.assertEqual(rows, [active, cancelled])
                for query in ("IŞIL", "ışıl İNANÇ", "inanç", "0555000"):
                    self.assertEqual(method(f"  {query}  "), [active, cancelled])
                self.assertEqual(method(active["reservation_id"].lower()), [active])
                self.assertEqual(method("008"), [cancelled])
                self.assertEqual(method("bulunmayacak"), [])
                with self.assertRaisesRegex(HotelError, "metin"):
                    method(None)
                rows[0]["first_name"] = "Değişti"
                self.assertEqual(method(), [active, cancelled])
        self.assertEqual(self.path.read_bytes(), previous)

    def test_customer_only_update_preserves_financial_information_and_own_interval(self):
        record = self.create_reservation()
        self.service.update_room("007", "suite", 3, 450)
        updated = self.update_reservation(record, first_name=" Çağrı ", last_name=" Şen ",
                                          phone="+90 (555) 000-00-00")
        self.assertEqual(updated, record | {
            "first_name": "Çağrı", "last_name": "Şen", "phone": "+905550000000",
        })
        self.restart()
        self.assertEqual(self.service.get_reservation(record["reservation_id"]), updated)

    def test_date_change_in_same_room_uses_original_room_type_and_price(self):
        record = self.create_reservation()
        self.service.update_room("007", "suite", 3, 999)
        updated = self.update_reservation(record, check_out="2026-12-15")
        self.assertEqual(updated, record | {
            "check_out": "2026-12-15", "nights": 5, "total_price": 1.45,
        })
        self.restart()
        self.assertEqual(self.service.list_reservations(), [updated])

    def test_update_uses_new_room_snapshot_and_exact_total(self):
        record = self.create_reservation()
        self.service.update_room("008", "suite", 5, 110.15)
        updated = self.update_reservation(record, room_number="008", guest_count=5)
        self.assertEqual(updated, record | {
            "room_number": "008", "room_type": "suite", "guest_count": 5,
            "nightly_price": 110.15, "total_price": 330.45,
        })
        self.assertEqual(self.service.get_reservation(record["reservation_id"]), updated)

    def test_update_rejects_overlap_cancelled_missing_and_invalid_inputs_without_writing(self):
        record = self.create_reservation()
        other = self.create_reservation(check_in="2026-12-13", check_out="2026-12-16")
        original = self.path.read_bytes()
        unknown_id = next(
            value for value in ("ST-00000000", "ST-11111111", "ST-22222222")
            if value not in {record["reservation_id"], other["reservation_id"]}
        )
        for change, message in (
            ({"check_out": "2026-12-14"}, "uygun değil"),
            ({"guest_count": 3}, "kapasite"),
            ({"room_number": "999"}, "Oda bulunamadı"),
            ({"reservation_id": unknown_id}, "Rezervasyon bulunamadı"),
            ({"reservation_id": "invalid"}, "kimliği"),
            ({"first_name": ""}, "Ad"),
            ({"last_name": " "}, "Soyad"),
            ({"phone": "1234"}, "Telefon"),
            ({"check_in": "2026-02-29"}, "takvim"),
            ({"guest_count": False}, "Misafir sayısı"),
        ):
            with self.subTest(change=change), self.assertRaisesRegex(HotelError, message):
                self.update_reservation(record, **change)
        self.assertEqual(self.path.read_bytes(), original)
        self.assertEqual(self.service.get_reservation(record["reservation_id"]), record)
        cancelled = self.service.cancel_reservation(other["reservation_id"])
        with self.assertRaisesRegex(HotelError, "İptal edilmiş"):
            self.update_reservation(cancelled, first_name="Yeni")
        self.assertEqual(self.service.get_reservation(other["reservation_id"]), cancelled)

    def test_empty_reports_match_exact_schemas(self):
        self.repository.save([], [])
        self.assertEqual(self.service.get_daily_status("2026-12-10"), {
            "date": "2026-12-10", "occupied_rooms": [], "available_rooms": [],
            "guests": [], "occupancy_rate": 0.0,
        })
        self.assertEqual(self.service.get_statistics(), {
            "total_reservations": 0, "active_reservations": 0,
            "cancelled_reservations": 0, "total_revenue": 0.0,
        })
        self.assertEqual(self.service.get_dashboard("2026-12-10"), {
            "total_rooms": 0, "occupied_rooms": 0, "available_rooms": 0,
            "active_reservations": 0, "total_customers": 0, "total_revenue": 0.0,
            "occupancy_rate": 0.0,
        })

    def test_daily_status_boundaries_multiple_rooms_and_cancelled_exclusion(self):
        first = self.create_reservation()
        second = self.create_reservation(
            room_number="008", check_in="2026-12-11", check_out="2026-12-12"
        )
        third = self.create_reservation(check_in="2026-12-13", check_out="2026-12-14")
        self.service.cancel_reservation(third["reservation_id"])
        for day, occupied, available, guests, rate in (
            ("2026-12-09", [], [self.room, self.other_room], [], 0.0),
            ("2026-12-10", [self.room], [self.other_room], [first], 50.0),
            ("2026-12-11", [self.room, self.other_room], [], [first, second], 100.0),
            ("2026-12-12", [self.room], [self.other_room], [first], 50.0),
            ("2026-12-13", [], [self.room, self.other_room], [], 0.0),
        ):
            with self.subTest(day=day):
                self.assertEqual(self.service.get_daily_status(day), {
                    "date": day, "occupied_rooms": [room.to_dict() for room in occupied],
                    "available_rooms": [room.to_dict() for room in available],
                    "guests": guests, "occupancy_rate": rate,
                })
        for method in (self.service.get_daily_status, self.service.get_dashboard):
            with self.assertRaises(HotelError):
                method("2026-02-29")

    def test_daily_status_counts_overlapping_legacy_reservations_per_room(self):
        record = self.create_reservation()
        rooms, reservations = self.repository.load()
        duplicate_stay = Reservation.from_dict(record | {"reservation_id": "ST-11111111"})
        if record["reservation_id"] == duplicate_stay.reservation_id:
            duplicate_stay.reservation_id = "ST-22222222"
        self.repository.save(rooms, [*reservations, duplicate_stay])
        self.restart()
        daily = self.service.get_daily_status("2026-12-10")
        self.assertEqual(daily["occupied_rooms"], [self.room.to_dict()])
        self.assertEqual(len(daily["guests"]), 2)
        self.assertEqual(daily["occupancy_rate"], 50.0)

    def test_dashboard_and_statistics_count_history_and_sum_snapshot_prices_exactly(self):
        current = self.create_reservation()
        self.create_reservation(phone="05550000000", check_in="2020-01-01", check_out="2020-01-02")
        third = self.create_reservation(room_number="008", phone="05551111111")
        self.service.cancel_reservation(third["reservation_id"])
        self.service.update_room("007", "suite", 2, 999.99)
        previous = self.path.read_bytes()
        with localcontext() as context, patch.object(self.repository, "save") as save:
            context.prec = 1
            self.assertEqual(self.service.get_statistics(), {
                "total_reservations": 3, "active_reservations": 2,
                "cancelled_reservations": 1, "total_revenue": 1.16,
            })
            dashboard = self.service.get_dashboard("2026-12-10")
            self.assertEqual(dashboard, {
                "total_rooms": 2, "occupied_rooms": 1, "available_rooms": 1,
                "active_reservations": 2, "total_customers": 2, "total_revenue": 1.16,
                "occupancy_rate": 50.0,
            })
            self.assertEqual(self.service.get_dashboard("2026-12-13")["occupied_rooms"], 0)
            daily = self.service.get_daily_status(" 2026-12-10 ")
            daily["occupied_rooms"][0]["capacity"] = 99
            daily["guests"][0]["status"] = "cancelled"
            self.assertEqual(self.service.get_daily_status("2026-12-10")["guests"], [current])
            self.assertEqual(self.service.list_rooms()[0]["capacity"], 2)
            save.assert_not_called()
        self.assertEqual(self.path.read_bytes(), previous)

    def test_dashboard_normalizes_legacy_phone_format_before_counting(self):
        first = self.create_reservation()
        second = self.create_reservation(room_number="008")
        rooms, reservations = self.repository.load()
        legacy = Reservation.from_dict(second | {"phone": "0 (555) 000-00-00"})
        self.repository.save(rooms, [reservations[0], legacy])
        self.restart()
        self.assertEqual(len(self.service.list_customers()), 2)
        self.assertEqual(self.service.get_dashboard("2026-12-10")["total_customers"], 1)
        self.assertEqual(self.service.get_reservation(first["reservation_id"]), first)

    def test_unrepresentable_revenue_raises_hotel_error(self):
        self.service.update_room("007", "double", 2, 1e308)
        self.service.update_room("008", "family", 4, 1e308)
        self.create_reservation(check_out="2026-12-11")
        self.create_reservation(room_number="008", check_out="2026-12-11")
        original = self.path.read_bytes()
        with self.assertRaisesRegex(HotelError, "güvenli"):
            self.service.get_statistics()
        with self.assertRaisesRegex(HotelError, "güvenli"):
            self.service.get_dashboard("2026-12-10")
        self.assertEqual(self.path.read_bytes(), original)

    def test_failed_save_preserves_json_and_memory_for_all_admin_mutations(self):
        record = self.create_reservation()
        original = self.path.read_bytes()
        operations = (
            (self.service.add_room, ("009", "single", 1, 30)),
            (self.service.update_room, ("007", "suite", 3, 40)),
            (self.service.delete_room, ("008",)),
            (self.update_reservation, (record,)),
        )
        for method, args in operations:
            with self.subTest(method=method.__name__):
                with patch("core.repository.os.replace", side_effect=PermissionError("test")):
                    with self.assertRaisesRegex(HotelError, "kaydedilemedi"):
                        if method == self.update_reservation:
                            method(*args, check_out="2026-12-14")
                        else:
                            method(*args)
                self.assertEqual(self.path.read_bytes(), original)
                self.assertEqual(self.service.list_rooms(), [self.room.to_dict(),
                                                             self.other_room.to_dict()])
                self.assertEqual(self.service.list_reservations(), [record])

    def test_cross_panel_changes_share_state_and_survive_restart(self):
        added = self.service.add_room("009", "suite", 6, 0.25)
        self.assertEqual(self.service.find_available_rooms("2026-12-10", "2026-12-13", 6), [added])
        record = self.create_reservation(room_number="009", guest_count=6)
        self.assertEqual(self.service.list_reservations(), [record])
        dashboard = self.service.get_dashboard("2026-12-10")
        self.assertEqual((dashboard["occupied_rooms"], dashboard["total_revenue"]), (1, 0.75))

        updated = self.update_reservation(record, check_out="2026-12-14", first_name="Deniz")
        self.assertEqual(self.service.get_reservation(record["reservation_id"]), updated)
        self.restart()
        self.assertEqual(self.service.list_reservations(), [updated])
        self.assertEqual(self.service.get_statistics()["total_revenue"], 1.0)

        cancelled = self.service.cancel_reservation(record["reservation_id"])
        self.assertEqual(self.service.find_available_rooms("2026-12-10", "2026-12-13", 6), [added])
        self.restart()
        self.assertEqual(self.service.list_customers(), [cancelled])
        self.assertEqual(self.service.get_statistics(), {
            "total_reservations": 1, "active_reservations": 0,
            "cancelled_reservations": 1, "total_revenue": 0.0,
        })


class CoreFinalReviewTests(unittest.TestCase):
    def setUp(self):
        directory = self.enterContext(TemporaryDirectory())
        self.root = Path(directory).resolve()
        self.path = self.root / "hotel.json"
        self.repository = JsonRepository(self.path)
        self.room = Room("007", "double", 2, 0.29)

    def test_duplicate_json_keys_are_rejected_and_original_bytes_preserved(self):
        for payload in (
            b'{"rooms":null,"rooms":[],"reservations":[]}',
            b'{"rooms":[{"room_number":"007","room_type":"double",'
            b'"capacity":1,"capacity":2,"nightly_price":0.29}],"reservations":[]}',
        ):
            with self.subTest(payload=payload):
                self.path.write_bytes(payload)
                with self.assertRaisesRegex(HotelError, "yinelenen"):
                    self.repository.load()
                with self.assertRaisesRegex(HotelError, "yinelenen"):
                    self.repository.save([self.room], [])
                self.assertEqual(self.path.read_bytes(), payload)

    def test_lossy_json_price_is_rejected_before_it_can_be_quoted_or_rewritten(self):
        self.repository.save([self.room], [])
        payload = self.path.read_bytes().replace(b"0.29", b"1000000000000000.01")
        self.path.write_bytes(payload)
        service = HotelService(self.repository)
        with self.assertRaisesRegex(HotelError, "hassasiyet"):
            service.quote_reservation("007", "2028-02-28", "2028-02-29", 1)
        with self.assertRaisesRegex(HotelError, "hassasiyet"):
            self.repository.save([self.room], [])
        self.assertEqual(self.path.read_bytes(), payload)

    def test_semantically_invalid_state_is_rejected_before_read_or_write(self):
        record = Reservation(
            "ST-00000001", "Çağrı", "Işık", "05550000000", "007", "double",
            "2028-02-28", "2028-03-01", 2, 2, 0.29, 0.58, "active",
        )
        cases = (
            ({"room_number": "999"}, "odası bulunamadı"),
            ({"guest_count": 3}, "kapasite"),
            ({"total_price": 999.0}, "toplam tutarı"),
            ({"nights": 9}, "gece sayısı"),
            ({"check_in": "2028-02-30"}, "takvim"),
            ({"check_in": " 2028-02-28"}, "YYYY-MM-DD"),
            ({"reservation_id": " ST-00000001"}, "kimliğinin"),
            ({"status": "completed"}, "durumu"),
            ({"room_type": "standard"}, "Oda tipi"),
        )
        for changes, message in cases:
            with self.subTest(changes=changes):
                invalid = Reservation.from_dict(record.to_dict() | changes)
                self.repository.save([self.room], [invalid])
                original = self.path.read_bytes()
                service = HotelService(self.repository)
                self.assertTrue(service.login("admin", "Stayora123!"))
                with self.assertRaisesRegex(HotelError, message):
                    service.get_dashboard("2028-02-29")
                with self.assertRaisesRegex(HotelError, message):
                    service.add_room("008", "single", 1, 100)
                self.assertEqual(self.path.read_bytes(), original)

                # A failed load must allow a later retry from corrected data.
                self.repository.save([self.room], [record])
                self.assertEqual(service.get_reservation(record.reservation_id), record.to_dict())

    def test_complete_service_scenario_with_relative_repository_and_restart(self):
        self.addCleanup(os.chdir, Path.cwd())
        os.chdir(self.root)
        repository = JsonRepository(Path("review") / "hotel.json")
        os.chdir(self.root.parent)
        repository.save([self.room], [])
        service = HotelService(repository)
        self.assertTrue(service.login("admin", "Stayora123!"))

        created_room = service.add_room("015", "suite", 4, Decimal("199.95"))
        stay = {"check_in": "2028-02-28", "check_out": "2028-03-02", "guest_count": 3}
        self.assertEqual(service.find_available_rooms(**stay), [created_room])
        quote = service.quote_reservation(room_number="015", **stay)
        self.assertEqual((quote["nights"], quote["total_price"]), (3, 599.85))

        customer = {"first_name": "Çağrı", "last_name": "Işık", "phone": "0 (555) 000-00-00"}
        record = service.create_reservation(**customer, room_number="015", **stay)
        reservation_id = record["reservation_id"]
        with self.assertRaisesRegex(HotelError, "uygun değil"):
            service.create_reservation(**customer, room_number="015", **stay)
        self.assertEqual(service.list_reservations(query=reservation_id.lower()), [record])
        daily = service.get_daily_status("2028-02-29")
        self.assertEqual(daily["occupied_rooms"], [created_room])
        self.assertEqual(daily["guests"], [record])
        self.assertEqual(daily["occupancy_rate"], 50.0)
        self.assertEqual(service.get_dashboard("2028-02-29")["total_revenue"], 599.85)

        updated = service.update_reservation(
            reservation_id, "Deniz", "Işık", record["phone"], "015",
            stay["check_in"], "2028-03-03", stay["guest_count"],
        )
        self.assertEqual(updated["total_price"], 799.80)
        self.assertEqual(service.get_reservation(reservation_id), updated)
        cancelled = service.cancel_reservation(reservation_id)
        self.assertEqual(cancelled, updated | {"status": "cancelled"})
        self.assertEqual(service.find_available_rooms(**stay), [created_room])
        self.assertEqual(service.get_statistics()["total_revenue"], 0.0)

        self.assertTrue(repository.path.is_relative_to(self.root))
        restarted = HotelService(JsonRepository(repository.path))
        self.assertEqual(restarted.get_reservation(reservation_id), cancelled)
        self.assertIn(created_room, restarted.list_rooms())
        self.assertTrue(restarted.login("admin", "Stayora123!"))
        self.assertEqual(restarted.get_statistics()["cancelled_reservations"], 1)
        restarted.logout()
        with self.assertRaisesRegex(HotelError, "yönetici"):
            restarted.get_statistics()

    def test_route_passes_same_service_to_panel_constructors(self):
        app = App.__new__(App)
        app.service = HotelService(self.repository)
        app.container = Mock()
        app.page = None
        with patch("app.CustomerPanel") as customer, patch("app.AdminPanel") as admin, \
                patch("app.AdminLoginPage") as login:
            app.show_customer()
            customer.assert_called_once_with(app.container, app, app.service)
            app.show_admin()
            login.assert_called_once_with(app.container, app, app.service)
            admin.assert_not_called()
            self.assertTrue(app.service.login("admin", "Stayora123!"))
            app.show_admin()
            admin.assert_called_once_with(app.container, app, app.service)
