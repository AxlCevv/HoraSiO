import unittest
from types import SimpleNamespace as NS
from servicios.perfil_usuario import datos_perfil
from servicios.gestion import Servicio

# Agrupa las operaciones de Perfil47.
class Perfil47(unittest.TestCase):
    # Verifica perfiles.
    def test_perfiles(self):
        s=NS(centro={'nombre':'Universidad'}, horario_actual=NS(periodo='2026'))
        for rol in ('Administrador','Coordinador','Docente','Estudiante'):
            u=NS(nombre='Ana',apellido='Vera',correo='a@b.ec',rol=rol,academicos=['Software / Semestre 2'],paralelo=NS(nombre='A'))
            d=dict(datos_perfil(s,u))
            self.assertEqual('Paralelo' in d,rol=='Estudiante')
            self.assertEqual('Perfil académico' in d,rol=='Docente')
            self.assertEqual('Carrera' in d,rol=='Estudiante')
            self.assertEqual('Institución' in d,rol!='Administrador')
            self.assertNotIn('Cédula',d)
    # Verifica codigos.
    def test_codigos(self):
        a=NS(rol='Administrador'); c=NS(rol='Coordinador',id=2)
        s=NS(usuarios=[a,c],centro={'nombre':'Universidad'},guardar_estado=lambda:None)
        a.id=1
        api=Servicio(s)
        primero=api.codigos_institucion(a,c)
        segundo=api.codigos_institucion(a,c)
        self.assertEqual(len(set(primero.values())|set(segundo.values())),4)
        for token in segundo.values(): self.assertRegex(token,r'^[0-9]{6}$')
