"""Comprueba separación de catálogo, sesiones y conservación de datos."""
import pytest
from servicios.instituciones import Instituciones
from persistencia.sqlite_store import SQLiteStore
from servicios.gestion import Servicio
from servicios.clubes import registrar_parametros,catalogo_clubes,guardar_clubes,editar_sesion,eliminar_sesion

def test_catalogo_y_sesiones(tmp_path):
    d=Instituciones(SQLiteStore(tmp_path/'db')); a=d.base.usuarios[0]
    s=d.crear(a,'Universidad Prueba','Universidad',[('Software',2)])
    c=d.vincular_coordinador(a,s,d.base.usuarios[1].correo); api=Servicio(s)
    registrar_parametros(api,c,[('Robótica','CL01','Tecnológico','',30)])
    assert not s.centro.get('clubes')
    with pytest.raises(ValueError): registrar_parametros(api,c,[('Otro','CL01','Tipo','',20)])
    guardar_clubes(api,c,[('Robótica','Lunes','10:00','11:00','Lab')])
    editar_sesion(api,c,0,('Robótica','Martes','10:00','11:00','Lab'))
    assert s.centro['clubes'][0]['fila'][0]=='Martes'
    eliminar_sesion(api,c,0)
    assert not s.centro['clubes'] and len(catalogo_clubes(s.centro))==1
