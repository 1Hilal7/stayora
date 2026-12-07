from tkinter import ttk

from ui.components import PageHeading, Sidebar
from ui.admin.dashboard import DashboardPage
from ui.admin.rooms import RoomsPage
from ui.admin.reservations import ReservationsPage
from ui.admin.customers import CustomersPage
from ui.admin.reports import DailyStatusPage, ReportsPage


class AdminPanel(ttk.Frame):

    def __init__(self, parent, app, service):
        super().__init__(parent)

        self.app = app
        self.service = service

        # Yönetici yetki kontrolü
        if not self.service.is_admin():

            self.after_idle(
                self.app.show_admin_login
            )

            return

        self.columnconfigure(1, weight=1)
        self.rowconfigure(0, weight=1)

        self.pages = {
            "Genel Bakış": (DashboardPage, "Otelin günlük doluluğu ve rezervasyon özeti."),
            "Oda Yönetimi": (RoomsPage, "Oda kayıtlarını, kapasiteleri ve fiyatları yönetin."),
            "Rezervasyonlar": (ReservationsPage, "Rezervasyonları arayın, düzenleyin veya iptal edin."),
            "Müşteriler": (CustomersPage, "Rezervasyonlara bağlı müşteri kayıtlarını inceleyin."),
            "Günlük Durum": (DailyStatusPage, "Seçilen tarihteki oda ve misafir durumunu görüntüleyin."),
            "Gelir ve İstatistikler": (ReportsPage, "Rezervasyon sayıları ve toplam tutarları inceleyin."),
        }
        self.sidebar = Sidebar(
            self, "Yönetim Merkezi", self.pages, self.show_page,
            "Oturumu Kapat", self.app.logout,
        )
        self.sidebar.grid(row=0, column=0, sticky="ns")
        self.menu_buttons = self.sidebar.buttons
        self.content = ttk.Frame(self, padding=(20, 16))
        self.content.grid(row=0, column=1, sticky="nsew")
        self.heading = PageHeading(self.content)
        self.heading.pack(fill="x", pady=(0, 12))
        self.page = None

        self.show_page("Genel Bakış")

    # SAYFALAR ARASINDA GEÇİŞ
    def show_page(self, page_name):

        if not self.service.is_admin():

            self.app.show_admin_login()
            return

        self.sidebar.select(page_name)
        page_class, description = self.pages[page_name]
        self.heading.show(page_name, description)
        if self.page is not None:
            self.page.destroy()
        self.page = page_class(self.content, self.service)
        self.page.pack(fill="both", expand=True)
