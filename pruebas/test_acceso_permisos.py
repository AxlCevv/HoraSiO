# Pruebas automatizadas de comportamiento.
import unittest,tempfile
from pathlib import Path
from modelos.gestion import SistemaGestion
from persistencia.sqlite_store import SQLiteStore
from servicios.gestion import Servicio
# IMPLEMENTACIÓN: POO: Herencia
# Especializa una clase base.
# Define V2 y agrupa sus atributos y operaciones.
class V2(unittest.TestCase):
 # Prepara los datos y dependencias antes de cada prueba.
 def setUp(self):
  self.t=tempfile.TemporaryDirectory(); self.addCleanup(self.t.cleanup); self.path=Path(self.t.name)/'test.db'; self.s=SistemaGestion(SQLiteStore(self.path)); self.a=Servicio(self.s); self.admin,self.coord,self.doc,self.est=self.s.usuarios
 # Comprueba el escenario de activation.
 def test_activation(self):
  code='HS2026'; self.a.codigos_institucion(self.admin,self.coord,code); self.a.registrar(self.coord,'Ana','Paz','ana@test.ec','Estudiante'); self.assertIsNone(self.s.autenticar('ana@test.ec','1234')); self.a.activar_estudiante('ana@test.ec',code,'ClaveSegura123'); self.assertIsNotNone(self.s.autenticar('ana@test.ec','ClaveSegura123'))
  # Gestiona el recurso mediante un contexto para asegurar su salida.
  with self.assertRaises(ValueError): self.a.activar_estudiante('ana@test.ec',code,'ClaveSegura123')
  s=SistemaGestion(SQLiteStore(self.path)); self.assertIsNotNone(s.autenticar('ana@test.ec','ClaveSegura123'))
 # Comprueba el escenario de permiso.
 def test_permiso(self):
  # Gestiona el recurso mediante un contexto para asegurar su salida.
  with self.assertRaises(ValueError): self.a.registrar(self.est,'A','B','a@b.ec','Docente')
 # Comprueba el escenario de generar.
 def test_generar(self):
  self.a.generar(self.coord,self.s.materias[0],self.s.paralelos[0],self.doc,60); self.assertEqual(len(self.s.horario_actual.preasignaciones),4); self.assertEqual(len(SistemaGestion(SQLiteStore(self.path)).horario_actual.preasignaciones),4)
 # Comprueba el escenario de solicitud.
 def test_solicitud(self):
  self.a.catalogo(self.coord,'Paralelo',['B','Segundo Nivel']); p=self.s.paralelos[-1]
  # El estudiante selecciona su paralelo directamente; las solicitudes son docentes.
  with self.assertRaises(ValueError): self.a.solicitud(self.est,p.id,'Transporte')
  self.a.generar(self.coord,self.s.materias[0],p,self.doc,60)
  self.a.asignar_horario_estudiante(self.est,self.est,p); self.assertEqual(self.est.paralelo,p)
