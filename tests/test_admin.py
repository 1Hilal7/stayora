import unittest
from tkinter import ttk

from ui.admin.login import AdminLoginPage
from ui.admin.panel import AdminPanel


class AdminBootstrapTests(unittest.TestCase):
    def test_admin_pages_are_frames(self):
        self.assertTrue(issubclass(AdminLoginPage, ttk.Frame))
        self.assertTrue(issubclass(AdminPanel, ttk.Frame))
