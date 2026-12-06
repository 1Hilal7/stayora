from tkinter import StringVar, messagebox, ttk

from core.exceptions import HotelError

class BookingPage(ttk.Frame):
    """Collect the information needed for a reservation."""

    def __init__(self, parent, service, on_availability_changed):
        super().__init__(parent, padding=16)
        self.service = service
        self.on_availability_changed = on_availability_changed
        self.columnconfigure(1, weight=1)
        self.entries = {}

        fields = (
            ("first_name", "Ad"),
            ("last_name", "Soyad"),
            ("phone", "Telefon"),
            ("room_number", "Oda numarası"),
            ("check_in", "Giriş tarihi (YYYY-MM-DD)"),
            ("check_out", "Çıkış tarihi (YYYY-MM-DD)"),
            ("guest_count", "Kişi sayısı"),
        )

        for row, (field_name, label) in enumerate(fields):
            ttk.Label(self, text=label).grid(
                row=row, column=0, sticky="w", padx=(0, 16), pady=(0, 8)
            )
            entry = ttk.Entry(self, width=28)
            entry.grid(row=row, column=1, sticky="w", pady=(0, 8))
            self.entries[field_name] = entry

        ttk.Button(
            self,
            text="Fiyatı Gör",
            command=self.show_quote,
            style="Primary.TButton",
        ).grid(row=len(fields), column=1, sticky="w", pady=(8, 0))

        self.status = ttk.Label(self, wraplength=480)
        self.status.grid(
            row=len(fields) + 1, column=0, columnspan=2, sticky="w", pady=(8, 0)
        )

        self.result = ttk.Frame(self)
        self.result_row = len(fields) + 2
        self.reservation_number = StringVar(master=self)

        ttk.Label(self.result, text="Son rezervasyon numarası").grid(
            row=0, column=0, columnspan=2, sticky="w"
        )
        ttk.Entry(
            self.result, textvariable=self.reservation_number, state="readonly"
        ).grid(row=1, column=0, sticky="w", pady=(8, 0))
        ttk.Button(
            self.result,
            text="Kopyala",
            command=self.copy_reservation_number,
            style="Secondary.TButton",
        ).grid(row=1, column=1, sticky="w", padx=(8, 0), pady=(8, 0))

        self.result_summary = ttk.Label(self.result, justify="left")
        self.result_summary.grid(row=2, column=0, columnspan=2, sticky="w", pady=(8, 0))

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
        summary = (
            f"Oda numarası: {quote['room_number']}\n"
            f"Giriş tarihi: {quote['check_in']}\n"
            f"Çıkış tarihi: {quote['check_out']}\n"
            f"Gece sayısı: {quote['nights']}\n"
            f"Gecelik fiyat: {nightly_price} TL\n"
            f"Toplam: {total_price} TL"
        )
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
        self.status.configure(
            text=f"Rezervasyon numaranız: {reservation['reservation_id']}"
        )

        self.show_reservation_result(reservation["reservation_id"], summary)

    def show_reservation_result(self, reservation_id, summary):
        self.reservation_number.set(reservation_id)
        self.result_summary.configure(text=summary)
        self.result.grid(
            row=self.result_row, column=0, columnspan=2, sticky="w", pady=(16, 0)
        )

    def copy_reservation_number(self):
        self.clipboard_clear()
        self.clipboard_append(self.reservation_number.get())
        self.status.configure(text="Rezervasyon numarası kopyalandı.")
