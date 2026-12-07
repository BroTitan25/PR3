"""Тесты на примерах конфигураций из разных предметных областей."""

import unittest
import xml.etree.ElementTree as etree
from pathlib import Path

from cfgtool import translate

EXAMPLES = Path(__file__).resolve().parent.parent / "examples"


def load(name):
    """Транслирует пример и возвращает корень XML-дерева."""
    text = (EXAMPLES / name).read_text(encoding="utf-8")
    return etree.fromstring(translate(text).encode("utf-8"))


def entry(parent, name):
    """Возвращает значение элемента словаря по имени."""
    for item in parent.findall("entry"):
        if item.get("name") == name:
            return item[0]
    raise AssertionError(f"нет элемента {name}")


class ExampleTests(unittest.TestCase):
    """Проверка вычисленных значений в трёх примерах."""

    def test_web_server(self):
        """Веб-сервер: порты, потоки, вложенные ограничения."""
        server = entry(load("web_server.conf")[0], "server")
        self.assertEqual(entry(server, "port").text, "80")
        self.assertEqual(entry(server, "altport").text, "88")
        self.assertEqual(entry(server, "threads").text, "6")
        limits = entry(server, "limits")
        self.assertEqual(entry(limits, "connections").text, "516")
        self.assertEqual(entry(limits, "timeout").text, "60")

    def test_game_level(self):
        """Игра: координаты, босс и враги во вложенных структурах."""
        level = entry(load("game_level.conf")[0], "level")
        boss = entry(level, "boss")
        self.assertEqual(entry(boss, "hp").text, "140")
        self.assertEqual([n.text for n in entry(boss, "pos")], ["15", "25"])
        enemies = entry(level, "enemies")
        self.assertEqual(entry(enemies[1], "hp").text, "40")
        self.assertEqual(entry(level, "gravity").text, "9")

    def test_smart_home(self):
        """Умный дом: max, abs и константа-словарь."""
        root = load("smart_home.conf")[0]
        rooms = entry(root, "rooms")
        self.assertEqual(entry(rooms[0], "heating").text, "22")
        self.assertEqual(entry(rooms[1], "heating").text, "16")
        defaults = entry(rooms[0], "settings")
        self.assertEqual(entry(defaults, "power").text, "1")
        self.assertEqual(entry(root, "limit").text, "15")


if __name__ == "__main__":
    unittest.main()
