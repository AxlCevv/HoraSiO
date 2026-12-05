import unittest, tempfile
from pathlib import Path
from persistencia.sqlite_store import SQLiteStore
from servicios.instituciones import Instituciones
from servicios.gestion import Servicio
from servicios.academico import codigos_estudiantiles
from servicios.clubes import guardar_clubes, confirmar_inscripcion

class SeleccionHorario(unittest.TestCase):
    def test_niveles_registro_y_conflictos(self):
        with tempfile.TemporaryDirectory() as d:
            store=SQLiteStore(Path(d)/'test.db'); directorio=Instituciones(store)
            admin=directorio.base.usuarios[0]
            s=directorio.crear(admin,'Universidad Prueba','Universidad',[('Software',2),('Derecho',1)])
            c=directorio.vincular_coordinador(admin,s,directorio.base.usuarios[1].correo); api=Servicio(s)
            codigo=codigos_estudiantiles(s.centro,s.centro['codigos_acceso']['Estudiante'])['Software']
            u=directorio.autorregistrar(s.persistencia.ambito,'ana@example.com',codigo,'Ana','Prueba','1234567890',None,'clave123')
            s,u=directorio.autenticar("ana@example.com","clave123"); api=Servicio(s); c=next(x for x in s.usuarios if x.rol=="Coordinador")
            m=api.catalogo(c,'Materia',['POO','POO','2','Teórico']); a=api.catalogo(c,'Aula',['101','30','A'])
            p1=api.catalogo(c,'Paralelo',['A','Software / Semestre 1']); p2=api.catalogo(c,'Paralelo',['B','Software / Semestre 2']); p3=api.catalogo(c,'Paralelo',['A','Derecho / Semestre 1'])
            for p,dia in [(p1,'Lunes'),(p2,'Martes'),(p3,'Miércoles')]: api.registrar_oferta(c,m,a,p,dia,'08:00','10:00')
            s,u=directorio.autenticar("ana@example.com","clave123"); api=Servicio(s); c=next(x for x in s.usuarios if x.rol=="Coordinador"); p1,p2,p3=[api.buscar(s.paralelos,p.id) for p in (p1,p2,p3)]
            self.assertEqual(set(p.id for p in api.paralelos_estudiante(u,u)),{p1.id,p2.id}); self.assertIsNone(u.paralelo)
            self.assertEqual(api.niveles_estudiante(u),["Software / Semestre 1","Software / Semestre 2"])
            self.assertEqual(api.filtrar_paralelos_estudiante(u,"Software / Semestre 2"),[p2])
            self.assertEqual(api.filtrar_paralelos_estudiante(u,nombre="A"),[p1])
            self.assertIsNone(u.paralelo)
            p4=api.catalogo(c,"Paralelo",["C","Software / Semestre 2"])
            self.assertIn(p4,api.paralelos_estudiante(u,u))
            self.assertEqual(api.cupos_paralelo(p4),(0,0))
            with self.assertRaisesRegex(ValueError,"no tiene horarios"): confirmar_inscripcion(api,u,p4,[])
            guardar_clubes(api,c,[('Robótica','Lunes','09:00','11:00','Lab')]); confirmar_inscripcion(api,u,None,[0])
            with self.assertRaises(ValueError): confirmar_inscripcion(api,u,p1,[])
            self.assertIsNone(u.paralelo); confirmar_inscripcion(api,u,p2,[])
            _,nuevo=Instituciones(store).autenticar('ana@example.com','clave123'); self.assertEqual(nuevo.paralelo.nombre,'B')
