import unittest
from core.parser import SpecParser

class TestSpecParser(unittest.TestCase):
    def test_parse_example_spec(self):
        spec = SpecParser.parse_file("c:/Users/isaac/OneDrive/Documentos/Laboratorio#1/specs/example_spec.md")
        self.assertEqual(spec.title, "Proyecto: Calculadora de Impuestos")
        self.assertEqual(len(spec.requirements), 1)
        self.assertEqual(spec.requirements[0].id, "REQ-01")
        self.assertIn("Python", spec.tech_stack)

if __name__ == '__main__':
    unittest.main()
