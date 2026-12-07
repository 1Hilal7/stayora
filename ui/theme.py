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

    style.configure(
        "Sidebar.TButton", anchor="w", padding=(12, 8), background=COLORS["navy"],
        foreground=COLORS["surface"], bordercolor="#375569",
        lightcolor=COLORS["navy"], darkcolor=COLORS["navy"],
    )
    style.map("Sidebar.TButton", background=[("active", "#25465A")],
              bordercolor=[("focus", COLORS["accent"])],
              focuscolor=[("focus", COLORS["accent"])])
    style.configure(
        "Active.Sidebar.TButton", background=COLORS["accent"], foreground=COLORS["navy"],
        bordercolor=COLORS["accent"], lightcolor=COLORS["accent"], darkcolor=COLORS["accent"],
        font=(FONT_FAMILY, 11, "bold"),
    )
    style.map("Active.Sidebar.TButton", background=[("active", "#E4CBA5")],
              bordercolor=[("focus", COLORS["navy"])],
              focuscolor=[("focus", COLORS["navy"])])
    style.configure("Card.TLabelframe", background=COLORS["surface"],
                    bordercolor=COLORS["border"], borderwidth=1, relief="solid")
    style.configure("Card.TLabelframe.Label", background=COLORS["background"],
                    foreground=COLORS["navy"], font=(FONT_FAMILY, 11, "bold"))
    style.configure("CardMuted.TLabel", background=COLORS["surface"], foreground=COLORS["muted"])
    style.configure("Quote.CardBody.TLabel", font=(FONT_FAMILY, 11, "bold"))
    style.configure("Metric.TLabel", background=COLORS["surface"],
                    foreground=COLORS["navy"], font=(FONT_FAMILY, 20, "bold"))
    style.configure("Status.TLabel", foreground=COLORS["muted"])
    for name in ("success", "danger"):
        style.configure(f"{name.title()}.Status.TLabel", foreground=COLORS[name])
        style.configure(f"{name.title()}.CardBody.TLabel", foreground=COLORS[name])
    style.configure("Occupancy.Horizontal.TProgressbar", background=COLORS["navy"],
                    troughcolor=COLORS["border"], lightcolor=COLORS["navy"],
                    darkcolor=COLORS["navy"], bordercolor=COLORS["border"], thickness=10)

    for field in ("TEntry", "TCombobox"):
        style.configure(field, fieldbackground=COLORS["surface"], bordercolor=COLORS["border"],
                        padding=(6, 4))
        style.map(
            field, bordercolor=[("focus", COLORS["navy"])],
            fieldbackground=[("disabled", COLORS["background"]), ("readonly", COLORS["surface"])],
        )

    style.configure("App.Treeview", background=COLORS["surface"],
                    fieldbackground=COLORS["surface"], rowheight=32)
    style.configure("App.Treeview.Heading", background=COLORS["background"],
                    foreground=COLORS["navy"], bordercolor=COLORS["border"],
                    padding=(8, 6), font=(FONT_FAMILY, 11, "bold"))
    style.map("App.Treeview", bordercolor=[("focus", COLORS["navy"])],
              background=[("selected", COLORS["navy"])],
              foreground=[("selected", COLORS["surface"])])
