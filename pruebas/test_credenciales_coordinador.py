import tempfile, unittest
from pathlib import Path
from servicios.instituciones import Instituciones
from servicios.gestion import Servicio
from persistencia.sqlite_store import SQLiteStore

# Agrupa las operaciones de TemporalCoordinador52.
class TemporalCoordinador52(unittest.TestCase):
    # Verifica registro y cambio.
    def test_registro_y_cambio(self):
        with tempfile.TemporaryDirectory() as tmp:
            path=Path(tmp)/'db'
            d=Instituciones(SQLiteStore(path)); admin=d.base.usuarios[0]
            s=d.crear(admin,'Universidad Regional Técnica','Universidad',[('Software',2)])
            api=Servicio(s)
            self.assertEqual(api.registrar(admin,'Ana','Prueba','coord@a.ec','Coordinador'),'Contraseña inicial: URT2026')
            s,u=d.autenticar('coord@a.ec','URT2026')
            self.assertTrue(u.cambio_obligatorio)
            self.assertEqual(u.temporal_visible,'URT2026')
            api=Servicio(s)
            api.registrar(u,'Luis','Prueba','doc@a.ec','Docente','0000000001',['Software / Semestre 1'])
            d.autenticar('doc@a.ec','URT2026')
            api.cambiar_temporal(u,'URT2026','Personal123')
            d=Instituciones(SQLiteStore(path))
            s,u=d.autenticar('coord@a.ec','Personal123')
            self.assertFalse(u.cambio_obligatorio)
            with self.assertRaises(ValueError): d.autenticar('coord@a.ec','URT2026')
