from persistencia.sqlite_store import SQLiteStore
from servicios.instituciones import Instituciones
from servicios.gestion import Servicio
from servicios.academico import codigos_estudiantiles
from servicios.clubes import guardar_clubes, confirmar_inscripcion

def test_recuperacion_registro(tmp_path):
    path=tmp_path/'test.db'; d=Instituciones(SQLiteStore(path)); admin=d.base.usuarios[0]
    s=d.crear(admin,'Universidad Prueba','Universidad',[('Software',2)])
    d.vincular_coordinador(admin,s,d.base.usuarios[1].correo)
    codigo=codigos_estudiantiles(s.centro,s.centro['codigos_acceso']['Estudiante'])['Software']
    d.autorregistrar(s.persistencia.ambito,'ana@example.com',codigo,'Ana','Prueba','1234567890',None,'clave123')
    s,u=d.autenticar('ana@example.com','clave123'); api=Servicio(s); c=next(x for x in s.usuarios if x.rol=='Coordinador')
    m=api.catalogo(c,'Materia',['POO','POO','2','Teórico']); a=api.catalogo(c,'Aula',['101','30','A'])
    p=api.catalogo(c,'Paralelo',['B','Software / Semestre 2']); api.registrar_oferta(c,m,a,p,'Lunes','08:00','10:00')
    guardar_clubes(api,c,[('Lectura','Martes','10:00','11:00','Biblioteca')]); confirmar_inscripcion(api,u,p,[0])
    for _ in range(2):
        s,u=Instituciones(SQLiteStore(path)).autenticar('ana@example.com','clave123'); api=Servicio(s)
        assert u.paralelo.nombre=='B' and u.paralelo.nivel=='Software / Semestre 2'
        assert u.paralelo in api.filtrar_paralelos_estudiante(u,u.paralelo.nivel,'B')
        assert [x.materia.nombre for x in api.sesiones_estudiante(u)]==['POO']
        assert s.centro['clubes'][0]['inscritos'].count(str(u.id))==1

def test_resumen_completo(tmp_path):
    from servicios.resumen_estudiante import resumen_estudiante
    from servicios.perfil_usuario import datos_perfil
    from archivos.exportaciones import pdf
    path=tmp_path/'resumen.db'; d=Instituciones(SQLiteStore(path)); admin=d.base.usuarios[0]
    s=d.crear(admin,'Universidad Prueba','Universidad',[('Software',2)])
    d.vincular_coordinador(admin,s,d.base.usuarios[1].correo)
    codigo=codigos_estudiantiles(s.centro,s.centro['codigos_acceso']['Estudiante'])['Software']
    d.autorregistrar(s.persistencia.ambito,'ana@example.com',codigo,'Ana','Prueba','1234567890',None,'clave123')
    s,u=d.autenticar('ana@example.com','clave123'); api=Servicio(s); c=next(x for x in s.usuarios if x.rol=='Coordinador')
    m=api.catalogo(c,'Materia',['POO','POO','2','Teórico']); a=api.catalogo(c,'Aula',['101','30','A'])
    p=api.catalogo(c,'Paralelo',['B','Software / Semestre 2']); api.registrar_oferta(c,m,a,p,'Lunes','08:00','10:00')
    guardar_clubes(api,c,[('Lectura','Martes','10:00','11:00','Biblioteca')]); confirmar_inscripcion(api,u,p,[0])
    s.centro.setdefault('horarios_personales',{})[str(u.id)]=[['Miércoles','19:00','20:00','Estudiar','Personal','Casa','Personal','—',0]]
    api.guardar(u,'Prueba personal')
    s,u=Instituciones(SQLiteStore(path)).autenticar('ana@example.com','clave123'); api=Servicio(s)
    stats, filas, _, _, _, completo=resumen_estudiante(api,u)
    assert dict(stats)=={'Asignaturas':1,'Clubes':1,'Actividades personales':1,'Horas semanales':'4'}
    assert [r[4] for r in filas]==['Institucional','Club','Personal']
    assert dict(datos_perfil(s,u))['Carrera']=='Software'
    destino=tmp_path/'completo.pdf'; pdf(str(destino),u,[],completo,s.centro,s.horario_actual.periodo,'Horario completo')
    assert destino.read_bytes().startswith(b'%PDF')
