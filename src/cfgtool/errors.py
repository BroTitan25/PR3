"""Исключения транслятора."""


class ConfigError(Exception):
    """Ошибка во входном тексте с необязательной позицией в нём."""

    def __init__(self, message, line=None, column=None):
        """Сохраняет сообщение и позицию (строка и столбец с единицы)."""
        super().__init__(message)
        self.message = message
        self.line = line
        self.column = column

    def __str__(self):
        """Возвращает сообщение, при наличии позиции - с ней."""
        if self.line is None:
            return self.message
        return (
            f"строка {self.line}, столбец {self.column}: {self.message}"
        )
