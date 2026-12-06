from tkinter import ttk, messagebox
from core.exceptions import HotelError


class ReservationsPage(ttk.Frame):

    def __init__(self, parent, service):
        super().__init__(parent)
        self.service = service
        self.selected_id = None
        self.records = {}
        self.entries = {}

        # Arama alanı
        search = ttk.Frame(self)
        search.pack(fill="x", pady=10)

        ttk.Label(search, text="Rezervasyon ara:").pack(side="left")

        self.search_entry = ttk.Entry(search)
        self.search_entry.pack(side="left", padx=10)

        ttk.Button(search, text="Ara",
                   command=self.refresh).pack(side="left")

        ttk.Button(search, text="Tümünü Göster",
                   command=self.show_all).pack(side="left", padx=5)

        # Rezervasyon bilgileri
        form = ttk.LabelFrame(self, text="Rezervasyon Bilgileri", padding=10)
        form.pack(fill="x", pady=10)

        fields = {
            "first_name": "Ad",
            "last_name": "Soyad",
            "phone": "Telefon",
            "room_number": "Oda No",
            "check_in": "Giriş Tarihi",
            "check_out": "Çıkış Tarihi",
            "guest_count": "Kişi Sayısı"
        }

        for index, (key, title) in enumerate(fields.items()):
            row = index // 4 * 2
            column = index % 4

            ttk.Label(form, text=title).grid(
                row=row, column=column, sticky="w", padx=5)

            entry = ttk.Entry(form, width=15)
            entry.grid(row=row+1, column=column, padx=5, pady=5)
            self.entries[key] = entry

        # İşlem butonları
        buttons = ttk.Frame(self)
        buttons.pack(fill="x", pady=10)

        ttk.Button(buttons, text="Güncelle",
                   command=self.update).pack(side="left", padx=5)

        ttk.Button(buttons, text="İptal Et",
                   command=self.cancel).pack(side="left", padx=5)

        ttk.Button(buttons, text="Temizle",
                   command=self.clear).pack(side="left", padx=5)

        # Rezervasyon tablosu
        columns = ("id", "name", "room", "start",
                   "end", "guests", "price", "status")

        headings = ("Rezervasyon No", "Müşteri", "Oda",
                    "Giriş", "Çıkış", "Kişi", "Tutar", "Durum")

        table_frame = ttk.Frame(self)
        table_frame.pack(fill="both", expand=True)

        self.table = ttk.Treeview(
            table_frame, columns=columns, show="headings",
            selectmode="browse")

        for column, title in zip(columns, headings):
            self.table.heading(column, text=title)
            self.table.column(column, width=110, anchor="center")

        scrollbar = ttk.Scrollbar(
            table_frame, orient="horizontal", command=self.table.xview)

        scrollbar.pack(side="bottom", fill="x")
        self.table.config(xscrollcommand=scrollbar.set)
        self.table.pack(fill="both", expand=True)

        self.table.bind("<<TreeviewSelect>>", self.select)

        self.refresh()

    # Rezervasyonları listele
    def refresh(self):
        try:
            records = self.service.list_reservations(
                query=self.search_entry.get().strip())

            self.clear()
            self.table.delete(*self.table.get_children())
            self.records = {}

            for record in records:
                rid = record["reservation_id"]
                self.records[rid] = record

                status = "Aktif" if record["status"] == "active" else "İptal"

                self.table.insert("", "end", iid=rid, values=(
                    rid,
                    record["first_name"] + " " + record["last_name"],
                    record["room_number"],
                    record["check_in"],
                    record["check_out"],
                    record["guest_count"],
                    f"{record['total_price']:.2f} TL",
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
    def update(self):
        if not self.selected_id:
            self.show_error("Önce rezervasyon seçiniz.")
            return

        if self.records[self.selected_id]["status"] != "active":
            self.show_error("İptal edilen rezervasyon güncellenemez.")
            return

        try:
            data = {key: entry.get().strip()
                    for key, entry in self.entries.items()}

            data["guest_count"] = int(data["guest_count"])

            self.service.update_reservation(
                reservation_id=self.selected_id, **data)

            self.refresh()
            messagebox.showinfo("Başarılı", "Rezervasyon güncellendi.")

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

        if messagebox.askyesno("Onay", "Rezervasyon iptal edilsin mi?"):
            try:
                self.service.cancel_reservation(
                    reservation_id=self.selected_id)

                self.refresh()

            except (HotelError, ValueError) as error:
                self.show_error(error)

    # Formu temizle
    def clear(self):
        self.selected_id = None

        for entry in self.entries.values():
            entry.delete(0, "end")

        for item in self.table.selection():
            self.table.selection_remove(item)

    def show_all(self):
        self.search_entry.delete(0, "end")
        self.refresh()

    def show_error(self, error):
        messagebox.showerror("Hata", str(error), parent=self)
