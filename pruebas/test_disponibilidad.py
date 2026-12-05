# Pruebas automatizadas de comportamiento.
from test_suspension_importacion import V26 as Base
from openpyxl import Workbook
from archivos.exportaciones import preparar
# IMPLEMENTACIÓN: POO: Herencia
# Especializa una clase base.
# Define V28 y agrupa sus atributos y operaciones.
class V28(Base):
 # Comprueba el escenario de alias cedula.
 def test_alias_cedula(self):
  self.doc.cedula='0000000004'; w=Workbook(); w.active.append(['Nivel','Paralelo','Materia','Aula','Profesor','Dia','Hora_Inicio','Hora_Fin']); w.active.append([self.s.paralelos[0].nivel,'A','POO-202','Lab 1',self.doc.cedula,'miercoles','08:00','10:00']); p=self.path.with_suffix('.xlsx'); w.save(p); self.assertEqual(preparar(self.a,self.admin,p)[0].docente,self.doc)
 # Comprueba el escenario de franjas.
 def test_franjas(self):
  self.a.establecer_franjas(self.coord,self.doc,[('Lunes','08:00','12:00')]); args=(self.s.materias[0],self.s.aulas[0],self.s.paralelos[0],self.doc)
  # Gestiona el recurso mediante un contexto para asegurar su salida.
  with self.assertRaisesRegex(ValueError,'franja'): self.a.clase(self.admin,*args,'Martes','08:00','09:00')
  self.a.clase(self.admin,*args,'Lunes','08:00','09:00')
  # Gestiona el recurso mediante un contexto para asegurar su salida.
  with self.assertRaisesRegex(ValueError,'Conflicto'): self.a.clase(self.admin,*args,'Lunes','08:30','09:30')
 # Comprueba el escenario de estudiante.
 def test_estudiante(self):
  self.a.establecer_franjas(self.coord,self.est,[('Lunes','08:00','12:00')]); args=(self.s.materias[0],self.s.aulas[0],self.s.paralelos[0],self.doc)
  self.a.clase(self.admin,*args,'Lunes','08:00','09:00'); self.a.asignar_horario_estudiante(self.coord,self.est,args[2])
  # Gestiona el recurso mediante un contexto para asegurar su salida.
  with self.assertRaisesRegex(ValueError,'franja'): self.a.clase(self.admin,*args,'Martes','08:00','09:00')
  from modelos.gestion import SistemaGestion
  from persistencia.sqlite_store import SQLiteStore
  self.assertEqual(SistemaGestion(SQLiteStore(self.path)).usuarios[-1].franjas,[['Lunes','08:00','12:00']])
del Base
