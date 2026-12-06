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
    style.configure("HomeBrand.TLabel", background=COLORS["navy"],
                    foreground=COLORS["surface"], font=(FONT_FAMILY, 39, "bold"))
    style.configure("HomeBrandBody.TLabel", background=COLORS["navy"],
                    foreground=COLORS["border"], font=(FONT_FAMILY, 12))
    style.configure("HomeTitle.TLabel", font=(FONT_FAMILY, 32, "bold"))

    style.map("TButton", focuscolor=[("focus", COLORS["navy"])])
    for name, background, foreground, hover, pressed, focus in (
        ("Primary", COLORS["accent"], COLORS["navy"], "#E4CBA5", "#C6A36F", COLORS["navy"]),
        ("Secondary", COLORS["navy"], COLORS["surface"], "#25465A", "#0D2230", COLORS["accent"]),
        ("Danger", COLORS["danger"], COLORS["surface"], "#972019", "#791B15", COLORS["surface"]),
    ):
        button = f"{name}.TButton"
        style.configure(
            button, background=background, foreground=foreground, padding=(16, 8),
            bordercolor=background, lightcolor=background, darkcolor=background,
            focuscolor=focus,
        )
        fills = [("disabled", COLORS["border"]), ("pressed", pressed), ("active", hover)]
        style.map(
            button, background=fills, lightcolor=fills, darkcolor=fills,
            foreground=[("disabled", COLORS["muted"])],
            bordercolor=[("disabled", COLORS["border"]), ("focus", focus)],
            focuscolor=[("focus", focus)],
        )

    for field in ("TEntry", "TCombobox"):
        style.configure(field, fieldbackground=COLORS["surface"], bordercolor=COLORS["border"])
        style.map(
            field, bordercolor=[("focus", COLORS["navy"])],
            fieldbackground=[("disabled", COLORS["background"]), ("readonly", COLORS["surface"])],
        )

    style.configure("App.Treeview", background=COLORS["surface"],
                    fieldbackground=COLORS["surface"], rowheight=32)
    style.configure("App.Treeview.Heading", background=COLORS["background"],
                    foreground=COLORS["navy"], bordercolor=COLORS["border"])
    style.map("App.Treeview", background=[("selected", COLORS["navy"])],
              foreground=[("selected", COLORS["surface"])])
