"""Синтаксический разбор учебного конфигурационного языка.

Разбор выполняется библиотекой pyparsing: грамматика описана
комбинаторами, а parse-действия строят синтаксическое дерево.
"""

import pyparsing as pp

from .ast_nodes import (
    NUMBER_KIND,
    WORD_KIND,
    Array,
    ConstDecl,
    Dictionary,
    Entry,
    ExprToken,
    Expression,
    Number,
    Position,
    Program,
)
from .errors import ConfigError

OCTAL_BASE = 8
OCTAL_PREFIX_LENGTH = 2
NAME_PATTERN = r"[a-zA-Z]+"
NUMBER_PATTERN = r"0[oO][0-7]+(?![0-9a-zA-Z])"
CONST_PATTERN = r"const(?![a-zA-Z])"
EXPECTED_PREFIX = "Expected "
END_OF_TEXT = "end of text"
END_OF_TEXT_RU = "конец текста"


def _position(text, loc):
    """Возвращает позицию смещения ``loc`` в тексте ``text``."""
    return Position(pp.lineno(loc, text), pp.col(loc, text))


def _make_number(text, loc, tokens):
    """Строит узел числа из восьмеричного литерала."""
    digits = tokens[0][OCTAL_PREFIX_LENGTH:]
    return Number(int(digits, OCTAL_BASE), _position(text, loc))


def _make_expr_number(text, loc, tokens):
    """Строит элемент выражения - число."""
    digits = tokens[0][OCTAL_PREFIX_LENGTH:]
    value = int(digits, OCTAL_BASE)
    return ExprToken(NUMBER_KIND, value, _position(text, loc))


def _make_expr_word(text, loc, tokens):
    """Строит элемент выражения - имя константы или операцию."""
    return ExprToken(WORD_KIND, tokens[0], _position(text, loc))


def _make_expression(text, loc, tokens):
    """Строит узел константного выражения."""
    return Expression(list(tokens), _position(text, loc))


def _make_array(text, loc, tokens):
    """Строит узел массива."""
    return Array(list(tokens), _position(text, loc))


def _make_entry(text, loc, tokens):
    """Строит элемент словаря ``имя : значение;``."""
    return Entry(tokens[0], tokens[1], _position(text, loc))


def _make_dictionary(text, loc, tokens):
    """Строит узел словаря."""
    return Dictionary(list(tokens), _position(text, loc))


def _make_const(text, loc, tokens):
    """Строит объявление константы."""
    return ConstDecl(tokens[0], tokens[1], _position(text, loc))


def _make_program(tokens):
    """Строит корень дерева."""
    return Program(list(tokens))


def _punctuation(symbol):
    """Возвращает подавляемый разделитель с понятным именем."""
    return pp.Suppress(symbol).set_name(f"'{symbol}'")


def _build_expression():
    """Строит правило постфиксного выражения ``[элемент элемент ...]``."""
    number = pp.Regex(NUMBER_PATTERN).set_parse_action(_make_expr_number)
    plus = pp.Literal("+").set_parse_action(_make_expr_word)
    word = pp.Regex(NAME_PATTERN).set_parse_action(_make_expr_word)
    element = (number | plus | word).set_name("число, имя или операция")
    items = pp.OneOrMore(element)
    rule = _punctuation("[") - items - _punctuation("]")
    return rule.set_parse_action(_make_expression).set_name("выражение")


def _build_array(value):
    """Строит правило массива ``( значение, значение, ... )``."""
    tail = pp.ZeroOrMore(_punctuation(",") - value)
    items = pp.Optional(value + tail)
    rule = _punctuation("(") - items - _punctuation(")")
    return rule.set_parse_action(_make_array).set_name("массив")


def _build_dictionary(value):
    """Строит правило словаря ``{ имя : значение; ... }``."""
    name = pp.Regex(NAME_PATTERN).set_name("имя")
    entry = name - _punctuation(":") - value - _punctuation(";")
    entry.set_parse_action(_make_entry)
    rule = _punctuation("{") - pp.ZeroOrMore(entry) - _punctuation("}")
    return rule.set_parse_action(_make_dictionary).set_name("словарь")


def _build_const(value):
    """Строит правило объявления ``const имя = значение;``."""
    keyword = pp.Regex(CONST_PATTERN).suppress()
    name = pp.Regex(NAME_PATTERN).set_name("имя")
    rule = keyword - name - _punctuation("=") - value - _punctuation(";")
    return rule.set_parse_action(_make_const).set_name("объявление")


def build_grammar():
    """Собирает грамматику всего входного текста."""
    value = pp.Forward()
    number = pp.Regex(NUMBER_PATTERN).set_parse_action(_make_number)
    number.set_name("число")
    alternatives = (
        number
        | _build_array(value)
        | _build_dictionary(value)
        | _build_expression()
    )
    value <<= alternatives.set_name("значение")
    statement = _build_const(value) | value
    end = pp.StringEnd().set_name("объявление, значение или конец текста")
    program = pp.ZeroOrMore(statement) + end
    program.set_parse_action(_make_program)
    program.parse_with_tabs()
    return program


_GRAMMAR = build_grammar()


def _describe(error):
    """Переводит сообщение pyparsing на русский язык."""
    message = error.msg.replace(END_OF_TEXT, END_OF_TEXT_RU)
    if message.startswith(EXPECTED_PREFIX):
        message = "ожидалось " + message[len(EXPECTED_PREFIX):]
    found = str(error.found).replace(END_OF_TEXT, END_OF_TEXT_RU)
    return f"{message}, найдено {found}"


def parse(text):
    """Разбирает текст и возвращает ``Program``.

    При синтаксической ошибке бросает ``ConfigError`` с позицией.
    """
    try:
        return _GRAMMAR.parse_string(text, parse_all=True)[0]
    except pp.ParseBaseException as error:
        raise ConfigError(
            _describe(error), error.lineno, error.column
        ) from None
