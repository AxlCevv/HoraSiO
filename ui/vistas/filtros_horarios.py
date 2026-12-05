"""Filtros y proyección de horarios, independientes de los widgets (SRP)."""
def separar_nivel(nivel):
    partes=str(nivel).split(' / ',1)
    return tuple(partes) if len(partes)==2 else ('',partes[0])


def filtrar_filas(institucional, clubes, tipo, filtros):
    def coincide(valores):
        return all(filtros.get(k,'Todos') in ('Todos',v) for k,v in valores.items())
    filas=[]
    if tipo!='Clubes':
        for r,correo in institucional:
            carrera,nivel=separar_nivel(r[6])
            if coincide(dict(carrera=carrera,nivel=nivel,paralelo=r[7],docente=correo)):
                filas.append(r)
    if tipo!='Institucional':
        filas.extend(r for r in clubes if coincide(dict(club=r[3],dia=r[0],lugar=r[5])))
    return filas


def tabla_filas(filas,tipo):
    if tipo=='Clubes':
        return ['Club','Día','Inicio','Fin','Lugar','Inscritos'],[(r[3],r[0],r[1],r[2],r[5],r[8]) for r in filas]
    if tipo=='Institucional':
        return ['Día','Inicio','Fin','Materia','Docente','Aula','Nivel','Paralelo','Estudiantes'],filas
    return ['Tipo','Nombre','Día','Inicio','Fin','Lugar / Aula','Nivel','Paralelo','Docente','Inscritos'],[('Club' if r[6]=='Club' else 'Institucional',r[3],*r[:3],r[5],*(['','',''] if r[6]=='Club' else [r[6],r[7],r[4]]),r[8]) for r in filas]
