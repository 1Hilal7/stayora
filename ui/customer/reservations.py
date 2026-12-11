from tkinter import StringVar, messagebox, ttk

from core.exceptions import HotelError


class ReservationLookupPage(ttk.Frame):
    """Show reservation details and allow cancellation of an active booking."""

    def __init__(self, parent, service, on_availability_changed):
        super().__init__(parent)
        self.service = service
        self.on_availability_changed = on_availability_changed
        self.active_reservation_id = None
        self.displayed_id = None
        self.columnconfigure(0, weight=1)

        lookup_form = ttk.Frame(self, style="Card.TFrame", padding=12)
        lookup_form.columnconfigure(0, weight=1)
        lookup_form.grid(row=0, column=0, sticky="ew")

        ttk.Label(
            lookup_form,
            text="Rezervasyon numarası",
            style="CardBody.TLabel",
        ).grid(row=0, column=0, sticky="w")

        self.number = StringVar(master=self)
        self.reservation_number_entry = ttk.Entry(lookup_form, width=28, textvariable=self.number)
        self.reservation_number_entry.grid(
            row=1, column=0, sticky="ew", pady=(8, 0)
        )

        ttk.Button(
            lookup_form,
            text="Sorgula",
            command=self.lookup_reservation,
            style="Primary.TButton",
        ).grid(row=1, column=1, sticky="w", padx=(8, 0), pady=(8, 0))

        self.status = ttk.Label(self, wraplength=480, style="Status.TLabel")
        self.status.grid(row=1, column=0, sticky="w", pady=(8, 0))

        self.details = ttk.Label(
            self, justify="left", style="CardBody.TLabel", padding=(16, 12)
        )
        self.details.grid(row=2, column=0, sticky="ew", pady=(8, 0))
        self.details.grid_remove()

        actions = ttk.Frame(self)
        actions.grid(row=3, column=0, sticky="w", pady=(8, 0))
        self.cancel_button = ttk.Button(
            actions,
            text="Rezervasyonu İptal Et",
            command=self.cancel_reservation,
            style="Danger.TButton",
        )
        self.copy_button = ttk.Button(
            actions,
            text="Numarayı Kopyala",
            command=self.copy_reservation_number,
            style="Secondary.TButton",
        )

        self.number.trace_add("write", self.clear_result)
        self.status.configure(text="ST- ile başlayan rezervasyon numaranızı girin.")

    def copy_reservation_number(self):
        reservation_id = self.displayed_id
        if not reservation_id or reservation_id != self.number.get().strip():
            return
        self.clipboard_clear()
        self.clipboard_append(reservation_id)
        self.status.configure(text="Rezervasyon numarası kopyalandı.")

    def clear_result(self, *_):
        self.status.configure(text="")
        self.details.grid_remove()
        self.details.configure(text="")
        self.active_reservation_id = None
        self.displayed_id = None
        self.cancel_button.grid_remove()
        self.copy_button.grid_remove()

    def lookup_reservation(self):
        self.clear_result()
        reservation_id = self.reservation_number_entry.get().strip()
        if not reservation_id:
            self.status.configure(text="Rezervasyon numarasını girin.")
            return

        try:
            reservation = self.service.get_reservation(
                reservation_id=reservation_id
            )
        except NotImplementedError:
            self.status.configure(
                text="Rezervasyon sorgulama geliştirme aşamasında."
            )
            return
        except HotelError as error:
            messagebox.showerror("İşlem tamamlanamadı", str(error), parent=self)
            return

        self.show_reservation(reservation)

    def show_reservation(self, reservation):
        room_types = {
            "single": "Tek Kişilik",
            "double": "Çift Kişilik",
            "family": "Aile",
            "suite": "Suit",
        }
        statuses = {
            "active": "Aktif",
            "cancelled": "İptal Edildi",
        }

        reservation_id = reservation["reservation_id"]
        separators = str.maketrans(",.", ".,")
        nightly_price = f"{reservation['nightly_price']:,.2f}".translate(separators)
        total_price = f"{reservation['total_price']:,.2f}".translate(separators)

        indicator = "Success" if reservation["status"] == "active" else "Danger"
        self.details.configure(
            style=f"{indicator}.CardBody.TLabel",
            text=(
                f"Rezervasyon numarası: {reservation_id}\n"
                f"Müşteri: {reservation['first_name']} {reservation['last_name']}\n"
                f"Telefon: {reservation['phone']}\n"
                f"Oda: {reservation['room_number']} "
                f"({room_types[reservation['room_type']]})\n"
                f"Giriş: {reservation['check_in']}     "
                f"Çıkış: {reservation['check_out']}\n"
                f"Kişi sayısı: {reservation['guest_count']}     "
                f"Gece sayısı: {reservation['nights']}\n"
                f"Gecelik fiyat: {nightly_price} TL     "
                f"Toplam: {total_price} TL\n"
                f"Durum: {statuses[reservation['status']]}"
            ),
        )
        self.details.grid()

        self.displayed_id = reservation_id
        self.copy_button.grid(row=0, column=1, sticky="w")

        if reservation["status"] == "active":
            self.active_reservation_id = reservation_id
            self.cancel_button.grid(row=0, column=0, sticky="w", padx=(0, 8))
        else:
            self.active_reservation_id = None
            self.cancel_button.grid_remove()

    def cancel_reservation(self):
        reservation_id = self.active_reservation_id
        if reservation_id is None:
            return

        if not messagebox.askyesno(
            "Rezervasyonu İptal Et",
            f"{reservation_id} numaralı rezervasyonu iptal etmek istiyor musunuz?",
            parent=self,
            default=messagebox.NO,
        ):
            return

        if self.active_reservation_id != reservation_id:
            return
        try:
            reservation = self.service.cancel_reservation(
                reservation_id=reservation_id
            )
        except NotImplementedError:
            self.status.configure(text="Rezervasyon iptali geliştirme aşamasında.")
            return
        except HotelError as error:
            messagebox.showerror("İşlem tamamlanamadı", str(error), parent=self)
            return

        self.on_availability_changed()
        self.show_reservation(reservation)
        self.status.configure(text="Rezervasyon iptal edildi.")
