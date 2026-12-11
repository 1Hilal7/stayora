from decimal import Decimal

from ui.components import ScrollableFrame


def format_money(value):
    """Tutarı Türkçe para biçimine dönüştürür."""
    amount = Decimal(str(value))
    return (
        f"{amount:,.2f}"
        .replace(",", "X")
        .replace(".", ",")
        .replace("X", ".")
        + " TL"
    )


class TableControls(ScrollableFrame):
    """Keep the table visible while long forms scroll independently."""

    def __init__(self, parent):
        super().__init__(parent)
        self.pack(fill="x")
        self.canvas.configure(height=1)
        parent.bind("<Configure>", self._fit_height, add="+")
        self.content.bind("<Configure>", self._fit_height, add="+")

    def _fit_height(self, event):
        # Leave space for the status, headers, scrollbars and at least two rows.
        available = max(1, self.master.winfo_height() - 190)
        self.canvas.configure(height=min(available, self.content.winfo_reqheight()))

    def bind_controls(self):
        def follow(event):
            self.reveal(event.widget)

        pending = [self.content]
        while pending:
            widget = pending.pop()
            widget.bind("<FocusIn>", follow, add="+")
            pending.extend(widget.winfo_children())

    def reveal(self, widget):
        self.update_idletasks()
        top = widget.winfo_rooty() - self.content.winfo_rooty()
        bottom = top + widget.winfo_height()
        start = self.canvas.canvasy(0)
        height = self.canvas.winfo_height()
        if top < start or bottom > start + height:
            self.canvas.yview_moveto(max(0, top - 16) / max(1, self.content.winfo_height()))
