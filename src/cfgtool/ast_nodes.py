"""Узлы синтаксического дерева учебного конфигурационного языка."""

from dataclasses import dataclass

NUMBER_KIND = "number"
WORD_KIND = "word"


@dataclass(frozen=True)
class Position:
    """Позиция в тексте: строка и столбец, нумерация с единицы."""

    line: int
    column: int


@dataclass
class Number:
    """Числовой литерал (уже переведённый из восьмеричной записи)."""

    value: int
    pos: Position


@dataclass
class Array:
    """Массив значений."""

    items: list
    pos: Position


@dataclass
class Entry:
    """Элемент словаря: имя и значение."""

    name: str
    value: object
    pos: Position


@dataclass
class Dictionary:
    """Словарь: упорядоченный список элементов."""

    entries: list
    pos: Position


@dataclass
class ExprToken:
    """Элемент постфиксного выражения: число или слово (имя, операция)."""

    kind: str
    value: object
    pos: Position


@dataclass
class Expression:
    """Константное выражение в постфиксной форме."""

    tokens: list
    pos: Position


@dataclass
class ConstDecl:
    """Объявление константы ``const имя = значение;``."""

    name: str
    value: object
    pos: Position


@dataclass
class Program:
    """Весь входной текст: объявления констант и значения верхнего уровня."""

    statements: list
