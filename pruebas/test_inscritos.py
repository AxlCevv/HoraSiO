# Pruebas automatizadas de comportamiento.
import unittest
from pruebas.test_edicion_horarios import EdicionHorario
from modelos.gestion import SistemaGestion
from persistencia.sqlite_store import SQLiteStore

# Define Inscritos y agrupa sus atributos y operaciones.
class Inscritos(EdicionHorario):
 # Comprueba el escenario de cantidad.
 def test_cantidad(self):
  self.a.editar_oferta(self.admin,self.x,self.m,self.aula,self.p,'Lunes','08:00','09:00',5)
  x=self.h.preasignaciones[0]; self.assertEqual(x.inscritos,5)
  self.a.editar_clase(self.coord,x,*self.args,'Martes','10:00','11:00')
  self.assertEqual(SistemaGestion(SQLiteStore(self.path)).horario_actual.preasignaciones[0].inscritos,5)
 # Comprueba el escenario de invalidos.
 def test_invalidos(self):
  # Recorre ('-1', '2.5', self.aula.capacidad + 1) y procesa cada elemento.
  for n in ('-1','2.5',self.aula.capacidad+1):
   # Gestiona el recurso mediante un contexto para asegurar su salida.
   with self.assertRaises(ValueError): self.a.editar_oferta(self.admin,self.x,self.m,self.aula,self.p,'Lunes','08:00','09:00',n)
  self.assertIs(self.h.preasignaciones[0],self.x)
