import tkinter as tk

from ui.theme import COLORS


def draw_logo(canvas, x, y, size):
    """Draw a centered hotel arch and return the new Canvas item IDs."""
    def points(*coordinates):
        return tuple(origin + value * size / 100
                     for index, value in enumerate(coordinates)
                     for origin in ((x, y)[index % 2],))

    ink = COLORS["accent"]
    weight = max(1, size / 44)
    return (
        canvas.create_line(*points(11, 82, 89, 82, 89, 40, 50, 12, 11, 40, 11, 82),
                           fill=ink, width=weight),
        canvas.create_arc(*points(34, 38, 66, 69), start=0, extent=180, style="arc",
                          outline=ink, width=weight),
        canvas.create_line(*points(34, 54, 34, 82, 66, 82, 66, 54),
                           fill=ink, width=weight),
        canvas.create_line(*points(50, 29, 50, 34), fill=ink, width=weight),
        canvas.create_line(*points(8, 91, 92, 91), fill=ink, width=weight),
    )


def draw_icon(canvas, name, x, y, size=24, *, color=None):
    """Draw a decorative line icon; return IDs so callers can move or remove it."""
    paths = {
        "room": ((2, 19, 2, 7), (2, 15, 22, 15, 22, 19), (7, 15, 7, 10, 19, 10, 22, 15)),
        "reservation": ((4, 5, 20, 5, 20, 21, 4, 21, 4, 5), (4, 10, 20, 10),
                        (8, 2, 8, 7), (16, 2, 16, 7), (8, 15, 11, 18, 16, 13)),
        "guest": ((12, 3, 16, 6, 16, 10, 12, 13, 8, 10, 8, 6, 12, 3),
                  (3, 21, 5, 17, 9, 15, 15, 15, 19, 17, 21, 21, 3, 21)),
        "admin": ((3, 10, 12, 3, 21, 10, 3, 10), (3, 21, 21, 21),
                  (6, 12, 6, 19), (12, 12, 12, 19), (18, 12, 18, 19)),
        "report": ((3, 3, 3, 21, 22, 21), (8, 18, 8, 12), (13, 18, 13, 7),
                   (18, 18, 18, 10)),
    }
    if not isinstance(name, str) or name not in paths:
        raise ValueError("Bilinmeyen ikon.")
    return tuple(
        canvas.create_line(*(value * size / 24 + (x, y)[index % 2]
                             for index, value in enumerate(path)),
                           fill=color or COLORS["navy"], width=max(1, size / 14),
                           capstyle="round", joinstyle="round")
        for path in paths[name]
    )


class RoomIllustration(tk.Canvas):
    _types = ("single", "double", "family", "suite")

    def __init__(self, parent, room_type, *, width=240, height=112):
        self._validate_type(room_type)
        super().__init__(parent, width=width, height=height, background=COLORS["accent-soft"],
                         highlightthickness=0, takefocus=False)
        self._room_type = room_type
        self._draw(width, height)
        self.bind("<Configure>", self._resize)

    @classmethod
    def _validate_type(cls, room_type):
        if room_type not in cls._types:
            raise ValueError("Bilinmeyen oda türü.")

    def set_room_type(self, room_type):
        self._validate_type(room_type)
        self._room_type = room_type
        width = self.winfo_width() if self.winfo_ismapped() else int(self.cget("width"))
        height = self.winfo_height() if self.winfo_ismapped() else int(self.cget("height"))
        self._draw(width, height)

    def _resize(self, event):
        self._draw(event.width, event.height)

    def _draw(self, width, height):
        self.delete("all")
        scale = min(width / 240, height / 112)
        ox, oy = (width - 240 * scale) / 2, (height - 112 * scale) / 2
        ink = COLORS["navy"]

        def coords(*values):
            return [value * scale + (ox, oy)[i % 2] for i, value in enumerate(values)]

        def line(*values):
            self.create_line(*coords(*values), fill=ink)

        def panel(x1, y1, x2, y2, fill):
            self.create_rectangle(*coords(x1, y1, x2, y2), fill=COLORS[fill], outline=ink)

        def bed(x, length, pillows):
            panel(x, 55, x + length, 86, "surface")
            panel(x, 68, x + length, 86, "accent")
            line(x, 43, x, 94)
            line(x + length, 86, x + length, 94)
            for i in range(pillows):
                l = x + 5 + i * 23
                panel(l, 51, l + 20, 60, "background")

        panel(155, 15, 199, 51, "background")
        line(177, 15, 177, 51)
        line(155, 33, 199, 33)
        line(20, 94, 220, 94)
        if self._room_type == "single":
            bed(63, 58, 1)
        elif self._room_type == "double":
            bed(54, 106, 2)
        elif self._room_type == "family":
            bed(34, 92, 2)
            bed(141, 56, 1)
        else:
            bed(40, 106, 2)
            panel(167, 67, 207, 88, "success-soft")
            line(171, 77, 203, 77)
            line(171, 88, 171, 94)
            line(203, 88, 203, 94)
