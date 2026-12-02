import importlib
import json
import unittest
from pathlib import Path
from unittest.mock import Mock

from app import App, AdminLoginPage, AdminPanel, HomePage
from core.exceptions import HotelError
from core.hotel_service import HotelService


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
