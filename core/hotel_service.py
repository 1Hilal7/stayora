from dataclasses import replace
from decimal import Context, Decimal
from math import isfinite
from threading import RLock
from uuid import uuid4

from core import validators
from core.exceptions import HotelError
from core.models import Reservation, Room
from core.repository import JsonRepository


class HotelService:
    def __init__(self, repository: JsonRepository | None = None):
        self.repository = repository if repository is not None else JsonRepository()
        self._admin = False
        self._state = None
        self._state_lock = RLock()

    def _load_state(self):
        with self._state_lock:
            if self._state is None:
                rooms, reservations = self.repository.load()
                # Reports can still inspect legacy overlapping stays. Writes reject them.
                self._validate_state(rooms, reservations, check_overlaps=False)
                self._state = rooms, reservations
            return self._state

    def list_rooms(self):
        rooms, _ = self._load_state()
        return [room.to_dict() for room in rooms]

    def find_available_rooms(self, check_in, check_out, guest_count):
        start, end = validators.validate_date_range(check_in, check_out)
        guests = validators.validate_guest_count(guest_count)
        rooms, reservations = self._load_state()
        return [
            room.to_dict()
            for room in rooms
            if validators.validate_room_capacity(room.capacity) >= guests
            and not self._has_overlap(reservations, room.room_number, start, end)
        ]

    def quote_reservation(self, room_number, check_in, check_out, guest_count):
        room_number = validators.validate_room_number(room_number)
        start, end = validators.validate_date_range(check_in, check_out)
        rooms, reservations = self._load_state()
        room = self._available_room(rooms, reservations, room_number, start, end, guest_count)

        nights = (end - start).days
        price = validators.validate_nightly_price(room.nightly_price)
        nightly_price = self._json_price(price)
        return {
            "room_number": room_number,
            "room_type": validators.validate_room_type(room.room_type),
            "check_in": start.isoformat(),
            "check_out": end.isoformat(),
            "guest_count": guest_count,
            "nights": nights,
            "nightly_price": nightly_price,
            "total_price": self._json_price(self._total_price(price, nights)),
        }

    def create_reservation(
        self, first_name, last_name, phone, room_number, check_in, check_out, guest_count
    ):
        first_name = validators.validate_first_name(first_name)
        last_name = validators.validate_last_name(last_name)
        phone = validators.normalize_phone(phone)

        with self._state_lock:
            quote = self.quote_reservation(room_number, check_in, check_out, guest_count)
            rooms, reservations = self._load_state()
            existing_ids = {reservation.reservation_id for reservation in reservations}
            reservation_id = self._new_reservation_id(existing_ids)
            reservation = Reservation.from_dict({
                **quote,
                "reservation_id": reservation_id,
                "first_name": first_name,
                "last_name": last_name,
                "phone": phone,
                "status": "active",
            })
            self._save_state(rooms, [*reservations, reservation])
            return reservation.to_dict()

    def get_reservation(self, reservation_id):
        reservation_id = validators.validate_reservation_id(reservation_id)
        _, reservations = self._load_state()
        index = self._reservation_index(reservations, reservation_id)
        return reservations[index].to_dict()

    def cancel_reservation(self, reservation_id):
        reservation_id = validators.validate_reservation_id(reservation_id)
        with self._state_lock:
            rooms, reservations = self._load_state()
            index = self._reservation_index(reservations, reservation_id)
            current = reservations[index]
            if validators.validate_reservation_status(current.status) == "cancelled":
                raise HotelError("Rezervasyon zaten iptal edilmiş.")

            cancelled = replace(current, status="cancelled")
            updated_reservations = reservations.copy()
            updated_reservations[index] = cancelled
            self._save_state(rooms, updated_reservations)
            return cancelled.to_dict()

    @staticmethod
    def _reservation_index(reservations, reservation_id):
        for index, reservation in enumerate(reservations):
            if reservation.reservation_id == reservation_id:
                return index
        raise HotelError("Rezervasyon bulunamadı.")

    @staticmethod
    def _new_reservation_id(existing_ids):
        while True:
            reservation_id = f"ST-{uuid4().hex[:8].upper()}"
            if reservation_id not in existing_ids:
                return reservation_id

    @staticmethod
    def _dates_overlap(start, end, existing_start, existing_end):
        return start < existing_end and existing_start < end

    def _has_overlap(self, reservations, room_number, start, end, exclude_id=None):
        for reservation in reservations:
            if reservation.room_number != room_number or reservation.reservation_id == exclude_id:
                continue
            if validators.validate_reservation_status(reservation.status) == "active":
                existing_start, existing_end = validators.validate_date_range(
                    reservation.check_in, reservation.check_out
                )
                if self._dates_overlap(start, end, existing_start, existing_end):
                    return True
        return False

    @staticmethod
    def _total_price(price, nights):
        # The product needs at most the sum of the operand digit counts.
        precision = len(price.as_tuple().digits) + len(str(nights))
        return Context(prec=precision).multiply(price, nights)

    @staticmethod
    def _json_price(price):
        try:
            number = float(price)
        except (OverflowError, ValueError) as error:
            raise HotelError("Fiyat JSON sayısı olarak güvenli biçimde saklanamıyor.") from error
        if not isfinite(number) or Decimal(str(number)) != price:
            raise HotelError("Fiyat JSON sayısı olarak güvenli biçimde saklanamıyor.")
        return number

    def _save_state(self, rooms, reservations):
        self._validate_state(rooms, reservations)
        try:
            self.repository.save(rooms, reservations, expected=self._state)
        except HotelError:
            # A competing writer may have committed since the last read.
            self._state = None
            raise
        self._state = rooms, reservations

    def _validate_state(self, rooms, reservations, *, check_overlaps=True):
        room_by_number = {}
        for room in rooms:
            number = validators.validate_room_number(room.room_number)
            if number != room.room_number:
                raise HotelError("Kayıtlı oda numarasının başında veya sonunda boşluk olamaz.")
            if number in room_by_number:
                raise HotelError("Oda numarası benzersiz olmalıdır.")
            if validators.validate_room_type(room.room_type) != room.room_type:
                raise HotelError("Kayıtlı oda tipi sözleşmedeki biçimde olmalıdır.")
            validators.validate_room_capacity(room.capacity)
            self._json_price(validators.validate_nightly_price(room.nightly_price))
            room_by_number[number] = room

        reservation_ids = set()
        active_dates = {}
        for reservation in reservations:
            reservation_id = validators.validate_reservation_id(reservation.reservation_id)
            if reservation_id != reservation.reservation_id:
                raise HotelError("Kayıtlı rezervasyon kimliğinin başında veya sonunda boşluk olamaz.")
            if reservation_id in reservation_ids:
                raise HotelError("Rezervasyon kimliği benzersiz olmalıdır.")
            reservation_ids.add(reservation_id)
            self._validate_reservation(reservation, room_by_number, active_dates)

        if not check_overlaps:
            return
        for ranges in active_dates.values():
            ranges.sort()
            for (start, end), (next_start, next_end) in zip(ranges, ranges[1:]):
                if self._dates_overlap(start, end, next_start, next_end):
                    raise HotelError("Aynı odada çakışan aktif rezervasyonlar var.")

    def _validate_reservation(self, reservation, room_by_number, active_dates):
        validators.validate_first_name(reservation.first_name)
        validators.validate_last_name(reservation.last_name)
        validators.normalize_phone(reservation.phone)
        number = validators.validate_room_number(reservation.room_number)
        if number != reservation.room_number:
            raise HotelError("Kayıtlı rezervasyonun oda numarası geçersiz.")
        if validators.validate_room_type(reservation.room_type) != reservation.room_type:
            raise HotelError("Kayıtlı rezervasyonun oda tipi geçersiz.")
        status = validators.validate_reservation_status(reservation.status)
        if status != reservation.status:
            raise HotelError("Kayıtlı rezervasyonun durumu geçersiz.")
        guests = validators.validate_guest_count(reservation.guest_count)
        start, end = validators.validate_date_range(reservation.check_in, reservation.check_out)
        if (start.isoformat(), end.isoformat()) != (reservation.check_in, reservation.check_out):
            raise HotelError("Kayıtlı rezervasyon tarihleri YYYY-MM-DD biçiminde olmalıdır.")
        nights = (end - start).days
        if reservation.nights != nights:
            raise HotelError("Rezervasyonun gece sayısı tarih aralığıyla uyuşmuyor.")

        price = validators.validate_nightly_price(reservation.nightly_price)
        total = validators.validate_nightly_price(reservation.total_price)
        self._json_price(price)
        self._json_price(total)
        if self._total_price(price, nights) != total:
            raise HotelError("Rezervasyonun toplam tutarı kayıtlı fiyatla uyuşmuyor.")

        if status == "active":
            room = room_by_number.get(number)
            if room is None:
                raise HotelError("Aktif rezervasyonun odası bulunamadı.")
            validators.validate_guest_capacity(guests, room.capacity)
            active_dates.setdefault(number, []).append((start, end))

    def login(self, username, password):
        self._admin = username == "admin" and password == "Stayora123!"
        return self._admin

    def logout(self):
        self._admin = False

    def is_admin(self):
        return self._admin

    def _require_admin(self):
        if not self.is_admin():
            raise HotelError("Bu işlem için yönetici girişi gerekli.")

    def add_room(self, room_number, room_type, capacity, nightly_price):
        self._require_admin()
        room = self._validated_room(room_number, room_type, capacity, nightly_price)
        with self._state_lock:
            rooms, reservations = self._load_state()
            self._save_state([*rooms, room], reservations)
            return room.to_dict()

    def update_room(self, room_number, room_type, capacity, nightly_price):
        self._require_admin()
        room = self._validated_room(room_number, room_type, capacity, nightly_price)
        with self._state_lock:
            rooms, reservations = self._load_state()
            index = self._room_index(rooms, room.room_number)
            updated_rooms = rooms.copy()
            updated_rooms[index] = room
            self._save_state(updated_rooms, reservations)
            return room.to_dict()

    def delete_room(self, room_number):
        self._require_admin()
        room_number = validators.validate_room_number(room_number)
        with self._state_lock:
            rooms, reservations = self._load_state()
            index = self._room_index(rooms, room_number)
            if any(
                reservation.room_number == room_number
                and validators.validate_reservation_status(reservation.status) == "active"
                for reservation in reservations
            ):
                raise HotelError("Aktif rezervasyonu bulunan oda silinemez.")
            updated_rooms = rooms.copy()
            del updated_rooms[index]
            self._save_state(updated_rooms, reservations)

    def list_reservations(self, query=""):
        self._require_admin()
        return self._search_reservations(query)

    def update_reservation(
        self, reservation_id, first_name, last_name, phone, room_number,
        check_in, check_out, guest_count
    ):
        self._require_admin()
        reservation_id = validators.validate_reservation_id(reservation_id)
        first_name = validators.validate_first_name(first_name)
        last_name = validators.validate_last_name(last_name)
        phone = validators.normalize_phone(phone)
        room_number = validators.validate_room_number(room_number)
        start, end = validators.validate_date_range(check_in, check_out)
        check_in, check_out = start.isoformat(), end.isoformat()
        nights = (end - start).days

        with self._state_lock:
            rooms, reservations = self._load_state()
            index = self._reservation_index(reservations, reservation_id)
            current = reservations[index]
            if validators.validate_reservation_status(current.status) == "cancelled":
                raise HotelError("İptal edilmiş rezervasyon güncellenemez.")

            room = self._available_room(
                rooms, reservations, room_number, start, end, guest_count,
                exclude_id=reservation_id,
            )
            room_type = current.room_type
            nightly_price = current.nightly_price
            total_price = current.total_price
            room_changed = room_number != current.room_number
            if room_changed:
                room_type = validators.validate_room_type(room.room_type)
                nightly_price = self._json_price(
                    validators.validate_nightly_price(room.nightly_price)
                )
            dates_changed = (check_in, check_out) != (current.check_in, current.check_out)
            if room_changed or dates_changed:
                price = validators.validate_nightly_price(nightly_price)
                total_price = self._json_price(self._total_price(price, nights))

            updated = replace(
                current,
                first_name=first_name,
                last_name=last_name,
                phone=phone,
                room_number=room_number,
                room_type=room_type,
                check_in=check_in,
                check_out=check_out,
                guest_count=guest_count,
                nights=nights,
                nightly_price=nightly_price,
                total_price=total_price,
            )
            updated_reservations = reservations.copy()
            updated_reservations[index] = updated
            self._save_state(rooms, updated_reservations)
            return updated.to_dict()

    def list_customers(self, query=""):
        self._require_admin()
        return self._search_reservations(query)

    def get_dashboard(self, date):
        self._require_admin()
        selected_date = validators.parse_date(date)
        rooms, reservations = self._load_state()
        daily = self._daily_status(selected_date, rooms, reservations)
        statistics = self._statistics(reservations)
        phones = {validators.normalize_phone(reservation.phone) for reservation in reservations}
        return {
            "total_rooms": len(rooms),
            "occupied_rooms": len(daily["occupied_rooms"]),
            "available_rooms": len(daily["available_rooms"]),
            "active_reservations": statistics["active_reservations"],
            "total_customers": len(phones),
            "total_revenue": statistics["total_revenue"],
            "occupancy_rate": daily["occupancy_rate"],
        }

    def get_daily_status(self, date):
        self._require_admin()
        selected_date = validators.parse_date(date)
        rooms, reservations = self._load_state()
        return self._daily_status(selected_date, rooms, reservations)

    def get_statistics(self):
        self._require_admin()
        _, reservations = self._load_state()
        return self._statistics(reservations)

    def _validated_room(self, room_number, room_type, capacity, nightly_price):
        return Room(
            room_number=validators.validate_room_number(room_number),
            room_type=validators.validate_room_type(room_type),
            capacity=validators.validate_room_capacity(capacity),
            nightly_price=self._json_price(validators.validate_nightly_price(nightly_price)),
        )

    @staticmethod
    def _room_index(rooms, room_number):
        for index, room in enumerate(rooms):
            if room.room_number == room_number:
                return index
        raise HotelError("Oda bulunamadı.")

    def _available_room(self, rooms, reservations, room_number, start, end, guests, exclude_id=None):
        room = rooms[self._room_index(rooms, room_number)]
        validators.validate_guest_capacity(guests, room.capacity)
        if self._has_overlap(reservations, room_number, start, end, exclude_id):
            raise HotelError("Oda seçilen tarihlerde uygun değil.")
        return room

    @staticmethod
    def _search_text(text):
        return " ".join(text.split()).casefold().replace("i\u0307", "i").replace("ı", "i")

    def _search_reservations(self, query):
        if not isinstance(query, str):
            raise HotelError("Arama değeri metin olmalıdır.")
        needle = self._search_text(query)
        _, reservations = self._load_state()
        result = []
        for reservation in reservations:
            fields = (
                reservation.reservation_id,
                f"{reservation.first_name} {reservation.last_name}",
                reservation.phone,
                reservation.room_number,
            )
            if not needle or any(needle in self._search_text(field) for field in fields):
                result.append(reservation.to_dict())
        return result

    @staticmethod
    def _daily_status(selected_date, rooms, reservations):
        guests = []
        occupied_numbers = set()
        for reservation in reservations:
            if validators.validate_reservation_status(reservation.status) == "active":
                start, end = validators.validate_date_range(
                    reservation.check_in, reservation.check_out
                )
                if start <= selected_date < end:
                    guests.append(reservation.to_dict())
                    occupied_numbers.add(reservation.room_number)

        occupied = []
        available = []
        for room in rooms:
            target = occupied if room.room_number in occupied_numbers else available
            target.append(room.to_dict())
        return {
            "date": selected_date.isoformat(),
            "occupied_rooms": occupied,
            "available_rooms": available,
            "guests": guests,
            "occupancy_rate": len(occupied) / len(rooms) * 100 if rooms else 0.0,
        }

    def _statistics(self, reservations):
        active_count = 0
        revenue_cents = 0
        for reservation in reservations:
            if validators.validate_reservation_status(reservation.status) == "active":
                active_count += 1
                total = validators.validate_nightly_price(reservation.total_price)
                numerator, denominator = total.as_integer_ratio()
                revenue_cents += numerator * 100 // denominator

        # Construct the decimal amount directly, independent of context precision.
        sign, digits, _ = Decimal(revenue_cents).as_tuple()
        revenue = Decimal((sign, digits, -2))
        return {
            "total_reservations": len(reservations),
            "active_reservations": active_count,
            "cancelled_reservations": len(reservations) - active_count,
            "total_revenue": self._json_price(revenue),
        }
