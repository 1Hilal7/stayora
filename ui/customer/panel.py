from tkinter import ttk


class CustomerPanel(ttk.Frame):
    """Temporary customer entry page for shared development."""

    def __init__(self, parent, app, service):
        super().__init__(parent, padding=24)
        ttk.Label(self, text="Müşteri paneli", style="Title.TLabel").grid(sticky="w")
        ttk.Label(
            self, text="Geçici geliştirme ekranı. Müşteri işlemleri hazırlanıyor.",
            style="Subtitle.TLabel",
        ).grid(sticky="w", pady=16)
        ttk.Button(self, text="Ana sayfa", command=app.show_home,
                   style="Secondary.TButton").grid(sticky="w")
