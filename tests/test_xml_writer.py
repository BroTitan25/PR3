"""Тесты вывода в XML."""

import unittest
import xml.etree.ElementTree as etree

from cfgtool.xml_writer import to_element, to_xml_text


class ElementTests(unittest.TestCase):
    """Преобразование отдельных значений."""

    def test_number(self):
        """Число - элемент number."""
        element = to_element(42)
        self.assertEqual(element.tag, "number")
        self.assertEqual(element.text, "42")

    def test_array(self):
        """Массив - элемент array с вложенными значениями."""
        element = to_element([1, [2]])
        self.assertEqual(element.tag, "array")
        self.assertEqual(element[1][0].text, "2")

    def test_empty_array(self):
        """Пустой массив - пустой элемент array."""
        self.assertEqual(len(to_element([])), 0)

    def test_dictionary(self):
        """Словарь - элемент dict с entry и атрибутом name."""
        element = to_element({"a": 1, "b": [2]})
        self.assertEqual(element.tag, "dict")
        self.assertEqual(element[0].get("name"), "a")
        self.assertEqual(element[1][0].tag, "array")


class DocumentTests(unittest.TestCase):
    """Преобразование всего документа."""

    def test_declaration_and_root(self):
        """Документ начинается с XML-объявления и корня config."""
        text = to_xml_text([])
        self.assertTrue(text.startswith('<?xml version="1.0"'))
        self.assertEqual(etree.fromstring(text.encode()).tag, "config")

    def test_exact_output(self):
        """Точный вид документа."""
        expected = (
            '<?xml version="1.0" encoding="UTF-8"?>\n'
            "<config>\n"
            "  <dict>\n"
            '    <entry name="a">\n'
            "      <number>1</number>\n"
            "    </entry>\n"
            "  </dict>\n"
            "</config>\n"
        )
        self.assertEqual(to_xml_text([{"a": 1}]), expected)

    def test_several_top_level_values(self):
        """Каждое значение верхнего уровня - отдельный потомок корня."""
        root = etree.fromstring(to_xml_text([1, [2]]).encode())
        self.assertEqual([child.tag for child in root], ["number", "array"])


if __name__ == "__main__":
    unittest.main()
