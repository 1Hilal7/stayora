from tkinter import ttk


class Sidebar(ttk.Frame):
    def __init__(self, parent, subtitle, pages, navigate, exit_label, exit_command):
        super().__init__(parent, style="Sidebar.TFrame", padding=16)
        ttk.Label(self, text="STAYORA", style="Brand.TLabel").pack(anchor="w")
        ttk.Label(self, text=subtitle, style="BrandSubtitle.TLabel").pack(
            anchor="w", pady=(2, 24)
        )
        self.buttons = {}
        for name in pages:
            button = ttk.Button(
                self, text=name, width=20, style="Sidebar.TButton",
                command=lambda name=name: navigate(name),
            )
            button.pack(fill="x", pady=(0, 6))
            self.buttons[name] = button
        ttk.Button(
            self, text=exit_label, command=exit_command, style="Sidebar.TButton",
        ).pack(side="bottom", fill="x", pady=(16, 0))

    def select(self, active_page):
        for name, button in self.buttons.items():
            button.configure(
                style="Active.Sidebar.TButton" if name == active_page else "Sidebar.TButton"
            )


class PageHeading(ttk.Frame):
    def __init__(self, parent):
        super().__init__(parent)
        self.title = ttk.Label(self, style="Title.TLabel")
        self.title.pack(anchor="w")
        self.description = ttk.Label(self, style="Subtitle.TLabel")
        self.description.pack(anchor="w", pady=(2, 0))

    def show(self, title, description):
        self.title.configure(text=title)
        self.description.configure(text=description)
