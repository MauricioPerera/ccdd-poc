"""Utilidades de fechas y tiempos: parsear duraciones tipo '1h30m' a segundos."""
import re


def parse_duration(s):
    """Parsea una duración ('1h', '30m', '45s') a segundos."""
    units = {'h': 3600, 'm': 60, 's': 1}
    m = re.match(r'^(\d+)([hms])$', s)  # BUG: solo soporta UNA unidad, no combinadas ('1h30m')
    if not m:
        raise ValueError(s)
    return int(m.group(1)) * units[m.group(2)]
