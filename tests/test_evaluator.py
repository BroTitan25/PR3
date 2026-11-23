"""Тесты вычисления констант и выражений."""

import unittest

from cfgtool.errors import ConfigError
from cfgtool.evaluator import Evaluator
from cfgtool.parser import parse


def run(text):
    """Разбирает и вычисляет текст, возвращая значения верхнего уровня."""
    return Evaluator().run(parse(text))


class ValueTests(unittest.TestCase):
    """Значения без выражений."""

    def test_number(self):
        """Число переводится в int."""
        self.assertEqual(run("0o10"), [8])

    def test_array(self):
        """Массив переводится в list."""
        self.assertEqual(run("(0o1, (0o2), ())"), [[1, [2], []]])

    def test_dictionary_keeps_order(self):
        """Словарь сохраняет порядок элементов."""
        result = run("{ b : 0o1; a : 0o2; }")[0]
        self.assertEqual(list(result), ["b", "a"])

    def test_nested(self):
        """Глубокая вложенность массивов и словарей."""
        result = run("{ a : { b : (0o1, { c : (0o2); }); }; }")
        self.assertEqual(result, [{"a": {"b": [1, {"c": [2]}]}}])

    def test_several_top_level_values(self):
        """Значений верхнего уровня может быть несколько."""
        self.assertEqual(run("0o1 (0o2)"), [1, [2]])

    def test_duplicate_key(self):
        """Повторяющееся имя в словаре - ошибка."""
        with self.assertRaises(ConfigError):
            run("{ a : 0o1; a : 0o2; }")

    def test_same_key_in_different_dictionaries(self):
        """Одинаковые имена в разных словарях допустимы."""
        run("({ a : 0o1; }, { a : 0o2; })")


class ConstantTests(unittest.TestCase):
    """Объявление и использование констант."""

    def test_const_is_not_in_output(self):
        """Объявление константы само ничего не выводит."""
        self.assertEqual(run("const a = 0o1;"), [])

    def test_const_used_in_expression(self):
        """Константа читается выражением из одного имени."""
        self.assertEqual(run("const a = 0o7; [a]"), [7])

    def test_const_array(self):
        """Выражение может вернуть массив-константу."""
        self.assertEqual(run("const a = (0o1, 0o2); [a]"), [[1, 2]])

    def test_const_dictionary(self):
        """Выражение может вернуть словарь-константу."""
        result = run("const a = { x : 0o1; }; (  [a] )")
        self.assertEqual(result, [[{"x": 1}]])

    def test_const_from_expression(self):
        """Константа может быть вычислена из другой константы."""
        text = "const a = 0o2; const b = [a a +]; [b]"
        self.assertEqual(run(text), [4])

    def test_undefined_constant(self):
        """Неизвестная константа - ошибка."""
        with self.assertRaises(ConfigError):
            run("[a]")

    def test_use_before_declaration(self):
        """Использование до объявления - ошибка."""
        with self.assertRaises(ConfigError):
            run("[a] const a = 0o1;")

    def test_self_reference(self):
        """Константа не видна в собственном значении."""
        with self.assertRaises(ConfigError):
            run("const a = [a];")

    def test_redeclaration(self):
        """Повторное объявление - ошибка."""
        with self.assertRaises(ConfigError):
            run("const a = 0o1; const a = 0o2;")

    def test_reserved_names(self):
        """Имена операций и const зарезервированы."""
        for name in ("abs", "max", "const"):
            with self.assertRaises(ConfigError):
                run(f"const {name} = 0o1;")


class OperationTests(unittest.TestCase):
    """Операции +, abs и max."""

    def test_addition(self):
        """Сложение."""
        self.assertEqual(run("[0o3 0o4 +]"), [7])

    def test_addition_chain(self):
        """Постфиксная цепочка сложений."""
        self.assertEqual(run("[0o1 0o2 + 0o3 +]"), [6])

    def test_abs_of_positive(self):
        """abs положительного числа."""
        self.assertEqual(run("[0o5 abs]"), [5])

    def test_abs_of_negative_result(self):
        """abs отрицательного значения из константы."""
        evaluator = Evaluator()
        evaluator._constants["neg"] = -9
        program = parse("[neg abs]")
        self.assertEqual(evaluator.run(program), [9])

    def test_max(self):
        """max двух чисел."""
        self.assertEqual(run("[0o3 0o7 max]"), [7])
        self.assertEqual(run("[0o7 0o3 max]"), [7])

    def test_combination(self):
        """Операции комбинируются."""
        self.assertEqual(run("[0o1 0o2 + 0o2 max abs]"), [3])

    def test_expression_in_containers(self):
        """Выражения внутри массива и словаря."""
        text = "const a = 0o2; { x : [a a +]; y : ([a abs], [a a max]); }"
        self.assertEqual(run(text), [{"x": 4, "y": [2, 2]}])

    def test_not_enough_operands(self):
        """Нехватка операндов - ошибка."""
        for text in ("[0o1 +]", "[abs]", "[0o1 max]"):
            with self.assertRaises(ConfigError):
                run(text)

    def test_leftover_operands(self):
        """Лишние значения на стеке - ошибка."""
        with self.assertRaises(ConfigError):
            run("[0o1 0o2]")

    def test_operation_on_array(self):
        """Операции применимы только к числам."""
        with self.assertRaises(ConfigError):
            run("const a = (0o1); [a 0o1 +]")

    def test_error_position(self):
        """Ошибка вычисления указывает позицию элемента."""
        with self.assertRaises(ConfigError) as context:
            run("{ x : [0o1 +]; }")
        self.assertEqual(context.exception.line, 1)
        self.assertEqual(context.exception.column, 12)


if __name__ == "__main__":
    unittest.main()
