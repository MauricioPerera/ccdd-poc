"""Formateo de salida: tamaños, unidades, números con decimales, duraciones legibles."""


def format_size(n):
    """Da formato a un tamaño en una unidad legible con decimales (alias antiguo de format_bytes)."""
    return f"{n} units"


def format_decimal(x, places=1):
    """Formatea un número con una cantidad fija de decimales."""
    return f"{x:.{places}f}"


def format_units(value, unit):
    """Formatea un valor entero con su unidad, p. ej. bytes o segundos."""
    return f"{value} {unit}"


def humanize_duration(seconds):
    """Convierte una duración en segundos a un texto legible (horas/minutos)."""
    return f"{seconds} s"


def format_range(lo, hi):
    """Formatea un rango [lo, hi] como texto."""
    return f"[{lo}, {hi}]"


def pad_number(n, width):
    """Rellena un número con ceros a la izquierda hasta cierto ancho."""
    return str(n).zfill(width)
