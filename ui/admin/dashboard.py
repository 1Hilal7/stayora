from datetime import date, timedelta
from tkinter import ttk, messagebox

from core.exceptions import HotelError
from ui.components import (
    Card, KPICard, ScrollableFrame,
    StatusBadge
)
from ui.charts import OccupancyDonut, WeeklyOccupancyChart
from ui.theme import COLORS
from ui.admin.utils import format_money


class DashboardPage(ttk.Frame):

    METRICS = {
        "total_rooms": "Toplam Oda",
        "occupied_rooms": "Dolu Oda",
        "available_rooms": "Müsait Oda",
        "active_reservations": "Aktif Rezervasyon",
        "total_customers": "Benzersiz Müşteri",
        "total_revenue": "Aktif Rezervasyon Tutarı"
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
        self.values = {}
        self.metric_cards = {}

        self.build_filters()

        self.status_label = ttk.Label(
            self, style="Status.TLabel"
        )
        self.status_label.pack(
            side="bottom", anchor="w", pady=4
        )

        self.scroller = ScrollableFrame(self)
        self.scroller.pack(fill="both", expand=True)

        self.body = self.scroller.content
        self.body.columnconfigure(0, weight=1)

        self.build_metrics()
        self.build_charts()
        self.build_operations()

        self.refresh()

    # Tarih seçimi ve yenileme
    def build_filters(self):
        filters = ttk.Frame(
            self, style="Card.TFrame", padding=8
        )
        filters.pack(fill="x", pady=(0, 8))
        ttk.Label(
            filters, text="Tarih (YYYY-MM-DD)", style="CardBody.TLabel"
        ).grid(row=0, column=0, sticky="w", padx=4)

        self.date_entry = ttk.Entry(
            filters, width=14
        )
        self.date_entry.grid(
            row=0, column=1, padx=8
        )
        self.date_entry.insert(
            0, date.today().isoformat()
        )

        refresh_button = ttk.Button(
            filters,
            text="Yenile",
            command=self.refresh,
            style="Primary.TButton"
        )
        refresh_button.grid(
            row=0, column=2
        )

        self.date_entry.bind(
            "<Return>", lambda event: self.refresh()
        )

        refresh_button.bind(
            "<Return>", lambda event: refresh_button.invoke()
        )

    # Altı istatistik kartı
    def build_metrics(self):
        cards = ttk.Frame(self.body)
        cards.grid(
            row=0, column=0, sticky="ew"
        )

        for column in range(3):
            cards.columnconfigure(
                column, weight=1, uniform="kpi"
            )

        for index, (key, title) in enumerate(
            self.METRICS.items()
        ):
            card = KPICard(cards, title, "—")
            if key == "total_revenue":
                card.value_label.configure(style="Section.TLabel")

            card.grid(
                row=index // 3,
                column=index % 3,
                sticky="nsew",
                padx=4, pady=4
            )

            self.metric_cards[key] = card
            self.values[key] = card.value_label

    # Haftalık ve günlük grafikler
    def build_charts(self):
        charts = ttk.Frame(self.body)
        charts.grid(
            row=1, column=0,
            sticky="ew", pady=8
        )

        charts.columnconfigure(0, weight=3)
        charts.columnconfigure(1, weight=2)

        weekly_card = Card(
            charts, "Haftalık Doluluk (%)"
        )
        weekly_card.grid(
            row=0, column=0,
            sticky="nsew", padx=4
        )

        self.weekly_chart = WeeklyOccupancyChart(
            weekly_card.content,
            width=360, height=220
        )
        self.weekly_chart.pack(
            fill="both", expand=True
        )

        daily_card = Card(
            charts, "Günlük Doluluk"
        )
        daily_card.grid(
            row=0, column=1,
            sticky="nsew", padx=4
        )

        self.occupancy_label = ttk.Label(
            daily_card.content,
            text="—",
            style="Metric.TLabel"
        )
        self.occupancy_label.pack(anchor="w")

        self.donut_chart = OccupancyDonut(
            daily_card.content,
            width=240, height=180
        )
        self.donut_chart.pack(
            fill="both", expand=True
        )

        self.donut_note = ttk.Label(
            daily_card.content,
            style="CardMuted.TLabel"
        )
        self.donut_note.pack(anchor="w")

    # Oda haritası ve operasyon bilgileri
    def build_operations(self):
        operations = ttk.Frame(self.body)
        operations.grid(
            row=2, column=0,
            sticky="ew", pady=(0, 8)
        )

        operations.columnconfigure(0, weight=3)
        operations.columnconfigure(1, weight=2)

        room_card = Card(
            operations, "Oda Durum Haritası"
        )
        room_card.grid(
            row=0, column=0,
            sticky="nsew", padx=4
        )

        legend = ttk.Frame(
            room_card.content,
            style="Card.TFrame",
            borderwidth=0
        )
        legend.pack(fill="x", pady=8)

        StatusBadge(
            legend, "occupied"
        ).pack(side="left", padx=4)

        StatusBadge(
            legend, "available"
        ).pack(side="left", padx=4)

        self.room_map = ttk.Frame(
            room_card.content,
            style="Card.TFrame",
            borderwidth=0
        )
        self.room_map.pack(fill="x")

        self.room_map.columnconfigure(
            (0, 1, 2), weight=1, uniform="rooms"
        )

        movement_card = Card(
            operations, "Günlük Hareketler"
        )
        movement_card.grid(
            row=0, column=1,
            sticky="nsew", padx=4
        )

        self.movement_label = ttk.Label(
            movement_card.content,
            style="CardBody.TLabel",
            justify="left"
        )
        movement_card.content.bind(
            "<Configure>", lambda event: self.movement_label.configure(wraplength=max(1, event.width))
        )
        self.movement_label.pack(
            anchor="w", pady=8
        )

        ttk.Separator(
            movement_card.content
        ).pack(fill="x", pady=8)

        ttk.Label(
            movement_card.content,
            text="Yaklaşan Girişler",
            style="Section.TLabel"
        ).pack(anchor="w")

        self.upcoming_frame = ttk.Frame(
            movement_card.content,
            style="Card.TFrame",
            borderwidth=0
        )
        self.upcoming_frame.pack(fill="x")

    # Gerçek odaları haritaya yerleştir
    def render_rooms(self, daily):
        for widget in self.room_map.winfo_children():
            widget.destroy()

        rooms = [
            (room, "occupied")
            for room in daily["occupied_rooms"]
        ] + [
            (room, "available")
            for room in daily["available_rooms"]
        ]

        rooms.sort(
            key=lambda item: item[0]["room_number"]
        )

        if not rooms:
            ttk.Label(
                self.room_map,
                text="Oda kaydı yok.",
                style="CardBody.TLabel"
            ).grid(row=0, column=0)
            return

        for index, (room, status) in enumerate(rooms):
            tile = ttk.Frame(
                self.room_map,
                padding=8,
                style="Card.TFrame"
            )

            tile.grid(
                row=index // 3,
                column=index % 3,
                sticky="nsew",
                padx=3, pady=3
            )

            ttk.Label(
                tile,
                text=room["room_number"],
                style="Quote.CardBody.TLabel"
            ).pack(anchor="w")

            ttk.Label(
                tile,
                text=self.ROOM_TYPES.get(
                    room["room_type"],
                    room["room_type"]
                ),
                style="CardMuted.TLabel",
                wraplength=90
            ).pack(anchor="w")

            StatusBadge(
                tile, status
            ).pack(anchor="w", pady=(4, 0))

    # Yaklaşan gerçek rezervasyonlar
    def render_upcoming(self, records):
        for widget in self.upcoming_frame.winfo_children():
            widget.destroy()

        if not records:
            ttk.Label(
                self.upcoming_frame,
                text="Yaklaşan giriş bulunamadı.",
                style="CardMuted.TLabel",
                wraplength=180
            ).pack(anchor="w", pady=8)
            return

        for record in records[:5]:
            name = (
                record["first_name"]
                + " "
                + record["last_name"]
            )

            ttk.Label(
                self.upcoming_frame,
                text=name,
                style="Quote.CardBody.TLabel",
                wraplength=180
            ).pack(anchor="w", pady=(8, 0))

            ttk.Label(
                self.upcoming_frame,
                text=(
                    record["check_in"]
                    + "\nOda: "
                    + record["room_number"]
                    + " | "
                    + record["reservation_id"]
                ),
                style="CardMuted.TLabel",
                wraplength=180
            ).pack(anchor="w")

    # Tüm görünümü aynı tarihe göre yenile
    def refresh(self):
        try:
            selected = date.fromisoformat(
                self.date_entry.get().strip()
            )
            selected_text = selected.isoformat()

            if self.date_entry.get().strip() != selected_text:
                raise ValueError(
                    "Tarihi YYYY-MM-DD biçiminde giriniz."
                )

            data = self.service.get_dashboard(
                date=selected_text
            )

            daily = self.service.get_daily_status(
                date=selected_text
            )

            records = self.service.list_reservations()

            weekly = []

            for offset in range(-3, 4):
                day = selected + timedelta(days=offset)

                if offset == 0:
                    rate = daily["occupancy_rate"]
                else:
                    rate = self.service.get_daily_status(
                        date=day.isoformat()
                    )["occupancy_rate"]

                weekly.append((
                    day.strftime("%d/%m"),
                    rate,
                    COLORS["accent"] if offset == 0
                    else COLORS["navy"]
                ))

            active = [
                record for record in records
                if record["status"] == "active"
            ]

            arrivals = [
                record for record in active
                if record["check_in"] == selected_text
            ]

            departures = [
                record for record in active
                if record["check_out"] == selected_text
            ]

            upcoming = sorted(
                [
                    record for record in active
                    if record["check_in"] >= selected_text
                ],
                key=lambda record: (
                    record["check_in"],
                    record["reservation_id"]
                )
            )

            for key, card in self.metric_cards.items():
                value = data[key]

                if key == "total_revenue":
                    value = format_money(value)

                card.set_data(
                    self.METRICS[key], str(value)
                )

            self.occupancy_label.config(
                text=f"%{data['occupancy_rate']:.1f}"
                .replace(".", ",")
            )

            self.donut_chart.set_data([
                (
                    "Dolu",
                    data["occupied_rooms"],
                    COLORS["success"]
                ),
                (
                    "Müsait",
                    data["available_rooms"],
                    COLORS["accent-soft"]
                )
            ])

            self.donut_note.config(
                text="Oda kaydı yok."
                if data["total_rooms"] == 0
                else ""
            )

            self.weekly_chart.set_data(weekly)

            self.render_rooms(daily)
            self.render_upcoming(upcoming)

            people = sum(guest["guest_count"] for guest in daily["guests"])
            self.movement_label.config(
                text=(
                    f"Giriş: {len(arrivals)}\n"
                    f"Çıkış: {len(departures)}\n"
                    f"Konaklayan kişi: {people}\n"
                    f"Konaklayan rezervasyon: {len(daily['guests'])}"
                )
            )

            self.status_label.config(
                text="Bilgiler güncellendi.",
                style="Success.Status.TLabel"
            )

        except (
            HotelError, ValueError,
            OverflowError, NotImplementedError
        ) as error:

            for label in self.values.values():
                label.config(text="—")

            self.occupancy_label.config(text="—")
            self.weekly_chart.set_data([])
            self.donut_chart.set_data([])
            self.donut_note.config(
                text="Veri alınamadı."
            )

            for frame in (
                self.room_map, self.upcoming_frame
            ):
                for widget in frame.winfo_children():
                    widget.destroy()

                ttk.Label(
                    frame,
                    text="Veri alınamadı.",
                    style="CardMuted.TLabel"
                ).pack(anchor="w")

            self.movement_label.config(
                text="Veri alınamadı."
            )

            self.status_label.config(
                text="Bilgiler alınamadı.",
                style="Danger.Status.TLabel"
            )

            messagebox.showerror(
                "Bilgiler alınamadı",
                str(error),
                parent=self
            )