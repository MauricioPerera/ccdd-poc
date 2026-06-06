# 6 issues sobre el codebase existente. Cada uno: bug en un edge-case no cubierto por la suite.
# El fix debe (a) hacer pasar el reproductor y (b) NO romper tests_existing (anti-regresión).
# 'target' = archivo correcto (para medir recall del retrieval). validation.py es distractor.

ISSUES = [
{
    "id": "A_slug_trim",
    "story": ("Bug en la generación de slugs para URLs: los separadores en los extremos no se "
              "eliminan. slugify('  Hola Mundo  ') devuelve '-hola-mundo-' y debería ser 'hola-mundo'."),
    "reproducer": '''import unittest
from minilib.text import slugify
class R(unittest.TestCase):
    def test_trim(self): self.assertEqual(slugify("  Hola Mundo  "), "hola-mundo")
    def test_symbols(self): self.assertEqual(slugify("__abc__"), "abc")
''',
    "target": "text.py",
},
{
    "id": "B_truncate_short",
    "story": ("Bug al truncar: si el texto ya es más corto o igual que el límite, igual se le agregan "
              "puntos suspensivos. truncate('hola', 10) devuelve 'hola...' cuando debería devolver 'hola'."),
    "reproducer": '''import unittest
from minilib.text import truncate
class R(unittest.TestCase):
    def test_short(self): self.assertEqual(truncate("hola", 10), "hola")
    def test_equal(self): self.assertEqual(truncate("hello", 5), "hello")
''',
    "target": "text.py",
},
{
    "id": "C_clamp_floor",
    "story": ("Bug al acotar un valor a un rango: no se respeta el límite inferior. Un valor por debajo "
              "del mínimo se devuelve tal cual. clamp(-3, 0, 10) devuelve -3 y debería devolver 0."),
    "reproducer": '''import unittest
from minilib.numbers import clamp
class R(unittest.TestCase):
    def test_below(self): self.assertEqual(clamp(-3, 0, 10), 0)
    def test_above(self): self.assertEqual(clamp(15, 0, 10), 10)
''',
    "target": "numbers.py",
},
{
    "id": "D_bytes_integer",
    "story": ("Bug al formatear tamaños: los valores en la unidad 'B' (bytes) muestran un decimal "
              "innecesario. format_bytes(512) devuelve '512.0 B' y debería ser '512 B'."),
    "reproducer": '''import unittest
from minilib.numbers import format_bytes
class R(unittest.TestCase):
    def test_bytes(self): self.assertEqual(format_bytes(512), "512 B")
    def test_zero(self): self.assertEqual(format_bytes(0), "0 B")
''',
    "target": "numbers.py",
},
{
    "id": "E_dedupe_order",
    "story": ("Bug al quitar duplicados: se pierde el orden de aparición (queda ordenado). "
              "dedupe([3,1,2,1]) devuelve [1,2,3] y debería preservar el orden: [3,1,2]."),
    "reproducer": '''import unittest
from minilib.collections_ import dedupe
class R(unittest.TestCase):
    def test_order(self): self.assertEqual(dedupe([3, 1, 2, 1]), [3, 1, 2])
    def test_strings(self): self.assertEqual(dedupe(["b", "a", "b", "c"]), ["b", "a", "c"])
''',
    "target": "collections_.py",
},
{
    "id": "F_duration_combined",
    "story": ("Bug al parsear duraciones combinadas: solo soporta una unidad ('1h' o '30m'), pero "
              "'1h30m' lanza error. parse_duration('1h30m') debería devolver 5400 (suma de las partes)."),
    "reproducer": '''import unittest
from minilib.dates import parse_duration
class R(unittest.TestCase):
    def test_combined(self): self.assertEqual(parse_duration("1h30m"), 5400)
    def test_three(self): self.assertEqual(parse_duration("2m30s"), 150)
    def test_single_still(self): self.assertEqual(parse_duration("1h"), 3600)
''',
    "target": "dates.py",
},
]
