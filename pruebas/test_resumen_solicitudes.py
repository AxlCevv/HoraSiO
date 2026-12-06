import unittest
from types import SimpleNamespace as N
from servicios.resumen_solicitudes import resumen_docente

class ResumenSolicitudes(unittest.TestCase):
    def test_estados_y_aislamiento(self):
        d=N(id=1,rol='Docente'); otro=N(id=2,rol='Docente')
        r=lambda u,e:N(estudiante=u,estado=e)
        self.assertEqual(resumen_docente([r(otro,'Pendiente')],d),('Sin solicitudes','Sin solicitudes'))
        self.assertEqual(resumen_docente([r(d,'Pendiente'),r(d,'En revisión'),r(d,'Aprobada')],d),('Pendientes','2 pendientes'))
        self.assertEqual(resumen_docente([r(d,'Rechazada')],d),('Respondidas','1 respondida'))
