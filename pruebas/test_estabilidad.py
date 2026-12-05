# Pruebas automatizadas de comportamiento.
import unittest, tempfile
from modelos.gestion import SistemaGestion
from modelos.horarios import Horario, PreAsignacion, FranjaHoraria
from persistencia.gestor_json import GestorPersistencia
from modelos.entidades import Solicitud

# IMPLEMENTACIÓN: POO: Herencia
# Especializa una clase base.
# Define Estabilidad y agrupa sus atributos y operaciones.
class Estabilidad(unittest.TestCase):
    # Prepara los datos y dependencias antes de cada prueba.
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.s = SistemaGestion(GestorPersistencia(self.tmp.name))
        self.doc = next(u for u in self.s.usuarios if u.rol == 'Docente')
    # Construye y registra una sesión tras aplicar las validaciones.
    def clase(self, id, inicio, fin, dia='Lunes'):
        return PreAsignacion(id,self.s.materias[0],self.s.aulas[0],self.s.paralelos[0],self.doc,FranjaHoraria(dia,inicio,fin))
    # Comprueba el escenario de acumular y recuperar.
    def test_acumular_y_recuperar(self):
        h=self.s.horario_actual
        h.agregarAsignacion(self.clase(1,'07:00','08:00'))
        h.agregarAsignacion(self.clase(2,'08:00','09:00'))
        self.s.solicitudes.append(Solicitud(1,self.doc,'Cambio'))
        self.s.guardar_estado()
        nuevo=SistemaGestion(GestorPersistencia(self.tmp.name))
        self.assertEqual(len(nuevo.horario_actual.preasignaciones),2)
        self.assertEqual(nuevo.solicitudes[0].estado,'Pendiente')
    # Comprueba el escenario de conflicto.
    def test_conflicto(self):
        h=self.s.horario_actual
        h.agregarAsignacion(self.clase(1,'07:00','09:00'))
        # Gestiona el recurso mediante un contexto para asegurar su salida.
        with self.assertRaises(ValueError): h.agregarAsignacion(self.clase(2,'08:00','10:00'))
        self.assertEqual(len(h.preasignaciones),1)
    # Comprueba el escenario de jornada.
    def test_jornada(self):
        # Gestiona el recurso mediante un contexto para asegurar su salida.
        with self.assertRaises(ValueError): self.s.horario_actual.agregarAsignacion(self.clase(1,'17:00','19:00'))
    # Comprueba el escenario de contrasena.
    def test_contrasena(self):
        self.assertNotEqual(self.doc._contrasena,'1234')
        self.assertIs(self.s.autenticar(self.doc.correo,'1234'),self.doc)
        self.assertIsNone(self.s.autenticar(self.doc.correo,'incorrecta'))
    # Comprueba el escenario de carga.
    def test_carga(self):
        h=self.s.horario_actual
        h.agregarAsignacion(self.clase(1,'07:00','11:00'))
        # Gestiona el recurso mediante un contexto para asegurar su salida.
        with self.assertRaises(ValueError): h.agregarAsignacion(self.clase(2,'07:00','08:00','Martes'))
