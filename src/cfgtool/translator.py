"""Полный конвейер: текст на учебном языке -> текст XML."""

from .evaluator import Evaluator
from .parser import parse
from .xml_writer import to_xml_text


def translate(text):
    """Переводит конфигурацию из входного формата в XML.

    Бросает ``ConfigError`` при синтаксической или смысловой ошибке.
    """
    program = parse(text)
    values = Evaluator().run(program)
    return to_xml_text(values)
