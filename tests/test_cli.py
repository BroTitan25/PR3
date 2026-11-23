"""Тесты интерфейса командной строки и всего конвейера."""

import contextlib
import io
import tempfile
import unittest
from pathlib import Path

from cfgtool import translate
from cfgtool.cli import EXIT_ERROR, EXIT_OK, main
from cfgtool.errors import ConfigError


class TranslateTests(unittest.TestCase):
    """Функция translate."""

    def test_full_pipeline(self):
        """Текст -> XML со вложенностью и выражениями."""
        text = "const n = 0o10; { a : ([n 0o1 +], { b : [n abs]; }); }"
        result = translate(text)
        self.assertIn("<number>9</number>", result)
        self.assertIn('<entry name="b">', result)

    def test_syntax_error(self):
        """Синтаксическая ошибка поднимается как ConfigError."""
        with self.assertRaises(ConfigError):
            translate("{ a : ; }")


class CliTests(unittest.TestCase):
    """Функция main."""

    def setUp(self):
        """Создаёт временную папку."""
        self._tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self._tmp.cleanup)
        self.folder = Path(self._tmp.name)

    def run_cli(self, source_text):
        """Запускает main и возвращает код, вывод ошибок и путь к XML."""
        source = self.folder / "in.conf"
        target = self.folder / "out.xml"
        source.write_text(source_text, encoding="utf-8")
        errors = io.StringIO()
        with contextlib.redirect_stderr(errors):
            code = main(["-i", str(source), "-o", str(target)])
        return code, errors.getvalue(), target

    def test_success(self):
        """Успешная трансляция пишет XML в файл."""
        code, errors, target = self.run_cli("(0o1, 0o2)")
        self.assertEqual(code, EXIT_OK)
        self.assertEqual(errors, "")
        self.assertIn("<array>", target.read_text(encoding="utf-8"))

    def test_syntax_error_message(self):
        """Ошибка выводится в stderr, выходной файл не создаётся."""
        code, errors, target = self.run_cli("(0o1")
        self.assertEqual(code, EXIT_ERROR)
        self.assertIn("строка 1", errors)
        self.assertFalse(target.exists())

    def test_missing_input_file(self):
        """Несуществующий входной файл - ошибка ввода-вывода."""
        errors = io.StringIO()
        with contextlib.redirect_stderr(errors):
            code = main(
                ["-i", str(self.folder / "no.conf"), "-o", "x.xml"]
            )
        self.assertEqual(code, EXIT_ERROR)
        self.assertIn("ввода-вывода", errors.getvalue())

    def test_missing_arguments(self):
        """Без обязательных ключей argparse завершает работу."""
        with contextlib.redirect_stderr(io.StringIO()):
            with self.assertRaises(SystemExit):
                main([])


if __name__ == "__main__":
    unittest.main()
