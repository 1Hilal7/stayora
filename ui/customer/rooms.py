from datetime import date
from decimal import Decimal, InvalidOperation
from tkinter import StringVar, messagebox, ttk

from core.exceptions import HotelError
from ui.components import Card, RoomIllustration, ScrollableFrame


ROOM_TYPE_FILTERS = {
    "Tümü": None,
    "Tek Kişilik": "single",
    "Çift Kişilik": "double",
    "Aile": "family",
    "Suit": "suite",
}


def parse_price_limit(text):
    text = text.strip()
    if not text:
        return None

    try:
        amount = Decimal(text.replace(",", "."))
    except InvalidOperation as error:
        raise ValueError from error

    if not amount.is_finite() or amount < 0:
        raise ValueError

    return amount


class RoomsPage(ttk.Frame):
    """Show the room list in the customer panel."""

    def __init__(self, parent, service):
        super().__init__(parent, style="Card.TFrame", padding=8)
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
        for name, width, anchor in (
            ("number", 125, "w"),
            ("type", 150, "w"),
            ("capacity", 100, "center"),
            ("price", 150, "e"),
        ):
            self.table.column(name, width=width, minwidth=80, anchor=anchor)
            self.table.heading(name, anchor=anchor)
        self.table.grid(row=0, column=0, sticky="nsew")

        self.vertical_scroll = ttk.Scrollbar(
            self, orient="vertical", command=self.table.yview
        )
        self.vertical_scroll.grid(row=0, column=1, sticky="ns")

        self.horizontal_scroll = ttk.Scrollbar(
            self, orient="horizontal", command=self.table.xview
        )
        self.horizontal_scroll.grid(row=1, column=0, sticky="ew")

        self.table.configure(
            yscrollcommand=self.vertical_scroll.set,
            xscrollcommand=self.horizontal_scroll.set,
        )
        # Aqua Tk 9 filters Treeview touchpad events by serial number.
        if self.tk.call("tk", "windowingsystem") == "aqua" and self.tk.call(
            "info", "commands", "::tk::PreciseScrollDeltas"
        ):
            self._scroll_pixels = {}
            top = self.winfo_toplevel()
            for sequence in ("<TouchpadScroll>", "<MouseWheel>"):
                def route(event, sequence=sequence):
                    return self._route_scroll(event, sequence)

                self.table.bind(sequence, route)
                binding = top.bind(sequence, route, add="+")
                self.bind("<Destroy>", lambda e, s=sequence, b=binding: top.unbind(s, b),
                          add="+")
        self.status = ttk.Label(self, style="CardMuted.TLabel")
        self.status.grid(row=2, column=0, sticky="w", pady=(8, 0))
        self.room_count = ttk.Label(self, style="CardBody.TLabel")
        self.room_count.grid(row=3, column=0, sticky="w", pady=(8, 0))
        self.catalog_scroller = None

    def _route_scroll(self, event, sequence):
        target = self.winfo_containing(event.x_root, event.y_root)
        if target is self.table:
            if sequence == "<TouchpadScroll>":
                return self._scroll_touchpad(event, self.table)
            if event.widget is self.table:
                return None  # Native Treeview wheel binding runs exactly once.
        elif event.widget is not self.table:
            if sequence == "<TouchpadScroll>" and self.catalog_scroller is not None:
                canvas = self.catalog_scroller.canvas
                while target is not None and target is not canvas:
                    target = target.master
                if target is canvas and event.widget is not canvas:
                    return self._scroll_touchpad(event, canvas)
            return None

        # Forward a misdirected event without moving keyboard focus.
        if target is not None:
            target.event_generate(sequence, delta=event.delta, state=event.state,
                                  x=event.x_root - target.winfo_rootx(),
                                  y=event.y_root - target.winfo_rooty())
        return "break"

    def _scroll_touchpad(self, event, widget):
        dx, dy = self.tk.splitlist(self.tk.call("tk::PreciseScrollDeltas", event.delta))
        if dx and widget is self.table:
            self.table.xview_scroll(-int(dx), "units")
        # Convert fine movement to rows or canvas increments independently.
        dy = int(dy)
        if dy:
            pixels = self._scroll_pixels.get(widget, 0)
            pixels = dy if pixels * dy < 0 else pixels + dy
            if widget is self.table:
                height = int(ttk.Style(self).lookup("App.Treeview", "rowheight"))
            else:
                height = int(widget.cget("yscrollincrement"))
            units = int(pixels / height)
            if units:
                widget.yview_scroll(-units, "units")
            self._scroll_pixels[widget] = pixels - units * height
        return "break"

    def refresh(self):
        self.room_count.configure(text="")
        if self.catalog_scroller is not None:
            self.render_catalog_cards([])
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

        self.room_count.configure(text=f"Toplam {len(rooms)} oda")
        self.show_rooms(rooms, empty_message="Listelenecek oda kaydı bulunmuyor.")
        if self.catalog_scroller is not None:
            self.render_catalog_cards(rooms)

    def enable_catalog_cards(self):
        controls = ttk.Frame(self, style="Card.TFrame")
        controls.grid(row=4, column=0, sticky="w", pady=(8, 0))

        self.view_buttons = {}
        for view, title in (("cards", "Kart"), ("table", "Tablo")):
            button = ttk.Button(
                controls, text=title, command=lambda v=view: self.show_catalog_view(v)
            )
            button.pack(side="left", padx=(0, 8))
            self.view_buttons[view] = button

        self.catalog_scroller = ScrollableFrame(self)
        self.show_catalog_view("table")
        self.catalog_columns = 0
        self.catalog_scroller.content.bind(
            "<Configure>", self.layout_catalog_cards, add="+"
        )

    def show_catalog_view(self, view):
        for name, button in self.view_buttons.items():
            button.configure(style="Primary.TButton" if view == name else "Secondary.TButton")
        if view == "cards":
            self.table.grid_remove()
            self.vertical_scroll.grid_remove()
            self.horizontal_scroll.grid_remove()
            self.catalog_scroller.grid(row=0, column=0, columnspan=2, sticky="nsew")
        else:
            self.catalog_scroller.grid_remove()
            self.table.grid()
            self.vertical_scroll.grid()
            self.horizontal_scroll.grid()

    def render_catalog_cards(self, rooms, on_select=None):
        content = self.catalog_scroller.content
        for widget in content.winfo_children():
            widget.destroy()

        room_types = {
            "single": "Tek Kişilik",
            "double": "Çift Kişilik",
            "family": "Aile",
            "suite": "Suit",
        }
        separators = str.maketrans(",.", ".,")
        for room in rooms:
            price = f"{room['nightly_price']:,.2f}".translate(separators)
            card = Card(
                content,
                f"Oda {room['room_number']} · {room_types[room['room_type']]}",
                value=f"{price} TL / gece",
                description=f"{room['capacity']} kişi",
            )
            RoomIllustration(card.content, room["room_type"]).pack(fill="x")
            if on_select is not None:
                ttk.Button(
                    card.content,
                    text="Odayı Seç",
                    command=lambda room_number=room["room_number"]: on_select(
                        room_number
                    ),
                ).pack(anchor="w", pady=(8, 0))

        self.catalog_columns = 0
        self.layout_catalog_cards()

    def layout_catalog_cards(self, event=None):
        content = self.catalog_scroller.content
        width = event.width if event is not None else content.winfo_width()
        columns = max(1, min(3, width // 340))
        if columns == self.catalog_columns:
            return

        self.catalog_columns = columns
        for column in range(3):
            content.columnconfigure(
                column, weight=int(column < columns), uniform="room_cards"
            )

        for index, card in enumerate(content.winfo_children()):
            row, column = divmod(index, columns)
            card.grid(row=row, column=column, sticky="ew", padx=8, pady=8)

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
        super().__init__(parent)
        self.service = service
        self.on_room_selected = on_room_selected
        self.columnconfigure(0, weight=1)
        self.rowconfigure(3, weight=1)

        criteria = ttk.LabelFrame(
            self, text="Arama kriterleri", style="Card.TLabelframe", padding=8
        )
        criteria.grid(row=0, column=0, sticky="ew")
        criteria.columnconfigure((0, 1, 2), weight=1, uniform="search_fields")
        self.check_in_var = StringVar(master=self)
        self.check_out_var = StringVar(master=self)
        self.guest_count_var = StringVar(master=self)
        self.room_type_var = StringVar(master=self, value="Tümü")
        self.min_price_var = StringVar(master=self)
        self.max_price_var = StringVar(master=self)

        self.check_in_entry = ttk.Entry(
            criteria, width=14, textvariable=self.check_in_var
        )
        self.check_out_entry = ttk.Entry(
            criteria, width=14, textvariable=self.check_out_var
        )
        self.guest_count_entry = ttk.Entry(
            criteria, width=8, textvariable=self.guest_count_var
        )
        for column, (label, entry) in enumerate((
            ("Giriş (YYYY-MM-DD)", self.check_in_entry),
            ("Çıkış (YYYY-MM-DD)", self.check_out_entry),
            ("Kişi sayısı", self.guest_count_entry),
        )):
            ttk.Label(criteria, text=label, style="CardBody.TLabel").grid(
                row=0, column=column, sticky="w", padx=(0, 12)
            )
            entry.grid(row=1, column=column, sticky="ew", padx=(0, 12), pady=(3, 0))

        ttk.Button(
            criteria, text="Oda Ara", command=self.search, style="Primary.TButton"
        ).grid(row=1, column=3, sticky="ew", pady=(3, 0))

        ttk.Label(criteria, text="Oda türü", style="CardBody.TLabel").grid(
            row=2, column=0, sticky="w", pady=(8, 0)
        )
        ttk.Combobox(
            criteria,
            textvariable=self.room_type_var,
            values=tuple(ROOM_TYPE_FILTERS),
            state="readonly",
            width=14,
        ).grid(row=3, column=0, sticky="ew", padx=(0, 12), pady=(3, 0))

        for column, label, variable in (
            (1, "En düşük gecelik fiyat (TL)", self.min_price_var),
            (2, "En yüksek gecelik fiyat (TL)", self.max_price_var),
        ):
            ttk.Label(criteria, text=label, style="CardBody.TLabel").grid(
                row=2, column=column, sticky="w", padx=(0, 12), pady=(8, 0)
            )
            ttk.Entry(criteria, textvariable=variable, width=12).grid(
                row=3, column=column, sticky="ew", padx=(0, 12), pady=(3, 0)
            )

        self.search_status = ttk.Label(self, style="Status.TLabel")
        self.search_status.grid(row=2, column=0, sticky="w", pady=(8, 0))
        self.results = RoomsPage(self, service)
        self.results.enable_catalog_cards()
        # Share the footer with the view selector so results retain their height.
        self.results.room_count.grid_remove()
        self.results.status.grid_remove()
        self.search_status.configure(text="Tarihleri ve kişi sayısını girip Oda Ara düğmesine basın.")
        self.reserve_button = ttk.Button(
            self,
            text="Seçilen Odayla Devam Et",
            command=self.reserve_selected_room,
            style="Primary.TButton",
        )

        for variable in (
            self.check_in_var,
            self.check_out_var,
            self.guest_count_var,
            self.room_type_var,
            self.min_price_var,
            self.max_price_var,
        ):
            variable.trace_add("write", lambda *_: self.invalidate_results())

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
            min_price = parse_price_limit(self.min_price_var.get())
            max_price = parse_price_limit(self.max_price_var.get())
        except ValueError:
            self.search_status.configure(
                text="Gecelik fiyat için sıfır veya pozitif bir sayı girin."
            )
            return

        if min_price is not None and max_price is not None and min_price > max_price:
            self.search_status.configure(
                text="En düşük fiyat, en yüksek fiyattan büyük olamaz."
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

        room_type = ROOM_TYPE_FILTERS[self.room_type_var.get()]
        empty_message = (
            "Bu tarihler ve kişi sayısı için uygun oda yok. "
            "Kriterleri değiştirip yeniden arayın."
        )
        if rooms and (
            room_type is not None or min_price is not None or max_price is not None
        ):
            filtered_rooms = []
            for room in rooms:
                if room_type is not None and room["room_type"] != room_type:
                    continue
                price = Decimal(str(room["nightly_price"]))
                if min_price is not None and price < min_price:
                    continue
                if max_price is not None and price > max_price:
                    continue
                filtered_rooms.append(room)
            rooms = filtered_rooms
            empty_message = "Filtrelere uyan oda yok. Filtreleri değiştirip yeniden arayın."

        for row_id in self.results.table.get_children():
            self.results.table.delete(row_id)
        self.results.status.configure(text="")
        self.results.show_rooms(rooms, empty_message=empty_message)
        self.results.render_catalog_cards(rooms, on_select=self.select_room_from_card)
        if rooms:
            self.results.grid(row=3, column=0, sticky="nsew", pady=(8, 0))
            self.result_rooms = rooms
            self.result_stay = (
                check_in.isoformat(),
                check_out.isoformat(),
                guest_count,
            )
            self.reserve_button.grid(in_=self.results, row=4, column=0, sticky="e", pady=(8, 0))
            self.search_status.configure(text=f"{len(rooms)} uygun oda bulundu.")
        else:
            self.search_status.configure(text=empty_message)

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
        else:
            self.search_status.configure(text="Güncel sonuçları görmek için Oda Ara düğmesine basın.")

    def select_room_from_card(self, room_number):
        table = self.results.table
        for row_id in table.get_children():
            if table.set(row_id, "number") == str(room_number):
                self.results.show_catalog_view("table")
                table.selection_set(row_id)
                table.focus(row_id)
                table.see(row_id)
                table.focus_set()
                return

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