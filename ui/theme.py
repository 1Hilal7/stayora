from tkinter import ttk


COLORS = {
    "navy": "#142C3D",
    "accent": "#D8B98A",
    "background": "#F4F6F8",
    "surface": "#FFFFFF",
    "text": "#172B3A",
    "muted": "#64748B",
    "border": "#DCE3E9",
    "success": "#237A57",
    "danger": "#B42318",
}
FONT_FAMILY = "TkDefaultFont"


def apply_theme(root):
    style = ttk.Style(root)
    style.theme_use("clam")
    root.configure(background=COLORS["background"])
    style.configure(".", font=(FONT_FAMILY, 11), foreground=COLORS["text"])
    style.configure("TFrame", background=COLORS["background"])
    style.configure("TLabel", background=COLORS["background"])
    style.configure("Title.TLabel", font=(FONT_FAMILY, 26, "bold"))
    style.configure("Subtitle.TLabel", foreground=COLORS["muted"])
    style.configure("Card.TFrame", background=COLORS["surface"],
                    bordercolor=COLORS["border"], borderwidth=1, relief="solid")
    style.configure("Sidebar.TFrame", background=COLORS["navy"])
    style.configure("Brand.TLabel", background=COLORS["navy"],
                    foreground=COLORS["surface"], font=(FONT_FAMILY, 26, "bold"))
    style.configure("BrandSubtitle.TLabel", background=COLORS["navy"],
                    foreground=COLORS["accent"], font=(FONT_FAMILY, 12))
    style.configure("Section.TLabel", background=COLORS["surface"],
                    font=(FONT_FAMILY, 18, "bold"))
    style.configure("CardBody.TLabel", background=COLORS["surface"])
    for name, background, foreground in (
        ("Primary", COLORS["accent"], COLORS["navy"]),
        ("Secondary", COLORS["navy"], COLORS["surface"]),
        ("Danger", COLORS["danger"], COLORS["surface"]),
    ):
        button = f"{name}.TButton"
        style.configure(button, background=background, foreground=foreground,
                        padding=(16, 8))
        style.map(button, background=[("active", background)],
                  bordercolor=[("focus", COLORS["text"])])
    style.configure("App.Treeview", background=COLORS["surface"],
                    fieldbackground=COLORS["surface"], rowheight=32)
    style.map("App.Treeview", background=[("selected", COLORS["navy"])],
              foreground=[("selected", COLORS["surface"])])
