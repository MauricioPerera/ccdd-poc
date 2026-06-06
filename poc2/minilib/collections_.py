"""Utilidades de colecciones: quitar duplicados, partir listas en bloques."""


def dedupe(lst):
    """Quita los elementos duplicados de una lista."""
    return sorted(set(lst))  # BUG: pierde el orden de aparición original


def chunk(lst, n):
    """Parte lst en bloques consecutivos de tamaño n."""
    return [lst[i:i + n] for i in range(0, len(lst), n)]
