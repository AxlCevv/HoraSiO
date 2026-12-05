"""Verifica la restricción vigente de importación integral por roles."""
from tempfile import TemporaryDirectory
from pathlib import Path
from modelos.gestion import SistemaGestion
from persistencia.sqlite_store import SQLiteStore
from servicios.gestion import Servicio
from archivos.importacion_integral import ejecutar
from openpyxl import Workbook
import pytest

def test_integral_restringida():
    with TemporaryDirectory() as t:
        s=SistemaGestion(SQLiteStore(Path(t)/'db')); api=Servicio(s)
        path=Path(t)/'datos.xlsx'; w=Workbook(); w.save(path); w.close()
        before=len(s.usuarios)
        with pytest.raises(ValueError,match='Importación integral no disponible'):
            ejecutar(api,s.usuarios[0],path,True)
        assert len(s.usuarios)==before
