from core.exceptions import HotelError
from core.repository import JsonRepository


class HotelService:
    def __init__(self):
        self.repository = JsonRepository()
        self._admin = False

    def list_rooms(self):
        raise NotImplementedError

    def find_available_rooms(self, check_in, check_out, guest_count):
        raise NotImplementedError

    def quote_reservation(self, room_number, check_in, check_out, guest_count):
        raise NotImplementedError

    def create_reservation(
        self, first_name, last_name, phone, room_number, check_in, check_out, guest_count
    ):
        raise NotImplementedError

    def get_reservation(self, reservation_id):
        raise NotImplementedError

    def cancel_reservation(self, reservation_id):
        raise NotImplementedError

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
        raise NotImplementedError

    def update_room(self, room_number, room_type, capacity, nightly_price):
        self._require_admin()
        raise NotImplementedError

    def delete_room(self, room_number):
        self._require_admin()
        raise NotImplementedError

    def list_reservations(self, query=""):
        self._require_admin()
        raise NotImplementedError

    def update_reservation(
        self, reservation_id, first_name, last_name, phone, room_number,
        check_in, check_out, guest_count
    ):
        self._require_admin()
        raise NotImplementedError

    def list_customers(self, query=""):
        self._require_admin()
        raise NotImplementedError

    def get_dashboard(self, date):
        self._require_admin()
        raise NotImplementedError

    def get_daily_status(self, date):
        self._require_admin()
        raise NotImplementedError

    def get_statistics(self):
        self._require_admin()
        raise NotImplementedError
