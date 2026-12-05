import tempfile, unittest
from pathlib import Path
from servicios.instituciones import Instituciones
from servicios.gestion import Servicio
from persistencia.sqlite_store import SQLiteStore
from archivos.importacion_usuarios import preparar
from openpyxl import Workbook

# Agrupa las operaciones de Multiinstitucional50.
class Multiinstitucional50(unittest.TestCase):
    # Verifica ciclo completo.
    def test_ciclo_completo(self):
        with tempfile.TemporaryDirectory() as tmp:
            path=Path(tmp)/'db'; d=Instituciones(SQLiteStore(path)); admin=d.base.usuarios[0]
            a=d.crear(admin,'Universidad A','Universidad',[('Software',2)])
            b=d.crear(admin,'Universidad B','Universidad',[('Software',2)])
            ca=a.centro['codigos_acceso']['Estudiante']; cb=b.centro['codigos_acceso']['Estudiante']; self.assertNotEqual(ca,cb)
            c=d.vincular_coordinador(admin,a,d.base.usuarios[1].correo); api=Servicio(a)
            self.assertEqual(api.estado_usuario(admin),'Activo')
            nivel='Software / Semestre 2'
            api.catalogo(c,'Materia',['POO','POO','2','Teórico']); api.catalogo(c,'Aula',['101','30','A']); api.catalogo(c,'Paralelo',['A',nivel])
            api.registrar(c,'Doc','Prueba','doc@a.ec','Docente','0000000001',[nivel],temporal='Temporal123')
            w=Workbook(); w.active.append(['Nombre','Apellido','Correo','Cédula','Perfil']); w.active.append(['Ana','Prueba','ana@a.ec','0000000002',nivel]); f=Path(tmp)/'est.xlsx'; w.save(f); w.close()
            rows=preparar(f,api,c,'Estudiante'); self.assertFalse(rows[0][2]); v=rows[0][1]; api.registrar(c,*v[:3],'Estudiante',*v[3:])
            api.registrar_oferta(c,a.materias[0],a.aulas[0],a.paralelos[0],'Lunes','08:00','09:00'); api.asignar_docentes_lote(c,a.horario_actual.preasignaciones,a.usuarios[-2])
            with self.assertRaises(ValueError): d.acceso_estudiante('ana@a.ec',cb)
            s,u,code=d.acceso_estudiante('ana@a.ec',ca); Servicio(s).activar_estudiante(u.correo,code,'Personal123')
            d=Instituciones(SQLiteStore(path)); a=d.abrir(a.persistencia.ambito); b=d.abrir(b.persistencia.ambito)
            self.assertEqual(a.centro['codigos_acceso']['Estudiante'],ca); self.assertEqual(b.centro['codigos_acceso']['Estudiante'],cb)
            self.assertEqual(len(a.horario_actual.preasignaciones),1); self.assertEqual(len(a.usuarios),4)
            self.assertEqual(len(b.usuarios),1); self.assertFalse(b.materias or b.aulas or b.paralelos or b.solicitudes or b.horario_actual.preasignaciones)
            for email,pw in [('ana@a.ec','Personal123'),('doc@a.ec','Temporal123'),(c.correo,'1234')]:
                s,u=d.autenticar(email,pw); self.assertEqual(s.centro['nombre'],'Universidad A')
                with self.assertRaises(ValueError): Servicio(b).permiso(u,u.rol)
