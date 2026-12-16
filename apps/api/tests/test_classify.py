import unittest

from discovery.classify import FAMILIES, LEVELS, brazil, match


class Classification(unittest.TestCase):
    def test_region(self):
        self.assertTrue(brazil("São Paulo"))
        self.assertFalse(brazil("Remote - LATAM"))

    def test_titles(self):
        self.assertEqual(match("Estágio em Dados", FAMILIES), "data")
        self.assertEqual(match("Desenvolvedora Júnior", LEVELS), "junior")
        self.assertEqual(match("Senior Developer Jr", LEVELS), "senior")
        self.assertEqual(match("Associate I", LEVELS), "unknown")
        self.assertEqual(match("Comercial Jr", FAMILIES), "unknown")
