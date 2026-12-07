from datetime import date
from tkinter import ttk, messagebox
from core.exceptions import HotelError
from ui.admin.utils import format_money


class DailyStatusPage(ttk.Frame):

    def __init__(self, parent, service):
        super().__init__(parent)
        self.service = service

        # Tarih filtresi
        filters = ttk.Frame(self, style="Card.TFrame", padding=8)
        filters.pack(fill="x", pady=5)

        ttk.Label(
            filters, text="Tarih (YYYY-MM-DD)", style="CardBody.TLabel"
        ).pack(side="left", padx=5)

        self.date_entry = ttk.Entry(filters, width=14)
        self.date_entry.pack(side="left")
        self.date_entry.insert(0, date.today().isoformat())

        ttk.Button(
            filters, text="Sorgula", command=self.refresh,
            style="Primary.TButton"
        ).pack(side="left", padx=8)

        self.date_entry.bind("<Return>", lambda event: self.refresh())

        self.summary = ttk.Label(self, style="Subtitle.TLabel")
        self.summary.pack(anchor="w", pady=8)

        # Günlük durum tablosu
        frame = ttk.Frame(self, style="Card.TFrame", padding=4)
        frame.pack(fill="both", expand=True)

        frame.columnconfigure(0, weight=1)
        frame.rowconfigure(0, weight=1)

        columns = ("room", "type", "status", "customer", "guests")

        headings = ["Oda No", "Oda Türü", "Durum", "Müşteri", "Kişi"]

        self.table = ttk.Treeview(
            frame, columns=columns, show="headings",
            style="App.Treeview", height=6, takefocus=True
        )

        for column, title in zip(columns, headings):
            self.table.heading(column, text=title)
            self.table.column(column, width=120, anchor="center")

        vertical = ttk.Scrollbar(
            frame, orient="vertical",
            command=self.table.yview, takefocus=False
        )

        horizontal = ttk.Scrollbar(
            frame, orient="horizontal",
            command=self.table.xview, takefocus=False
        )

        self.table.grid(row=0, column=0, sticky="nsew")
        vertical.grid(row=0, column=1, sticky="ns")
        horizontal.grid(row=1, column=0, sticky="ew")

        self.table.config(
            yscrollcommand=vertical.set,
            xscrollcommand=horizontal.set
        )

        self.refresh()

    def refresh(self):
        try:
            data = self.service.get_daily_status(
                self.date_entry.get().strip()
            )

            occupied = data["occupied_rooms"]
            available = data["available_rooms"]
            guests = data["guests"]

            rate = f"{data['occupancy_rate']:.1f}".replace(".", ",")

            self.summary.config(
                text=f"Dolu: {len(occupied)} | "
                     f"Boş: {len(available)} | Doluluk: %{rate}"
            )

            self.table.delete(*self.table.get_children())

            room_types = {
                "single": "Tek Kişilik",
                "double": "Çift Kişilik",
                "family": "Aile",
                "suite": "Suit"
            }

            for room in occupied + available:
                name = "-"
                count = 0
                status = "Boş"

                for guest in guests:
                    if guest["room_number"] == room["room_number"]:
                        name = guest["first_name"] + " " + guest["last_name"]
                        count = guest["guest_count"]
                        status = "Dolu"

                self.table.insert("", "end", values=(
                    room["room_number"],
                    room_types.get(room["room_type"], room["room_type"]),
                    status, name, count
                ))

        except (HotelError, ValueError) as error:
            self.summary.config(text="Bilgiler alınamadı.")
            self.table.delete(*self.table.get_children())

            messagebox.showerror("Hata", str(error), parent=self)


class ReportsPage(ttk.Frame):

    def __init__(self, parent, service):
        super().__init__(parent)
        self.service = service
        self.labels = {}

        metrics = {
            "total_reservations": "Toplam Rezervasyon",
            "active_reservations": "Aktif Rezervasyon",
            "cancelled_reservations": "İptal Edilen",
            "total_revenue": "Toplam Gelir"
        }

        cards = ttk.Frame(self)
        cards.pack(fill="x", pady=8)

        for column in range(2):
            cards.columnconfigure(column, weight=1)

        for index, (key, title) in enumerate(metrics.items()):
            card = ttk.Frame(cards, padding=12, style="Card.TFrame")

            card.grid(
                row=index // 2, column=index % 2,
                sticky="nsew", padx=5, pady=5
            )

            ttk.Label(card, text=title, style="CardMuted.TLabel").pack(anchor="w")

            label = ttk.Label(card, style="Metric.TLabel")
            label.pack(anchor="w", pady=5)

            self.labels[key] = label

        ttk.Button(
            self, text="Yenile", command=self.refresh,
            style="Primary.TButton"
        ).pack(pady=10)

        ttk.Label(
            self,
            text="Gelir, iptal edilmemiş rezervasyonların toplam tutarıdır.",
            wraplength=420
        ).pack(pady=5)

        self.refresh()

    def refresh(self):
        try:
            data = self.service.get_statistics()

            for key, label in self.labels.items():
                value = data[key]

                if key == "total_revenue":
                    value = format_money(value)

                label.config(text=str(value))

        except (HotelError, ValueError) as error:
            for label in self.labels.values():
                label.config(text="—")

            messagebox.showerror(
                "İstatistikler alınamadı", str(error), parent=self
            )
