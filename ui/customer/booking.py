from tkinter import StringVar, messagebox, ttk

from core.exceptions import HotelError


class BookingPage(ttk.Frame):
    """Collect the information needed for a reservation."""

    def __init__(self, parent, service, on_availability_changed):
        super().__init__(parent)
        self.service = service
        self.on_availability_changed = on_availability_changed
        self.columnconfigure((0, 1), weight=1, uniform="booking")
        self.entries = {}
        self.form_variables = {}

        form = ttk.Frame(self)
        form.grid(row=0, column=0, sticky="new", padx=(0, 12))
        groups = (
            (
                "Misafir bilgileri",
                (("first_name", "Ad"), ("last_name", "Soyad"), ("phone", "Telefon")),
            ),
            (
                "Konaklama bilgileri",
                (
                    ("room_number", "Oda numarası"),
                    ("guest_count", "Kişi sayısı"),
                    ("check_in", "Giriş (YYYY-MM-DD)"),
                    ("check_out", "Çıkış (YYYY-MM-DD)"),
                ),
            ),
        )
        for title, fields in groups:
            card = ttk.LabelFrame(
                form, text=title, style="Card.TLabelframe", padding=10
            )
            card.pack(fill="x", pady=(0, 8))
            card.columnconfigure((0, 1), weight=1, uniform="field")
            for index, (name, label) in enumerate(fields):
                row, column = divmod(index, 2)
                gap = (0, 8) if column == 0 else 0
                ttk.Label(card, text=label, style="CardBody.TLabel").grid(
                    row=row * 2, column=column, sticky="w", padx=gap
                )
                variable = StringVar(master=self)
                self.form_variables[name] = variable
                entry = ttk.Entry(card, width=13, textvariable=variable)
                entry.grid(
                    row=row * 2 + 1,
                    column=column,
                    sticky="ew",
                    padx=gap,
                    pady=(3, 6),
                )
                self.entries[name] = entry

        ttk.Button(
            form, text="Fiyatı Gör", command=self.show_quote, style="Primary.TButton"
        ).pack(anchor="w", pady=(4, 0))

        self.status = ttk.Label(self, wraplength=530, style="Status.TLabel")
        self.status.grid(row=1, column=0, columnspan=2, sticky="w", pady=(8, 0))

        summary = ttk.LabelFrame(
            self, text="Rezervasyon özeti", style="Card.TLabelframe", padding=12
        )
        summary.grid(row=0, column=1, sticky="new")
        self.quote_details = ttk.Label(
            summary,
            text="Güncel teklifi görmek için Fiyatı Gör düğmesini kullanın.",
            style="CardMuted.TLabel",
            wraplength=230,
            justify="left",
        )
        self.quote_details.pack(anchor="w")
        self.quote_breakdown = ttk.Label(
            summary, style="Quote.CardBody.TLabel", wraplength=230, justify="left"
        )
        self.quote_breakdown.pack(anchor="w")
        self.quote_total = ttk.Label(summary, style="Metric.TLabel", wraplength=230)
        self.quote_total.pack(anchor="w", pady=(4, 0))

        self.result = ttk.Frame(summary, style="Card.TFrame", padding=8)
        self.reservation_number = StringVar(master=self)
        ttk.Label(
            self.result,
            text="Son rezervasyon numarası",
            style="Success.CardBody.TLabel",
        ).grid(row=0, column=0, columnspan=2, sticky="w")
        ttk.Entry(
            self.result,
            textvariable=self.reservation_number,
            state="readonly",
            width=14,
        ).grid(row=1, column=0, sticky="w", pady=(6, 0))
        ttk.Button(
            self.result,
            text="Kopyala",
            command=self.copy_reservation_number,
            style="Secondary.TButton",
        ).grid(row=1, column=1, sticky="w", padx=(8, 0), pady=(6, 0))

        for variable in self.form_variables.values():
            variable.trace_add("write", self.clear_quote_summary)

    def clear_quote_summary(self, *_):
        self.quote_details.configure(
            text="Güncel teklifi görmek için Fiyatı Gör düğmesini kullanın.",
            style="CardMuted.TLabel",
        )
        self.quote_breakdown.configure(text="")
        self.quote_total.configure(text="")
        self.status.configure(text="")

    def show_summary(self, summary):
        details, _, total = summary.rpartition("\n")
        stay, _, breakdown = details.partition("Gece sayısı:")
        self.quote_details.configure(text=stay.rstrip(), style="CardBody.TLabel")
        self.quote_breakdown.configure(
            text=f"Gece sayısı:{breakdown}" if breakdown else ""
        )
        self.quote_total.configure(text=total)

    def prefill_stay(self, room_number, check_in, check_out, guest_count):
        stay_details = {
            "room_number": room_number,
            "check_in": check_in,
            "check_out": check_out,
            "guest_count": guest_count,
        }

        for field_name, value in stay_details.items():
            entry = self.entries[field_name]
            entry.delete(0, "end")
            entry.insert(0, str(value))

    def show_quote(self):
        self.status.configure(text="")
        room_number = self.entries["room_number"].get().strip()
        check_in = self.entries["check_in"].get().strip()
        check_out = self.entries["check_out"].get().strip()

        if not all((room_number, check_in, check_out)):
            self.status.configure(text="Oda numarasını ve iki tarihi girin.")
            return

        try:
            guest_count = int(self.entries["guest_count"].get().strip())
            if guest_count < 1:
                raise ValueError
        except ValueError:
            self.status.configure(text="Kişi sayısını pozitif tam sayı olarak girin.")
            return

        try:
            quote = self.service.quote_reservation(
                room_number=room_number,
                check_in=check_in,
                check_out=check_out,
                guest_count=guest_count,
            )
        except NotImplementedError:
            self.status.configure(text="Fiyat ön izlemesi geliştirme aşamasında.")
            return
        except HotelError as error:
            messagebox.showerror("İşlem tamamlanamadı", str(error), parent=self)
            return

        separators = str.maketrans(",.", ".,")
        nightly_price = f"{quote['nightly_price']:,.2f}".translate(separators)
        total_price = f"{quote['total_price']:,.2f}".translate(separators)
        room_types = {
            "single": "Tek Kişilik",
            "double": "Çift Kişilik",
            "family": "Aile",
            "suite": "Suit",
        }
        summary = (
            f"Oda numarası: {quote['room_number']}\n"
            f"Oda türü: {room_types[quote['room_type']]}\n"
            f"Giriş tarihi: {quote['check_in']}\n"
            f"Çıkış tarihi: {quote['check_out']}\n"
            f"Gece sayısı: {quote['nights']}\n"
            f"Gecelik fiyat: {nightly_price} TL\n"
            f"Toplam: {total_price} TL"
        )
        self.show_summary(summary)

        guest_details = {
            "first_name": self.entries["first_name"].get().strip(),
            "last_name": self.entries["last_name"].get().strip(),
            "phone": self.entries["phone"].get().strip(),
        }
        if not all(guest_details.values()):
            messagebox.showinfo("Fiyat Ön İzlemesi", summary, parent=self)
            self.status.configure(
                text="Rezervasyon için ad, soyad ve telefon bilgilerini girin."
            )
            return

        confirmed = messagebox.askyesno(
            "Rezervasyonu Onayla",
            f"{summary}\n\nBu rezervasyonu onaylıyor musunuz?",
            parent=self,
            default=messagebox.NO,
        )
        if not confirmed:
            self.status.configure(text="Rezervasyon kaydedilmedi.")
            return

        try:
            reservation = self.service.create_reservation(
                **guest_details,
                room_number=room_number,
                check_in=check_in,
                check_out=check_out,
                guest_count=guest_count,
            )
        except NotImplementedError:
            self.status.configure(text="Rezervasyon kaydı geliştirme aşamasında.")
            return
        except HotelError as error:
            messagebox.showerror("İşlem tamamlanamadı", str(error), parent=self)
            return

        self.on_availability_changed()
        for entry in self.entries.values():
            entry.delete(0, "end")

        reservation_id = reservation["reservation_id"]
        self.status.configure(text=f"Rezervasyon numaranız: {reservation_id}")
        self.show_reservation_result(reservation_id, summary)

    def show_reservation_result(self, reservation_id, summary):
        self.reservation_number.set(reservation_id)
        self.show_summary(summary)
        self.result.pack(anchor="w", pady=(12, 0))

    def copy_reservation_number(self):
        self.clipboard_clear()
        self.clipboard_append(self.reservation_number.get())
        self.status.configure(text="Rezervasyon numarası kopyalandı.")