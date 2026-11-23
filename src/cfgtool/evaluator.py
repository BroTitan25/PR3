"""Вычисление констант и константных выражений на этапе трансляции."""

from collections import namedtuple

from .ast_nodes import (
    NUMBER_KIND,
    Array,
    ConstDecl,
    Dictionary,
    Number,
)
from .errors import ConfigError

Operation = namedtuple("Operation", ["arity", "function"])

UNARY_ARITY = 1
BINARY_ARITY = 2
SINGLE_RESULT = 1

OPERATIONS = {
    "+": Operation(BINARY_ARITY, lambda left, right: left + right),
    "abs": Operation(UNARY_ARITY, abs),
    "max": Operation(BINARY_ARITY, max),
}
RESERVED_NAMES = frozenset(OPERATIONS) | {"const"}


class Evaluator:
    """Вычисляет программу, превращая дерево в обычные значения Python.

    Числа становятся ``int``, массивы - ``list``, словари - ``dict``.
    """

    def __init__(self):
        """Создаёт вычислитель с пустой таблицей констант."""
        self._constants = {}

    def run(self, program):
        """Выполняет объявления и возвращает значения верхнего уровня."""
        results = []
        for statement in program.statements:
            if isinstance(statement, ConstDecl):
                self._declare(statement)
            else:
                results.append(self.value(statement))
        return results

    def value(self, node):
        """Вычисляет значение узла дерева."""
        if isinstance(node, Number):
            return node.value
        if isinstance(node, Array):
            return [self.value(item) for item in node.items]
        if isinstance(node, Dictionary):
            return self._dictionary(node)
        return self._expression(node)

    def _declare(self, declaration):
        """Вычисляет значение и запоминает его под именем константы."""
        name = declaration.name
        pos = declaration.pos
        if name in RESERVED_NAMES:
            raise ConfigError(
                f"имя '{name}' зарезервировано", pos.line, pos.column
            )
        if name in self._constants:
            raise ConfigError(
                f"константа '{name}' уже объявлена", pos.line, pos.column
            )
        self._constants[name] = self.value(declaration.value)

    def _dictionary(self, node):
        """Вычисляет словарь, проверяя уникальность имён."""
        result = {}
        for entry in node.entries:
            if entry.name in result:
                raise ConfigError(
                    f"повторяющееся имя '{entry.name}' в словаре",
                    entry.pos.line,
                    entry.pos.column,
                )
            result[entry.name] = self.value(entry.value)
        return result

    def _expression(self, node):
        """Вычисляет постфиксное выражение стековой машиной."""
        stack = []
        for token in node.tokens:
            self._step(stack, token)
        if len(stack) != SINGLE_RESULT:
            raise ConfigError(
                "выражение должно давать одно значение, "
                f"а осталось {len(stack)}",
                node.pos.line,
                node.pos.column,
            )
        return stack[0]

    def _step(self, stack, token):
        """Обрабатывает один элемент выражения."""
        if token.kind == NUMBER_KIND:
            stack.append(token.value)
        elif token.value in OPERATIONS:
            self._apply(stack, token)
        else:
            stack.append(self._lookup(token))

    def _lookup(self, token):
        """Возвращает значение константы или сообщает о её отсутствии."""
        if token.value not in self._constants:
            raise ConfigError(
                f"константа '{token.value}' не объявлена",
                token.pos.line,
                token.pos.column,
            )
        return self._constants[token.value]

    def _apply(self, stack, token):
        """Применяет операцию к верхушке стека."""
        operation = OPERATIONS[token.value]
        pos = token.pos
        if len(stack) < operation.arity:
            raise ConfigError(
                f"операции '{token.value}' не хватает операндов: "
                f"нужно {operation.arity}, есть {len(stack)}",
                pos.line,
                pos.column,
            )
        operands = stack[-operation.arity:]
        del stack[-operation.arity:]
        if not all(isinstance(item, int) for item in operands):
            raise ConfigError(
                f"операция '{token.value}' применима только к числам",
                pos.line,
                pos.column,
            )
        stack.append(operation.function(*operands))
