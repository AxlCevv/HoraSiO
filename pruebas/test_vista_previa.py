# Pruebas automatizadas de comportamiento.
import unittest,tempfile
from pathlib import Path
from types import SimpleNamespace
from openpyxl import Workbook,load_workbook
from archivos.importacion_usuarios import preparar,plantilla
from servicios.gestion import Servicio
# IMPLEMENTACIÓN: POO: Herencia
# Especializa una clase base.
# Define Importacion y agrupa sus atributos y operaciones.
class Importacion(unittest.TestCase):
 # Comprueba el escenario de preview.
 def test_preview(self):
  admin=SimpleNamespace(rol='Administrador',activo=True); s=SimpleNamespace(usuarios=[admin],centro={'tipo':'Universidad','academicos':['Software / Semestre 2']}); admin.correo='admin@example.com'; api=Servicio(s)
  # Gestiona el recurso mediante un contexto para asegurar su salida.
  with tempfile.TemporaryDirectory() as d:
   p=Path(d)/'a.xlsx'; plantilla(p,s); w=load_workbook(p); ws=w.active
   # Recorre [('a@b.com', '0000000001', 'Software / Semestre 2'), ('a@b.com', '0000000002', 'Software / S... y procesa cada elemento.
   for c,ced,ps in [('a@b.com','0000000001','Software / Semestre 2'),('a@b.com','0000000002','Software / Semestre 2'),('b@b.com','0000000001','Software / Semestre 2'),('c@b.com','0000000003','Incorrecto')]: ws.append(['A','B',c,ced,ps])
   w.save(p); w.close(); r=preparar(p,api,admin,'Estudiante'); self.assertEqual([x[2] for x in r],['','Correo duplicado','Cédula duplicada','Seleccione un perfil académico válido']); self.assertEqual(len(s.usuarios),1)
