"""Utilidades de texto: slugs para URLs, truncado, conteo de palabras."""
import re


def slugify(text):
    """Convierte un texto en un slug para URL (minúsculas, separadores a guion)."""
    return re.sub(r'[^a-z0-9]+', '-', text.lower())  # BUG: no quita guiones del inicio/fin


def truncate(s, n):
    """Trunca s a n caracteres agregando puntos suspensivos."""
    return s[:n] + "..."  # BUG: agrega '...' aunque s sea más corto o igual que n


def word_count(s):
    """Cuenta las palabras de s separadas por espacios."""
    return len(s.split())
