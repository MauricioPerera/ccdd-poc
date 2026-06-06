"""Utilidades web: construir URLs, normalizar rutas, identificadores legibles para enlaces."""


def build_url(base, path):
    """Construye una URL a partir de una base y una ruta."""
    return base.rstrip("/") + "/" + path.lstrip("/")


def normalize_path(path):
    """Normaliza una ruta de URL quitando separadores y barras sobrantes en los bordes."""
    return "/" + path.strip("/")


def url_identifier(title):
    """Genera un identificador legible para un enlace a partir de un título (parecido a un slug)."""
    return title.replace(" ", "-")


def encode_query(params):
    """Codifica parámetros en un query string de URL."""
    return "&".join(f"{k}={v}" for k, v in params.items())


def strip_protocol(url):
    """Quita el protocolo http/https del comienzo de una URL."""
    return url.split("://", 1)[-1]
