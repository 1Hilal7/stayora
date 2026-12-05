"""Reusable validation and normalization for Stayora service inputs."""

import re
from datetime import date
from decimal import Decimal

from core.exceptions import HotelError


def _required_text(value: object, field_name: str) -> str:
    if not isinstance(value, str) or not value.strip():
        raise HotelError(f"{field_name} boş bırakılamaz ve metin olmalıdır.")
    return value.strip()


def parse_date(value: object, field_name: str = "Tarih") -> date:
    text = _required_text(value, field_name)
    if not re.fullmatch(r"[0-9]{4}-[0-9]{2}-[0-9]{2}", text):
        raise HotelError(f"{field_name} YYYY-MM-DD biçiminde olmalıdır.")
    try:
        return date.fromisoformat(text)
    except ValueError as error:
        raise HotelError(f"{field_name} geçerli bir takvim tarihi olmalıdır.") from error


def validate_date_range(check_in: object, check_out: object) -> tuple[date, date]:
    start = parse_date(check_in, "Giriş tarihi")
    end = parse_date(check_out, "Çıkış tarihi")
    if start >= end:
        raise HotelError("Çıkış tarihi giriş tarihinden sonra olmalıdır.")
    return start, end


def _positive_integer(value: object, field_name: str) -> int:
    if type(value) is not int or value <= 0:
        raise HotelError(f"{field_name} pozitif bir tam sayı olmalıdır.")
    return value


def validate_guest_count(value: object) -> int:
    return _positive_integer(value, "Misafir sayısı")


def validate_room_capacity(value: object) -> int:
    return _positive_integer(value, "Oda kapasitesi")


def validate_nightly_price(value: object) -> Decimal:
    if type(value) not in (int, float, Decimal):
        raise HotelError("Gecelik fiyat sayısal bir değer olmalıdır.")

    price = Decimal(str(value)) if isinstance(value, float) else Decimal(value)
    if not price.is_finite() or price <= 0:
        raise HotelError("Gecelik fiyat sonlu ve sıfırdan büyük olmalıdır.")

    # Count meaningful decimal places without rounding or using the Decimal context.
    _, digits, exponent = price.as_tuple()
    for digit in reversed(digits):
        if digit != 0:
            break
        exponent += 1
    if exponent < -2:
        raise HotelError("Gecelik fiyat en fazla iki ondalık basamak içermelidir.")
    return price


def validate_guest_capacity(guest_count: object, capacity: object) -> None:
    guests = validate_guest_count(guest_count)
    room_capacity = validate_room_capacity(capacity)
    if guests > room_capacity:
        raise HotelError("Misafir sayısı oda kapasitesini aşamaz.")


def validate_room_number(value: object) -> str:
    return _required_text(value, "Oda numarası")


def validate_room_type(value: object) -> str:
    room_type = _required_text(value, "Oda tipi")
    if room_type not in ("single", "double", "family", "suite"):
        raise HotelError("Oda tipi single, double, family veya suite olmalıdır.")
    return room_type


def validate_reservation_id(value: object) -> str:
    reservation_id = _required_text(value, "Rezervasyon kimliği")
    if not re.fullmatch(r"ST-[0-9A-F]{8}", reservation_id):
        raise HotelError("Rezervasyon kimliği ST- ile başlamalı ve ardından 8 büyük onaltılık karakter içermelidir.")
    return reservation_id


def validate_first_name(value: object) -> str:
    return _required_text(value, "Ad")


def validate_last_name(value: object) -> str:
    return _required_text(value, "Soyad")


def normalize_phone(value: object) -> str:
    text = _required_text(value, "Telefon numarası")
    phone = "".join(text.split()).translate(str.maketrans("", "", "-()"))
    if not re.fullmatch(r"\+?[0-9]{10,15}", phone):
        raise HotelError("Telefon numarası 10 ile 15 rakam içermelidir. Başında + olabilir.")
    return phone


def validate_reservation_status(value: object) -> str:
    status = _required_text(value, "Rezervasyon durumu")
    if status not in ("active", "cancelled"):
        raise HotelError("Rezervasyon durumu active veya cancelled olmalıdır.")
    return status
