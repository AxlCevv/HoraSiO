import unittest,tempfile
from pathlib import Path
from modelos.gestion import SistemaGestion
from persistencia.sqlite_store import SQLiteStore
from servicios.gestion import Servicio
from archivos.exportaciones import preparar, plantilla_horarios
from openpyxl import load_workbook

# Agrupa las operaciones de Matricula44.
class Matricula44(unittest.TestCase):
    # Gestiona la operación de setUp.
    def setUp(self):
        t=tempfile.TemporaryDirectory(); self.addCleanup(t.cleanup)
        self.path=Path(t.name)/'db'; self.s=SistemaGestion(SQLiteStore(self.path)); self.api=Servicio(self.s)
        self.admin,self.coord,self.doc,self.est=self.s.usuarios
        self.m,self.a,self.p=self.s.materias[0],self.s.aulas[0],self.s.paralelos[0]
        self.est._paralelo=None; self.est.academicos=[self.p.nivel]
        self.api.clase(self.coord,self.m,self.a,self.p,self.doc,'Lunes','08:00','09:00',1)
    # Verifica permisos.
    def test_permisos(self):
        with self.assertRaises(ValueError): self.api.catalogo(self.admin,'Paralelo',['B',self.p.nivel])
        with self.assertRaises(ValueError): self.api.clase(self.admin,self.m,self.a,self.p,None,'Martes','08:00','09:00')
        with self.assertRaises(ValueError): self.api.asignar_horario_estudiante(self.coord,self.est,self.p)
        with self.assertRaises(ValueError): self.api.solicitud(self.est,self.p.id,'Cambio')
    # Verifica matricula y listado.
    def test_matricula_y_listado(self):
        self.api.asignar_horario_estudiante(self.est,self.est,self.p)
        self.assertEqual(self.api.inscritos_docente(self.doc,self.m,self.p),[self.est])
        self.assertEqual(self.api.cupos_paralelo(self.p),(1,1))
        s=SistemaGestion(SQLiteStore(self.path)); self.assertEqual(s.usuarios[-1].paralelo.id,self.p.id)
    # Verifica excel.
    def test_excel(self):
        f=self.path.parent/'horarios.xlsx'; plantilla_horarios(f,self.s)
        with self.assertRaises(ValueError): preparar(self.api,self.admin,f,oferta=True)
        w=load_workbook(f); w.active.append([self.m.codigo,self.p.nivel,self.p.id,self.a.numero,'Martes','10:00','11:00',1]); w.save(f); w.close()
        filas=preparar(self.api,self.coord,f,oferta=True); self.assertEqual(len(filas),1)
        self.assertEqual(filas[0].inscritos,1)
