import unittest
from tkinter import ttk

from ui.customer.panel import CustomerPanel


class CustomerBootstrapTests(unittest.TestCase):
    def test_customer_panel_is_a_frame(self):
        self.assertTrue(issubclass(CustomerPanel, ttk.Frame))
