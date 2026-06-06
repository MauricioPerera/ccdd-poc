# 8 tareas greenfield de funciones puras. Graduadas en dificultad.
# El modelo ve 'story' (no los tests). 'test_code' es el ORÁCULO (unittest).

TASKS = [
{
"id": "01_chunk",
"story": (
"Como dev quiero `chunk(lst: list, n: int) -> list[list]` que parta `lst` en sublistas "
"consecutivas de tamaño `n` (la última puede ser más corta). `n` es >= 1. "
"Ejemplos: chunk([1,2,3,4,5],2) -> [[1,2],[3,4],[5]]; chunk([],3) -> []."
),
"test_code": '''import unittest
from solution import chunk
class T(unittest.TestCase):
    def test_basic(self): self.assertEqual(chunk([1,2,3,4,5],2), [[1,2],[3,4],[5]])
    def test_exact(self): self.assertEqual(chunk([1,2,3,4],2), [[1,2],[3,4]])
    def test_empty(self): self.assertEqual(chunk([],3), [])
    def test_n_bigger(self): self.assertEqual(chunk([1,2],5), [[1,2]])
    def test_n_one(self): self.assertEqual(chunk([1,2,3],1), [[1],[2],[3]])
if __name__=="__main__": unittest.main()
''',
},
{
"id": "02_roman",
"story": (
"Como dev quiero `roman_to_int(s: str) -> int` que convierta un numeral romano válido "
"(símbolos I,V,X,L,C,D,M) a entero. Soporta sustractivos (IV=4, IX=9, XL=40, XC=90, CD=400, CM=900). "
"Ejemplos: 'III'->3, 'LVIII'->58, 'MCMXCIV'->1994."
),
"test_code": '''import unittest
from solution import roman_to_int
class T(unittest.TestCase):
    def test_iii(self): self.assertEqual(roman_to_int("III"), 3)
    def test_iv(self): self.assertEqual(roman_to_int("IV"), 4)
    def test_ix(self): self.assertEqual(roman_to_int("IX"), 9)
    def test_lviii(self): self.assertEqual(roman_to_int("LVIII"), 58)
    def test_mcmxciv(self): self.assertEqual(roman_to_int("MCMXCIV"), 1994)
    def test_m(self): self.assertEqual(roman_to_int("M"), 1000)
if __name__=="__main__": unittest.main()
''',
},
{
"id": "03_flatten",
"story": (
"Como dev quiero `flatten(nested: list) -> list` que aplane una lista anidada arbitrariamente "
"(solo listas; los demás valores son hojas) preservando el orden. "
"Ejemplo: flatten([1,[2,[3,4],5]]) -> [1,2,3,4,5]; flatten([]) -> []."
),
"test_code": '''import unittest
from solution import flatten
class T(unittest.TestCase):
    def test_basic(self): self.assertEqual(flatten([1,[2,[3,4],5]]), [1,2,3,4,5])
    def test_empty(self): self.assertEqual(flatten([]), [])
    def test_flat(self): self.assertEqual(flatten([1,2,3]), [1,2,3])
    def test_deep(self): self.assertEqual(flatten([[[[1]]]]), [1])
    def test_empties(self): self.assertEqual(flatten([1,[],[2,[]],3]), [1,2,3])
if __name__=="__main__": unittest.main()
''',
},
{
"id": "04_slugify",
"story": (
"Como dev quiero `slugify(text: str) -> str`: pasar a minúsculas; reemplazar cada secuencia de "
"caracteres que NO sean [a-z0-9] por un único guion '-'; quitar guiones al inicio y al final. "
"Solo caracteres ASCII a-z y 0-9 sobreviven (los no-ascii se tratan como separadores). "
"Ejemplos: 'Hello, World!' -> 'hello-world'; '  A__B  ' -> 'a-b'; 'café' -> 'caf'; '' -> ''."
),
"test_code": '''import unittest
from solution import slugify
class T(unittest.TestCase):
    def test_basic(self): self.assertEqual(slugify("Hello, World!"), "hello-world")
    def test_underscores(self): self.assertEqual(slugify("  A__B  "), "a-b")
    def test_nonascii(self): self.assertEqual(slugify("café"), "caf")
    def test_spaces(self): self.assertEqual(slugify("Multiple   Spaces"), "multiple-spaces")
    def test_strip(self): self.assertEqual(slugify("---already---"), "already")
    def test_empty(self): self.assertEqual(slugify(""), "")
if __name__=="__main__": unittest.main()
''',
},
{
"id": "05_merge_intervals",
"story": (
"Como dev quiero `merge_intervals(intervals: list[list[int]]) -> list[list[int]]` que mezcle "
"intervalos [inicio,fin] que se solapen o sean adyacentes (fin==inicio), y devuelva la lista "
"resultante ordenada por inicio. Ejemplo: [[1,3],[2,6],[8,10]] -> [[1,6],[8,10]]; [[1,4],[4,5]] -> [[1,5]]."
),
"test_code": '''import unittest
from solution import merge_intervals
class T(unittest.TestCase):
    def test_basic(self): self.assertEqual(merge_intervals([[1,3],[2,6],[8,10],[15,18]]), [[1,6],[8,10],[15,18]])
    def test_adjacent(self): self.assertEqual(merge_intervals([[1,4],[4,5]]), [[1,5]])
    def test_contained(self): self.assertEqual(merge_intervals([[1,4],[2,3]]), [[1,4]])
    def test_empty(self): self.assertEqual(merge_intervals([]), [])
    def test_unsorted(self): self.assertEqual(merge_intervals([[5,6],[1,2]]), [[1,2],[5,6]])
if __name__=="__main__": unittest.main()
''',
},
{
"id": "06_caesar",
"story": (
"Como dev quiero `caesar(text: str, shift: int) -> str`: desplazar cada letra `shift` posiciones "
"en el alfabeto inglés, con wrap (a..z y A..Z por separado), preservando mayúsculas/minúsculas y "
"dejando intactos los caracteres no-letra. Ejemplos: caesar('abc',1)->'bcd'; caesar('XYZ',3)->'ABC'; "
"caesar('Hello, World!',13)->'Uryyb, Jbeyq!'."
),
"test_code": '''import unittest
from solution import caesar
class T(unittest.TestCase):
    def test_abc(self): self.assertEqual(caesar("abc",1), "bcd")
    def test_wrap(self): self.assertEqual(caesar("xyz",3), "abc")
    def test_upper(self): self.assertEqual(caesar("XYZ",3), "ABC")
    def test_rot13(self): self.assertEqual(caesar("Hello, World!",13), "Uryyb, Jbeyq!")
    def test_zero(self): self.assertEqual(caesar("abc",0), "abc")
    def test_full(self): self.assertEqual(caesar("abc",26), "abc")
if __name__=="__main__": unittest.main()
''',
},
{
"id": "07_format_duration",
"story": (
"Como dev quiero `format_duration(seconds: int) -> str` (seconds >= 0) que devuelva las unidades "
"horas/minutos/segundos como 'Xh Ym Zs' OMITIENDO las unidades con valor cero, separadas por un "
"espacio. Si todo es cero, devolver '0s'. Ejemplos: 3661->'1h 1m 1s'; 90->'1m 30s'; 45->'45s'; "
"3600->'1h'; 3645->'1h 45s'; 0->'0s'."
),
"test_code": '''import unittest
from solution import format_duration
class T(unittest.TestCase):
    def test_all(self): self.assertEqual(format_duration(3661), "1h 1m 1s")
    def test_ms(self): self.assertEqual(format_duration(90), "1m 30s")
    def test_s(self): self.assertEqual(format_duration(45), "45s")
    def test_h(self): self.assertEqual(format_duration(3600), "1h")
    def test_skip_zero(self): self.assertEqual(format_duration(3645), "1h 45s")
    def test_zero(self): self.assertEqual(format_duration(0), "0s")
if __name__=="__main__": unittest.main()
''',
},
{
"id": "08_most_common_char",
"story": (
"Como dev quiero `most_common_char(s: str) -> str` que devuelva el carácter más frecuente de `s`. "
"En caso de empate, el que aparece PRIMERO en `s`. Para string vacío, devolver ''. "
"Ejemplos: 'aabbbc'->'b'; 'abab'->'a' (empate a/b, gana 'a' por aparecer primero); ''->''."
),
"test_code": '''import unittest
from solution import most_common_char
class T(unittest.TestCase):
    def test_basic(self): self.assertEqual(most_common_char("aabbbc"), "b")
    def test_tie(self): self.assertEqual(most_common_char("abab"), "a")
    def test_empty(self): self.assertEqual(most_common_char(""), "")
    def test_single(self): self.assertEqual(most_common_char("xyz"), "x")
    def test_tie2(self): self.assertEqual(most_common_char("aabb"), "a")
if __name__=="__main__": unittest.main()
''',
},
]
