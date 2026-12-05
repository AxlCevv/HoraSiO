import tempfile, unittest
from pathlib import Path
from servicios.instituciones import Instituciones
from servicios.gestion import Servicio
from persistencia.sqlite_store import SQLiteStore

# Agrupa las operaciones de Revision51.
class Revision51(unittest.TestCase):
    # Verifica credenciales y asignacion.
    def test_credenciales_y_asignacion(self):
        with tempfile.TemporaryDirectory() as tmp:
            path=Path(tmp)/'db'; d=Instituciones(SQLiteStore(path)); admin=d.base.usuarios[0]
            s=d.crear(admin,'Universidad Prueba','Universidad',[('Software',2)])
            c=d.vincular_coordinador(admin,s,d.base.usuarios[1].correo); api=Servicio(s)
            nivel='Software / Semestre 2'
            api.registrar(c,'Doc','Uno','doc@a.ec','Docente','0000000001',[nivel]); u=s.usuarios[-1]; pw=u.temporal_visible
            self.assertTrue(pw.startswith('UP')); self.assertEqual(pw,api.generar_temporal()); self.assertTrue(u._verificar(pw))
            api.registrar(c,'Est','Uno','est@a.ec','Estudiante','0000000002',[nivel]); code=s.centro['codigos_acceso']['Estudiante']
            with self.assertRaises(ValueError): api.activar_estudiante('est@a.ec',code,'12345')
            api.activar_estudiante('est@a.ec',code,'123456')
            api.catalogo(c,'Materia',['POO','POO','2','Teórico']); api.catalogo(c,'Aula',['101','30','A']); api.catalogo(c,'Paralelo',['A',nivel])
            for dia in ('Lunes','Martes'): api.registrar_oferta(c,s.materias[0],s.aulas[0],s.paralelos[0],dia,'08:00','09:00')
            api.asignar_docentes_lote(c,s.horario_actual.preasignaciones,u)
            d=Instituciones(SQLiteStore(path)); s,u=d.autenticar('doc@a.ec',pw); api=Servicio(s)
            self.assertEqual(api.estado_clave(u),pw); self.assertEqual(len([x for x in s.horario_actual.preasignaciones if x.docente is u]),2)
            api.cambiar_temporal(u,pw,'Nueva123'); self.assertEqual(api.estado_clave(u),'Establecida'); self.assertIsNone(u.temporal_visible)
            d=Instituciones(SQLiteStore(path)); d.autenticar('doc@a.ec','Nueva123'); d.autenticar('est@a.ec','123456')
            with self.assertRaises(ValueError): d.autenticar('doc@a.ec',pw)
