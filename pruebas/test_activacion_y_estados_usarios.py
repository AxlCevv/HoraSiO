import unittest,tempfile
from pathlib import Path
from persistencia.sqlite_store import SQLiteStore
from servicios.instituciones import Instituciones
from servicios.gestion import Servicio

# Agrupa las operaciones de Acceso49.
class Acceso49(unittest.TestCase):
    # Gestiona la operación de setUp.
    def setUp(self):
        t=tempfile.TemporaryDirectory(); self.addCleanup(t.cleanup)
        self.path=Path(t.name)/'db'; self.d=Instituciones(SQLiteStore(self.path)); self.admin=self.d.base.usuarios[0]
        self.s=self.d.crear(self.admin,'Universidad A','Universidad',[('Software',2)])
        self.c=self.d.vincular_coordinador(self.admin,self.s,self.d.base.usuarios[1].correo); self.api=Servicio(self.s)
        self.codigo=self.s.centro['codigos_acceso']['Estudiante']
        self.api.registrar(self.c,'Ana','Prueba','ana@a.ec','Estudiante','0000000001',['Software / Semestre 2']); self.u=self.s.usuarios[-1]
    # Verifica activacion.
    def test_activacion(self):
        with self.assertRaises(ValueError): self.d.acceso_estudiante('ana@a.ec','incorrecto')
        s,u,c=self.d.acceso_estudiante('ana@a.ec',self.codigo); Servicio(s).activar_estudiante(u.correo,c,'Personal123')
        d=Instituciones(SQLiteStore(self.path)); self.assertEqual(d.autenticar('ana@a.ec','Personal123')[1].rol,'Estudiante')
        with self.assertRaises(ValueError): d.acceso_estudiante('ana@a.ec',self.codigo)
        self.assertEqual(d.contextos()[0].centro['codigos_acceso'],{'Estudiante':self.codigo})
    # Verifica estados.
    def test_estados(self):
        self.api.estados_lote(self.c,[self.u],'Bloqueado')
        with self.assertRaises(ValueError): self.d.acceso_estudiante(self.u.correo,self.codigo)
        self.api.estados_lote(self.c,[self.u],'Activo'); self.assertFalse(self.u.activo)
        self.assertEqual(self.api.estado_usuario(self.u),'Activo')
        self.assertEqual(self.d.acceso_estudiante(self.u.correo,self.codigo)[1].correo,self.u.correo)
    # Verifica docente.
    def test_docente(self):
        self.api.registrar(self.c,'Doc','Prueba','doc@a.ec','Docente','0000000002',['Software / Semestre 2'],temporal='Temporal123')
        s,u=self.d.autenticar('doc@a.ec','Temporal123'); self.assertTrue(u.cambio_obligatorio)
        Servicio(s).cambiar_temporal(u,'Temporal123','Personal123')
        self.assertFalse(self.d.autenticar('doc@a.ec','Personal123')[1].cambio_obligatorio)
        with self.assertRaises(ValueError): self.d.acceso_estudiante('doc@a.ec',self.codigo)
