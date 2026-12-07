"""Преобразование вычисленных значений в XML."""

import xml.etree.ElementTree as etree

ROOT_TAG = "config"
NUMBER_TAG = "number"
ARRAY_TAG = "array"
DICT_TAG = "dict"
ENTRY_TAG = "entry"
NAME_ATTRIBUTE = "name"
XML_DECLARATION = '<?xml version="1.0" encoding="UTF-8"?>\n'


def to_element(value):
    """Строит XML-элемент для числа, списка или словаря."""
    if isinstance(value, list):
        element = etree.Element(ARRAY_TAG)
        element.extend(to_element(item) for item in value)
        return element
    if isinstance(value, dict):
        return _dict_element(value)
    element = etree.Element(NUMBER_TAG)
    element.text = str(value)
    return element


def _dict_element(mapping):
    """Строит элемент словаря: по ``entry`` на каждое имя."""
    element = etree.Element(DICT_TAG)
    for name, value in mapping.items():
        entry = etree.SubElement(element, ENTRY_TAG, {NAME_ATTRIBUTE: name})
        entry.append(to_element(value))
    return element


def to_xml_text(values):
    """Возвращает XML-документ со значениями верхнего уровня."""
    root = etree.Element(ROOT_TAG)
    root.extend(to_element(value) for value in values)
    etree.indent(root)
    body = etree.tostring(root, encoding="unicode")
    return XML_DECLARATION + body + "\n"
