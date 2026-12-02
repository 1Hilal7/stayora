from pathlib import Path


class JsonRepository:
    """Holds the path for the future JSON persistence implementation."""

    def __init__(self):
        self.path = Path(__file__).resolve().parents[1] / "data" / "hotel.json"
