import tempfile
import unittest
from pathlib import Path
from persistencia.sqlite_store import SQLiteStore
from servicios.instituciones import Instituciones
from servicios.academico import opciones_academicas, codigos_estudiantiles

class Autorregistro(unittest.TestCase):
    def test_registro_y_validaciones(self):
        # Comprueba persistencia, aislamiento y rechazo de datos duplicados.
        with tempfile.TemporaryDirectory() as d:
            store=SQLiteStore(Path(d)/'test.db'); directorio=Instituciones(store)
            admin=next(u for u in directorio.base.usuarios if u.rol=='Administrador')
            s=directorio.crear(admin,'Universidad Regional Técnica','Universidad',[('Software','2')]); i=s.persistencia.ambito
            otro=directorio.crear(admin,'Colegio Central','Colegio general',[('', 'Octavo grado')]); codigo=codigos_estudiantiles(s.centro,s.centro['codigos_acceso']['Estudiante'])['Software']
            with self.assertRaises(ValueError): directorio.validar_autorregistro(otro.persistencia.ambito,'ana@example.com',codigo)
            args=(i,'ana@example.com',codigo,'Ana','Prueba','1234567890',None,'clave123')
            directorio.autorregistrar(*args)
            with self.assertRaises(ValueError): directorio.autorregistrar(*args)
            nuevo=Instituciones(store); contexto,u=nuevo.autenticar('ana@example.com','clave123')
            self.assertEqual(contexto.persistencia.ambito,i); self.assertIsNone(u.paralelo)
            self.assertEqual(opciones_academicas(s.centro)[('Software','Semestre 2')],'Software / Semestre 2')
            self.assertEqual(opciones_academicas(otro.centro)[('Educación General Básica','Octavo grado')],'Octavo grado')
