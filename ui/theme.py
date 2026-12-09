from tkinter import font, ttk


COLORS = {
    "navy": "#142C3D",
    "accent": "#C9A875",
    "background": "#F7F4EE",
    "surface": "#FFFFFF",
    "text": "#242C35",
    "muted": "#64748B",
    "border": "#E5DED3",
    "success": "#34765E",
    "danger": "#B42318",
    "success-soft": "#E2EEE6",
    "accent-soft": "#F1E7D3",
    "danger-soft": "#F8E3E3",
}
FONT_FAMILY = "TkDefaultFont"
SPACING = (4, 8, 12, 16, 24, 32)


def _heading_family(root):
    families = {family.casefold(): family for family in font.families(root)}
    for candidate in ("georgia", "times new roman", "times", "liberation serif", "dejavu serif"):
        if candidate in families:
            return families[candidate]
    # Tk resolves this portable family alias to the platform's serif font.
    return "Times"


def apply_theme(root):
    style = ttk.Style(root)
    style.theme_use("clam")
    heading = _heading_family(root)
    root.configure(background=COLORS["background"])
    style.configure(".", font=(FONT_FAMILY, 11), foreground=COLORS["text"])
    style.configure("TFrame", background=COLORS["background"])
    style.configure("TLabel", background=COLORS["background"])
    style.configure("Title.TLabel", font=(heading, 26))
    style.configure("Subtitle.TLabel", foreground=COLORS["muted"])
    style.configure("Card.TFrame", background=COLORS["surface"],
                    bordercolor=COLORS["border"], borderwidth=1, relief="solid")
    style.configure("Sidebar.TFrame", background=COLORS["navy"])
    style.configure("Brand.TLabel", background=COLORS["navy"],
                    foreground=COLORS["surface"], font=(heading, 26))
    style.configure("BrandSubtitle.TLabel", background=COLORS["navy"],
                    foreground=COLORS["accent"], font=(FONT_FAMILY, 12))
    style.configure("Section.TLabel", background=COLORS["surface"],
                    font=(heading, 18))
    style.configure("CardBody.TLabel", background=COLORS["surface"])
    style.configure("HomeBrand.TLabel", background=COLORS["navy"],
                    foreground=COLORS["surface"], font=(heading, 56))
    style.configure("HomeBrandBody.TLabel", background=COLORS["navy"],
                    foreground=COLORS["border"], font=(FONT_FAMILY, 12))
    style.configure("HomeTitle.TLabel", font=(heading, 36))
    style.configure("HomeEyebrow.TLabel", foreground=COLORS["navy"],
                    font=(FONT_FAMILY, 10, "bold"))
    style.configure("HomeSignature.TLabel", background=COLORS["navy"],
                    foreground=COLORS["accent"], font=(FONT_FAMILY, 10))

    style.map("TButton", focuscolor=[("focus", COLORS["navy"])])
    for name, background, foreground, hover, pressed, focus in (
        ("Primary", COLORS["accent"], COLORS["navy"], COLORS["accent-soft"], "#BB965E", COLORS["navy"]),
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

    for prefix in ("Sidebar", "Topbar"):
        for active in (False, True):
            button = f"{prefix}.TButton"
            if active:
                button = f"Active.{button}"
            base = COLORS["accent" if active else "navy"]
            ink = COLORS["navy" if active else "surface"]
            focus = COLORS["navy" if active else "accent"]
            hover = COLORS["accent-soft"] if active else "#25465A"
            pressed = "#BB965E" if active else "#0D2230"
            style.configure(
                button, anchor="w", padding=(12, 8), background=base,
                foreground=ink, bordercolor=base, lightcolor=base, darkcolor=base,
            )
            fills = [("disabled", COLORS["border"]), ("pressed", pressed), ("active", hover)]
            style.map(
                button, background=fills, lightcolor=fills, darkcolor=fills,
                foreground=[("disabled", COLORS["muted"])],
                bordercolor=[("disabled", COLORS["border"]), ("focus", focus)],
                focuscolor=[("focus", focus)],
            )
    for tone, foreground in (("success", "success"), ("danger", "danger"), ("accent", "navy")):
        style.configure(
            f"{tone.title()}.Badge.TLabel", background=COLORS[f"{tone}-soft"],
            foreground=COLORS[foreground], padding=(8, 4),
        )
    style.configure("TopbarBrand.TLabel", background=COLORS["navy"],
                    foreground=COLORS["surface"], font=(heading, 22))
    style.configure("Kpi.TLabel", background=COLORS["surface"],
                    foreground=COLORS["navy"], font=(heading, 28))
    style.configure("Card.TLabelframe", background=COLORS["surface"],
                    bordercolor=COLORS["border"], borderwidth=1, relief="solid")
    style.configure("Card.TLabelframe.Label", background=COLORS["background"],
                    foreground=COLORS["navy"], font=(FONT_FAMILY, 11, "bold"))
    style.configure("CardMuted.TLabel", background=COLORS["surface"], foreground=COLORS["muted"])
    style.configure("Quote.CardBody.TLabel", font=(FONT_FAMILY, 11, "bold"))
    style.configure("Metric.TLabel", background=COLORS["surface"],
                    foreground=COLORS["navy"], font=(heading, 24))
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
