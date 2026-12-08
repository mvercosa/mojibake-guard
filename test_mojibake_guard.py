import subprocess
import sys
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

from mojibake_guard import ensure_clean


SCRIPT = Path(__file__).with_name("mojibake_guard.py")


class GuardTests(unittest.TestCase):
    def test_valid_text(self):
        ensure_clean({"Até amanhã": ["PROMOÇÃO", "Ã", "Â", "ação", "東京", "🙂", 42, None]})

    def test_replacement_character(self):
        with self.assertRaisesRegex(ValueError, "replacement character at character 5"):
            ensure_clean("promo\ufffd\ufffdo")

    def test_windows_1252_damage_in_nested_values(self):
        for original in ("ação", "d’água", "10 €", "😀"):
            with self.subTest(original=original):
                damaged = original.encode("utf-8").decode("cp1252")
                with self.assertRaisesRegex(ValueError, "Possible Windows-1252 mojibake"):
                    ensure_clean({"messages": [(damaged,)]})

    def test_windows_1252_damage_in_dict_keys(self):
        with self.assertRaisesRegex(ValueError, "character 0"):
            ensure_clean({"\u00c3\u00a9": "valid text"})

    def test_lone_surrogate(self):
        with self.assertRaisesRegex(ValueError, "Cannot encode as UTF-8"):
            ensure_clean("\ud800")

    def test_cli_accepts_valid_utf8_stdin(self):
        result = subprocess.run(
            [sys.executable, str(SCRIPT)], input="Promoção".encode("utf-8"), capture_output=True
        )
        self.assertEqual((result.returncode, result.stderr), (0, b""))

    def test_cli_rejects_legacy_bytes(self):
        result = subprocess.run(
            [sys.executable, str(SCRIPT), "-"], input=b"caf\xe9", capture_output=True
        )
        self.assertEqual(result.returncode, 1)
        self.assertIn(b"Invalid UTF-8 at byte 3", result.stderr)

    def test_cli_rejects_valid_utf8_containing_damaged_text(self):
        with TemporaryDirectory() as directory:
            path = Path(directory) / "message.txt"
            path.write_text("caf\u00c3\u00a9", encoding="utf-8")
            result = subprocess.run([sys.executable, str(SCRIPT), str(path)], capture_output=True)
        self.assertEqual(result.returncode, 1)
        self.assertIn(b"Possible Windows-1252 mojibake", result.stderr)

    def test_cli_reports_missing_file(self):
        with TemporaryDirectory() as directory:
            path = Path(directory) / "missing.txt"
            result = subprocess.run([sys.executable, str(SCRIPT), str(path)], capture_output=True)
        self.assertEqual(result.returncode, 2)


if __name__ == "__main__":
    unittest.main()
