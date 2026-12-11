from decimal import Decimal, InvalidOperation
from tkinter import ttk, messagebox

from core.exceptions import HotelError
from ui.components import KPICard
from ui.admin.utils import format_money


class RoomsPage(ttk.Frame):

    ROOM_TYPES = {
        "Tek Kişilik": "single",
        "Çift Kişilik": "double",
        "Aile": "family",
        "Suit": "suite"
    }

    def __init__(self, parent, service):
        super().__init__(parent)

        self.service = service
        self.selected_room = None
        self.rooms = {}

        self.build_metrics()
        self.build_filters()
        self.build_form()
        self.build_buttons()

        self.status = ttk.Label(
            self, style="Status.TLabel"
        )
        self.status.pack(
            side="bottom", anchor="w", pady=4
        )

        self.build_table()
        self.refresh()

    # Özet kartları
    def build_metrics(self):
        cards = ttk.Frame(self)
        cards.pack(fill="x", pady=(0, 8))

        for column in range(3):
            cards.columnconfigure(
                column, weight=1, uniform="room_cards"
            )

        self.total_card = KPICard(
            cards, "Toplam Oda", "—"
        )

        self.capacity_card = KPICard(
            cards, "Toplam Kapasite", "—"
        )

        self.filtered_card = KPICard(
            cards, "Listelenen Oda", "—"
        )

        for index, card in enumerate([
            self.total_card,
            self.capacity_card,
            self.filtered_card
        ]):
            card.configure(padding=8)
            card.grid(
                row=0, column=index,
                sticky="nsew", padx=4
            )

    # Arama ve filtreleme
    def build_filters(self):
        filters = ttk.Frame(
            self, style="Card.TFrame", padding=8
        )
        filters.pack(fill="x", pady=(0, 8))
        filters.columnconfigure(0, weight=1)
        filters.columnconfigure(1, weight=1)

        ttk.Label(
            filters,
            text="Oda numarası",
            style="CardBody.TLabel"
        ).grid(row=0, column=0, sticky="w")

        self.search_entry = ttk.Entry(
            filters, width=12
        )
        self.search_entry.grid(
            row=1, column=0,
            sticky="ew", padx=(0, 8)
        )

        ttk.Label(
            filters,
            text="Oda türü",
            style="CardBody.TLabel"
        ).grid(row=0, column=1, sticky="w")

        self.type_filter = ttk.Combobox(
            filters,
            values=["Tümü", *self.ROOM_TYPES],
            state="readonly",
            width=12
        )
        self.type_filter.grid(
            row=1, column=1,
            sticky="ew", padx=(0, 8)
        )
        self.type_filter.set("Tümü")

        self.make_button(
            filters, "Ara", self.apply_filters,
            "Primary.TButton"
        ).grid(row=1, column=2, padx=4)

        self.make_button(
            filters, "Tümünü Göster", self.show_all,
            "Secondary.TButton"
        ).grid(row=1, column=3, padx=4)

        self.search_entry.bind(
            "<Return>", self.apply_filters
        )

        self.type_filter.bind(
            "<<ComboboxSelected>>", self.apply_filters
        )

    # Oda ekleme ve düzenleme formu
    def build_form(self):
        form = ttk.LabelFrame(
            self,
            text="Oda Bilgileri",
            style="Card.TLabelframe",
            padding=8
        )
        form.pack(fill="x", pady=(0, 8))

        fields = [
            "Oda Numarası",
            "Oda Türü",
            "Kapasite",
            "Gecelik Fiyat (TL)"
        ]

        for index, title in enumerate(fields):
            form.columnconfigure(index, weight=1)

            ttk.Label(
                form,
                text=title,
                style="CardBody.TLabel"
            ).grid(
                row=0, column=index, sticky="w"
            )

        self.room_number = ttk.Entry(
            form, width=10
        )

        self.room_type = ttk.Combobox(
            form,
            values=list(self.ROOM_TYPES),
            state="readonly",
            width=12
        )

        self.capacity = ttk.Entry(
            form, width=8
        )

        self.price = ttk.Entry(
            form, width=12
        )

        self.entries = [
            self.room_number,
            self.room_type,
            self.capacity,
            self.price
        ]

        for index, entry in enumerate(self.entries):
            entry.grid(
                row=1, column=index,
                sticky="ew", padx=4, pady=4
            )

        self.room_type.current(0)

        self.selection_label = ttk.Label(
            form,
            text="Yeni oda kaydı",
            style="CardMuted.TLabel"
        )
        self.selection_label.grid(
            row=2, column=0,
            columnspan=4, sticky="w", pady=4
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

    # İşlem butonları
    def build_buttons(self):
        buttons = ttk.Frame(self)
        buttons.pack(fill="x", pady=(0, 8))

        self.add_button = self.make_button(
            buttons, "Oda Ekle",
            self.add_room, "Primary.TButton"
        )
        self.add_button.pack(side="left", padx=4)

        self.update_button = self.make_button(
            buttons, "Güncelle",
            self.update_room, "Secondary.TButton"
        )
        self.update_button.pack(side="left", padx=4)

        self.make_button(
            buttons, "Temizle",
            self.clear_form, "Secondary.TButton"
        ).pack(side="left", padx=4)

        self.delete_button = self.make_button(
            buttons, "Oda Sil",
            self.delete_room, "Danger.TButton"
        )
        self.delete_button.pack(side="right", padx=4)

        self.set_button_states()

    # Seçime göre butonları aç veya kapat
    def set_button_states(self):
        selected = self.selected_room is not None

        self.add_button.config(
            state="disabled" if selected else "normal"
        )

        for button in [
            self.update_button, self.delete_button
        ]:
            button.config(
                state="normal" if selected else "disabled"
            )

    # Oda tablosu ve kaydırma çubukları
    def build_table(self):
        frame = ttk.Frame(
            self, style="Card.TFrame", padding=4
        )
        frame.pack(fill="both", expand=True)

        frame.columnconfigure(0, weight=1)
        frame.rowconfigure(0, weight=1)

        columns = (
            "number", "type", "capacity", "price"
        )

        self.table = ttk.Treeview(
            frame,
            columns=columns,
            show="headings",
            selectmode="browse",
            style="App.Treeview",
            height=4,
            takefocus=True
        )

        headings = [
            ("number", "Oda No", 110, "w"),
            ("type", "Oda Türü", 160, "w"),
            ("capacity", "Kapasite", 100, "center"),
            ("price", "Gecelik Fiyat", 160, "e")
        ]

        for key, title, width, anchor in headings:
            self.table.heading(
                key, text=title, anchor=anchor
            )
            self.table.column(
                key, width=width,
                minwidth=width, anchor=anchor
            )

        vertical = ttk.Scrollbar(
            frame, orient="vertical",
            command=self.table.yview,
            takefocus=False
        )

        horizontal = ttk.Scrollbar(
            frame, orient="horizontal",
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

        self.table.config(
            yscrollcommand=vertical.set,
            xscrollcommand=horizontal.set
        )

        self.table.bind(
            "<<TreeviewSelect>>", self.select_room
        )

    # Servisten gerçek oda verilerini al
    def refresh(self):
        try:
            rooms = self.service.list_rooms()

            self.rooms = {
                room["room_number"]: room
                for room in rooms
            }

            self.apply_filters()

        except (HotelError, ValueError) as error:
            self.status.config(
                text="Odalar alınamadı.",
                style="Danger.Status.TLabel"
            )
            self.show_error(error)

    # Arama ve oda türü filtrelerini uygula
    def apply_filters(self, event=None):
        query = self.search_entry.get().strip().casefold()
        selected_type = self.type_filter.get()

        rooms = [
            room for room in self.rooms.values()
            if query in room["room_number"].casefold()
            and (
                selected_type == "Tümü"
                or room["room_type"]
                == self.ROOM_TYPES[selected_type]
            )
        ]

        rooms.sort(
            key=lambda room: room["room_number"]
        )

        selected = self.selected_room

        self.clear_form(False)
        self.table.delete(*self.table.get_children())

        names = {
            value: key
            for key, value in self.ROOM_TYPES.items()
        }

        for room in rooms:
            number = room["room_number"]

            self.table.insert(
                "", "end",
                iid="room:" + number,
                values=(
                    number,
                    names.get(
                        room["room_type"],
                        room["room_type"]
                    ),
                    room["capacity"],
                    format_money(room["nightly_price"])
                )
            )

        self.total_card.set_data(
            "Toplam Oda", len(self.rooms)
        )

        self.capacity_card.set_data(
            "Toplam Kapasite",
            sum(
                room["capacity"]
                for room in self.rooms.values()
            )
        )

        self.filtered_card.set_data(
            "Listelenen Oda", len(rooms)
        )

        if selected is not None:
            row_id = "room:" + selected

            if self.table.exists(row_id):
                self.table.selection_set(row_id)
                self.select_room()

        self.status.config(
            text=f"{len(rooms)} oda listelendi."
            if rooms else "Uygun kayıt bulunamadı.",
            style="Status.TLabel"
        )

        return "break"

    def show_all(self):
        self.search_entry.delete(0, "end")
        self.type_filter.set("Tümü")
        self.refresh()

    # Form verilerini güvenli biçimde al
    def get_form_data(self):
        try:
            price = Decimal(
                self.price.get().strip().replace(",", ".")
            )
        except InvalidOperation:
            raise ValueError(
                "Gecelik fiyat geçerli bir sayı olmalıdır."
            )

        try:
            capacity = int(self.capacity.get())
        except ValueError:
            raise ValueError(
                "Kapasite tam sayı olmalıdır."
            )

        return {
            "room_number": self.room_number.get().strip(),
            "room_type": self.ROOM_TYPES[self.room_type.get()],
            "capacity": capacity,
            "nightly_price": price
        }

    # Yeni oda ekle
    def add_room(self):
        if self.selected_room is not None:
            self.show_error(
                "Yeni oda için önce formu temizleyiniz."
            )
            return

        try:
            self.service.add_room(
                **self.get_form_data()
            )
            self.finish("Yeni oda başarıyla eklendi.")

        except (HotelError, ValueError) as error:
            self.show_error(error)

    # Mevcut odayı güncelle
    def update_room(self):
        if self.selected_room is None:
            self.show_error("Önce bir oda seçiniz.")
            return

        try:
            data = self.get_form_data()
            data["room_number"] = self.selected_room

            self.service.update_room(**data)

            self.finish("Oda bilgileri güncellendi.")

        except (HotelError, ValueError) as error:
            self.show_error(error)

    # Odayı kullanıcı onayıyla sil
    def delete_room(self):
        if self.selected_room is None:
            self.show_error("Önce bir oda seçiniz.")
            return

        confirmed = messagebox.askyesno(
            "Silme Onayı",
            f"{self.selected_room} numaralı oda silinsin mi?",
            default="no",
            parent=self
        )

        if not confirmed:
            return

        try:
            self.service.delete_room(
                room_number=self.selected_room
            )
            self.finish("Oda başarıyla silindi.")

        except (HotelError, ValueError) as error:
            self.show_error(error)

    # Seçilen oda bilgilerini forma aktar
    def select_room(self, event=None):
        selection = self.table.selection()

        if not selection:
            return

        # Oda numarasındaki baştaki sıfırları korur.
        number = selection[0].removeprefix("room:")
        room = self.rooms.get(number)

        if room is None:
            self.clear_form()
            return

        self.clear_form(False)
        self.selected_room = number

        self.room_number.insert(0, number)
        self.room_number.config(state="readonly")

        for name, value in self.ROOM_TYPES.items():
            if value == room["room_type"]:
                self.room_type.set(name)

        self.capacity.insert(
            0, str(room["capacity"])
        )

        self.price.insert(
            0, str(room["nightly_price"])
        )

        self.selection_label.config(
            text=f"Seçili oda: {number}"
        )

        self.set_button_states()

    # Formu yeni kayıt için hazırla
    def clear_form(self, clear_selection=True):
        self.selected_room = None

        self.room_number.config(state="normal")

        for entry in [
            self.room_number,
            self.capacity,
            self.price
        ]:
            entry.delete(0, "end")

        self.room_type.current(0)

        self.selection_label.config(
            text="Yeni oda kaydı"
        )

        if clear_selection:
            self.table.selection_remove(
                *self.table.selection()
            )
            self.room_number.focus_set()

        self.set_button_states()

    def finish(self, message):
        self.clear_form()
        self.refresh()

        messagebox.showinfo(
            "Başarılı", message, parent=self
        )

    def show_error(self, error):
        messagebox.showerror(
            "Hata", str(error), parent=self
        )