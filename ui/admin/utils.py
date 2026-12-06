from decimal import Decimal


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