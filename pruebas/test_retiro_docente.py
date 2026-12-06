# Pruebas automatizadas de comportamiento.
import unittest
from tempfile import TemporaryDirectory
from pathlib import Path
from modelos.gestion import SistemaGestion
from persistencia.sqlite_store import SQLiteStore
from servicios.gestion import Servicio
# IMPLEMENTACIÓN: POO: Herencia
# Especializa una clase base.
# Define Retiro y agrupa sus atributos y operaciones.
class Retiro(unittest.TestCase):
 # Comprueba el escenario de retiro.
 def test_retiro(self):
  # Gestiona el recurso mediante un contexto para asegurar su salida.
  with TemporaryDirectory() as t:
   store=SQLiteStore(Path(t)/'db'); s=SistemaGestion(store); api=Servicio(s); admin,coord,doc,est=s.usuarios[:4]; p=s.paralelos[0]
   # Recorre ('Lunes', 'Martes') y procesa cada elemento.
   for dia in ('Lunes','Martes'): api.registrar_oferta(admin,s.materias[0],s.aulas[0],p,dia,'08:00','09:00')
   # Recorre list(s.horario_actual.preasignaciones) y procesa cada elemento.
   for x in list(s.horario_actual.preasignaciones): api.asignar_docente(coord,x,doc)
   self.assertEqual(len(api.sesiones_estudiante(est)),2)
   api.confirmar_horario_estudiante(coord,est)
   api.solicitar_retiro(doc,1,'Motivo de prueba')
   # Gestiona el recurso mediante un contexto para asegurar su salida.
   with self.assertRaises(ValueError): api.solicitar_retiro(doc,1,'Duplicada')
   api.resolver(coord,s.solicitudes[0],True,'Autorizado')
   s=SistemaGestion(store); self.assertEqual(len(s.horario_actual.preasignaciones),2); self.assertIsNone(s.horario_actual.preasignaciones[0].docente); self.assertIsNotNone(s.horario_actual.preasignaciones[1].docente); self.assertEqual(s.solicitudes[0].estado,'Aprobada')
