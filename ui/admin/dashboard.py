from datetime import date
from tkinter import ttk, messagebox
from core.exceptions import HotelError


class DashboardPage(ttk.Frame):

    def __init__(self, parent, service):
        super().__init__(parent)

        self.service = service
        self.values = {}

        # Tarih filtresi
        filters = ttk.Frame(self)
        filters.pack(fill="x", pady=(0, 24))

        ttk.Label(
            filters,
            text="Tarih (YYYY-MM-DD)"
        ).pack(side="left", padx=(0, 10))

        self.date_entry = ttk.Entry(filters, width=14)
        self.date_entry.pack(side="left")

        self.date_entry.insert(0, date.today().isoformat())

        ttk.Button(
            filters,
            text="Güncelle",
            command=self.refresh,
            style="Primary.TButton"
        ).pack(side="left", padx=12)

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

        for column in range(2):
            cards.columnconfigure(column, weight=1)

        for index, (key, title) in enumerate(metrics):

            card = ttk.Frame(
                cards,
                padding=20,
                style="Card.TFrame"
            )

            card.grid(
                row=index // 2,
                column=index % 2,
                sticky="nsew",
                padx=6,
                pady=6
            )

            ttk.Label(
                card,
                text=title
            ).pack(anchor="w")

            value_label = ttk.Label(
                card,
                text="—",
                style="Title.TLabel"
            )
            value_label.pack(anchor="w", pady=(8, 0))

            self.values[key] = value_label

        # Doluluk oranı
        occupancy = ttk.Frame(
            self,
            padding=20,
            style="Card.TFrame"
        )
        occupancy.pack(fill="x", padx=6, pady=16)

        ttk.Label(
            occupancy,
            text="Doluluk Oranı"
        ).pack(anchor="w")

        self.occupancy_label = ttk.Label(
            occupancy,
            text="—",
            style="Title.TLabel"
        )
        self.occupancy_label.pack(anchor="w", pady=8)

        self.progress = ttk.Progressbar(
            occupancy,
            maximum=100,
            mode="determinate"
        )
        self.progress.pack(fill="x")

        self.status_label = ttk.Label(self, text="")
        self.status_label.pack(anchor="w")

        self.refresh()

    def refresh(self):

        try:
            selected_date = self.date_entry.get().strip()

            data = self.service.get_dashboard(
                date=selected_date
            )

            for key, label in self.values.items():

                value = data[key]

                if key == "total_revenue":
                    value = self.format_money(value)

                label.configure(text=str(value))

            rate = data["occupancy_rate"]

            self.occupancy_label.configure(
                text=f"%{rate:.1f}".replace(".", ",")
            )

            self.progress["value"] = rate

            self.status_label.configure(
                text="Bilgiler güncellendi."
            )

        except (HotelError, ValueError, NotImplementedError) as error:

            for label in self.values.values():
                label.configure(text="—")

            self.occupancy_label.configure(text="—")
            self.progress["value"] = 0

            message = (
                "Bu işlem henüz geliştirme aşamasında."
                if isinstance(error, NotImplementedError)
                else str(error)
            )

            self.status_label.configure(text=message)

            messagebox.showerror(
                "Bilgiler alınamadı",
                message,
                parent=self
            )

    @staticmethod
    def format_money(value):

        formatted = f"{value:,.2f}"

        formatted = formatted.replace(",", "X")
        formatted = formatted.replace(".", ",")
        formatted = formatted.replace("X", ".")

        return formatted + " TL"
