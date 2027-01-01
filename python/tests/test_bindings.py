from __future__ import annotations
import os
import sys
import unittest
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from bloodg2p import Engine, EngineError, phonemize_prepared

LIB = os.environ["BLOODG2P_LIB"]


class BindingTests(unittest.TestCase):
    def test_phonemize_and_character_offsets(self):
        text = "cat 👋 dog"
        result = phonemize_prepared(text, "en-US", library_path=LIB)
        self.assertEqual(result.text, text)
        self.assertTrue(result.symbols.endswith("dɑɡ"))
        for token in result.tokens:
            self.assertEqual(token.text, text[token.start_char : token.end_char])
            self.assertLessEqual(token.start_byte, token.end_byte)
        emoji = result.tokens[2]
        self.assertEqual(emoji.text, "👋")
        self.assertEqual(emoji.kind, "Other")
        dog = [t for t in result.tokens if t.text == "dog"][0]
        self.assertEqual(dog.start_byte, 9)
        self.assertEqual(dog.start_char, 6)
        self.assertEqual(dog.end_byte, 12)
        self.assertEqual(dog.end_char, 9)
        self.assertEqual(dog.source, "rules:en")

    def test_diagnostics_and_close_are_explicit(self):
        with Engine("en-US", library_path=LIB) as engine:
            self.assertEqual(engine.phonemize("cat"), "kæt")
            result = engine.phonemize_prepared("123")
            self.assertEqual(result.tokens[0].status, "Missing")
            self.assertEqual(len(result.diagnostics), 1)
            self.assertEqual(result.diagnostics[0].code, "unresolved_pronunciation")
            self.assertEqual(result.diagnostics[0].start_char, 0)
        engine.close()
        with self.assertRaises(EngineError):
            engine.phonemize("cat")
        with self.assertRaises(EngineError):
            Engine("xx-YY", library_path=LIB)

    def test_separate_engines_are_safe_concurrently(self):
        def work(index):
            with Engine("en-US", library_path=LIB) as engine:
                text = "cat" if index % 2 == 0 else "dog"
                expected = "kæt" if index % 2 == 0 else "dɑɡ"
                assert engine.phonemize(text) == expected
                return expected
        with ThreadPoolExecutor(max_workers=8) as pool:
            results = list(pool.map(work, range(32)))
        self.assertEqual(results, ["kæt" if i % 2 == 0 else "dɑɡ" for i in range(32)])


if __name__ == "__main__":
    unittest.main()
