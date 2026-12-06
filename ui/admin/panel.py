from tkinter import ttk

from ui.theme import COLORS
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

        # SOL MENÜ
        self.sidebar = ttk.Frame(
            self,
            padding=20,
            style="Sidebar.TFrame"
        )

        self.sidebar.grid(
            row=0,
            column=0,
            sticky="ns"
        )

        ttk.Label(
            self.sidebar,
            text="STAYORA",
            font=("TkDefaultFont", 24, "bold"),
            background=COLORS["navy"],
            foreground=COLORS["accent"]
        ).pack(anchor="w", pady=(10, 5))

        ttk.Label(
            self.sidebar,
            text="Yönetim Merkezi",
            background=COLORS["navy"],
            foreground="white"
        ).pack(anchor="w", pady=(0, 30))

        # Sayfa sınıfları
        self.pages = {
            "Genel Bakış": DashboardPage,
            "Oda Yönetimi": RoomsPage,
            "Rezervasyonlar": ReservationsPage,
            "Müşteriler": CustomersPage,
            "Günlük Durum": DailyStatusPage,
            "Gelir ve İstatistikler": ReportsPage
        }

        self.menu_buttons = {}

        # Menü butonları
        for item in self.pages:

            button = ttk.Button(
                self.sidebar,
                text=item,
                width=23,
                style="Secondary.TButton",
                command=lambda name=item:
                    self.show_page(name)
            )

            button.pack(fill="x", pady=5)

            self.menu_buttons[item] = button

        # Oturum kapatma
        ttk.Button(
            self.sidebar,
            text="Oturumu Kapat",
            command=self.app.logout,
            style="Danger.TButton"
        ).pack(
            side="bottom",
            fill="x",
            pady=15
        )

        # SAĞ İÇERİK ALANI
        self.content = ttk.Frame(
            self,
            padding=24
        )

        self.content.grid(
            row=0,
            column=1,
            sticky="nsew"
        )

        self.show_page("Genel Bakış")

    # SAYFALAR ARASINDA GEÇİŞ
    def show_page(self, page_name):

        if not self.service.is_admin():

            self.app.show_admin_login()
            return

        # Aktif menü rengini belirleme
        for name, button in self.menu_buttons.items():

            style = (
                "Primary.TButton"
                if name == page_name
                else "Secondary.TButton"
            )

            button.configure(style=style)

        # Önceki sayfayı temizleme
        for widget in self.content.winfo_children():
            widget.destroy()

        # Sayfa başlığı
        ttk.Label(
            self.content,
            text=page_name,
            style="Title.TLabel"
        ).pack(anchor="w", pady=(0, 12))

        ttk.Separator(
            self.content,
            orient="horizontal"
        ).pack(fill="x", pady=(0, 20))

        # Seçilen sayfayı oluşturma
        page_class = self.pages[page_name]

        page = page_class(
            self.content,
            self.service
        )

        page.pack(
            fill="both",
            expand=True
        )