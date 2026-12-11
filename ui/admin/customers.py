from datetime import date
from tkinter import ttk, messagebox

from core.exceptions import HotelError
from core.validators import normalize_phone
from ui.components import KPICard, Card, StatusBadge
from ui.theme import COLORS
from ui.admin.utils import TableControls


# Rezervasyonun seçilen tarihteki görsel durumu
def customer_status(record, selected_date):
    if record["status"] == "cancelled":
        return "cancelled"

    if selected_date < record["check_in"]:
        return "upcoming"

    if selected_date < record["check_out"]:
        return "staying"

    return "completed"


class CustomersPage(ttk.Frame):

    STATUS_NAMES = {
        "staying": "Konaklıyor",
        "upcoming": "Gelecek",
        "completed": "Tamamlandı",
        "cancelled": "İptal Edildi"
    }

    STATUS_FILTERS = {
        "Tümü": None,
        "Konaklıyor": "staying",
        "Gelecek": "upcoming",
        "Tamamlandı": "completed",
        "İptal Edildi": "cancelled"
    }

    def __init__(self, parent, service):
        super().__init__(parent)

        self.service = service
        self.records = {}
        self.selected_id = None
        self.selected_date = date.today().isoformat()

        self.controls = TableControls(self)
        self.build_metrics()
        self.build_filters()
        self.build_details()

        self.controls.bind_controls()
        self.status_label = ttk.Label(
            self, style="Status.TLabel"
        )
        self.status_label.pack(
            side="bottom", anchor="w", pady=4
        )

        self.build_table()
        self.refresh()

    # Tüm müşterilerin istatistikleri
    def build_metrics(self):
        ttk.Label(
            self.controls.content,
            text="Tüm müşteriler",
            style="Subtitle.TLabel"
        ).pack(anchor="w", pady=(0, 4))

        cards = ttk.Frame(self.controls.content)
        cards.pack(fill="x", pady=(0, 8))

        for column in range(3):
            cards.columnconfigure(
                column, weight=1, uniform="customers"
            )

        self.total_card = KPICard(
            cards, "Benzersiz Müşteri", "—"
        )

        self.staying_card = KPICard(
            cards, "Konaklayan Müşteri", "—"
        )

        self.upcoming_card = KPICard(
            cards, "Gelecek Müşteri", "—"
        )

        for index, card in enumerate([
            self.total_card,
            self.staying_card,
            self.upcoming_card
        ]):
            card.configure(padding=8)
            card.grid(
                row=0, column=index,
                sticky="nsew", padx=4
            )

        self.total_label = self.total_card.value_label

    # Tarih, arama ve durum filtreleri
    def build_filters(self):
        filters = ttk.Frame(
            self.controls.content, style="Card.TFrame", padding=8
        )
        filters.pack(fill="x", pady=(0, 8))

        filters.columnconfigure(0, weight=2)
        filters.columnconfigure(1, weight=1)
        filters.columnconfigure(2, weight=1)

        ttk.Label(
            filters,
            text="Müşteri ara",
            style="CardBody.TLabel"
        ).grid(row=0, column=0, sticky="w")

        self.search_entry = ttk.Entry(
            filters, width=16
        )
        self.search_entry.grid(
            row=1, column=0,
            sticky="ew", padx=(0, 8)
        )

        ttk.Label(
            filters,
            text="Durum",
            style="CardBody.TLabel"
        ).grid(row=0, column=1, sticky="w")

        self.status_filter = ttk.Combobox(
            filters,
            values=list(self.STATUS_FILTERS),
            state="readonly",
            width=12
        )
        self.status_filter.grid(
            row=1, column=1,
            sticky="ew", padx=(0, 8)
        )
        self.status_filter.set("Tümü")

        ttk.Label(
            filters,
            text="Tarih (YYYY-MM-DD)",
            style="CardBody.TLabel"
        ).grid(row=0, column=2, sticky="w")

        self.date_entry = ttk.Entry(
            filters, width=12
        )
        self.date_entry.grid(
            row=1, column=2, sticky="ew"
        )
        self.date_entry.insert(
            0, self.selected_date
        )

        buttons = ttk.Frame(
            filters,
            style="Card.TFrame",
            borderwidth=0
        )
        buttons.grid(
            row=2, column=0,
            columnspan=3, sticky="ew",
            pady=(8, 0)
        )

        self.make_button(
            buttons, "Ara / Yenile",
            self.refresh, "Primary.TButton"
        ).pack(side="left")

        self.make_button(
            buttons, "Tümünü Göster",
            self.show_all, "Secondary.TButton"
        ).pack(side="left", padx=8)

        self.result_label = ttk.Label(
            buttons,
            text="0",
            style="CardBody.TLabel"
        )
        self.result_label.pack(
            side="right", padx=(4, 0)
        )

        ttk.Label(
            buttons,
            text="Listelenen rezervasyon:",
            style="CardMuted.TLabel"
        ).pack(side="right")

        self.search_entry.bind(
            "<Return>", self.refresh
        )
        self.date_entry.bind(
            "<Return>", self.refresh
        )
        self.status_filter.bind(
            "<<ComboboxSelected>>", self.refresh
        )

    # Enter ve Space destekli buton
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

    # Müşteri detay kartı
    def build_details(self):
        self.detail_card = Card(
            self.controls.content, "Müşteri Detayı"
        )
        self.detail_card.configure(padding=8)
        self.detail_card.pack(fill="x", pady=(0, 8))

        self.detail_label = ttk.Label(
            self.detail_card.content,
            text="Detayları görmek için bir kayıt seçiniz.",
            style="CardBody.TLabel",
            justify="left",
            wraplength=600
        )
        self.detail_label.pack(anchor="w")

        self.detail_card.content.bind(
            "<Configure>", self.wrap_details
        )

        self.detail_badge = StatusBadge(
            self.detail_card.content
        )

        self.make_button(
            self.detail_card.content,
            "Seçimi Kaldır",
            self.clear_selection,
            "Secondary.TButton"
        ).pack(anchor="e", pady=(4, 0))

    def wrap_details(self, event):
        self.detail_label.configure(
            wraplength=max(1, event.width - 8)
        )

    # Müşteri tablosu
    def build_table(self):
        frame = ttk.Frame(
            self, style="Card.TFrame", padding=4
        )
        frame.pack(fill="both", expand=True)

        frame.columnconfigure(0, weight=1)
        frame.rowconfigure(0, weight=1)

        headings = [
            ("name", "Ad Soyad", 150),
            ("phone", "Telefon", 130),
            ("room", "Oda No", 80),
            ("check_in", "Giriş Tarihi", 110),
            ("check_out", "Çıkış Tarihi", 110),
            ("guests", "Kişi", 60),
            ("reservation", "Rezervasyon No", 145),
            ("status", "Durum", 120)
        ]

        self.table = ttk.Treeview(
            frame,
            columns=[item[0] for item in headings],
            show="headings",
            selectmode="browse",
            style="App.Treeview",
            height=5,
            takefocus=True
        )

        for key, title, width in headings:
            self.table.heading(key, text=title)
            self.table.column(
                key, width=width,
                minwidth=width,
                anchor="center"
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
            "staying", foreground=COLORS["success"]
        )
        self.table.tag_configure(
            "upcoming", foreground=COLORS["navy"]
        )
        self.table.tag_configure(
            "completed", foreground=COLORS["muted"]
        )
        self.table.tag_configure(
            "cancelled", foreground=COLORS["danger"]
        )

        self.table.bind(
            "<<TreeviewSelect>>", self.select_customer
        )

    # Gerçek müşteri verilerini getir
    def refresh(self, event=None):
        try:
            selected = self.date_entry.get().strip()

            parsed = date.fromisoformat(selected)

            if parsed.isoformat() != selected:
                raise ValueError(
                    "Tarihi YYYY-MM-DD biçiminde giriniz."
                )

            # KPI kartları tüm müşterileri kapsar.
            all_records = self.service.list_customers(
                query=""
            )

            query = self.search_entry.get().strip()

            # Arama sonuçları ayrı alınır.
            if query:
                customers = self.service.list_customers(
                    query=query
                )
            else:
                customers = all_records

            all_phones = set()
            staying_phones = set()
            upcoming_phones = set()

            for record in all_records:
                phone = normalize_phone(
                    record["phone"]
                )

                all_phones.add(phone)

                status = customer_status(
                    record, selected
                )

                if status == "staying":
                    staying_phones.add(phone)

                elif status == "upcoming":
                    upcoming_phones.add(phone)

            selected_filter = self.STATUS_FILTERS[
                self.status_filter.get()
            ]

            filtered = [
                record for record in customers
                if selected_filter is None
                or customer_status(record, selected)
                == selected_filter
            ]

            self.selected_date = selected

            self.clear_selection()
            self.table.delete(
                *self.table.get_children()
            )
            self.records = {}

            for record in filtered:
                rid = record["reservation_id"]
                self.records[rid] = record

                status = customer_status(
                    record, selected
                )

                self.table.insert(
                    "", "end",
                    iid=rid,
                    values=(
                        record["first_name"]
                        + " "
                        + record["last_name"],
                        record["phone"],
                        record["room_number"],
                        record["check_in"],
                        record["check_out"],
                        record["guest_count"],
                        rid,
                        self.STATUS_NAMES[status]
                    ),
                    tags=(status,)
                )

            self.total_card.set_data(
                "Benzersiz Müşteri",
                len(all_phones)
            )

            self.staying_card.set_data(
                "Konaklayan Müşteri",
                len(staying_phones)
            )

            self.upcoming_card.set_data(
                "Gelecek Müşteri",
                len(upcoming_phones)
            )

            self.result_label.config(
                text=str(len(filtered))
            )

            self.status_label.config(
                text=f"{len(filtered)} rezervasyon kaydı listelendi."
                if filtered
                else "Müşteri kaydı bulunamadı.",
                style="Status.TLabel"
            )

        except (HotelError, ValueError) as error:
            self.clear_selection()
            self.table.delete(
                *self.table.get_children()
            )
            self.records = {}

            self.total_card.set_data(
                "Benzersiz Müşteri", "—"
            )
            self.staying_card.set_data(
                "Konaklayan Müşteri", "—"
            )
            self.upcoming_card.set_data(
                "Gelecek Müşteri", "—"
            )
            self.result_label.config(text="—")

            self.status_label.config(
                text="Müşteriler alınamadı.",
                style="Danger.Status.TLabel"
            )

            messagebox.showerror(
                "Müşteriler alınamadı",
                str(error),
                parent=self
            )

    # Seçilen müşteri kaydını göster
    def select_customer(self, event=None):
        selection = self.table.selection()

        if not selection:
            return

        record = self.records.get(selection[0])

        if record is None:
            self.clear_selection()
            return

        self.selected_id = record["reservation_id"]

        status = customer_status(
            record, self.selected_date
        )

        self.detail_label.config(
            text=(
                f"{record['first_name']} "
                f"{record['last_name']} | "
                f"{record['phone']}\n"
                f"Oda: {record['room_number']} | "
                f"{record['guest_count']} kişi\n"
                f"{record['check_in']} — "
                f"{record['check_out']}\n"
                f"Rezervasyon: {record['reservation_id']}"
            )
        )

        self.detail_badge.set_status(status)
        self.detail_badge.pack(
            anchor="w", pady=4
        )

        self.controls.reveal(self.detail_card)

    # Seçimi kaldır
    def clear_selection(self):
        self.selected_id = None

        self.table.selection_remove(
            *self.table.selection()
        )

        self.detail_label.config(
            text="Detayları görmek için bir kayıt seçiniz."
        )

        self.detail_badge.set_status(None)
        self.detail_badge.pack_forget()

    # Arama ve durum filtresini temizle
    def show_all(self):
        self.search_entry.delete(0, "end")
        self.status_filter.set("Tümü")
        self.refresh()