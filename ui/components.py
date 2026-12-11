import tkinter as tk
from tkinter import ttk

from ui.charts import BarChart, DonutChart
from ui.illustrations import RoomIllustration, draw_icon, draw_logo
from ui.theme import COLORS


def _enable_enter(button):
    # ttk already handles Space. Return should also work on macOS and Windows.
    def invoke(event):
        button.invoke()
        return "break"

    button.bind("<Return>", invoke)


class Sidebar(ttk.Frame):
    def __init__(self, parent, subtitle, pages, navigate, exit_label, exit_command):
        super().__init__(parent, style="Sidebar.TFrame", padding=16)
        mark = tk.Canvas(self, width=40, height=40, background=COLORS["navy"],
                         highlightthickness=0, takefocus=False)
        draw_logo(mark, 0, 0, 40)
        mark.pack(anchor="w")
        ttk.Label(self, text="Stayora", style="Brand.TLabel").pack(anchor="w")
        ttk.Label(self, text=subtitle, style="BrandSubtitle.TLabel").pack(
            anchor="w", pady=(4, 24)
        )
        self.buttons = {}
        for name in pages:
            button = ttk.Button(
                self, text=name, width=20, style="Sidebar.TButton", takefocus=True,
                command=lambda name=name: navigate(name),
            )
            _enable_enter(button)
            button.pack(fill="x", pady=(0, 4))
            self.buttons[name] = button
        self.exit_button = ttk.Button(
            self, text=exit_label, command=exit_command, style="Sidebar.TButton", takefocus=True,
        )
        _enable_enter(self.exit_button)
        self.exit_button.pack(side="bottom", fill="x", pady=(16, 0))

    def select(self, active_page):
        for name, button in self.buttons.items():
            button.configure(
                style="Active.Sidebar.TButton" if name == active_page else "Sidebar.TButton"
            )


class Topbar(ttk.Frame):
    def __init__(self, parent, subtitle, pages, navigate, exit_label, exit_command):
        super().__init__(parent, style="Sidebar.TFrame", padding=(16, 8))
        self.columnconfigure(1, weight=1)
        brand = ttk.Frame(self, style="Sidebar.TFrame")
        brand.grid(row=0, column=0, sticky="nw", padx=(0, 16))
        mark = tk.Canvas(brand, width=40, height=40, background=COLORS["navy"],
                         highlightthickness=0, takefocus=False)
        draw_logo(mark, 0, 0, 40)
        mark.pack(side="left", padx=(0, 8))
        wordmark = ttk.Frame(brand, style="Sidebar.TFrame")
        wordmark.pack(side="left")
        ttk.Label(wordmark, text="Stayora", style="TopbarBrand.TLabel").pack(anchor="w")
        if subtitle:
            ttk.Label(wordmark, text=subtitle, style="BrandSubtitle.TLabel").pack(anchor="w")
        self._menu = ttk.Frame(self, style="Sidebar.TFrame")
        self._menu.grid(row=0, column=1, sticky="ew")
        self.buttons = {}
        for name in pages:
            self.buttons[name] = ttk.Button(
                self._menu, text=name, style="Topbar.TButton", takefocus=True,
                command=lambda name=name: navigate(name),
            )
        self.exit_button = ttk.Button(
            self._menu, text=exit_label, style="Topbar.TButton", takefocus=True,
            command=exit_command,
        )
        for button in (*self.buttons.values(), self.exit_button):
            _enable_enter(button)
        self._menu.bind("<Configure>", self._layout)
        self._arrange(sum(button.winfo_reqwidth() + 4
                          for button in (*self.buttons.values(), self.exit_button)))

    def _layout(self, event):
        self._arrange(event.width)

    def _arrange(self, width):
        buttons = (*self.buttons.values(), self.exit_button)
        row_height = max(button.winfo_reqheight() for button in buttons) + 8
        x, y = 0, 4
        for button in buttons:
            size = button.winfo_reqwidth() + 4
            if x and x + size > width:
                x = 0
                y += row_height
            button.place(x=x, y=y, width=min(size - 4, max(1, width)))
            x += size
        self._menu.configure(height=y - 4 + row_height)

    def select(self, active_page):
        for name, button in self.buttons.items():
            button.configure(
                style="Active.Topbar.TButton" if name == active_page else "Topbar.TButton"
            )


class PageHeading(ttk.Frame):
    def __init__(self, parent):
        super().__init__(parent)
        self.title = ttk.Label(self, style="Title.TLabel")
        self.title.pack(anchor="w")
        self.description = ttk.Label(self, style="Subtitle.TLabel", justify="left")
        self.description.pack(anchor="w", pady=(4, 0))
        self.bind("<Configure>", self._wrap_description)

    def _wrap_description(self, event):
        self.description.configure(wraplength=max(1, event.width))

    def show(self, title, description):
        self.title.configure(text=title)
        self.description.configure(text=description)


class Card(ttk.Frame):
    def __init__(self, parent, title, value="", description="", *, status=None):
        super().__init__(parent, style="Card.TFrame", padding=16)
        self.title_label = ttk.Label(self, style="Section.TLabel")
        self.title_label.pack(anchor="w")
        self.value_label = ttk.Label(self, style="Metric.TLabel")
        self.description_label = ttk.Label(self, style="CardMuted.TLabel", justify="left")
        self.status_badge = StatusBadge(self)
        self.content = ttk.Frame(self, style="Card.TFrame", borderwidth=0)
        self.content.pack(fill="both", expand=True)
        self.bind("<Configure>", self._wrap)
        self.set_data(title, value, description, status=status)

    def _wrap(self, event):
        width = max(1, event.width - 34)
        for label in (self.title_label, self.value_label, self.description_label):
            label.configure(wraplength=width)

    def set_data(self, title, value="", description="", *, status=None):
        self.status_badge.set_status(status)
        self.title_label.configure(text=title)
        for widget, text in ((self.value_label, value), (self.description_label, description),
                             (self.status_badge, status)):
            if text is None or text == "":
                widget.pack_forget()
            else:
                if widget is not self.status_badge:
                    widget.configure(text=text)
                widget.pack(before=self.content, anchor="w", pady=(4, 0))


class KPICard(Card):
    def __init__(self, parent, title, value="", description="", *, status=None):
        super().__init__(parent, title, value, description, status=status)
        self.title_label.configure(style="CardMuted.TLabel")
        self.value_label.configure(style="Kpi.TLabel")


class StatusBadge(ttk.Label):
    _statuses = {
        "active": ("Aktif", "Success"),
        "cancelled": ("İptal edildi", "Danger"),
        "staying": ("Konaklıyor", "Success"),
        "upcoming": ("Gelecek", "Accent"),
        "completed": ("Tamamlandı", "Accent"),
        "occupied": ("Dolu", "Success"),
        "available": ("Müsait", "Accent"),
    }

    def __init__(self, parent, status=None):
        text, style = self._appearance(status)
        super().__init__(parent, text=text, style=style)

    @classmethod
    def _appearance(cls, status):
        if status is None:
            return "", "Accent.Badge.TLabel"
        if not isinstance(status, str) or status not in cls._statuses:
            raise ValueError("Bilinmeyen görsel durum.")
        text, tone = cls._statuses[status]
        return text, f"{tone}.Badge.TLabel"

    def set_status(self, status):
        text, style = self._appearance(status)
        self.configure(text=text, style=style)


class ScrollableFrame(ttk.Frame):
    def __init__(self, parent):
        super().__init__(parent)
        self.columnconfigure(0, weight=1)
        self.rowconfigure(0, weight=1)
        self.canvas = tk.Canvas(self, background=COLORS["background"],
                                highlightthickness=1, highlightcolor=COLORS["navy"],
                                highlightbackground=COLORS["background"], takefocus=True)
        self.scrollbar = ttk.Scrollbar(self, orient="vertical", command=self.canvas.yview)
        self.canvas.configure(yscrollcommand=self.scrollbar.set, yscrollincrement=24)
        self.canvas.grid(row=0, column=0, sticky="nsew")
        self.scrollbar.grid(row=0, column=1, sticky="ns")
        self.content = ttk.Frame(self.canvas)
        self._window = self.canvas.create_window(0, 0, window=self.content, anchor="nw")
        self.content.bind("<Configure>", self._sync_region)
        self.canvas.bind("<Configure>", self._fit_width)
        for key, amount, unit in (
            ("Up", -1, "units"), ("Down", 1, "units"),
            ("Prior", -1, "pages"), ("Next", 1, "pages"),
        ):
            self.canvas.bind(f"<{key}>", lambda event, n=amount, u=unit: self._scroll(n, u))
        self._toplevel = self.winfo_toplevel()
        self._mac = self.tk.call("tk", "windowingsystem") == "aqua"
        self._wheel_bindings = {
            event: self._toplevel.bind(event, self._wheel, add="+")
            for event in ("<MouseWheel>", "<Button-4>", "<Button-5>")
        }

    def _sync_region(self, event=None):
        self.canvas.configure(scrollregion=self.canvas.bbox(self._window))

    def _fit_width(self, event):
        inset = 2 * int(self.canvas.cget("highlightthickness"))
        self.canvas.itemconfigure(self._window, width=max(1, event.width - inset))
        self._sync_region()

    def _scroll(self, amount, unit):
        self.canvas.yview_scroll(amount, unit)
        return "break"

    def _wheel(self, event):
        # Windows can deliver a wheel event to the focused widget. Follow the pointer.
        widget = self.winfo_containing(event.x_root, event.y_root)
        while widget is not None and widget is not self:
            if isinstance(widget, ScrollableFrame):
                return None
            widget = widget.master
        if widget is None or self.canvas.yview() == (0.0, 1.0):
            return None
        if event.num in (4, 5):
            amount = -1 if event.num == 4 else 1
        elif event.delta:
            step = abs(event.delta) if self._mac else max(1, abs(event.delta) // 120)
            amount = -step if event.delta > 0 else step
        else:
            return None
        return self._scroll(amount, "units")

    def destroy(self):
        for event, binding in self._wheel_bindings.items():
            self._toplevel.unbind(event, binding)
        self._wheel_bindings.clear()
        super().destroy()
