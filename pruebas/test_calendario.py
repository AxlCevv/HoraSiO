# Pruebas automatizadas de comportamiento.
import unittest
from ui.vistas.calendario import bloques

# Define CalendarioPrueba y agrupa sus atributos y operaciones.
class CalendarioPrueba(unittest.TestCase):
    # Comprueba el escenario de vacio.
    def test_vacio(self):
        self.assertEqual(bloques([])[3],[])
    # Comprueba el escenario de minutos y duracion.
    def test_minutos_y_duracion(self):
        r=('Martes','08:15','10:45','POO','Docente','101','Nivel','A',25)
        self.assertEqual(bloques([r])[3],[(r,1,495,645,0,1)])
    # Comprueba el escenario de simultaneas.
    def test_simultaneas(self):
        a=('Lunes','08:00','10:00'); b=('Lunes','09:00','11:00'); c=('Lunes','11:00','12:00')
        self.assertEqual([x[4:] for x in bloques([a,b,c])[3]],[(0,2),(1,2),(0,1)])
