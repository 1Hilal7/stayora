from datetime import date
from tkinter import ttk, messagebox
from core.exceptions import HotelError
from ui.admin.utils import format_money


class DashboardPage(ttk.Frame):

    def __init__(self, parent, service):
        super().__init__(parent)
        self.service = service
        self.values = {}

        # Tarih filtresi
        filters = ttk.Frame(self, style="Card.TFrame", padding=8)
        filters.pack(fill="x", pady=(0, 8))

        ttk.Label(filters, text="Tarih (YYYY-MM-DD)", style="CardBody.TLabel").pack(
            side="left", padx=(0, 8)
        )

        self.date_entry = ttk.Entry(filters, width=14)
        self.date_entry.pack(side="left")
        self.date_entry.insert(0, date.today().isoformat())

        ttk.Button(
            filters, text="Güncelle",
            command=self.refresh,
            style="Primary.TButton"
        ).pack(side="left", padx=8)

        self.date_entry.bind("<Return>", lambda event: self.refresh())

        # Durum etiketi
        self.status_label = ttk.Label(self, style="Status.TLabel")
        self.status_label.pack(side="bottom", anchor="w", pady=4)

        # İstatistik kartları
        cards = ttk.Frame(self)
        cards.pack(fill="x")

        metrics = [
            ("total_rooms", "Toplam Oda"),
            ("occupied_rooms", "Dolu Oda"),
            ("available_rooms", "Boş Oda"),
            ("active_reservations", "Aktif Rezervasyon"),
            ("total_customers", "Toplam Müşteri"),
            ("total_revenue", "Toplam Gelir")
        ]

        for column in range(3):
            cards.columnconfigure(column, weight=1, uniform="metric")

        for index, (key, title) in enumerate(metrics):
            card = ttk.Frame(cards, padding=8, style="Card.TFrame")

            card.grid(
                row=index // 3,
                column=index % 3,
                sticky="nsew",
                padx=4, pady=4
            )

            ttk.Label(card, text=title, style="CardMuted.TLabel").pack(anchor="w")

            label = ttk.Label(card, text="—", style="Metric.TLabel")
            label.pack(anchor="w", pady=(3, 0))
            self.values[key] = label

        # Doluluk oranı
        occupancy = ttk.Frame(self, padding=8, style="Card.TFrame")
        occupancy.pack(fill="x", padx=4, pady=6)

        ttk.Label(occupancy, text="Doluluk Oranı", style="CardMuted.TLabel").pack(anchor="w")

        self.occupancy_label = ttk.Label(
            occupancy, text="—", style="Metric.TLabel"
        )
        self.occupancy_label.pack(anchor="w", pady=3)

        self.progress = ttk.Progressbar(
            occupancy, maximum=100, mode="determinate",
            style="Occupancy.Horizontal.TProgressbar"
        )
        self.progress.pack(fill="x")

        self.refresh()

    def refresh(self):
        try:
            data = self.service.get_dashboard(
                date=self.date_entry.get().strip()
            )

            for key, label in self.values.items():
                value = data[key]

                if key == "total_revenue":
                    value = format_money(value)

                label.config(text=str(value))

            rate = data["occupancy_rate"]

            self.occupancy_label.config(
                text=f"%{rate:.1f}".replace(".", ",")
            )

            self.progress["value"] = rate
            self.status_label.config(text="Bilgiler güncellendi.", style="Success.Status.TLabel")

        except (HotelError, ValueError, NotImplementedError) as error:

            for label in self.values.values():
                label.config(text="—")

            self.occupancy_label.config(text="—")
            self.progress["value"] = 0

            message = (
                "Bu işlem henüz geliştirme aşamasında."
                if isinstance(error, NotImplementedError)
                else str(error)
            )

            self.status_label.config(text="Bilgiler alınamadı.", style="Danger.Status.TLabel")

            messagebox.showerror(
                "Bilgiler alınamadı", message, parent=self
            )
