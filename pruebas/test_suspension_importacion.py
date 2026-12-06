# Pruebas automatizadas de comportamiento.
import unittest,tempfile
from pathlib import Path
from openpyxl import Workbook
from modelos.gestion import SistemaGestion
from persistencia.sqlite_store import SQLiteStore
from servicios.gestion import Servicio
from archivos.exportaciones import preparar,CAB
# IMPLEMENTACIÓN: POO: Herencia
# Especializa una clase base.
# Define V26 y agrupa sus atributos y operaciones.
class V26(unittest.TestCase):
 # Prepara los datos y dependencias antes de cada prueba.
 def setUp(self):
  t=tempfile.TemporaryDirectory(); self.addCleanup(t.cleanup); self.path=Path(t.name)/'db'; self.s=SistemaGestion(SQLiteStore(self.path)); self.a=Servicio(self.s); self.admin,self.coord,self.doc,self.est=self.s.usuarios
 # Comprueba el escenario de suspend restore.
 def test_suspend_restore(self):
  self.a.editar_usuario(self.admin,self.est,self.est.nombre,self.est.apellido,self.est.correo,habilitado=False)
  s=SistemaGestion(SQLiteStore(self.path)); self.assertIsNone(s.autenticar(self.est.correo,'1234'))
  self.a.editar_usuario(self.admin,self.est,self.est.nombre,self.est.apellido,self.est.correo,habilitado=True); self.assertIsNotNone(self.s.autenticar(self.est.correo,'1234'))
 # Comprueba el escenario de pending blocked.
 def test_pending_blocked(self):
  code=self.a.registrar(self.admin,'A','B','a@test.ec','Estudiante'); u=self.s.usuarios[-1]; self.a.suspender(self.admin,u)
  # Gestiona el recurso mediante un contexto para asegurar su salida.
  with self.assertRaises(ValueError): self.a.validar_codigo(u.correo,code)
 # Comprueba el escenario de excel second sheet.
 def test_excel_second_sheet(self):
  w=Workbook(); w.active.append(CAB); ws=w.create_sheet('Datos'); ws.append(CAB); ws.append(['POO-202',self.doc.correo,'A','Lab 1','Lunes','08:00','10:00']); p=self.path.with_suffix('.xlsx'); w.save(p); self.assertEqual(len(preparar(self.a,self.admin,p)),1)
 # Comprueba el escenario de empty.
 def test_empty(self):
  w=Workbook(); w.active.append(CAB); p=self.path.with_suffix('.xlsx'); w.save(p)
  # Gestiona el recurso mediante un contexto para asegurar su salida.
  with self.assertRaisesRegex(ValueError,'ninguna sesión'): preparar(self.a,self.admin,p)
