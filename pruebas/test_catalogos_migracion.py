# Pruebas automatizadas de comportamiento.
import unittest,tempfile
from pathlib import Path
from modelos.gestion import SistemaGestion
from persistencia.sqlite_store import SQLiteStore
from servicios.gestion import Servicio
from archivos.exportaciones import resolver_paralelo,plantilla_horarios,preparar
from openpyxl import load_workbook
# IMPLEMENTACIÓN: POO: Herencia
# Especializa una clase base.
# Define V34 y agrupa sus atributos y operaciones.
class V34(unittest.TestCase):
 # Prepara los datos y dependencias antes de cada prueba.
 def setUp(self):
  t=tempfile.TemporaryDirectory(); self.addCleanup(t.cleanup); self.path=Path(t.name)/'db'; self.s=SistemaGestion(SQLiteStore(self.path)); self.a=Servicio(self.s); self.admin=self.s.usuarios[0]
  self.a.configurar_academia(self.admin,'Prueba','Universidad',[('Software',8)])
 # Comprueba el escenario de resolver.
 def test_resolver(self):
  # Gestiona el recurso mediante un contexto para asegurar su salida.
  with self.assertRaisesRegex(ValueError,'Segundo Nivel'): resolver_paralelo(self.s,'A','Software / Semestre 2')
  self.a.catalogo(self.s.usuarios[1],'Paralelo',['A','Software / Semestre 2'])
  self.assertEqual(resolver_paralelo(self.s,'A','Software / Semestre 2').id,2)
  # Gestiona el recurso mediante un contexto para asegurar su salida.
  with self.assertRaisesRegex(ValueError,'ambiguo'): resolver_paralelo(self.s,'A')
  # Gestiona el recurso mediante un contexto para asegurar su salida.
  with self.assertRaises(ValueError): resolver_paralelo(self.s,1,'Software / Semestre 2')
 # Comprueba el escenario de plantilla.
 def test_plantilla(self):
  p=self.path.with_suffix('.xlsx'); plantilla_horarios(p,self.s); w=load_workbook(p); w.active.append(['POO-202','Segundo Nivel',1,'Lab 1','Lunes','08:00','09:00']); w.save(p); w.close(); self.assertEqual(len(preparar(self.a,self.s.usuarios[1],p,True)),1)
 # Comprueba el escenario de migracion.
 def test_migracion(self):
  # Gestiona el recurso mediante un contexto para asegurar su salida.
  with self.assertRaises(ValueError): self.a.migrar_paralelo(self.s.usuarios[1],self.s.paralelos[0],'Software / Semestre 2')
  self.a.catalogo(self.s.usuarios[1],'Paralelo',['B','Software / Semestre 1']); p=self.s.paralelos[-1]; self.a.migrar_paralelo(self.s.usuarios[1],p,'Software / Semestre 2'); self.assertEqual(SistemaGestion(SQLiteStore(self.path)).paralelos[-1].nivel,'Software / Semestre 2')
