"""Интерфейс командной строки."""

import argparse
import sys

from .errors import ConfigError
from .translator import translate

EXIT_OK = 0
EXIT_ERROR = 1
ENCODING = "utf-8"


def build_arg_parser():
    """Создаёт разборщик аргументов командной строки."""
    parser = argparse.ArgumentParser(
        prog="cfgtool",
        description=(
            "Переводит учебный конфигурационный язык в XML."
        ),
    )
    parser.add_argument(
        "-i",
        "--input",
        required=True,
        metavar="FILE",
        help="путь к входному файлу с конфигурацией",
    )
    parser.add_argument(
        "-o",
        "--output",
        required=True,
        metavar="FILE",
        help="путь к выходному XML-файлу",
    )
    return parser


def _configure_streams():
    """Включает UTF-8 для сообщений об ошибках (важно в Windows)."""
    if hasattr(sys.stderr, "reconfigure"):
        sys.stderr.reconfigure(encoding=ENCODING, errors="replace")


def _read_text(path):
    """Читает входной файл целиком."""
    with open(path, encoding=ENCODING) as source:
        return source.read()


def _write_text(path, text):
    """Записывает результат в выходной файл."""
    with open(path, "w", encoding=ENCODING, newline="\n") as target:
        target.write(text)


def main(argv=None):
    """Запускает трансляцию и возвращает код завершения."""
    _configure_streams()
    args = build_arg_parser().parse_args(argv)
    try:
        result = translate(_read_text(args.input))
        _write_text(args.output, result)
    except ConfigError as error:
        print(f"Ошибка в {args.input}: {error}", file=sys.stderr)
        return EXIT_ERROR
    except OSError as error:
        print(f"Ошибка ввода-вывода: {error}", file=sys.stderr)
        return EXIT_ERROR
    return EXIT_OK
