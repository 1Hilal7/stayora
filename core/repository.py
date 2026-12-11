import json
import math
import os
import sys
from contextlib import contextmanager
from dataclasses import fields
from decimal import Decimal, InvalidOperation
from pathlib import Path
from tempfile import NamedTemporaryFile

from core.exceptions import HotelError
from core.models import Reservation, Room


_UNCONDITIONAL = object()


class JsonRepository:
    """Read and atomically update the hotel's JSON file."""

    def __init__(self, path: str | Path | None = None):
        default_path = Path(__file__).resolve().parents[1] / "data" / "hotel.json"
        self._seed_path = None

        if path is None and getattr(sys, "frozen", False):
            self._seed_path = Path(sys._MEIPASS) / "data" / "hotel.json"
            if sys.platform == "win32":
                data_root = Path(os.environ.get("LOCALAPPDATA")
                                 or (Path.home() / "AppData" / "Local"))
            else:
                data_root = Path.home() / "Library" / "Application Support"

            default_path = data_root / "Stayora" / "hotel.json"

        self.path = default_path if path is None else Path(path).absolute()

    def load(self) -> tuple[list[Room], list[Reservation]]:
        try:
            return self._read()
        except FileNotFoundError:
            if self._seed_path is not None:
                rooms, reservations = JsonRepository(self._seed_path)._read()
            else:
                rooms = [Room("101", "double", 2, 1500.0)]
                reservations = []
            self.save(rooms, reservations, expected=None)
            return rooms, reservations

    @contextmanager
    def _write_lock(self):
        # Lock a stable object: os.replace changes the JSON file's identity.
        self.path.parent.mkdir(parents=True, exist_ok=True)
        if os.name == "nt":
            import msvcrt

            flags = os.O_RDWR | os.O_CREAT | os.O_TEMPORARY
            fd = os.open(str(self.path) + ".lock", flags)
        else:
            import fcntl

            fd = os.open(self.path.parent, os.O_RDONLY)
        try:
            try:
                if os.name == "nt":
                    msvcrt.locking(fd, msvcrt.LK_NBLCK, 1)
                else:
                    fcntl.flock(fd, fcntl.LOCK_EX | fcntl.LOCK_NB)
            except OSError as error:
                raise HotelError("Veri dosyası kullanımda. Lütfen tekrar deneyin.") from error
            yield
        finally:
            os.close(fd)

    def save(self, rooms: list[Room], reservations: list[Reservation], *,
             expected=_UNCONDITIONAL) -> None:
        try:
            data = {
                "rooms": [room.to_dict() for room in rooms],
                "reservations": [reservation.to_dict() for reservation in reservations],
            }
            self._decode(data)
            with self._write_lock():
                try:
                    current = self._read()
                except FileNotFoundError:
                    current = None
                if expected is not _UNCONDITIONAL and current != expected:
                    raise HotelError("Veriler başka bir oturumda değişti. Sayfayı yenileyip tekrar deneyin.")
                self._write(data)
        except HotelError:
            raise
        except (AttributeError, OSError, TypeError, ValueError, RecursionError) as error:
            raise HotelError(f"Otel verileri kaydedilemedi: {error}") from error

    def _read(self) -> tuple[list[Room], list[Reservation]]:
        try:
            content = self.path.read_text(encoding="utf-8")
            data = json.loads(
                content, parse_float=self._parse_float, object_pairs_hook=self._unique_object
            )
            return self._decode(data)
        except FileNotFoundError:
            raise
        except OSError as error:
            raise HotelError(f"Otel veri dosyası okunamadı: {error}") from error
        except (ValueError, RecursionError) as error:
            raise HotelError(f"Otel veri dosyası geçersiz: {error}") from error

    @staticmethod
    def _parse_float(text: str) -> float:
        number = float(text)
        # Non-finite values are rejected with field context by _decode_records.
        if math.isfinite(number):
            try:
                original = Decimal(text)
            except InvalidOperation as error:
                raise ValueError("JSON sayısı güvenli biçimde okunamıyor.") from error
            if Decimal(str(number)) != original:
                raise ValueError("JSON sayısı hassasiyet kaybı olmadan okunamıyor.")
        return number

    @staticmethod
    def _unique_object(pairs) -> dict:
        result = {}
        for name, value in pairs:
            if name in result:
                raise ValueError(f"JSON nesnesinde yinelenen alan var: {name}")
            result[name] = value
        return result

    @staticmethod
    def _decode(data: object) -> tuple[list[Room], list[Reservation]]:
        if not isinstance(data, dict) or data.keys() != {"rooms", "reservations"}:
            raise ValueError("Kök nesne yalnızca rooms ve reservations alanlarını içermeli.")

        return (
            JsonRepository._decode_records(data["rooms"], Room, "rooms"),
            JsonRepository._decode_records(data["reservations"], Reservation, "reservations"),
        )

    @staticmethod
    def _decode_records(records, model, collection):
        if not isinstance(records, list):
            raise ValueError(f"{collection} alanı bir liste olmalı.")

        model_fields = {field.name: field.type for field in fields(model)}
        result = []
        for index, record in enumerate(records, start=1):
            if not isinstance(record, dict) or record.keys() != model_fields.keys():
                raise ValueError(f"{collection} listesindeki {index}. kaydın alanları geçersiz.")
            for name, field_type in model_fields.items():
                value = record[name]
                allowed_types = (int, float) if field_type is float else (field_type,)
                if type(value) not in allowed_types or (
                    isinstance(value, float) and not math.isfinite(value)
                ):
                    raise ValueError(f"{collection} listesindeki {index}. kaydın {name} alanı geçersiz.")
            result.append(model.from_dict(record))
        return result

    def _write(self, data: dict) -> None:
        self.path.parent.mkdir(parents=True, exist_ok=True)
        temp_path = None
        try:
            with NamedTemporaryFile(
                mode="w", encoding="utf-8", dir=self.path.parent, delete=False
            ) as temporary:
                temp_path = Path(temporary.name)
                json.dump(data, temporary, ensure_ascii=False, allow_nan=False, indent=2)
                temporary.write("\n")
            os.replace(temp_path, self.path)
            temp_path = None
        finally:
            if temp_path is not None:
                temp_path.unlink(missing_ok=True)
