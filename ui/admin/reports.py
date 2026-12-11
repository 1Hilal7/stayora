from datetime import date
from tkinter import ttk, messagebox

from core.exceptions import HotelError
from ui.components import (
    Card, KPICard, DonutChart, BarChart,
    ScrollableFrame
)
from ui.charts import OccupancyDonut
from ui.theme import COLORS
from ui.admin.utils import format_money


class DailyStatusPage(ttk.Frame):

    ROOM_TYPES = {
        "single": "Tek Kişilik",
        "double": "Çift Kişilik",
        "family": "Aile",
        "suite": "Suit"
    }

    def __init__(self, parent, service):
        super().__init__(parent)

        self.service = service

        self.build_filters()
        self.build_metrics()

        self.summary = ttk.Label(
            self, style="Status.TLabel"
        )
        self.summary.pack(
            side="bottom", anchor="w", pady=4
        )

        self.build_chart()
        self.build_table()
        self.refresh()

    # Tarih seçimi
    def build_filters(self):
        filters = ttk.Frame(
            self, style="Card.TFrame", padding=8
        )
        filters.pack(fill="x", pady=(0, 8))

        ttk.Label(
            filters,
            text="Tarih (YYYY-MM-DD)",
            style="CardBody.TLabel"
        ).pack(side="left", padx=4)

        self.date_entry = ttk.Entry(
            filters, width=14
        )
        self.date_entry.pack(side="left", padx=4)

        self.date_entry.insert(
            0, date.today().isoformat()
        )

        button = ttk.Button(
            filters,
            text="Yenile",
            command=self.refresh,
            style="Primary.TButton"
        )
        button.pack(side="left", padx=8)

        self.date_entry.bind(
            "<Return>", self.refresh
        )
        button.bind("<Return>", self.refresh)

    # Günlük istatistik kartları
    def build_metrics(self):
        cards = ttk.Frame(self)
        cards.pack(fill="x", pady=(0, 8))

        for column in range(4):
            cards.columnconfigure(
                column, weight=1, uniform="daily"
            )

        self.occupied_card = KPICard(
            cards, "Dolu Oda", "—"
        )
        self.available_card = KPICard(
            cards, "Müsait Oda", "—"
        )
        self.rate_card = KPICard(
            cards, "Doluluk", "—"
        )
        self.guests_card = KPICard(
            cards, "Konaklayan Kişi", "—"
        )

        for index, card in enumerate([
            self.occupied_card,
            self.available_card,
            self.rate_card,
            self.guests_card
        ]):
            card.configure(padding=8)

            card.grid(
                row=0, column=index,
                sticky="nsew", padx=4
            )

    # Doluluk grafiği
    def build_chart(self):
        card = Card(
            self, "Günlük Doluluk Dağılımı"
        )
        card.configure(padding=8)
        card.pack(fill="x", pady=(0, 8))

        self.donut_chart = OccupancyDonut(
            card.content,
            width=320,
            height=130
        )
        self.donut_chart.pack(fill="x")

        self.chart_note = ttk.Label(
            card.content,
            style="CardMuted.TLabel"
        )
        self.chart_note.pack(anchor="w")

    # Oda ve misafir tablosu
    def build_table(self):
        frame = ttk.Frame(
            self, style="Card.TFrame", padding=4
        )
        frame.pack(fill="both", expand=True)

        frame.columnconfigure(0, weight=1)
        frame.rowconfigure(0, weight=1)

        headings = [
            ("room", "Oda No", 80),
            ("type", "Oda Türü", 125),
            ("status", "Durum", 100),
            ("customer", "Konaklayan Misafir", 180),
            ("guests", "Kişi", 60)
        ]

        self.table = ttk.Treeview(
            frame,
            columns=[item[0] for item in headings],
            show="headings",
            style="App.Treeview",
            height=4,
            takefocus=True
        )

        for key, title, width in headings:
            self.table.heading(key, text=title)

            self.table.column(
                key,
                width=width,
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
            "occupied",
            foreground=COLORS["success"]
        )

        self.table.tag_configure(
            "available",
            foreground=COLORS["navy"]
        )

    # Seçilen tarihteki gerçek verileri getir
    def refresh(self, event=None):
        try:
            selected = self.date_entry.get().strip()

            if date.fromisoformat(selected).isoformat() != selected:
                raise ValueError(
                    "Tarihi YYYY-MM-DD biçiminde giriniz."
                )

            data = self.service.get_daily_status(
                date=selected
            )

            occupied = data["occupied_rooms"]
            available = data["available_rooms"]
            guests = data["guests"]

            rate = (
                f"{data['occupancy_rate']:.1f}"
                .replace(".", ",")
            )

            guest_count = sum(
                guest["guest_count"]
                for guest in guests
            )

            self.occupied_card.set_data(
                "Dolu Oda", len(occupied)
            )

            self.available_card.set_data(
                "Müsait Oda", len(available)
            )

            self.rate_card.set_data(
                "Doluluk", "%" + rate
            )

            self.guests_card.set_data(
                "Konaklayan Kişi", guest_count
            )

            self.donut_chart.set_data([
                (
                    "Dolu",
                    len(occupied),
                    COLORS["success"]
                ),
                (
                    "Müsait",
                    len(available),
                    COLORS["accent-soft"]
                )
            ])

            self.chart_note.config(
                text="Oda kaydı yok."
                if not occupied and not available
                else ""
            )

            self.table.delete(
                *self.table.get_children()
            )

            # Misafirleri oda numarasına göre grupla
            guests_by_room = {}

            for guest in guests:
                number = guest["room_number"]

                guests_by_room.setdefault(
                    number, []
                ).append(guest)

            rooms = [
                (room, "occupied")
                for room in occupied
            ] + [
                (room, "available")
                for room in available
            ]

            rooms.sort(
                key=lambda item: item[0]["room_number"]
            )

            for room, status in rooms:
                number = room["room_number"]

                room_guests = guests_by_room.get(
                    number, []
                )

                names = ", ".join(
                    guest["first_name"]
                    + " "
                    + guest["last_name"]
                    for guest in room_guests
                )

                count = sum(
                    guest["guest_count"]
                    for guest in room_guests
                )

                self.table.insert(
                    "", "end",
                    iid="room:" + number,
                    values=(
                        number,
                        self.ROOM_TYPES.get(
                            room["room_type"],
                            room["room_type"]
                        ),
                        "Dolu"
                        if status == "occupied"
                        else "Müsait",
                        names or "—",
                        count
                    ),
                    tags=(status,)
                )

            self.summary.config(
                text=(
                    f"Dolu: {len(occupied)} | "
                    f"Müsait: {len(available)} | "
                    f"Doluluk: %{rate}"
                ),
                style="Success.Status.TLabel"
            )

        except (HotelError, ValueError) as error:
            self.occupied_card.set_data(
                "Dolu Oda", "—"
            )
            self.available_card.set_data(
                "Müsait Oda", "—"
            )
            self.rate_card.set_data(
                "Doluluk", "—"
            )
            self.guests_card.set_data(
                "Konaklayan Kişi", "—"
            )

            self.donut_chart.set_data([])
            self.chart_note.config(
                text="Veri alınamadı."
            )

            self.table.delete(
                *self.table.get_children()
            )

            self.summary.config(
                text="Bilgiler alınamadı.",
                style="Danger.Status.TLabel"
            )

            messagebox.showerror(
                "Günlük durum alınamadı",
                str(error),
                parent=self
            )

        return "break"


class ReportsPage(ttk.Frame):

    METRICS = {
        "total_reservations": "Toplam Rezervasyon",
        "active_reservations": "Aktif Rezervasyon",
        "cancelled_reservations": "İptal Edilen",
        "total_revenue": "Aktif Rezervasyon Tutarı"
    }

    def __init__(self, parent, service):
        super().__init__(parent)

        self.service = service
        self.labels = {}
        self.cards = {}

        toolbar = ttk.Frame(self)
        toolbar.pack(fill="x", pady=(0, 8))

        ttk.Label(
            toolbar,
            text="Tüm rezervasyonların özeti",
            style="Subtitle.TLabel"
        ).pack(side="left")

        button = ttk.Button(
            toolbar,
            text="Yenile",
            command=self.refresh,
            style="Primary.TButton"
        )
        button.pack(side="right")
        button.bind("<Return>", self.refresh)

        self.status_label = ttk.Label(
            self, style="Status.TLabel"
        )
        self.status_label.pack(
            side="bottom", anchor="w", pady=4
        )

        self.scroller = ScrollableFrame(self)
        self.scroller.pack(
            fill="both", expand=True
        )

        self.body = self.scroller.content

        self.build_metrics()
        self.build_charts()
        self.build_explanation()

        self.refresh()

    # Rezervasyon istatistikleri
    def build_metrics(self):
        cards = ttk.Frame(self.body)
        cards.pack(fill="x", pady=(0, 8))

        for column in range(2):
            cards.columnconfigure(
                column,
                weight=1,
                uniform="reports"
            )

        for index, (key, title) in enumerate(
            self.METRICS.items()
        ):
            card = KPICard(
                cards, title, "—"
            )

            card.grid(
                row=index // 2,
                column=index % 2,
                sticky="nsew",
                padx=4, pady=4
            )

            self.cards[key] = card
            self.labels[key] = card.value_label

    # Rezervasyon dağılım grafikleri
    def build_charts(self):
        charts = ttk.Frame(self.body)
        charts.pack(fill="x", pady=8)

        charts.columnconfigure(0, weight=1)
        charts.columnconfigure(1, weight=1)

        donut_card = Card(
            charts, "Rezervasyon Dağılımı"
        )
        donut_card.grid(
            row=0, column=0,
            sticky="nsew", padx=4
        )

        self.donut_chart = DonutChart(
            donut_card.content,
            width=260,
            height=220
        )
        self.donut_chart.pack(
            fill="both", expand=True
        )

        bar_card = Card(
            charts, "Rezervasyon Sayıları"
        )
        bar_card.grid(
            row=0, column=1,
            sticky="nsew", padx=4
        )

        self.bar_chart = BarChart(
            bar_card.content,
            width=260,
            height=220
        )
        self.bar_chart.pack(
            fill="both", expand=True
        )

        self.chart_note = ttk.Label(
            self.body,
            style="Subtitle.TLabel"
        )
        self.chart_note.pack(
            anchor="w", padx=4
        )

    # Gelir kavramının açıklaması
    def build_explanation(self):
        card = Card(
            self.body,
            "Rezervasyon Tutarı Hakkında",
            description=(
                "Gösterilen tutar, iptal edilmemiş "
                "rezervasyonların toplam tutarıdır. "
                "Tahsil edilmiş ödeme veya net kâr değildir. "
                "İptal edilen kayıtlar geçmişte korunur."
            )
        )
        card.pack(fill="x", padx=4, pady=8)

    # Gerçek istatistikleri yenile
    def refresh(self, event=None):
        try:
            data = self.service.get_statistics()

            for key, card in self.cards.items():
                value = data[key]

                if key == "total_revenue":
                    value = format_money(value)

                card.set_data(
                    self.METRICS[key],
                    str(value)
                )

            distribution = [
                (
                    "Aktif",
                    data["active_reservations"],
                    COLORS["success"]
                ),
                (
                    "İptal",
                    data["cancelled_reservations"],
                    COLORS["danger"]
                )
            ]

            self.donut_chart.set_data(distribution)
            self.bar_chart.set_data(distribution)

            self.chart_note.config(
                text="Rezervasyon kaydı yok."
                if data["total_reservations"] == 0
                else ""
            )

            self.status_label.config(
                text="İstatistikler güncellendi.",
                style="Success.Status.TLabel"
            )

        except (HotelError, ValueError) as error:
            for key, card in self.cards.items():
                card.set_data(
                    self.METRICS[key], "—"
                )

            self.donut_chart.set_data([])
            self.bar_chart.set_data([])

            self.chart_note.config(
                text="Veri alınamadı."
            )

            self.status_label.config(
                text="İstatistikler alınamadı.",
                style="Danger.Status.TLabel"
            )

            messagebox.showerror(
                "İstatistikler alınamadı",
                str(error),
                parent=self
            )

        return "break"