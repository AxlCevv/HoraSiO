import tempfile
from pathlib import Path
from modelos.gestion import SistemaGestion
from persistencia.sqlite_store import SQLiteStore
from servicios.gestion import Servicio
import pytest


def test_observer_horarios():
    with tempfile.TemporaryDirectory() as tmp:
        path = Path(tmp)/'test.db'
        s = SistemaGestion(SQLiteStore(path)); api = Servicio(s)
        admin, coord, docente, estudiante = s.usuarios
        m,a,p = s.materias[0],s.aulas[0],s.paralelos[0]
        api.clase(coord,m,a,p,docente,'Lunes','08:00','09:00')
        assert all(len(api.avisos_usuario(u)) == 1 for u in (coord,docente,estudiante))
        assert api.avisos_usuario(admin) == []
        x = s.horario_actual.preasignaciones[0]
        api.editar_clase(coord,x,m,a,p,docente,'Martes','08:00','09:00')
        with pytest.raises(ValueError):
            api.clase(estudiante,m,a,p,docente,'Lunes','08:00','09:00')
        assert len(api.avisos_usuario(estudiante)) == 2
        api.eliminar_clase(coord,s.horario_actual.preasignaciones[0])
        nuevo = SistemaGestion(SQLiteStore(path)); nuevo_api = Servicio(nuevo)
        assert len(nuevo_api.avisos_usuario(nuevo.usuarios[3])) == 3
        assert nuevo_api.avisos_usuario(nuevo.usuarios[0]) == []
