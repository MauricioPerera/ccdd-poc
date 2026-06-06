"""Operaciones sobre secuencias: orden, únicos, agrupamiento, conteo de repeticiones."""


def unique_sorted(lst):
    """Devuelve los elementos únicos de una lista, ordenados."""
    return sorted(set(lst))


def group_by(lst, key):
    """Agrupa elementos de una lista según una función clave, preservando el orden."""
    out = {}
    for x in lst:
        out.setdefault(key(x), []).append(x)
    return out


def count_repeats(lst):
    """Cuenta cuántas veces se repite cada elemento de una lista."""
    out = {}
    for x in lst:
        out[x] = out.get(x, 0) + 1
    return out


def reorder(lst, indices):
    """Reordena una lista según una secuencia de índices."""
    return [lst[i] for i in indices]


def first_unique(lst):
    """Devuelve el primer elemento que no se repite, preservando el orden de aparición."""
    counts = count_repeats(lst)
    for x in lst:
        if counts[x] == 1:
            return x
    return None
