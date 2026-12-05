# Pruebas automatizadas de comportamiento.
import unittest,tempfile
from pathlib import Path
from modelos.gestion import SistemaGestion
from persistencia.sqlite_store import SQLiteStore
from servicios.gestion import Servicio
# IMPLEMENTACIÓN: POO: Herencia
# Especializa una clase base.
# Define EdicionHorario y agrupa sus atributos y operaciones.
class EdicionHorario(unittest.TestCase):
 # Prepara los datos y dependencias antes de cada prueba.
 def setUp(self):
  t=tempfile.TemporaryDirectory(); self.addCleanup(t.cleanup); self.path=Path(t.name)/'db'; self.s=SistemaGestion(SQLiteStore(self.path)); self.a=Servicio(self.s); self.admin,self.coord,self.doc,self.est=self.s.usuarios
  self.m,self.aula,self.p=self.s.materias[0],self.s.aulas[0],self.s.paralelos[0]; self.args=(self.m,self.aula,self.p,self.doc); self.a.clase(self.admin,*self.args,'Lunes','08:00','09:00'); self.h=self.s.horario_actual; self.x=self.h.preasignaciones[0]
 # Comprueba el escenario de editar persistir.
 def test_editar_persistir(self):
  self.a.editar_clase(self.coord,self.x,*self.args,'Martes','10:00','11:00'); h=SistemaGestion(SQLiteStore(self.path)).horario_actual; self.assertEqual(len(h.preasignaciones),1); self.assertEqual((h.preasignaciones[0].id,h.preasignaciones[0].franja.dia),(self.x.id,'Martes'))
 # Comprueba el escenario de conflicto conserva original.
 def test_conflicto_conserva_original(self):
  self.a.clase(self.admin,*self.args,'Martes','08:00','09:00')
  # Gestiona el recurso mediante un contexto para asegurar su salida.
  with self.assertRaises(ValueError): self.a.editar_clase(self.admin,self.x,*self.args,'Martes','08:00','09:00')
  self.assertIs(self.h.preasignaciones[0],self.x)
 # Comprueba el escenario de permiso y misma franja.
 def test_permiso_y_misma_franja(self):
  # Gestiona el recurso mediante un contexto para asegurar su salida.
  with self.assertRaises(ValueError): self.a.editar_clase(self.est,self.x,*self.args,'Martes','08:00','09:00')
  self.a.editar_clase(self.admin,self.x,*self.args,'Lunes','08:00','09:00'); self.assertEqual(len(self.h.preasignaciones),1)
