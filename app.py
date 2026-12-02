import tkinter as tk
from tkinter import ttk

from core.hotel_service import HotelService
from ui.admin.login import AdminLoginPage
from ui.admin.panel import AdminPanel
from ui.customer.panel import CustomerPanel
from ui.home import HomePage
from ui.theme import apply_theme


class App:
    def __init__(self):
        self.root = tk.Tk()
        self.root.title("STAYORA")
        self.root.geometry("1200x760")
        self.root.minsize(960, 640)
        apply_theme(self.root)
        self.service = HotelService()
        self.root.rowconfigure(0, weight=1)
        self.root.columnconfigure(0, weight=1)
        self.container = ttk.Frame(self.root)
        self.container.grid(sticky="nsew")
        self.container.rowconfigure(0, weight=1)
        self.container.columnconfigure(0, weight=1)
        self.page = None
        self.show_home()

    def _show(self, page_class):
        if self.page is not None:
            self.page.destroy()
        self.page = page_class(self.container, self, self.service)
        self.page.grid(sticky="nsew")

    def show_home(self):
        self.service.logout()
        self._show(HomePage)

    def show_customer(self):
        self.service.logout()
        self._show(CustomerPanel)

    def show_admin_login(self):
        self.service.logout()
        self._show(AdminLoginPage)

    def show_admin(self):
        if self.service.is_admin():
            self._show(AdminPanel)
        else:
            self.show_admin_login()

    def logout(self):
        self.show_home()
