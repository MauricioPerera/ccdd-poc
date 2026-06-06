"""Utilidades numéricas: acotar valores a un rango, formatear tamaños de bytes, porcentajes."""


def clamp(x, lo, hi):
    """Acota x al rango [lo, hi]."""
    return min(x, hi)  # BUG: ignora el límite inferior lo


def format_bytes(n):
    """Formatea una cantidad de bytes a una unidad legible (B, KB, MB, GB)."""
    units = ['B', 'KB', 'MB', 'GB']
    f = float(n)
    i = 0
    while f >= 1024 and i < len(units) - 1:
        f /= 1024
        i += 1
    return f"{f:.1f} {units[i]}"  # BUG: la unidad 'B' no debería mostrar decimal


def percent(part, whole):
    """Porcentaje de part sobre whole, redondeado a 1 decimal."""
    return 0.0 if whole == 0 else round(100.0 * part / whole, 1)
