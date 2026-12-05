# Pruebas automatizadas de comportamiento.
import unittest,tempfile
from pathlib import Path
from modelos.gestion import SistemaGestion
from persistencia.sqlite_store import SQLiteStore
from servicios.gestion import Servicio
# IMPLEMENTACIÓN: POO: Herencia
# Especializa una clase base.
# Define V35 y agrupa sus atributos y operaciones.
class V35(unittest.TestCase):
 # Comprueba el escenario de filtrado.
 def test_filtrado(self):
  # Gestiona el recurso mediante un contexto para asegurar su salida.
  with tempfile.TemporaryDirectory() as t:
   s=SistemaGestion(SQLiteStore(Path(t)/'db')); a=Servicio(s); admin=s.usuarios[0]; coord=next(x for x in s.usuarios if x.rol=='Coordinador')
   a.configurar_academia(admin,'Prueba','Universidad',[('Software',8),('Civil',8)])
   n='Software / Semestre 2'; a.registrar(admin,'Ana','Prueba','ana35@example.com','Estudiante','0000000035',[n]); e=s.usuarios[-1]
   self.assertEqual(a.paralelos_estudiante(coord,e),[])
   a.catalogo(admin,'Paralelo',['A',n]); p=s.paralelos[-1]; a.catalogo(admin,'Paralelo',['A','Civil / Semestre 2'])
   self.assertEqual(a.paralelos_estudiante(coord,e),[p]); a.asignar_horario_estudiante(coord,e,p); self.assertEqual(e.academicos,[n]); self.assertEqual(e.paralelo,p)
   # Gestiona el recurso mediante un contexto para asegurar su salida.
   with self.assertRaises(ValueError): a.asignar_horario_estudiante(coord,e,s.paralelos[-1])
