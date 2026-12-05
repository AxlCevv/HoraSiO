# Pruebas automatizadas de comportamiento.
import tempfile, unittest
from pathlib import Path
from persistencia.sqlite_store import SQLiteStore
from servicios.instituciones import Instituciones
from servicios.gestion import Servicio

# Define InstitucionesPrueba y agrupa sus atributos y operaciones.
class InstitucionesPrueba(unittest.TestCase):
    # Comprueba el escenario de aislamiento y perfil.
    def test_aislamiento_y_perfil(self):
        # Gestiona el recurso mediante un contexto para asegurar su salida.
        with tempfile.TemporaryDirectory() as d:
            path=Path(d)/'horasio.db'; directorio=Instituciones(SQLiteStore(path)); admin=directorio.base.usuarios[0]
            a=directorio.crear(admin,'Universidad A','Universidad',[('Software',2)])
            api=Servicio(a); nivel='Software / Semestre 2'
            self.assertEqual(len(a.usuarios),1); self.assertFalse(a.paralelos)
            api.catalogo(admin,'Paralelo',['A',nivel]); api.catalogo(admin,'Materia',['POO','POO1','2','Teórico']); api.catalogo(admin,'Aula',['101','30','A'])
            token=api.registrar(admin,'Ana','Prueba','ana@a.ec','Estudiante','0000000001',[nivel],a.paralelos[0]); u=a.usuarios[-1]
            api.editar_usuario(admin,u,u.nombre,u.apellido,u.correo,estado='Activo')
            api.registrar_oferta(admin,a.materias[0],a.aulas[0],a.paralelos[0],'Lunes','08:00','09:00')
            b=directorio.crear(admin,'Colegio B','Colegio general',[('', 'Octavo')]); self.assertEqual(len(b.usuarios),1); self.assertFalse(b.horario_actual.preasignaciones)
            # Gestiona el recurso mediante un contexto para asegurar su salida.
            with self.assertRaises(ValueError): Servicio(b).editar_usuario(admin,u,u.nombre,u.apellido,u.correo)
            # Gestiona el recurso mediante un contexto para asegurar su salida.
            with self.assertRaises(ValueError): Servicio(b).registrar(admin,'Ana','Prueba','ana@a.ec','Estudiante','0000000001',['Octavo'])
            contexto,usuario,codigo=directorio.acceso_codigo('Estudiante',token); Servicio(contexto).activar(usuario.correo,codigo,'123456','Estudiante')
            contexto,usuario=directorio.autenticar('ana@a.ec','123456'); Servicio(contexto).cambiar_clave_perfil(usuario,'123456','654321')
            nuevo=Instituciones(SQLiteStore(path)); contexto,usuario=nuevo.autenticar('ana@a.ec','654321'); self.assertEqual(contexto.centro['nombre'],'Universidad A'); self.assertEqual(len(contexto.horario_actual.preasignaciones),1)
            self.assertEqual(len(nuevo.abrir(b.persistencia.ambito).usuarios),1)

    # Comprueba el escenario de roles y excel.
    def test_roles_y_excel(self):
        from archivos.importacion_usuarios import preparar
        from openpyxl import Workbook
        # Gestiona el recurso mediante un contexto para asegurar su salida.
        with tempfile.TemporaryDirectory() as d:
            root=Path(d); directorio=Instituciones(SQLiteStore(root/'db')); admin=directorio.base.usuarios[0]
            a=directorio.crear(admin,'A','Colegio general',[('', 'Octavo')]); b=directorio.crear(admin,'B','Colegio general',[('', 'Octavo')]); api=Servicio(a)
            coord=directorio.vincular_coordinador(admin,a,directorio.base.usuarios[1].correo)
            self.assertEqual(directorio.autenticar(coord.correo,'1234')[0].centro['nombre'],'A')
            self.assertEqual(set(api.codigos_institucion(admin,coord)),{'Estudiante','Docente'})
            # Gestiona el recurso mediante un contexto para asegurar su salida.
            with self.assertRaises(ValueError): directorio.vincular_coordinador(admin,b,coord.correo)
            # Gestiona el recurso mediante un contexto para asegurar su salida.
            with self.assertRaises(ValueError): Servicio(b).permiso(coord,'Coordinador')
            api.catalogo(admin,'Paralelo',['A','Octavo'])
            w=Workbook(); w.active.append(['Nombre','Apellido','Correo','Cédula','Perfil']); w.active.append(['Doc','Prueba','doc@a.ec','0000000002','Octavo']); f=root/'doc.xlsx'; w.save(f); w.close()
            filas=preparar(f,api,admin,'Docente'); self.assertFalse(filas[0][2]); v=filas[0][1]; token=api.registrar(admin,*v[:3],'Docente',*v[3:]); u=a.usuarios[-1]
            self.assertTrue(preparar(f,Servicio(b),admin,'Docente')[0][2]); api.editar_usuario(admin,u,u.nombre,u.apellido,u.correo,estado='Activo')
            contexto,doc,token=directorio.acceso_codigo('Docente',token); Servicio(contexto).activar(doc.correo,token,'123456','Docente')
            contexto,doc=directorio.autenticar('doc@a.ec','123456'); self.assertEqual(contexto.centro['nombre'],'A')
            Servicio(contexto).cambiar_clave_perfil(doc,'123456','654321'); self.assertEqual(directorio.autenticar('doc@a.ec','654321')[1].rol,'Docente')
            Servicio(a).cambiar_clave_perfil(admin,'1234','admin123'); self.assertEqual(Instituciones(SQLiteStore(root/'db')).autenticar(admin.correo,'admin123')[1].rol,'Administrador')
