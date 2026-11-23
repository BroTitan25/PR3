"""Тесты синтаксического разбора."""

import unittest

from cfgtool.ast_nodes import (
    Array,
    ConstDecl,
    Dictionary,
    Expression,
    Number,
)
from cfgtool.errors import ConfigError
from cfgtool.parser import parse


class NumberTests(unittest.TestCase):
    """Числа вида 0[oO][0-7]+."""

    def test_lowercase_prefix(self):
        """Префикс 0o переводит число из восьмеричной записи."""
        program = parse("0o17")
        self.assertIsInstance(program.statements[0], Number)
        self.assertEqual(program.statements[0].value, 15)

    def test_uppercase_prefix(self):
        """Префикс 0O тоже допустим."""
        self.assertEqual(parse("0O777").statements[0].value, 511)

    def test_invalid_digit(self):
        """Цифра 8 в восьмеричном числе - ошибка."""
        with self.assertRaises(ConfigError):
            parse("0o18")

    def test_decimal_is_rejected(self):
        """Десятичные числа не входят в язык."""
        with self.assertRaises(ConfigError):
            parse("17")

    def test_letters_after_number(self):
        """Буквы сразу после числа - ошибка."""
        with self.assertRaises(ConfigError):
            parse("0o17abc")


class ArrayTests(unittest.TestCase):
    """Массивы ( значение, значение, ... )."""

    def test_flat_array(self):
        """Массив из чисел."""
        array = parse("(0o1, 0o2, 0o3)").statements[0]
        self.assertIsInstance(array, Array)
        self.assertEqual([n.value for n in array.items], [1, 2, 3])

    def test_empty_array(self):
        """Пустой массив допустим."""
        self.assertEqual(parse("()").statements[0].items, [])

    def test_nested_array(self):
        """Массивы вкладываются друг в друга."""
        outer = parse("((0o1), (0o2, ()))").statements[0]
        self.assertEqual(len(outer.items), 2)
        self.assertIsInstance(outer.items[1].items[1], Array)

    def test_array_of_dictionaries(self):
        """Массив может содержать словари."""
        array = parse("({ a : 0o1; }, { b : 0o2; })").statements[0]
        self.assertTrue(all(isinstance(i, Dictionary) for i in array.items))

    def test_trailing_comma(self):
        """Запятая перед закрывающей скобкой - ошибка."""
        with self.assertRaises(ConfigError):
            parse("(0o1, )")

    def test_missing_comma(self):
        """Пропущенная запятая - ошибка."""
        with self.assertRaises(ConfigError):
            parse("(0o1 0o2)")

    def test_unclosed_array(self):
        """Незакрытый массив - ошибка."""
        with self.assertRaises(ConfigError):
            parse("(0o1, 0o2")


class DictionaryTests(unittest.TestCase):
    """Словари { имя : значение; ... }."""

    def test_flat_dictionary(self):
        """Словарь с двумя элементами."""
        node = parse("{ a : 0o1; bc : 0o2; }").statements[0]
        self.assertIsInstance(node, Dictionary)
        self.assertEqual([e.name for e in node.entries], ["a", "bc"])

    def test_empty_dictionary(self):
        """Пустой словарь допустим."""
        self.assertEqual(parse("{}").statements[0].entries, [])

    def test_nested_dictionary(self):
        """Словари вкладываются друг в друга и в массивы."""
        text = "{ a : { b : (0o1, { c : 0o2; }); }; }"
        outer = parse(text).statements[0]
        inner = outer.entries[0].value
        array = inner.entries[0].value
        self.assertIsInstance(array.items[1], Dictionary)

    def test_name_with_digits_is_rejected(self):
        """Имя состоит только из латинских букв."""
        with self.assertRaises(ConfigError):
            parse("{ a1 : 0o1; }")

    def test_missing_semicolon(self):
        """Элемент без точки с запятой - ошибка."""
        with self.assertRaises(ConfigError):
            parse("{ a : 0o1 }")

    def test_missing_colon(self):
        """Элемент без двоеточия - ошибка."""
        with self.assertRaises(ConfigError):
            parse("{ a 0o1; }")

    def test_unclosed_dictionary(self):
        """Незакрытый словарь - ошибка."""
        with self.assertRaises(ConfigError):
            parse("{ a : 0o1;")


class ConstantTests(unittest.TestCase):
    """Объявления const имя = значение;"""

    def test_const_number(self):
        """Константа-число."""
        node = parse("const abc = 0o7;").statements[0]
        self.assertIsInstance(node, ConstDecl)
        self.assertEqual(node.name, "abc")

    def test_const_array_and_dictionary(self):
        """Константой может быть массив или словарь."""
        program = parse("const a = (0o1); const b = { x : 0o2; };")
        self.assertEqual(len(program.statements), 2)

    def test_const_without_semicolon(self):
        """Объявление без точки с запятой - ошибка."""
        with self.assertRaises(ConfigError):
            parse("const a = 0o1")

    def test_const_without_value(self):
        """Объявление без значения - ошибка."""
        with self.assertRaises(ConfigError):
            parse("const a = ;")

    def test_const_with_digit_in_name(self):
        """Цифра в имени константы - ошибка."""
        with self.assertRaises(ConfigError):
            parse("const a1 = 0o1;")

    def test_keyword_prefix_is_not_keyword(self):
        """Слово constx не является объявлением."""
        with self.assertRaises(ConfigError):
            parse("constx a = 0o1;")


class ExpressionTests(unittest.TestCase):
    """Постфиксные выражения [элемент элемент ...]."""

    def test_expression_tokens(self):
        """Выражение разбивается на элементы."""
        node = parse("[a 0o1 +]").statements[0]
        self.assertIsInstance(node, Expression)
        self.assertEqual([t.value for t in node.tokens], ["a", 1, "+"])

    def test_function_words(self):
        """abs и max - обычные слова на этапе разбора."""
        node = parse("[0o1 abs 0o2 max]").statements[0]
        self.assertEqual(len(node.tokens), 4)

    def test_empty_expression(self):
        """Пустое выражение - ошибка."""
        with self.assertRaises(ConfigError):
            parse("[ ]")

    def test_unclosed_expression(self):
        """Незакрытое выражение - ошибка."""
        with self.assertRaises(ConfigError):
            parse("[a 0o1 +")

    def test_unknown_symbol(self):
        """Неизвестный символ в выражении - ошибка."""
        with self.assertRaises(ConfigError):
            parse("[a 0o1 -]")

    def test_expression_inside_containers(self):
        """Выражение допустимо как значение в массиве и словаре."""
        parse("([a 0o1 +], { x : [b abs]; })")


class PositionTests(unittest.TestCase):
    """Позиции в сообщениях об ошибках."""

    def test_position_of_error(self):
        """Ошибка указывает строку и столбец."""
        with self.assertRaises(ConfigError) as context:
            parse("const a = 0o1;\n{ x : @; }")
        self.assertEqual(context.exception.line, 2)
        self.assertEqual(context.exception.column, 7)

    def test_message_mentions_position(self):
        """Текст ошибки содержит позицию."""
        with self.assertRaises(ConfigError) as context:
            parse("(0o1")
        self.assertIn("строка 1", str(context.exception))

    def test_empty_text(self):
        """Пустой текст - корректная пустая программа."""
        self.assertEqual(parse("  \n ").statements, [])

    def test_garbage_at_top_level(self):
        """Лишний символ на верхнем уровне - ошибка."""
        with self.assertRaises(ConfigError):
            parse("}")


if __name__ == "__main__":
    unittest.main()
