# Pruebas automatizadas de comportamiento.
import unittest
from tempfile import TemporaryDirectory
from pathlib import Path
from modelos.gestion import SistemaGestion
from persistencia.sqlite_store import SQLiteStore
from servicios.gestion import Servicio
# IMPLEMENTACIÓN: POO: Herencia
# Especializa una clase base.
# Define SolicitudesFinal y agrupa sus atributos y operaciones.
class SolicitudesFinal(unittest.TestCase):
 # Comprueba el escenario de cambio conserva sesiones.
 def test_cambio_conserva_sesiones(self):
  # Gestiona el recurso mediante un contexto para asegurar su salida.
  with TemporaryDirectory() as t:
   store=SQLiteStore(Path(t)/'db'); s=SistemaGestion(store); api=Servicio(s); admin,coord,doc,est=s.usuarios[:4]
   api.catalogo(admin,'Paralelo',['B','Segundo Nivel']); p,q=s.paralelos
   api.registrar_oferta(admin,s.materias[0],s.aulas[0],p,'Lunes','08:00','09:00')
   api.registrar_oferta(admin,s.materias[0],s.aulas[0],q,'Martes','08:00','09:00')
   api.asignar_docente(coord,s.horario_actual.preasignaciones[0],doc)
   a,b=s.horario_actual.preasignaciones
   self.assertEqual(api.destinos_docente(doc,a),[b])
   # Gestiona el recurso mediante un contexto para asegurar su salida.
   with self.assertRaises(ValueError): api.solicitud(doc,p.id,'Mismo',a.id)
   api.solicitud(doc,q.id,'Cambio',a.id,b.id)
   # Gestiona el recurso mediante un contexto para asegurar su salida.
   with self.assertRaises(ValueError): api.solicitar_retiro(doc,a.id,'Duplicada')
   r=s.solicitudes[0]; self.assertEqual(api.detalle_solicitud(r)[-1],'B')
   api.resolver(coord,r,True,'Autorizado')
   s=SistemaGestion(store); a,b=s.horario_actual.preasignaciones
   self.assertEqual(a.paralelo.nombre,'A'); self.assertIsNone(a.docente); self.assertEqual(b.paralelo.nombre,'B'); self.assertIsNotNone(b.docente)
   self.assertEqual(Servicio(s).detalle_solicitud(s.solicitudes[0])[-2:],('A','B'))
