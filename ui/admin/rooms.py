from decimal import Decimal, InvalidOperation
from tkinter import ttk, messagebox
from core.exceptions import HotelError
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

        # Oda bilgileri
        form = ttk.LabelFrame(self, text="Oda Bilgileri", style="Card.TLabelframe", padding=8)
        form.pack(fill="x", pady=5)

        fields = ["Oda Numarası", "Oda Türü", "Kapasite", "Gecelik Fiyat"]

        for i, title in enumerate(fields):
            form.columnconfigure(i, weight=1)
            ttk.Label(form, text=title, style="CardBody.TLabel").grid(row=0, column=i)

        self.room_number = ttk.Entry(form, width=10)
        self.room_type = ttk.Combobox(
            form, values=list(self.ROOM_TYPES),
            state="readonly", width=12
        )
        self.capacity = ttk.Entry(form, width=8)
        self.price = ttk.Entry(form, width=12)

        self.entries = [
            self.room_number, self.room_type,
            self.capacity, self.price
        ]

        for i, entry in enumerate(self.entries):
            entry.grid(
                row=1, column=i,
                padx=4, pady=5, sticky="ew"
            )

        self.room_type.current(0)

        # İşlem butonları
        buttons = ttk.Frame(self)
        buttons.pack(fill="x", pady=6)

        actions = [
            ("Oda Ekle", self.add_room, "Primary.TButton"),
            ("Güncelle", self.update_room, "Secondary.TButton"),
            ("Temizle", self.clear_form, "Secondary.TButton"),
            ("Oda Sil", self.delete_room, "Danger.TButton")
        ]

        for title, command, style in actions:
            ttk.Button(
                buttons, text=title, command=command, style=style
            ).pack(side="right" if style == "Danger.TButton" else "left", padx=3)

        # Durum bilgisi
        self.status = ttk.Label(self, style="Status.TLabel")
        self.status.pack(side="bottom", anchor="w", pady=5)

        # Oda tablosu
        frame = ttk.Frame(self, style="Card.TFrame", padding=4)
        frame.pack(fill="both", expand=True)

        frame.columnconfigure(0, weight=1)
        frame.rowconfigure(0, weight=1)

        columns = ("number", "type", "capacity", "price")

        self.table = ttk.Treeview(
            frame, columns=columns, show="headings",
            selectmode="browse", style="App.Treeview",
            height=6, takefocus=True
        )

        for column, title in zip(columns, fields):
            anchor = {"number": "w", "type": "w", "price": "e"}.get(column, "center")
            self.table.heading(column, text=title, anchor=anchor)
            self.table.column(column, width=140, anchor=anchor)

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

        self.table.bind("<<TreeviewSelect>>", self.select_room)

        self.refresh()

    # Odaları listele
    def refresh(self):
        try:
            rooms = self.service.list_rooms()
            self.rooms = {str(r["room_number"]): r for r in rooms}

            self.table.delete(*self.table.get_children())

            names = {v: k for k, v in self.ROOM_TYPES.items()}

            for room in rooms:
                self.table.insert("", "end", values=(
                    room["room_number"],
                    names.get(room["room_type"], room["room_type"]),
                    room["capacity"],
                    format_money(room["nightly_price"])
                ))

            self.status.config(
                text=f"Toplam {len(rooms)} oda bulunmaktadır."
            )

        except (HotelError, ValueError) as error:
            self.status.config(text="Odalar alınamadı.")
            self.show_error(error)

    # Form bilgilerini al
    def get_form_data(self):
        try:
            price = Decimal(
                self.price.get().strip().replace(",", ".")
            )
        except InvalidOperation:
            raise ValueError("Gecelik fiyat geçerli bir sayı olmalıdır.")

        try:
            capacity = int(self.capacity.get())
        except ValueError:
            raise ValueError("Kapasite tam sayı olmalıdır.")

        return {
            "room_number": self.room_number.get().strip(),
            "room_type": self.ROOM_TYPES[self.room_type.get()],
            "capacity": capacity,
            "nightly_price": price
        }

    # Oda ekle
    def add_room(self):
        try:
            self.service.add_room(**self.get_form_data())
            self.finish("Yeni oda başarıyla eklendi.")
        except (HotelError, ValueError) as error:
            self.show_error(error)

    # Odayı güncelle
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

    # Odayı sil
    def delete_room(self):
        if self.selected_room is None:
            self.show_error("Önce bir oda seçiniz.")
            return

        if messagebox.askyesno(
            "Onay", f"{self.selected_room} numaralı oda silinsin mi?",
            parent=self
        ):
            try:
                self.service.delete_room(
                    room_number=self.selected_room
                )
                self.finish("Oda başarıyla silindi.")
            except (HotelError, ValueError) as error:
                self.show_error(error)

    # Seçilen odayı forma aktar
    def select_room(self, event=None):
        selection = self.table.selection()

        if not selection:
            return

        number = str(self.table.item(selection[0], "values")[0])
        room = self.rooms[number]

        self.clear_form(False)
        self.selected_room = number

        self.room_number.insert(0, number)
        self.room_number.config(state="readonly")

        for name, value in self.ROOM_TYPES.items():
            if value == room["room_type"]:
                self.room_type.set(name)

        self.capacity.insert(0, str(room["capacity"]))
        self.price.insert(0, str(room["nightly_price"]))

    # Formu temizle
    def clear_form(self, clear_selection=True):
        self.selected_room = None
        self.room_number.config(state="normal")

        for entry in [self.room_number, self.capacity, self.price]:
            entry.delete(0, "end")

        self.room_type.current(0)

        if clear_selection:
            self.table.selection_remove(*self.table.selection())
            self.room_number.focus_set()

    def finish(self, message):
        self.clear_form()
        self.refresh()
        messagebox.showinfo("Başarılı", message, parent=self)

    def show_error(self, error):
        messagebox.showerror("Hata", str(error), parent=self)
