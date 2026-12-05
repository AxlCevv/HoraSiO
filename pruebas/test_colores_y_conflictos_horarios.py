import unittest
from servicios.colores_horario import segmentos,validar_actividad
from ui.vistas.calendario import bloques
# Agrupa las operaciones de Revision52.
class Revision52(unittest.TestCase):
    # Verifica colores.
    def test_colores(self):
        r=['Sábado','11:00','16:00','Actividad','Personal','Casa','Personal','—',0]
        self.assertEqual([x[2] for x in segmentos(r,660,960)],['#CFFAFE','#FED7AA','#E2E8F0','#FBCFE8'])
        self.assertEqual(bloques([r])[3][0][1],5)
    # Verifica conflicto.
    def test_conflicto(self):
        rows=[('Lunes','08:00','09:00','POO')]
        with self.assertRaises(ValueError): validar_actividad('Leer','Lunes','08:30','09:30',rows)
        validar_actividad('Leer','Lunes','09:00','10:00',rows)
    # Verifica club.
    def test_club(self):
        self.assertEqual(segmentos(['Lunes','08:00','09:00','Club','Club','A','Club','—',0],480,540)[0][2],'#E9D5FF')
