# Pruebas automatizadas de comportamiento.
import unittest,tempfile
from pathlib import Path
from modelos.gestion import SistemaGestion
from persistencia.sqlite_store import SQLiteStore
from servicios.gestion import Servicio

# Define CodigoIndividual y agrupa sus atributos y operaciones.
class CodigoIndividual(unittest.TestCase):
    # Comprueba el escenario de acceso y persistencia.
    def test_acceso_y_persistencia(self):
        # Gestiona el recurso mediante un contexto para asegurar su salida.
        with tempfile.TemporaryDirectory() as d:
            path=Path(d)/'db'; s=SistemaGestion(SQLiteStore(path)); a=Servicio(s); admin=s.usuarios[0]
            # Recorre ('Estudiante', 'Docente') y procesa cada elemento.
            for rol in ('Estudiante','Docente'):
                correo=rol.lower()+'@test.ec'; code=a.registrar(admin,'Ana','Prueba',correo,rol); u=s.usuarios[-1]
                # Gestiona el recurso mediante un contexto para asegurar su salida.
                with self.assertRaisesRegex(ValueError,'pendiente'): a.acceso_codigo(rol,code)
                a.editar_usuario(admin,u,u.nombre,u.apellido,u.correo,estado='Activo')
                self.assertEqual(a.acceso_codigo(rol,code),(u,code))
                # Gestiona el recurso mediante un contexto para asegurar su salida.
                with self.assertRaisesRegex(ValueError,'rol'): a.acceso_codigo('Docente' if rol=='Estudiante' else 'Estudiante',code)
                loaded=SistemaGestion(SQLiteStore(path)); self.assertEqual(Servicio(loaded).acceso_codigo(rol,code)[0].correo,correo)
                a.editar_usuario(admin,u,u.nombre,u.apellido,u.correo,estado='Inactivo')
                # Gestiona el recurso mediante un contexto para asegurar su salida.
                with self.assertRaises(ValueError): a.acceso_codigo(rol,code)
                a.editar_usuario(admin,u,u.nombre,u.apellido,u.correo,estado='Activo')
                a.activar(correo,code,'clave123',rol)
                self.assertIsNotNone(s.autenticar(correo,'clave123'))
                # Gestiona el recurso mediante un contexto para asegurar su salida.
                with self.assertRaises(ValueError): a.acceso_codigo(rol,code)
