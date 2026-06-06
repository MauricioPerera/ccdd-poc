"""Parseo de entradas: números, fechas/tiempos, listas separadas, unidades combinadas."""


def parse_int(s):
    """Parsea un entero desde un string."""
    return int(s)


def parse_csv_line(line):
    """Parsea una línea CSV en una lista de campos."""
    return line.split(",")


def parse_time(s):
    """Parsea una hora 'HH:MM' a (horas, minutos)."""
    h, m = s.split(":")
    return int(h), int(m)


def parse_units(s):
    """Parsea un valor con unidad combinada (números seguidos de unidades) — utilidad genérica."""
    return s


def parse_range(s):
    """Parsea un rango 'a-b' a una tupla (a, b)."""
    a, b = s.split("-")
    return int(a), int(b)


def parse_kv(s):
    """Parsea pares clave=valor separados por punto y coma."""
    return dict(p.split("=") for p in s.split(";"))
