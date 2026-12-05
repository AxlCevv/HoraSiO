"""SRP: consulta del horario y resumen del estudiante, sin modificar registros."""
from servicios.colores_horario import filas_clubes, DIAS
from modelos.horarios import minutos


def resumen_estudiante(api, u):
    api.permiso(u, 'Estudiante')
    sesiones = api.sesiones_estudiante(u)
    academico = [(x.franja.dia,x.franja.horaInicio,x.franja.horaFin,x.materia.nombre,x.docente.nombre if x.docente else 'Sin asignar',x.aula.numero,x.paralelo.nivel,x.paralelo.nombre,0) for x in sesiones]
    clubes = list(filas_clubes(api.s.centro,u))
    personal = list(api.s.centro.get('horarios_personales',{}).get(str(u.id),[]))
    completo = sorted(academico+clubes+personal,key=lambda r:(DIAS.index(r[0]),minutos(r[1])))
    stats = [('Asignaturas',len({x.materia.id for x in sesiones})),('Clubes',len({r[3].casefold() for r in clubes})),('Actividades personales',len(personal)),('Horas semanales',f'{sum(minutos(r[2])-minutos(r[1]) for r in completo)/60:g}')]
    filas = [(r[0],r[1],r[2],r[3],r[6] if r[6] in ('Club','Personal') else 'Institucional',r[5],r[4] if r[6] not in ('Club','Personal') else '—') for r in completo]
    return stats, filas, academico, clubes, personal, completo