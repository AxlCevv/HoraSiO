# Pruebas automatizadas de comportamiento.
import unittest
from types import SimpleNamespace
from servicios.gestion import Servicio
from modelos.usuarios import Usuario
from inspect import isabstract

# Define FundamentosPOO y agrupa sus atributos y operaciones.
class FundamentosPOO(unittest.TestCase):
    # Comprueba el escenario de abstraccion.
    def test_abstraccion(self):
        self.assertTrue(isabstract(Usuario))

    # Comprueba el escenario de sobrecarga.
    def test_sobrecarga(self):
        usuario = SimpleNamespace(id=7, correo='demo@example.com', cedula='0000000007')
        api = Servicio(SimpleNamespace(usuarios=[usuario]))
        self.assertIs(api.buscar_usuario(7), usuario)
        self.assertIs(api.buscar_usuario(' DEMO@example.com '), usuario)
        self.assertIs(api.buscar_usuario('0000000007'), usuario)
        self.assertIsNone(api.buscar_usuario(8))
        self.assertIsNone(api.buscar_usuario(''))
        # Gestiona el recurso mediante un contexto para asegurar su salida.
        with self.assertRaises(TypeError):
            api.buscar_usuario(7.5)
