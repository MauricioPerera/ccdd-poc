# Mismos 6 bugs que el POC #2, pero con historias SOLO-SÍNTOMA: no nombran la función ni muestran
# la llamada. El vocabulario está elegido para pisar los módulos distractores (web/formatting/parsing/
# sequences). El retrieval usa SOLO la historia -> mide la localización pura.

ISSUES = [
{
    "id": "A_slug_trim",
    "story": ("Al convertir títulos en identificadores legibles para enlaces de URL, los caracteres "
              "separadores quedan colgando en los extremos del resultado en lugar de eliminarse."),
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
    "story": ("Cuando un texto es más corto o igual que el límite establecido, al acortarlo igual se le "
              "agregan puntos suspensivos, en lugar de dejarlo intacto."),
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
    "story": ("Al restringir un valor dentro de un rango permitido, los valores por debajo del mínimo no "
              "se elevan al límite inferior: se devuelven sin cambios."),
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
    "story": ("Al mostrar tamaños en su unidad más pequeña (bytes), aparece un decimal innecesario; los "
              "valores enteros deberían verse sin parte decimal."),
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
    "story": ("Al eliminar elementos repetidos de una lista, se pierde el orden de aparición original: "
              "el resultado queda ordenado en vez de respetar el orden en que aparecían."),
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
    "story": ("Al interpretar una duración que combina varias unidades de tiempo (horas y minutos "
              "juntos), se produce un error; solo se acepta una unidad por vez."),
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
