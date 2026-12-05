"""Integración: recursos manuales, importación y selección combinada persistente."""
from servicios.instituciones import Instituciones
from servicios.gestion import Servicio
from persistencia.sqlite_store import SQLiteStore
from servicios.clubes import guardar_clubes, confirmar_inscripcion
from archivos.importacion_clubes import plantilla, preparar
from openpyxl import load_workbook
import pytest

def test_registro_combinado(tmp_path):
    path=tmp_path/'db'; d=Instituciones(SQLiteStore(path)); admin=d.base.usuarios[0]
    s=d.crear(admin,'Universidad Prueba','Universidad',[('Software',2)])
    c=d.vincular_coordinador(admin,s,d.base.usuarios[1].correo); api=Servicio(s); nivel='Software / Semestre 2'
    api.registrar(c,'Est','Uno','est@a.ec','Estudiante','0000000002',[nivel]); api.activar_estudiante('est@a.ec',s.centro['codigos_acceso']['Estudiante'],'123456'); u=s.usuarios[-1]
    m=api.catalogo(c,'Materia',['POO','POO','2','Teórico']); a=api.catalogo(c,'Aula',['101','30','A']); p=api.catalogo(c,'Paralelo',['A',nivel]); api.registrar_oferta(c,m,a,p,'Lunes','08:00','10:00')
    f=tmp_path/'clubes.xlsx'; plantilla(f); w=load_workbook(f)
    for r in [('Robótica','Lunes','09:00','11:00','Lab'),('Lectura','Lunes','10:00','11:00','Biblioteca'),('Ajedrez','Martes','10:00','11:00','Aula 2'),('Otro','Martes','10:30','11:30','Aula 3')]: w.active.append(r)
    w.save(f); w.close(); filas,errores=preparar(api,c,f); assert len(filas)==4 and not errores; guardar_clubes(api,c,filas)
    with pytest.raises(ValueError,match='Conflicto'): confirmar_inscripcion(api,u,p,[0])
    with pytest.raises(ValueError,match='Conflicto'): confirmar_inscripcion(api,u,p,[2,3])
    # Registro exclusivo de club, sin paralelo, y posterior inscripción institucional.
    confirmar_inscripcion(api,u,None,[2]); assert u.paralelo is None
    confirmar_inscripcion(api,u,p,[]); assert u.paralelo==p
    confirmar_inscripcion(api,u,None,[1]); assert u.paralelo==p
    confirmar_inscripcion(api,u,None,[1]); assert s.centro['clubes'][1]['inscritos'].count(str(u.id))==1
    d=Instituciones(SQLiteStore(path)); s,u=d.autenticar('est@a.ec','123456')
    assert u.paralelo.nombre=='A'; assert len(s.aulas)==1 and len(s.materias)==1; assert sum(str(u.id) in c['inscritos'] for c in s.centro['clubes'])==2
