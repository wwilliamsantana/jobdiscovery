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

    def test_technology_context(self):
        self.assertEqual(match("Analista de Analytics Jr", FAMILIES), "data")
        self.assertEqual(match("Projetos em Tecnologia Jr", FAMILIES), "project")
        self.assertEqual(match("Projetos comerciais Jr", FAMILIES), "unknown")
