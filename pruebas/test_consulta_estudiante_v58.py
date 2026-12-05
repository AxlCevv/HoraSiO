import tempfile
from pathlib import Path
import unittest
from persistencia.sqlite_store import SQLiteStore
from servicios.instituciones import Instituciones
from servicios.gestion import Servicio
from servicios.academico import codigos_estudiantiles

class ConsultaEstudiante(unittest.TestCase):
    def setUp(self):
        tmp=tempfile.TemporaryDirectory(); self.addCleanup(tmp.cleanup)
        self.store=SQLiteStore(Path(tmp.name)/'db'); self.d=Instituciones(self.store)
        admin=self.d.base.usuarios[0]
        self.s=self.d.crear(admin,'Universidad Regional Técnica','Universidad',[('Ingeniería de Software',2)])
        self.d.vincular_coordinador(admin,self.s,self.d.base.usuarios[1].correo)
        codigo=codigos_estudiantiles(self.s.centro,self.s.centro['codigos_acceso']['Estudiante'])['Ingeniería de Software']
        self.d.autorregistrar(self.s.persistencia.ambito,'ana@example.com',codigo,'Ana','Prueba','1234567890',None,'clave123')
        self.s,self.u=self.d.autenticar('ana@example.com','clave123'); self.api=Servicio(self.s)
        c=next(u for u in self.s.usuarios if u.rol=='Coordinador')
        m=self.api.catalogo(c,'Materia',['POO','POO','2','Teórico']); a=self.api.catalogo(c,'Aula',['101','30','A'])
        self.n='Ingeniería de Software / Semestre 2'
        for nombre,dia in [('A','Lunes'),('B','Martes')]:
            p=self.api.catalogo(c,'Paralelo',[nombre,self.n]); self.api.registrar_oferta(c,m,a,p,dia,'08:00','09:00')
    def test_consulta_sin_inscripcion_y_persistencia(self):
        s,u=Instituciones(self.store).autenticar('ana@example.com','clave123'); api=Servicio(s)
        self.assertEqual(u.area_academica,'Ingeniería de Software')
        self.assertEqual([p.nombre for p in api.filtrar_paralelos_estudiante(u,self.n)],['A','B'])
        self.assertEqual(len(api.sesiones_consulta_estudiante(u)),2)
        self.assertEqual(api.sesiones_consulta_estudiante(u,self.n,'B')[0].franja.dia,'Martes')
        self.assertIsNone(u.paralelo)
    def test_perfil_antiguo_vacio(self):
        self.u.area_academica=None; self.u.academicos=[]
        self.assertEqual(len(self.api.sesiones_consulta_estudiante(self.u)),2)
        self.assertIsNone(self.u.paralelo)
    def test_perfil_antiguo_carrera(self):
        self.u.area_academica=None; self.u.academicos=[' ingenieria  de software ']
        self.assertEqual(len(self.api.sesiones_consulta_estudiante(self.u)),2)
    def test_no_adivinar_carrera_ambigua(self):
        self.s.centro['academicos'].append('Derecho / Semestre 1')
        self.u.area_academica=None; self.u.academicos=[]
        self.assertEqual(self.api.sesiones_consulta_estudiante(self.u),[])
        self.u.area_academica='Ingeniería de Software'
        self.assertNotIn('Derecho / Semestre 1',self.api.niveles_estudiante(self.u))
    def test_otra_institucion(self):
        otro=self.d.crear(self.d.base.usuarios[0],'Otra Universidad','Universidad',[('Ingeniería de Software',2)])
        with self.assertRaises(ValueError): Servicio(otro).sesiones_consulta_estudiante(self.u)
    def test_codigo_civil_sin_oferta_y_oferta_posterior(self):
        self.s.centro['academicos'] += ['Ingeniería Civil / Semestre 1','Ingeniería Civil / Semestre 2']
        c=next(u for u in self.s.usuarios if u.rol=='Coordinador')
        self.api.guardar(c,'Catálogo ampliado')
        codigo=codigos_estudiantiles(self.s.centro,self.s.centro['codigos_acceso']['Estudiante'])['Ingeniería Civil']
        self.d.autorregistrar(self.s.persistencia.ambito,'civil@example.com',codigo,'Eva','Prueba','1234567891',None,'clave123')
        s,u=self.d.autenticar('civil@example.com','clave123'); api=Servicio(s)
        self.assertEqual(u.area_academica,'Ingeniería Civil')
        self.assertEqual(api.filtrar_paralelos_estudiante(u),[])
        self.assertIn('Ingeniería Civil',api.aviso_oferta_estudiante(u))
        c=next(x for x in s.usuarios if x.rol=='Coordinador')
        p=api.catalogo(c,'Paralelo',['C','Ingeniería Civil / Semestre 2'])
        self.assertEqual(api.filtrar_paralelos_estudiante(u),[])
        api.registrar_oferta(c,s.materias[0],s.aulas[0],p,'Viernes','10:00','11:00')
        self.assertEqual(api.niveles_con_horario_estudiante(u),[p.nivel])
        self.assertEqual(api.filtrar_paralelos_estudiante(u,p.nivel),[p])
        self.assertEqual(len(api.sesiones_consulta_estudiante(u)),1)
        api.asignar_horario_estudiante(u,u,p)
        self.assertEqual(u.paralelo,p)
