import tempfile, unittest
from pathlib import Path
from servicios.instituciones import Instituciones
from persistencia.sqlite_store import SQLiteStore

# Agrupa las operaciones de RegistroInstitucional.
class RegistroInstitucional(unittest.TestCase):
    # Verifica persistencia y aislamiento.
    def test_persistencia_y_aislamiento(self):
        with tempfile.TemporaryDirectory() as tmp:
            path=Path(tmp)/'db'; d=Instituciones(SQLiteStore(path)); admin=d.base.usuarios[0]
            a=d.crear(admin,'Universidad Regional Técnica','Universidad',[('Software',2)])
            b=d.crear(admin,'Universidad Alterna','Universidad',[('Software',2)])
            with self.assertRaises(ValueError): d.registrar_coordinador(admin,d.base,'Ana','Prueba','ana@a.ec')
            self.assertEqual(d.registrar_coordinador(admin,a,'Ana','Prueba','ana@a.ec'),'Contraseña inicial: URT2026')
            d.registrar_coordinador(admin,a,'Luis','Prueba','luis@a.ec')
            with self.assertRaises(ValueError): d.registrar_coordinador(admin,b,'Ana','Prueba','ana@a.ec')
            d=Instituciones(SQLiteStore(path))
            self.assertEqual({u.correo for u in d.abrir(a.persistencia.ambito).usuarios if u.rol=='Coordinador'},{'ana@a.ec','luis@a.ec'})
            self.assertFalse(any(u.rol=='Coordinador' for u in d.abrir(b.persistencia.ambito).usuarios))
            self.assertEqual(d.autenticar('ana@a.ec','URT2026')[0].persistencia.ambito,a.persistencia.ambito)