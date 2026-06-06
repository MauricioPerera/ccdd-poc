"""Suite existente: cubre los caminos felices. DEBE seguir verde tras cualquier fix (anti-regresión).
Pasa sobre el código con bugs porque ninguno de estos casos toca los edge-cases buggeados."""
import unittest
from minilib.text import slugify, truncate, word_count
from minilib.numbers import clamp, format_bytes, percent
from minilib.collections_ import dedupe, chunk
from minilib.dates import parse_duration
from minilib.validation import is_email, is_url


class Existing(unittest.TestCase):
    def test_slugify_basic(self): self.assertEqual(slugify("Hello World"), "hello-world")
    def test_truncate_long(self): self.assertEqual(truncate("hello world", 5), "hello...")
    def test_word_count(self): self.assertEqual(word_count("a b c"), 3)
    def test_clamp_mid(self): self.assertEqual(clamp(5, 0, 10), 5)
    def test_format_kb(self): self.assertEqual(format_bytes(1536), "1.5 KB")
    def test_percent(self): self.assertEqual(percent(1, 4), 25.0)
    def test_dedupe_sorted(self): self.assertEqual(dedupe([1, 2, 2, 3]), [1, 2, 3])
    def test_chunk(self): self.assertEqual(chunk([1, 2, 3, 4, 5], 2), [[1, 2], [3, 4], [5]])
    def test_parse_single(self): self.assertEqual(parse_duration("1h"), 3600)
    def test_email(self): self.assertTrue(is_email("a@b.com"))
    def test_url(self): self.assertTrue(is_url("https://x.com"))


if __name__ == "__main__":
    unittest.main()
