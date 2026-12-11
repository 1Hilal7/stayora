from tkinter import ttk, messagebox

from core.exceptions import HotelError
from ui.components import KPICard, Card, StatusBadge
from ui.theme import COLORS
from ui.admin.utils import TableControls, format_money


class ReservationsPage(ttk.Frame):

    STATUS_FILTERS = {
        "Tümü": None,
        "Aktif": "active",
        "İptal Edildi": "cancelled"
    }

    ROOM_TYPES = {
        "single": "Tek Kişilik",
        "double": "Çift Kişilik",
        "family": "Aile",
        "suite": "Suit"
    }

    def __init__(self, parent, service):
        super().__init__(parent)

        self.service = service
        self.selected_id = None
        self.records = {}
        self.entries = {}

        self.controls = TableControls(self)
        self.build_metrics()
        self.build_search()
        self.build_details()
        self.build_form()
        self.build_buttons()

        self.controls.bind_controls()
        self.status_label = ttk.Label(
            self, style="Status.TLabel"
        )
        self.status_label.pack(
            side="bottom", anchor="w", pady=4
        )

        self.build_table()
        self.refresh()

    # Rezervasyon özet kartları
    def build_metrics(self):
        cards = ttk.Frame(self.controls.content)
        cards.pack(fill="x", pady=(0, 8))

        for column in range(3):
            cards.columnconfigure(
                column, weight=1, uniform="reservation"
            )

        self.total_card = KPICard(
            cards, "Toplam Rezervasyon", "—"
        )

        self.active_card = KPICard(
            cards, "Aktif Rezervasyon", "—"
        )

        self.cancelled_card = KPICard(
            cards, "İptal Edilen", "—"
        )

        for index, card in enumerate([
            self.total_card,
            self.active_card,
            self.cancelled_card
        ]):
            card.configure(padding=8)
            card.grid(
                row=0, column=index,
                sticky="nsew", padx=4
            )

    # Arama ve durum filtresi
    def build_search(self):
        search = ttk.Frame(
            self.controls.content, style="Card.TFrame", padding=8
        )
        search.pack(fill="x", pady=(0, 8))

        search.columnconfigure(0, weight=1)
        search.columnconfigure(1, weight=1)

        ttk.Label(
            search,
            text="Rezervasyon ara",
            style="CardBody.TLabel"
        ).grid(row=0, column=0, sticky="w")

        self.search_entry = ttk.Entry(
            search, width=18
        )
        self.search_entry.grid(
            row=1, column=0,
            sticky="ew", padx=(0, 8)
        )

        ttk.Label(
            search,
            text="Rezervasyon durumu",
            style="CardBody.TLabel"
        ).grid(row=0, column=1, sticky="w")

        self.status_filter = ttk.Combobox(
            search,
            values=list(self.STATUS_FILTERS),
            state="readonly",
            width=12
        )
        self.status_filter.grid(
            row=1, column=1,
            sticky="ew", padx=(0, 8)
        )
        self.status_filter.set("Tümü")

        self.make_button(
            search, "Ara",
            self.refresh, "Primary.TButton"
        ).grid(row=1, column=2, padx=4)

        self.make_button(
            search, "Tümünü Göster",
            self.show_all, "Secondary.TButton"
        ).grid(row=1, column=3, padx=4)

        self.search_entry.bind(
            "<Return>", self.refresh
        )

        self.status_filter.bind(
            "<<ComboboxSelected>>", self.refresh
        )

    # Seçilen rezervasyonun detay kartı
    def build_details(self):
        self.detail_card = Card(
            self.controls.content,
            "Rezervasyon Detayı"
        )
        self.detail_card.configure(padding=8)
        self.detail_card.pack(fill="x", pady=(0, 8))

        self.detail_label = ttk.Label(
            self.detail_card.content,
            text="Detayları görmek için bir rezervasyon seçiniz.",
            style="CardBody.TLabel",
            justify="left",
            wraplength=620
        )
        self.detail_label.pack(anchor="w")

        self.detail_card.content.bind(
            "<Configure>", self.wrap_details
        )

        self.detail_badge = StatusBadge(
            self.detail_card.content
        )
        self.detail_badge.pack(
            anchor="w", pady=(4, 0)
        )

    def wrap_details(self, event):
        self.detail_label.configure(
            wraplength=max(1, event.width - 8)
        )

    # Güncelleme formu
    def build_form(self):
        form = ttk.LabelFrame(
            self.controls.content,
            text="Rezervasyon Bilgileri",
            style="Card.TLabelframe",
            padding=8
        )
        form.pack(fill="x", pady=(0, 8))

        fields = {
            "first_name": "Ad",
            "last_name": "Soyad",
            "phone": "Telefon",
            "room_number": "Oda No",
            "check_in": "Giriş (YYYY-MM-DD)",
            "check_out": "Çıkış (YYYY-MM-DD)",
            "guest_count": "Kişi Sayısı"
        }

        for column in range(4):
            form.columnconfigure(
                column, weight=1
            )

        for index, (key, title) in enumerate(
            fields.items()
        ):
            row = index // 4 * 2
            column = index % 4

            ttk.Label(
                form, text=title,
                style="CardBody.TLabel"
            ).grid(
                row=row, column=column,
                sticky="w", padx=4
            )

            entry = ttk.Entry(
                form, width=12
            )
            entry.grid(
                row=row + 1, column=column,
                sticky="ew", padx=4, pady=4
            )

            self.entries[key] = entry

    # Klavyeyle kullanılabilen buton
    def make_button(self, parent, title, command, style):
        button = ttk.Button(
            parent,
            text=title,
            command=command,
            style=style,
            takefocus=True
        )

        def invoke(event):
            button.invoke()
            return "break"

        button.bind("<Return>", invoke)
        return button

    # Rezervasyon işlemleri
    def build_buttons(self):
        buttons = ttk.Frame(self.controls.content)
        buttons.pack(fill="x", pady=(0, 8))

        self.update_button = self.make_button(
            buttons, "Güncelle",
            self.update_reservation,
            "Primary.TButton"
        )
        self.update_button.pack(
            side="left", padx=4
        )

        self.make_button(
            buttons, "Seçimi Kaldır",
            self.clear,
            "Secondary.TButton"
        ).pack(side="left", padx=4)

        self.cancel_button = self.make_button(
            buttons, "Rezervasyonu İptal Et",
            self.cancel,
            "Danger.TButton"
        )
        self.cancel_button.pack(
            side="right", padx=4
        )

        self.set_button_states()

    # Sadece aktif kayıt düzenlenebilir
    def set_button_states(self):
        record = self.records.get(
            self.selected_id
        )

        editable = (
            record is not None
            and record["status"] == "active"
        )

        state = "normal" if editable else "disabled"

        self.update_button.config(state=state)
        self.cancel_button.config(state=state)

    # Rezervasyon tablosu
    def build_table(self):
        frame = ttk.Frame(
            self, style="Card.TFrame", padding=4
        )
        frame.pack(fill="both", expand=True)

        frame.columnconfigure(0, weight=1)
        frame.rowconfigure(0, weight=1)

        headings = [
            ("id", "Rezervasyon No", 145),
            ("name", "Misafir", 145),
            ("room", "Oda", 65),
            ("start", "Giriş", 110),
            ("end", "Çıkış", 110),
            ("guests", "Kişi", 60),
            ("price", "Toplam Tutar", 145),
            ("status", "Durum", 110)
        ]

        self.table = ttk.Treeview(
            frame,
            columns=[item[0] for item in headings],
            show="headings",
            selectmode="browse",
            style="App.Treeview",
            height=4,
            takefocus=True
        )

        for key, title, width in headings:
            anchor = {
                "id": "w",
                "name": "w",
                "price": "e"
            }.get(key, "center")

            self.table.heading(
                key, text=title, anchor=anchor
            )

            self.table.column(
                key,
                width=width,
                minwidth=width,
                anchor=anchor
            )

        vertical = ttk.Scrollbar(
            frame,
            orient="vertical",
            command=self.table.yview,
            takefocus=False
        )

        horizontal = ttk.Scrollbar(
            frame,
            orient="horizontal",
            command=self.table.xview,
            takefocus=False
        )

        self.table.grid(
            row=0, column=0, sticky="nsew"
        )
        vertical.grid(
            row=0, column=1, sticky="ns"
        )
        horizontal.grid(
            row=1, column=0, sticky="ew"
        )

        self.table.configure(
            yscrollcommand=vertical.set,
            xscrollcommand=horizontal.set
        )

        self.table.tag_configure(
            "active",
            foreground=COLORS["success"]
        )

        self.table.tag_configure(
            "cancelled",
            foreground=COLORS["danger"]
        )

        self.table.bind(
            "<<TreeviewSelect>>", self.select
        )

    # Gerçek rezervasyonları servisten al
    def refresh(self, event=None):
        try:
            statistics = self.service.get_statistics()

            records = self.service.list_reservations(
                query=self.search_entry.get().strip()
            )

            selected_status = self.STATUS_FILTERS[
                self.status_filter.get()
            ]

            filtered = [
                record for record in records
                if selected_status is None
                or record["status"] == selected_status
            ]

            self.clear()

            self.table.delete(
                *self.table.get_children()
            )

            self.records = {}

            for record in filtered:
                rid = record["reservation_id"]
                self.records[rid] = record

                status = (
                    "Aktif"
                    if record["status"] == "active"
                    else "İptal Edildi"
                )

                self.table.insert(
                    "", "end",
                    iid=rid,
                    values=(
                        rid,
                        record["first_name"]
                        + " "
                        + record["last_name"],
                        record["room_number"],
                        record["check_in"],
                        record["check_out"],
                        record["guest_count"],
                        format_money(
                            record["total_price"]
                        ),
                        status
                    ),
                    tags=(record["status"],)
                )

            self.total_card.set_data(
                "Toplam Rezervasyon",
                statistics["total_reservations"]
            )

            self.active_card.set_data(
                "Aktif Rezervasyon",
                statistics["active_reservations"]
            )

            self.cancelled_card.set_data(
                "İptal Edilen",
                statistics["cancelled_reservations"]
            )

            self.status_label.config(
                text=f"{len(filtered)} rezervasyon listelendi."
                if filtered
                else "Rezervasyon bulunamadı.",
                style="Status.TLabel"
            )

            return True

        except (HotelError, ValueError) as error:
            self.status_label.config(
                text="Rezervasyonlar alınamadı.",
                style="Danger.Status.TLabel"
            )

            self.show_error(error)
            return False

    # Seçilen rezervasyonu göster
    def select(self, event=None):
        selection = self.table.selection()

        if not selection:
            return

        record = self.records.get(selection[0])

        if record is None:
            self.clear()
            return

        self.selected_id = record["reservation_id"]

        for key, entry in self.entries.items():
            entry.config(state="normal")
            entry.delete(0, "end")
            entry.insert(0, str(record[key]))

            if record["status"] == "cancelled":
                entry.config(state="readonly")

        room_type = record.get("room_type", "")
        nights = record.get("nights", "—")
        nightly_price = record.get("nightly_price")

        price_text = (
            format_money(nightly_price)
            if nightly_price is not None
            else "—"
        )

        self.detail_label.config(
            text=(
                f"{record['reservation_id']} | "
                f"{record['first_name']} "
                f"{record['last_name']} | "
                f"{record['phone']}\n"
                f"Oda: {record['room_number']} | "
                f"{self.ROOM_TYPES.get(room_type, room_type)} | "
                f"{record['guest_count']} kişi | "
                f"{nights} gece\n"
                f"{record['check_in']} — "
                f"{record['check_out']}\n"
                f"Gecelik: {price_text} | "
                f"Toplam: "
                f"{format_money(record['total_price'])}"
            )
        )

        self.detail_badge.set_status(
            record["status"]
        )

        self.set_button_states()

        self.controls.reveal(self.detail_card)

    # Rezervasyonu güncelle
    def update_reservation(self):
        if not self.service.is_admin():
            self.show_error("Yonetici yetkisi gerekli.")
            return

        record = self.records.get(
            self.selected_id
        )

        if record is None:
            self.show_error(
                "Önce rezervasyon seçiniz."
            )
            return

        if record["status"] != "active":
            self.show_error(
                "İptal edilen rezervasyon güncellenemez."
            )
            return

        try:
            data = {
                key: entry.get().strip()
                for key, entry in self.entries.items()
            }

            data["guest_count"] = int(
                data["guest_count"]
            )

            self.service.update_reservation(
                reservation_id=self.selected_id,
                **data
            )

            if self.refresh():
                messagebox.showinfo(
                    "Başarılı",
                    "Rezervasyon güncellendi.",
                    parent=self
                )

        except (HotelError, ValueError) as error:
            self.show_error(error)

    # Rezervasyonu iptal et
    def cancel(self):
        if not self.service.is_admin():
            self.show_error("Yonetici yetkisi gerekli.")
            return

        record = self.records.get(
            self.selected_id
        )

        if record is None:
            self.show_error(
                "Önce rezervasyon seçiniz."
            )
            return

        if record["status"] != "active":
            self.show_error(
                "Bu rezervasyon zaten iptal edilmiş."
            )
            return

        confirmed = messagebox.askyesno(
            "İptal Onayı",
            f"{self.selected_id} numaralı rezervasyon "
            "iptal edilsin mi?",
            default="no",
            parent=self
        )

        if not confirmed:
            return

        try:
            self.service.cancel_reservation(
                reservation_id=self.selected_id
            )

            self.refresh()

        except (HotelError, ValueError) as error:
            self.show_error(error)

    # Seçimi kaldır, formu temizle
    def clear(self):
        self.selected_id = None

        for entry in self.entries.values():
            entry.config(state="normal")
            entry.delete(0, "end")

        self.table.selection_remove(
            *self.table.selection()
        )

        self.detail_label.config(
            text="Detayları görmek için bir rezervasyon seçiniz."
        )

        self.detail_badge.set_status(None)

        self.set_button_states()

    def show_all(self):
        self.search_entry.delete(0, "end")
        self.status_filter.set("Tümü")
        self.refresh()

    def show_error(self, error):
        messagebox.showerror(
            "Hata", str(error), parent=self
        )