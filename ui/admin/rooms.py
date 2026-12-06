from tkinter import ttk, messagebox
from core.exceptions import HotelError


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

        # Oda bilgileri formu
        form = ttk.LabelFrame(self, text="Oda Bilgileri", padding=15)
        form.pack(fill="x", pady=10)

        fields = ["Oda Numarası", "Oda Türü", "Kapasite", "Gecelik Fiyat"]

        for i, title in enumerate(fields):
            form.columnconfigure(i, weight=1)
            ttk.Label(form, text=title).grid(row=0, column=i)

        self.room_number = ttk.Entry(form, width=12)
        self.room_type = ttk.Combobox(
            form, values=list(self.ROOM_TYPES),
            state="readonly", width=14
        )
        self.capacity = ttk.Entry(form, width=10)
        self.price = ttk.Entry(form, width=12)

        self.entries = [
            self.room_number, self.room_type,
            self.capacity, self.price
        ]

        for i, entry in enumerate(self.entries):
            entry.grid(row=1, column=i, padx=5, pady=8, sticky="ew")

        self.room_type.current(0)

        # İşlem butonları
        buttons = ttk.Frame(self)
        buttons.pack(fill="x", pady=10)

        actions = [
            ("Oda Ekle", self.add_room, "Primary.TButton"),
            ("Güncelle", self.update_room, "Secondary.TButton"),
            ("Oda Sil", self.delete_room, "Danger.TButton"),
            ("Temizle", self.clear_form, "Secondary.TButton")
        ]

        for title, command, style in actions:
            ttk.Button(buttons, text=title, command=command,
                       style=style).pack(side="left", padx=5)

        # Oda tablosu
        frame = ttk.Frame(self)
        frame.pack(fill="both", expand=True)

        columns = ("number", "type", "capacity", "price")

        self.table = ttk.Treeview(
            frame, columns=columns, show="headings",
            selectmode="browse", style="App.Treeview"
        )

        for column, title in zip(columns, fields):
            self.table.heading(column, text=title)
            self.table.column(column, width=140, anchor="center")

        vertical = ttk.Scrollbar(
            frame, orient="vertical", command=self.table.yview
        )
        horizontal = ttk.Scrollbar(
            frame, orient="horizontal", command=self.table.xview
        )

        vertical.pack(side="right", fill="y")
        horizontal.pack(side="bottom", fill="x")
        self.table.pack(fill="both", expand=True)

        self.table.config(
            yscrollcommand=vertical.set,
            xscrollcommand=horizontal.set
        )

        self.table.bind("<<TreeviewSelect>>", self.select_room)

        self.status = ttk.Label(self)
        self.status.pack(anchor="w", pady=10)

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
                    self.format_money(room["nightly_price"])
                ))

            self.status.config(text=f"Toplam {len(rooms)} oda bulunmaktadır.")

        except (HotelError, ValueError) as error:
            self.show_error(error)

    # Formdaki bilgileri al
    def get_form_data(self):
        try:
            return {
                "room_number": self.room_number.get().strip(),
                "room_type": self.ROOM_TYPES[self.room_type.get()],
                "capacity": int(self.capacity.get()),
                "nightly_price": float(self.price.get().replace(",", "."))
            }
        except ValueError:
            raise ValueError("Kapasite tam sayı, fiyat sayı olmalıdır.")

    # Yeni oda ekle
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
                self.service.delete_room(room_number=self.selected_room)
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

    # Başarılı işlem sonrası
    def finish(self, message):
        self.clear_form()
        self.refresh()
        messagebox.showinfo("Başarılı", message, parent=self)

    # Para biçimlendirme
    @staticmethod
    def format_money(value):
        return f"{value:,.2f}".replace(",", "X").replace(
            ".", ",").replace("X", ".") + " TL"

    # Hata mesajı
    def show_error(self, error):
        messagebox.showerror("Hata", str(error), parent=self)