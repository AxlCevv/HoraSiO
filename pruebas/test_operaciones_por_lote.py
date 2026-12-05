import unittest
from pruebas.test_inscripcion_y_permisos import Matricula44
from persistencia.sqlite_store import SQLiteStore
from modelos.gestion import SistemaGestion
from modelos.entidades import Paralelo,Aula

# Agrupa las operaciones de Version48.
class Version48(Matricula44):
    # Verifica lote persistido.
    def test_lote_persistido(self):
        self.api.clase(self.coord,self.m,self.a,self.p,None,'Martes','08:00','09:00')
        self.api.asignar_docentes_lote(self.coord,self.s.horario_actual.preasignaciones,self.doc)
        rec=SistemaGestion(SQLiteStore(self.path))
        self.assertTrue(all(x.docente.id==self.doc.id for x in rec.horario_actual.preasignaciones))
    # Verifica lote conflicto.
    def test_lote_conflicto(self):
        p=Paralelo(99,'B',self.p.nivel); a=Aula(99,'Otra',30,'Bloque'); self.s.paralelos.append(p); self.s.aulas.append(a)
        self.api.clase(self.coord,self.m,a,p,None,'Lunes','08:00','09:00')
        xs=self.s.horario_actual.preasignaciones
        with self.assertRaises(ValueError): self.api.asignar_docentes_lote(self.coord,xs,self.doc)
        self.assertIsNone(xs[-1].docente)
        with self.assertRaises(ValueError): self.api.asignar_docentes_lote(self.admin,xs,self.doc)
    # Verifica revision.
    def test_revision(self):
        self.api.solicitar_retiro(self.doc, self.s.horario_actual.preasignaciones[0].id,'Motivo')
        r=self.s.solicitudes[-1]; self.api.revisar_solicitud(self.coord,r,'Analizando')
        self.assertEqual(r.estado,'En revisión')
        with self.assertRaises(ValueError): self.api.solicitar_retiro(self.doc,r.origen,'Otro')
        self.api.resolver(self.coord,r,False,'No procede'); self.assertEqual(r.estado,'Rechazada')
