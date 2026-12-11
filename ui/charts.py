import math
import tkinter as tk
from tkinter import font
from collections.abc import Mapping

from ui.theme import COLORS, FONT_FAMILY


_DEFAULT_COLORS = tuple(COLORS[token] for token in (
    "success", "accent-soft", "danger", "navy", "muted", "accent",
))


class _Chart(tk.Canvas):
    def __init__(self, parent, data=(), *, width=400, height=240):
        super().__init__(parent, width=width, height=height, background=COLORS["surface"],
                         highlightthickness=0, takefocus=False)
        self._legend_font = font.nametofont(FONT_FAMILY, root=self)
        try:
            self.set_data(data)
        except ValueError:
            self.destroy()
            raise
        self.bind("<Configure>", self._resize)

    def set_data(self, data):
        """Replace the series after every row has passed validation."""
        rows = []
        try:
            if isinstance(data, (str, bytes, Mapping)):
                raise ValueError
            for index, row in enumerate(data):
                if not isinstance(row, (tuple, list)) or len(row) not in (2, 3):
                    raise ValueError
                label, value = row[:2]
                if not isinstance(label, str) or not label.strip():
                    raise ValueError
                if isinstance(value, bool) or not isinstance(value, (int, float)):
                    raise ValueError
                if value < 0 or not math.isfinite(value):
                    raise ValueError
                color = row[2] if len(row) == 3 else _DEFAULT_COLORS[index % len(_DEFAULT_COLORS)]
                if not isinstance(color, str) or not color:
                    raise ValueError
                self.winfo_rgb(color)
                rows.append((label.strip(), value, color))
        except (TypeError, ValueError, OverflowError, tk.TclError) as error:
            raise ValueError("Grafik verisi geçersiz. Etiket, sonlu pozitif veya sıfır değer ve geçerli renk beklenir.") from error
        self._data = tuple(rows)
        width = self.winfo_width() if self.winfo_ismapped() else int(self.cget("width"))
        height = self.winfo_height() if self.winfo_ismapped() else int(self.cget("height"))
        self._draw(width, height)

    def _resize(self, event):
        self._draw(event.width, event.height)

    def _draw(self, width, height):
        self.delete("all")
        if not self._data:
            self.create_text(width / 2, height / 2, text="Veri yok", fill=COLORS["text"],
                             width=max(1, width - 16))
            return
        # Place legend items left-to-right. Reserve the remaining space above for the plot.
        x, y = 8, 0
        row_height = self._legend_font.metrics("linespace") + 8
        entries = []
        for index, (label, value, color) in enumerate(self._data, 1):
            text = f"{index}. {label}: {value}" if isinstance(self, BarChart) else f"{label}: {value}"
            size = min(max(1, width - 16), self._legend_font.measure(text) + 36)
            if x > 8 and x + size > width - 8:
                x, y = 8, y + row_height
            entries.append((x, y, size, text, color))
            x += size
        legend_top = max(0, height - y - row_height - 4)
        if legend_top >= 20:
            self._plot(width, legend_top)
        for x, y, size, text, color in entries:
            y += legend_top + row_height / 2
            self.create_rectangle(x, y - 4, x + 8, y + 4, fill=color, outline=COLORS["border"])
            max_text = max(1, size - 16)
            if self._legend_font.measure(text) > max_text:
                while text and self._legend_font.measure(text + "…") > max_text:
                    text = text[:-1]
                text = text + "…"
            self.create_text(x + 12, y, text=text, anchor="w", fill=COLORS["text"],
                             font=self._legend_font)


class DonutChart(_Chart):
    def _plot(self, width, height):
        radius = min(width, height) / 2 - 8
        if radius <= 0:
            return
        x, y = width / 2, height / 2
        bounds = x - radius, y - radius, x + radius, y + radius
        self.create_oval(*bounds, fill=COLORS["border"], outline="")
        largest = max(value for _, value, _ in self._data)
        if largest:
            # Normalize before adding to avoid overflow with large finite values.
            total = sum(value / largest for _, value, _ in self._data)
            start = 90
            for _, value, color in self._data:
                extent = 360 * (value / largest) / total
                if extent >= 360:
                    self.create_oval(*bounds, fill=color, outline="")
                elif extent > 0:
                    self.create_arc(*bounds, start=start, extent=-extent,
                                    style="pieslice", fill=color, outline="")
                start -= extent
        hole = radius * .62
        self.create_oval(x - hole, y - hole, x + hole, y + hole,
                         fill=COLORS["surface"], outline="")
        if not largest and hole * 2 >= self._legend_font.measure("Değer yok"):
            self.create_text(x, y, text="Değer yok", fill=COLORS["text"])


class BarChart(_Chart):
    def _plot(self, width, height):
        largest = max(value for _, value, _ in self._data)
        baseline = height - self._legend_font.metrics("linespace") - 8
        if baseline <= 8 or width <= 16:
            return
        self.create_line(8, baseline, width - 8, baseline, fill=COLORS["border"])
        step = (width - 16) / len(self._data)
        for index, (_, value, color) in enumerate(self._data):
            x = 8 + (index + .5) * step
            half_bar = min(24, step * .32)
            if value:
                top = baseline - (baseline - 8) * (value / largest)
                self.create_rectangle(x - half_bar, top, x + half_bar, baseline,
                                      fill=color, outline="")
            label = str(index + 1)
            if step >= self._legend_font.measure(label) + 4:
                self.create_text(x, baseline + 4, text=label, anchor="n", fill=COLORS["text"])


class OccupancyDonut(DonutChart):
    """Occupied and available room counts, in that order."""

    def _plot(self, width, height):
        super()._plot(width, height)
        total = sum(value for _, value, _ in self._data)
        if total:
            percent = f"%{100 * self._data[0][1] / total:.1f}".replace(".", ",")
            diameter = (min(width, height) - 16) * .62
            if diameter >= self._legend_font.measure(percent):
                self.create_text(width / 2, height / 2, text=percent,
                                 font=self._legend_font, fill=COLORS["navy"])


class WeeklyOccupancyChart(BarChart):
    """Seven daily rates on a fixed 0–100 percent scale."""

    def _draw(self, width, height):
        if not self._data:
            super()._draw(width, height)
            return
        self.delete("all")
        line = self._legend_font.metrics("linespace")
        left = self._legend_font.measure("%100") + 8
        step = (width - left) / len(self._data)
        baseline = height - line - 8
        scale = (baseline - line * 2) / 100
        if scale <= 0 or step <= 0:
            return
        for rate in (0, 50, 100):
            y = baseline - scale * rate
            self.create_line(left, y, width, y, fill=COLORS["border"])
            self.create_text(left - 4, y, text=f"%{rate}", anchor="e",
                             font=self._legend_font, fill=COLORS["muted"])
        for index, (day, value, color) in enumerate(self._data):
            x = left + (index + .5) * step
            top = baseline - scale * value
            half = min(24, step * .32)
            if value:
                self.create_rectangle(x - half, top, x + half, baseline, fill=color, outline="")
            label = f"{value:.1f}".removesuffix(".0").replace(".", ",")
            self.create_text(x, top - 3, text=label, anchor="s",
                             font=self._legend_font, fill=COLORS["navy"])
            self.create_text(x, baseline + 4, text=day, anchor="n",
                             font=self._legend_font, fill=COLORS["text"])
