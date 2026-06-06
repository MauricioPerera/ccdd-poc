"""Validación de datos: emails y URLs. (Módulo distractor — ningún issue lo apunta.)"""
import re


def is_email(s):
    """Valida (de forma simple) si s parece un email."""
    return bool(re.match(r'^[^@\s]+@[^@\s]+\.[^@\s]+$', s))


def is_url(s):
    """Valida (de forma simple) si s parece una URL http(s)."""
    return s.startswith('http://') or s.startswith('https://')
