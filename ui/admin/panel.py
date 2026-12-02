from tkinter import ttk


class AdminPanel(ttk.Frame):
    """Temporary page reached through the administrator route."""

    def __init__(self, parent, app, service):
        super().__init__(parent, padding=24)
        ttk.Label(self, text="Yönetici paneli", style="Title.TLabel").grid(sticky="w")
        ttk.Label(
            self, text="Geçici geliştirme ekranı. Yönetim işlemleri hazırlanıyor.",
            style="Subtitle.TLabel",
        ).grid(sticky="w", pady=16)
        ttk.Button(self, text="Oturumu kapat", command=app.logout,
                   style="Secondary.TButton").grid(sticky="w")
