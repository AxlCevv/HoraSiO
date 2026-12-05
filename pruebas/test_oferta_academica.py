# Pruebas automatizadas de comportamiento.
import unittest,tempfile
from pathlib import Path
from modelos.gestion import SistemaGestion
from persistencia.sqlite_store import SQLiteStore
from servicios.gestion import Servicio
from archivos.exportaciones import preparar
from openpyxl import Workbook
# IMPLEMENTACIÓN: POO: Herencia
# Especializa una clase base.
# Define V29 y agrupa sus atributos y operaciones.
class V29(unittest.TestCase):
 # Prepara los datos y dependencias antes de cada prueba.
 def setUp(self):
  t=tempfile.TemporaryDirectory(); self.addCleanup(t.cleanup); self.path=Path(t.name)/'db'; self.s=SistemaGestion(SQLiteStore(self.path)); self.a=Servicio(self.s); self.admin,self.coord,self.doc,self.est=self.s.usuarios
 # Operación de oferta: utiliza el estado o los datos del contexto actual.
 def oferta(self):
  self.a.registrar_oferta(self.admin,self.s.materias[0],self.s.aulas[0],self.s.paralelos[0],'Lunes','08:00','09:00'); return self.s.horario_actual.preasignaciones[0]
 # Comprueba el escenario de oferta.
 def test_oferta(self):
  x=self.oferta(); self.assertIsNone(x.docente); self.assertIsNone(SistemaGestion(SQLiteStore(self.path)).horario_actual.preasignaciones[0].docente)
  # Gestiona el recurso mediante un contexto para asegurar su salida.
  with self.assertRaises(ValueError): self.a.asignar_docente(self.admin,x,self.doc)
  self.a.asignar_docente(self.coord,x,self.doc); self.assertEqual(self.s.horario_actual.preasignaciones[0].docente,self.doc)
 # Comprueba el escenario de conflicto.
 def test_conflicto(self):
  self.oferta()
  # Gestiona el recurso mediante un contexto para asegurar su salida.
  with self.assertRaisesRegex(ValueError,'Conflicto'): self.oferta()
 # Comprueba el escenario de importacion.
 def test_importacion(self):
  w=Workbook(); w.active.append(['Asignatura','Nivel','Paralelo','Aula','Día','Inicio','Fin']); w.active.append(['POO-202','Segundo Nivel','A','Lab 1','Lunes','08:00','09:00']); p=self.path.with_suffix('.xlsx'); w.save(p); self.assertIsNone(preparar(self.a,self.admin,p,oferta=True)[0].docente)
 # Comprueba el escenario de centro.
 def test_centro(self):
  self.a.configurar_centro(self.admin,'Institución prueba','Colegio','2026-2027',['Segundo Nivel','Tercero']); self.assertEqual(SistemaGestion(SQLiteStore(self.path)).centro['tipo'],'Colegio')
