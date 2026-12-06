from tkinter import ttk, messagebox
from core.exceptions import HotelError


class CustomersPage(ttk.Frame):

    def __init__(self, parent, service):
        super().__init__(parent)

        self.service = service

        self.columnconfigure(0, weight=1)
        self.rowconfigure(2, weight=1)

        # Müşteri istatistikleri
        cards = ttk.Frame(self)
        cards.grid(
            row=0, column=0,
            sticky="ew", pady=(0, 16)
        )

        cards.columnconfigure(0, weight=1)
        cards.columnconfigure(1, weight=1)

        total_card = ttk.Frame(
            cards, padding=16,
            style="Card.TFrame"
        )
        total_card.grid(
            row=0, column=0,
            sticky="ew", padx=(0, 8)
        )

        ttk.Label(
            total_card,
            text="Toplam Müşteri"
        ).pack(anchor="w")

        self.total_label = ttk.Label(
            total_card,
            text="—",
            style="Title.TLabel"
        )
        self.total_label.pack(anchor="w", pady=8)

        result_card = ttk.Frame(
            cards, padding=16,
            style="Card.TFrame"
        )
        result_card.grid(
            row=0, column=1,
            sticky="ew"
        )

        ttk.Label(
            result_card,
            text="Listelenen Kayıt"
        ).pack(anchor="w")

        self.result_label = ttk.Label(
            result_card,
            text="—",
            style="Title.TLabel"
        )
        self.result_label.pack(anchor="w", pady=8)

        # Müşteri arama alanı
        search = ttk.Frame(self)
        search.grid(
            row=1, column=0,
            sticky="ew", pady=(0, 16)
        )

        search.columnconfigure(1, weight=1)

        ttk.Label(
            search,
            text="Müşteri ara:"
        ).grid(row=0, column=0, padx=(0, 8))

        self.search_entry = ttk.Entry(search)
        self.search_entry.grid(
            row=0, column=1, sticky="ew"
        )

        ttk.Button(
            search,
            text="Ara",
            command=self.refresh,
            style="Primary.TButton"
        ).grid(row=0, column=2, padx=8)

        ttk.Button(
            search,
            text="Tümünü Göster",
            command=self.show_all,
            style="Secondary.TButton"
        ).grid(row=0, column=3)

        self.search_entry.bind(
            "<Return>",
            lambda event: self.refresh()
        )

        # Müşteri tablosu
        table_frame = ttk.Frame(self)
        table_frame.grid(
            row=2, column=0, sticky="nsew"
        )

        table_frame.columnconfigure(0, weight=1)
        table_frame.rowconfigure(0, weight=1)

        headings = [
            ("name", "Ad Soyad", 150),
            ("phone", "Telefon", 120),
            ("room", "Oda No", 80),
            ("check_in", "Giriş Tarihi", 110),
            ("check_out", "Çıkış Tarihi", 110),
            ("guests", "Kişi Sayısı", 80),
            ("reservation", "Rezervasyon No", 140),
            ("status", "Durum", 110)
        ]

        self.table = ttk.Treeview(
            table_frame,
            columns=[item[0] for item in headings],
            show="headings",
            style="App.Treeview"
        )

        for key, title, width in headings:
            self.table.heading(key, text=title)
            self.table.column(
                key, width=width, anchor="center"
            )

        self.table.grid(
            row=0, column=0, sticky="nsew"
        )

        vertical = ttk.Scrollbar(
            table_frame,
            orient="vertical",
            command=self.table.yview
        )
        vertical.grid(
            row=0, column=1, sticky="ns"
        )

        horizontal = ttk.Scrollbar(
            table_frame,
            orient="horizontal",
            command=self.table.xview
        )
        horizontal.grid(
            row=1, column=0, sticky="ew"
        )

        self.table.configure(
            yscrollcommand=vertical.set,
            xscrollcommand=horizontal.set
        )

        self.table.tag_configure(
            "active", foreground="#237A57"
        )

        self.table.tag_configure(
            "cancelled", foreground="#B42318"
        )

        self.status_label = ttk.Label(self, text="")
        self.status_label.grid(
            row=3, column=0,
            sticky="w", pady=12
        )

        self.refresh()

    # Müşteri bilgilerini getirme
    def refresh(self):

        try:
            query = self.search_entry.get().strip()

            customers = self.service.list_customers(
                query=query
            )

            # Toplam müşteri sayısı ortak servisten gelir
            from datetime import date

            dashboard = self.service.get_dashboard(
                date=date.today().isoformat()
            )

            self.total_label.configure(
                text=str(dashboard["total_customers"])
            )

        except (HotelError, ValueError) as error:

            messagebox.showerror(
                "Müşteriler alınamadı",
                str(error),
                parent=self
            )
            return

        for item in self.table.get_children():
            self.table.delete(item)

        for customer in customers:

            status = (
                "Aktif"
                if customer["status"] == "active"
                else "İptal Edildi"
            )

            self.table.insert(
                "",
                "end",
                values=(
                    customer["first_name"] + " "
                    + customer["last_name"],
                    customer["phone"],
                    customer["room_number"],
                    customer["check_in"],
                    customer["check_out"],
                    customer["guest_count"],
                    customer["reservation_id"],
                    status
                ),
                tags=(customer["status"],)
            )

        self.result_label.configure(
            text=str(len(customers))
        )

        self.status_label.configure(
            text=(
                f"{len(customers)} kayıt listelendi."
                if customers
                else "Müşteri kaydı bulunamadı."
            )
        )

    def show_all(self):

        self.search_entry.delete(0, "end")
        self.refresh()
