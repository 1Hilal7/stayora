from dataclasses import dataclass


@dataclass
class Room:
    room_number: str
    room_type: str
    capacity: int
    nightly_price: float


@dataclass
class Reservation:
    reservation_id: str
    first_name: str
    last_name: str
    phone: str
    room_number: str
    room_type: str
    check_in: str
    check_out: str
    guest_count: int
    nights: int
    nightly_price: float
    total_price: float
    status: str
