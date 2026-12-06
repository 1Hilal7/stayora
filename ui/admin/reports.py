from datetime import date
from tkinter import ttk, messagebox
from core.exceptions import HotelError


class DailyStatusPage(ttk.Frame):

    def __init__(self, parent, service):
        super().__init__(parent)
        self.service = service

        ttk.Label(self, text="Tarih (YYYY-MM-DD)").pack()

        self.date_entry = ttk.Entry(self)
        self.date_entry.pack(pady=5)
        self.date_entry.insert(0, date.today().isoformat())

        ttk.Button(
            self, text="Sorgula", command=self.refresh
        ).pack(pady=10)

        self.summary = ttk.Label(self, style="Title.TLabel")
        self.summary.pack(pady=10)

        columns = ("room", "type", "status", "customer", "guests")

        self.table = ttk.Treeview(
            self, columns=columns, show="headings"
        )

        headings = ["Oda No", "Oda Türü", "Durum", "Müşteri", "Kişi"]

        for column, title in zip(columns, headings):
            self.table.heading(column, text=title)
            self.table.column(column, width=110, anchor="center")

        self.table.pack(fill="both", expand=True)

        self.refresh()

    def refresh(self):
        try:
            data = self.service.get_daily_status(
                self.date_entry.get().strip()
            )

            occupied = data["occupied_rooms"]
            available = data["available_rooms"]
            guests = data["guests"]

            self.summary.config(
                text=f"Dolu: {len(occupied)} | "
                     f"Boş: {len(available)} | "
                     f"Doluluk: %{data['occupancy_rate']:.1f}"
            )

            for item in self.table.get_children():
                self.table.delete(item)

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

            for item in self.table.get_children():
                self.table.delete(item)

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

        for key, title in metrics.items():

            ttk.Label(self, text=title).pack(pady=(15, 0))

            label = ttk.Label(self, style="Title.TLabel")
            label.pack(pady=5)

            self.labels[key] = label

        ttk.Button(
            self, text="Yenile", command=self.refresh
        ).pack(pady=20)

        ttk.Label(
            self,
            text="Gelir, iptal edilmemiş rezervasyonların toplam tutarıdır."
        ).pack()

        self.refresh()

    def refresh(self):
        try:
            data = self.service.get_statistics()

            for key, label in self.labels.items():

                value = data[key]

                if key == "total_revenue":
                    value = f"{value:.2f} TL"

                label.config(text=str(value))

        except (HotelError, ValueError) as error:
            for label in self.labels.values():
                label.config(text="—")

            messagebox.showerror("Hata", str(error), parent=self)