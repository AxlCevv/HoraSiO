import tempfile, unittest, sqlite3, json
from pathlib import Path
from servicios.instituciones import Instituciones
from servicios.gestion import Servicio
from persistencia.sqlite_store import SQLiteStore

# Agrupa las operaciones de CodigoInstitucional52.
class CodigoInstitucional52(unittest.TestCase):
    # Verifica migracion y activacion.
    def test_migracion_y_activacion(self):
        with tempfile.TemporaryDirectory() as tmp:
            path=Path(tmp)/'db'; d=Instituciones(SQLiteStore(path)); admin=d.base.usuarios[0]
            a=d.crear(admin,'Universidad Regional Técnica','Universidad',[('Software',2)])
            ident=a.persistencia.ambito
            self.assertEqual(a.centro['codigos_acceso']['Estudiante'],'URT2026')
            c=d.vincular_coordinador(admin,a,d.base.usuarios[1].correo)
            api=Servicio(a); api.registrar(c,'Ana','Prueba','ana@a.ec','Estudiante','0000000001',['Software / Semestre 2'])
            api.registrar(c,'Luis','Prueba','luis@a.ec','Estudiante','0000000002',['Software / Semestre 2'])
            api.activar_estudiante('luis@a.ec','URT2026','Personal123')
            a.centro['codigos_acceso']['Estudiante']='Uni237'; a.guardar_estado()
            with sqlite3.connect(path) as conn: antes=json.loads(conn.execute('SELECT datos FROM instituciones WHERE id=?',(ident,)).fetchone()[0])
            d=Instituciones(SQLiteStore(path))
            with sqlite3.connect(path) as conn: despues=json.loads(conn.execute('SELECT datos FROM instituciones WHERE id=?',(ident,)).fetchone()[0])
            antes['centro']['codigos_acceso']['Estudiante']='URT2026'; self.assertEqual(antes,despues)
            a,u,code=d.acceso_estudiante('ana@a.ec','URT2026'); Servicio(a).activar_estudiante(u.correo,code,'123456')
            d.autenticar('luis@a.ec','Personal123'); d.autenticar('ana@a.ec','123456')
    # Verifica colision.
    def test_colision(self):
        with tempfile.TemporaryDirectory() as tmp:
            d=Instituciones(SQLiteStore(Path(tmp)/'db')); admin=d.base.usuarios[0]
            a=d.crear(admin,'Universidad Regional Técnica','Universidad',[('Software',2)])
            b=d.crear(admin,'Universidad Rural Tecnológica','Universidad',[('Software',2)])
            self.assertEqual(a.centro['codigos_acceso']['Estudiante'],'URT2026')
            self.assertEqual(b.centro['codigos_acceso']['Estudiante'],'URT2026-2')
            self.assertEqual(d.abrir(b.persistencia.ambito).centro['codigos_acceso']['Estudiante'],'URT2026-2')
