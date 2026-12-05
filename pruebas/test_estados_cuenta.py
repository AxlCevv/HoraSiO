# Pruebas automatizadas de comportamiento.
import unittest,tempfile
from pathlib import Path
from modelos.gestion import SistemaGestion
from persistencia.sqlite_store import SQLiteStore
from servicios.gestion import Servicio
# IMPLEMENTACIÓN: POO: Herencia
# Especializa una clase base.
# Define Estados y agrupa sus atributos y operaciones.
class Estados(unittest.TestCase):
 # Comprueba el escenario de ciclo.
 def test_ciclo(self):
  # Gestiona el recurso mediante un contexto para asegurar su salida.
  with tempfile.TemporaryDirectory() as d:
   path=Path(d)/'db'; s=SistemaGestion(SQLiteStore(path)); a=Servicio(s); admin=s.usuarios[0]
   # Recorre ('Estudiante', 'Docente') y procesa cada elemento.
   for rol in ('Estudiante','Docente'):
    correo=rol.lower()+'@test.ec'; code=a.registrar(admin,'Ana','Prueba',correo,rol); u=s.usuarios[-1]
    # Operación de edit: recibe estado.
    def edit(estado): return a.editar_usuario(admin,u,u.nombre,u.apellido,u.correo,estado=estado)
    self.assertFalse(u.activo); self.assertIsNone(edit('Activo')); self.assertTrue(u.habilitado_sin_clave); self.assertFalse(u.activo)
    loaded=SistemaGestion(SQLiteStore(path)); v=next(x for x in loaded.usuarios if x.correo==correo); self.assertTrue(v.habilitado_sin_clave)
    self.assertIsNone(loaded.autenticar(correo,'123456'))
    edit('Inactivo')
    # Gestiona el recurso mediante un contexto para asegurar su salida.
    with self.assertRaises(ValueError): a.activar(correo,code,'123456')
    edit('Activo')
    # Gestiona el recurso mediante un contexto para asegurar su salida.
    with self.assertRaises(ValueError): a.activar(correo,code,'12345')
    a.activar(correo,code,'123456'); self.assertTrue(u.activo); self.assertIsNotNone(s.autenticar(correo,'123456'))
    # Gestiona el recurso mediante un contexto para asegurar su salida.
    with self.assertRaises(ValueError): a.activar(correo,code,'123456')
    edit('Inactivo'); self.assertIsNone(s.autenticar(correo,'123456')); self.assertIsNone(edit('Activo')); self.assertIsNotNone(s.autenticar(correo,'123456'))
    code=edit('Pendiente'); self.assertFalse(u.activo); self.assertIsNone(s.autenticar(correo,'123456')); a.activar(correo,code,'654321'); self.assertTrue(u.activo)
