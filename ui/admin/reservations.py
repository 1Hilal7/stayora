from tkinter import ttk, messagebox
from core.exceptions import HotelError
from ui.admin.utils import format_money


class ReservationsPage(ttk.Frame):

    def __init__(self, parent, service):
        super().__init__(parent)
        self.service = service
        self.selected_id = None
        self.records = {}
        self.entries = {}

        # Arama alanı
        search = ttk.Frame(self, style="Card.TFrame", padding=8)
        search.pack(fill="x", pady=5)

        ttk.Label(search, text="Rezervasyon ara:", style="CardBody.TLabel").pack(side="left")

        self.search_entry = ttk.Entry(search, width=16)
        self.search_entry.pack(side="left", padx=5, fill="x", expand=True)

        ttk.Button(
            search, text="Ara", command=self.refresh,
            style="Primary.TButton"
        ).pack(side="left")

        ttk.Button(
            search, text="Tümünü Göster", command=self.show_all,
            style="Secondary.TButton"
        ).pack(side="left", padx=5)

        self.search_entry.bind("<Return>", lambda event: self.refresh())

        # Rezervasyon bilgileri
        form = ttk.LabelFrame(
            self, text="Rezervasyon Bilgileri", style="Card.TLabelframe", padding=8
        )
        form.pack(fill="x", pady=5)

        fields = {
            "first_name": "Ad",
            "last_name": "Soyad",
            "phone": "Telefon",
            "room_number": "Oda No",
            "check_in": "Giriş Tarihi",
            "check_out": "Çıkış Tarihi",
            "guest_count": "Kişi Sayısı"
        }

        for i in range(4):
            form.columnconfigure(i, weight=1)

        for index, (key, title) in enumerate(fields.items()):
            row = index // 4 * 2
            column = index % 4

            ttk.Label(form, text=title, style="CardBody.TLabel").grid(
                row=row, column=column, sticky="w", padx=4
            )

            entry = ttk.Entry(form, width=12)
            entry.grid(
                row=row + 1, column=column,
                padx=4, pady=4, sticky="ew"
            )
            self.entries[key] = entry

        # İşlem butonları
        buttons = ttk.Frame(self)
        buttons.pack(fill="x", pady=5)

        actions = [
            ("Güncelle", self.update_reservation, "Primary.TButton"),
            ("Temizle", self.clear, "Secondary.TButton"),
            ("İptal Et", self.cancel, "Danger.TButton")
        ]

        for title, command, style in actions:
            ttk.Button(
                buttons, text=title, command=command, style=style
            ).pack(side="right" if style == "Danger.TButton" else "left", padx=4)

        # Rezervasyon tablosu
        columns = (
            "id", "name", "room", "start",
            "end", "guests", "price", "status"
        )

        headings = (
            "Rezervasyon No", "Müşteri", "Oda",
            "Giriş", "Çıkış", "Kişi", "Tutar", "Durum"
        )

        frame = ttk.Frame(self, style="Card.TFrame", padding=4)
        frame.pack(fill="both", expand=True)
        frame.columnconfigure(0, weight=1)
        frame.rowconfigure(0, weight=1)

        self.table = ttk.Treeview(
            frame, columns=columns, show="headings",
            selectmode="browse", style="App.Treeview",
            height=6, takefocus=True
        )

        for column, title in zip(columns, headings):
            anchor = {"id": "w", "name": "w", "price": "e"}.get(column, "center")
            self.table.heading(column, text=title, anchor=anchor)
            self.table.column(column, width=110, anchor=anchor)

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

        self.table.bind("<<TreeviewSelect>>", self.select)

        self.refresh()

    # Rezervasyonları listele
    def refresh(self):
        try:
            records = self.service.list_reservations(
                query=self.search_entry.get().strip()
            )

            self.clear()
            self.table.delete(*self.table.get_children())
            self.records = {}

            for record in records:
                rid = str(record["reservation_id"])
                self.records[rid] = record

                status = (
                    "Aktif" if record["status"] == "active"
                    else "İptal Edildi"
                )

                self.table.insert("", "end", iid=rid, values=(
                    rid,
                    record["first_name"] + " " + record["last_name"],
                    record["room_number"],
                    record["check_in"],
                    record["check_out"],
                    record["guest_count"],
                    format_money(record["total_price"]),
                    status
                ))

        except (HotelError, ValueError) as error:
            self.show_error(error)

    # Seçilen rezervasyonu forma aktar
    def select(self, event=None):
        selection = self.table.selection()

        if selection:
            self.selected_id = selection[0]
            record = self.records[self.selected_id]

            for key, entry in self.entries.items():
                entry.delete(0, "end")
                entry.insert(0, str(record[key]))

    # Rezervasyonu güncelle
    def update_reservation(self):
        if not self.selected_id:
            self.show_error("Önce rezervasyon seçiniz.")
            return

        if self.records[self.selected_id]["status"] != "active":
            self.show_error("İptal edilen rezervasyon güncellenemez.")
            return

        try:
            data = {
                key: entry.get().strip()
                for key, entry in self.entries.items()
            }

            data["guest_count"] = int(data["guest_count"])

            self.service.update_reservation(
                reservation_id=self.selected_id, **data
            )

            self.refresh()

            messagebox.showinfo(
                "Başarılı", "Rezervasyon güncellendi.", parent=self
            )

        except (HotelError, ValueError) as error:
            self.show_error(error)

    # Rezervasyonu iptal et
    def cancel(self):
        if not self.selected_id:
            self.show_error("Önce rezervasyon seçiniz.")
            return

        if self.records[self.selected_id]["status"] != "active":
            self.show_error("Bu rezervasyon zaten iptal edilmiş.")
            return

        if messagebox.askyesno(
            "Onay", "Rezervasyon iptal edilsin mi?", parent=self
        ):
            try:
                self.service.cancel_reservation(
                    reservation_id=self.selected_id
                )
                self.refresh()

            except (HotelError, ValueError) as error:
                self.show_error(error)

    def clear(self):
        self.selected_id = None

        for entry in self.entries.values():
            entry.delete(0, "end")

        self.table.selection_remove(*self.table.selection())

    def show_all(self):
        self.search_entry.delete(0, "end")
        self.refresh()

    def show_error(self, error):
        messagebox.showerror("Hata", str(error), parent=self)
