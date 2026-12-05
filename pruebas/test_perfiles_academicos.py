# Pruebas automatizadas de comportamiento.
import test_oferta_academica
from servicios.academico import niveles
from modelos.gestion import SistemaGestion
from persistencia.sqlite_store import SQLiteStore
# IMPLEMENTACIÓN: POO: Herencia
# Especializa una clase base.
# Define V30 y agrupa sus atributos y operaciones.
class V30(test_oferta_academica.V29):
 # Comprueba el escenario de perfil.
 def test_perfil(self):
  self.a.configurar_academia(self.admin,'Universidad prueba','Universidad',[('Software',8),('Medicina',10)])
  n='Software / Semestre 2'; self.a.catalogo(self.admin,'Paralelo',['A',n]); p=self.s.paralelos[-1]
  # Gestiona el recurso mediante un contexto para asegurar su salida.
  with self.assertRaises(ValueError): self.a.registrar(self.admin,'A','B','a@b.com','Estudiante','0000000001')
  self.a.registrar(self.admin,'A','B','a@b.com','Estudiante','0000000001',[n]); e=self.s.usuarios[-1]
  self.a.asignar_horario_estudiante(self.coord,e,p)
  # Gestiona el recurso mediante un contexto para asegurar su salida.
  with self.assertRaises(ValueError): self.a.asignar_horario_estudiante(self.coord,e,self.s.paralelos[0])
  self.assertEqual(SistemaGestion(SQLiteStore(self.path)).usuarios[-1].academicos,[n])
 # Comprueba el escenario de tipos.
 def test_tipos(self):
  self.assertEqual(niveles('Colegio general',[('', 'Octavo')]),['Octavo'])
  self.assertEqual(niveles('Colegio técnico',[('Informática','Primero')]),['Informática / Primero'])
  self.assertEqual(niveles('Colegio especializado',[('Música','Primero')]),['Música / Primero'])
  # Gestiona el recurso mediante un contexto para asegurar su salida.
  with self.assertRaises(ValueError): niveles('Universidad',[('Software',8),('Software',8)])
