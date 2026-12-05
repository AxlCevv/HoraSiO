# Pruebas automatizadas de comportamiento.
from test_acceso_permisos import V2
import unittest
# IMPLEMENTACIÓN: POO: Herencia
# Especializa una clase base.
# Define Cambios y agrupa sus atributos y operaciones.
class Cambios(V2):
 # Comprueba el escenario de edicion.
 def test_edicion(self):
  self.a.editar_usuario(self.admin,self.doc,'Nuevo','Nombre','nuevo@test.ec'); self.assertEqual(self.doc.correo,'nuevo@test.ec')
  self.a.editar_usuario(self.admin,self.coord,'A','B','x@test.ec'); self.assertEqual(self.coord.correo,'x@test.ec')
 # Comprueba el escenario de codigo corto.
 def test_codigo_corto(self):
  c=self.a.registrar(self.admin,'Ana','Paz','ana@test.ec','Estudiante'); self.assertRegex(c,r'^\d{6}$')
  # Recorre range(5) y procesa cada elemento.
  for _ in range(5):
   # Gestiona el recurso mediante un contexto para asegurar su salida.
   with self.assertRaises(ValueError): self.a.validar_codigo('ana@test.ec','incorrecto')
  # Gestiona el recurso mediante un contexto para asegurar su salida.
  with self.assertRaises(ValueError): self.a.validar_codigo('ana@test.ec',c)
 # Comprueba el escenario de horario admin.
 def test_horario_admin(self):
  m,p,a=self.s.materias[0],self.s.paralelos[0],self.s.aulas[0]; self.a.clase(self.admin,m,a,p,self.doc,'Lunes','08:00','09:00'); x=self.s.horario_actual.preasignaciones[0]; self.a.editar_clase(self.coord,x,m,a,p,self.doc,'Martes','08:00','09:00'); self.assertEqual(self.s.horario_actual.preasignaciones[0].franja.dia,'Martes')
