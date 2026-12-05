from pruebas.test_inscripcion_y_permisos import Matricula44

# Agrupa las operaciones de Matricula46.
class Matricula46(Matricula44):
    # Verifica configuracion eliminada.
    def test_configuracion_eliminada(self):
        self.s.centro.update(matricula_habilitada=False,matricula_periodo=True,matricula_fin='2000-01-01')
        self.assertFalse(hasattr(self.api,'configurar_matricula'))
        self.api.asignar_horario_estudiante(self.est,self.est,self.p)
        self.assertEqual(self.est.paralelo,self.p)
    # Verifica roles registro.
    def test_roles_registro(self):
        with self.assertRaises(ValueError): self.api.registrar(self.admin,'A','B','a@demo.edu','Docente')
        with self.assertRaises(ValueError): self.api.registrar(self.coord,'A','B','a@demo.edu','Coordinador')
