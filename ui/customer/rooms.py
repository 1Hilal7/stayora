from datetime import date
from tkinter import messagebox, ttk
from core.exceptions import HotelError


class RoomsPage(ttk.Frame):
    """Show the room list in the customer panel."""

    def __init__(self, parent, service):
        super().__init__(parent, padding=16)
        self.service = service
        self.columnconfigure(0, weight=1)
        self.rowconfigure(0, weight=1)

        self.table = ttk.Treeview(
            self,
            columns=("number", "type", "capacity", "price"),
            show="headings",
            style="App.Treeview",
        )
        self.table.heading("number", text="Oda Numarası")
        self.table.heading("type", text="Oda Türü")
        self.table.heading("capacity", text="Kapasite")
        self.table.heading("price", text="Gecelik Fiyat")
        self.table.grid(row=0, column=0, sticky="nsew")

        vertical_scroll = ttk.Scrollbar(
            self, orient="vertical", command=self.table.yview
        )
        vertical_scroll.grid(row=0, column=1, sticky="ns")

        horizontal_scroll = ttk.Scrollbar(
            self, orient="horizontal", command=self.table.xview
        )
        horizontal_scroll.grid(row=1, column=0, sticky="ew")

        self.table.configure(
            yscrollcommand=vertical_scroll.set,
            xscrollcommand=horizontal_scroll.set,
        )
        self.status = ttk.Label(self)
        self.status.grid(row=2, column=0, sticky="w", pady=(8, 0))

    def refresh(self):
        for row_id in self.table.get_children():
            self.table.delete(row_id)

        self.status.configure(text="")
        try:
            rooms = self.service.list_rooms()
        except NotImplementedError:
            self.status.configure(text="Oda listeleme geliştirme aşamasında.")
            return
        except HotelError as error:
            messagebox.showerror("İşlem tamamlanamadı", str(error), parent=self)
            return

        self.show_rooms(rooms)

    def show_rooms(self, rooms, empty_message="Gösterilecek oda yok."):
        if not rooms:
            self.status.configure(text=empty_message)
            return

        room_types = {
            "single": "Tek Kişilik",
            "double": "Çift Kişilik",
            "family": "Aile",
            "suite": "Suit",
        }
        for room in rooms:
            nightly_price = f"{room['nightly_price']:,.2f}".translate(
                str.maketrans(",.", ".,")
            )
            self.table.insert(
                "",
                "end",
                values=(
                    room["room_number"],
                    room_types[room["room_type"]],
                    room["capacity"],
                    f"{nightly_price} TL",
                ),
            )
class RoomSearchPage(ttk.Frame):
    """Collect the dates and guest count for a room search."""

    def __init__(self, parent, service, on_room_selected):
        super().__init__(parent, padding=16)
        self.service = service
        self.on_room_selected = on_room_selected

        ttk.Label(self, text="Giriş tarihi (YYYY-MM-DD)").grid(
            row=0, column=0, sticky="w"
        )
        self.check_in_entry = ttk.Entry(self, width=22)
        self.check_in_entry.grid(
            row=1, column=0, sticky="w", padx=(0, 16), pady=(8, 0)
        )

        ttk.Label(self, text="Çıkış tarihi (YYYY-MM-DD)").grid(
            row=0, column=1, sticky="w"
        )
        self.check_out_entry = ttk.Entry(self, width=22)
        self.check_out_entry.grid(
            row=1, column=1, sticky="w", padx=(0, 16), pady=(8, 0)
        )

        ttk.Label(self, text="Kişi sayısı").grid(
            row=0, column=2, sticky="w"
        )
        self.guest_count_entry = ttk.Entry(self, width=10)
        self.guest_count_entry.grid(
            row=1, column=2, sticky="w", pady=(8, 0)
        )
        ttk.Button(
            self,
            text="Oda Ara",
            command=self.search,
            style="Primary.TButton",
        ).grid(row=1, column=3, sticky="w", padx=(16, 0), pady=(8, 0))

        self.search_status = ttk.Label(self)
        self.search_status.grid(
            row=2, column=0, columnspan=4, sticky="w", pady=(16, 0)
        )
        self.columnconfigure(4, weight=1)
        self.rowconfigure(3, weight=1)
        self.results = RoomsPage(self, service)
        self.reserve_button = ttk.Button(
            self,
            text="Seçilen Odayla Devam Et",
            command=self.reserve_selected_room,
            style="Primary.TButton",
        )

    def search(self):
        self.results.grid_remove()
        self.reserve_button.grid_remove()
        self.search_status.configure(text="")
        check_in_text = self.check_in_entry.get().strip()
        check_out_text = self.check_out_entry.get().strip()

        try:
            check_in = date.fromisoformat(check_in_text)
            check_out = date.fromisoformat(check_out_text)
            if (
                check_in.isoformat() != check_in_text
                or check_out.isoformat() != check_out_text
            ):
                raise ValueError
        except ValueError:
            self.search_status.configure(
                text="Tarihleri YYYY-MM-DD biçiminde girin."
            )
            return

        if check_out <= check_in:
            self.search_status.configure(
                text="Çıkış tarihi giriş tarihinden sonra olmalı."
            )
            return

        try:
            guest_count = int(self.guest_count_entry.get().strip())
            if guest_count < 1:
                raise ValueError
        except ValueError:
            self.search_status.configure(
                text="Kişi sayısını 1 veya daha büyük bir tam sayı olarak girin."
            )
            return

        try:
            rooms = self.service.find_available_rooms(
                check_in=check_in.isoformat(),
                check_out=check_out.isoformat(),
                guest_count=guest_count,
            )
        except NotImplementedError:
            self.search_status.configure(text="Uygun oda arama geliştirme aşamasında.")
            return
        except HotelError as error:
            messagebox.showerror("İşlem tamamlanamadı", str(error), parent=self)
            return

        for row_id in self.results.table.get_children():
            self.results.table.delete(row_id)
        self.results.status.configure(text="")
        self.results.show_rooms(rooms, empty_message="Uygun oda bulunamadı.")
        self.results.grid(
            row=3, column=0, columnspan=5, sticky="nsew", pady=(16, 0)
        )
        if rooms:
            self.result_rooms = rooms
            self.result_stay = (
                check_in.isoformat(),
                check_out.isoformat(),
                guest_count,
            )
            self.reserve_button.grid(row=4, column=0, columnspan=5, sticky="w")

    def invalidate_results(self):
        had_results = bool(self.results.winfo_manager())

        for row_id in self.results.table.get_children():
            self.results.table.delete(row_id)

        self.results.grid_remove()
        self.reserve_button.grid_remove()
        self.result_rooms = []
        self.result_stay = None

        if had_results:
            self.search_status.configure(
                text="Uygun odaları görmek için yeniden arayın."
            )

    def reserve_selected_room(self):
        selected_rows = self.results.table.selection()
        if not selected_rows:
            self.search_status.configure(
                text="Devam etmek için tablodan bir oda seçin."
            )
            return

        row_index = self.results.table.index(selected_rows[0])
        room = self.result_rooms[row_index]
        self.search_status.configure(text="")
        self.on_room_selected(room["room_number"], *self.result_stay)
