"""Reglas compartidas de clubes e inscripción combinada (SRP)."""
from servicios.colores_horario import validar_actividad
from modelos.horarios import minutos

def preparar_club(api,u,campos,existentes=None):
    api.permiso(u,'Coordinador')
    nombre,dia,inicio,fin,lugar=[str(x or '').strip() for x in campos]
    if not lugar: raise ValueError('Indique el lugar del club')
    def hora(v):
        m=minutos(v); return f'{m//60:02}:{m%60:02}'
    inicio,fin=hora(inicio),hora(fin)
    clubes=api.s.centro.get('clubes',[]) if existentes is None else existentes
    ocupados=[c['fila'] for c in clubes if c['fila'][3].casefold()==nombre.casefold() or c['fila'][5].casefold()==lugar.casefold()]
    validar_actividad(nombre,dia,inicio,fin,ocupados)
    return {'fila':[dia,inicio,fin,nombre,'Club',lugar,'Club','—',0],'inscritos':[]}

def guardar_clubes(api,u,campos):
    # Valida el lote completo antes de modificar el catálogo institucional.
    clubes=api.s.centro.setdefault('clubes',[]); nuevos=[]
    for fila in campos: nuevos.append(preparar_club(api,u,fila,clubes+nuevos))
    clubes.extend(nuevos)
    try: api.guardar(u,'Registro de clubes')
    except Exception:
        if nuevos: del clubes[-len(nuevos):]
        raise
    return len(nuevos)

def validar_inscripcion(api,u,p,indices):
    api.permiso(u,'Estudiante')
    p = p if p is not None else u.paralelo
    if p is not None:
        if p not in api.paralelos_estudiante(u,u): raise ValueError('Paralelo no disponible')
        api.validar_paralelo(u,p)
    clubes=api.s.centro.get('clubes',[])
    if len(set(indices))!=len(indices) or any(i<0 or i>=len(clubes) for i in indices): raise ValueError('Selección de clubes inválida')
    # Conserva inscripciones anteriores y comprueba cupos de nuevas sesiones.
    indices=list(dict.fromkeys([i for i,c in enumerate(clubes) if str(u.id) in c['inscritos']]+list(indices)))
    for i in indices:
        c=clubes[i]; nombre=c['fila'][3]
        limite=next((int(x.get('capacidad') or 0) for x in api.s.centro.get('catalogo_clubes',[]) if x['nombre'].casefold()==nombre.casefold()),0)
        if limite and str(u.id) not in c['inscritos'] and len(set(c['inscritos']))>=limite: raise ValueError(f'Club {nombre} sin cupos disponibles')
    filas=[(x.franja.dia,x.franja.horaInicio,x.franja.horaFin,x.materia.nombre,x.docente.nombre if x.docente else 'Sin asignar',x.aula.numero,x.paralelo.nivel,x.paralelo.nombre,0) for x in api.s.horario_actual.preasignaciones if x.paralelo==p]
    personales=api.s.centro.get('horarios_personales',{}).get(str(u.id),[])
    for r in filas: validar_actividad(r[3],r[0],r[1],r[2],personales)
    ocupados=filas+list(personales)
    for i in indices:
        r=clubes[i]['fila']; validar_actividad(r[3],r[0],r[1],r[2],ocupados); ocupados.append(r)
    return filas+[clubes[i]['fila'] for i in indices]

def confirmar_inscripcion(api,u,p,indices):
    # Guarda paralelo y clubes juntos, sin cambios parciales por conflictos.
    validar_inscripcion(api,u,p,indices)
    clubes=api.s.centro.get('clubes',[]); uid=str(u.id); anterior=u.paralelo; copias=[list(c['inscritos']) for c in clubes]
    if p is not None: u._paralelo=p
    for i,c in enumerate(clubes):
        if i in indices and uid not in c['inscritos']: c['inscritos'].append(uid)
    try: api.guardar(u,'Registro de horario institucional y clubes')
    except Exception:
        u._paralelo=anterior
        for c,old in zip(clubes,copias): c['inscritos']=old
        raise

# Catálogo independiente; conserva los clubes históricos sin perder inscripciones.
def catalogo_clubes(centro):
    catalogo=centro.setdefault('catalogo_clubes',[])
    for c in centro.get('clubes',[]):
        nombre=c['fila'][3]
        if not any(x['nombre'].casefold()==nombre.casefold() for x in catalogo):
            catalogo.append(dict(nombre=nombre,codigo='',tipo='',descripcion='',capacidad=0))
    return catalogo

def registrar_parametros(api,u,filas):
    api.permiso(u,'Coordinador'); catalogo=catalogo_clubes(api.s.centro); nuevos=[]
    for fila in filas:
        nombre,codigo,tipo,descripcion,capacidad=[str(v if v is not None else '').strip() for v in fila]
        if not nombre or not codigo or not tipo or not capacidad.isdigit() or int(capacidad)<=0: raise ValueError('Indique nombre, código, tipo y capacidad positiva')
        if any(x['nombre'].casefold()==nombre.casefold() or x['codigo'].casefold()==codigo.casefold() for x in catalogo+nuevos): raise ValueError('Club o código duplicado')
        nuevos.append(dict(nombre=nombre,codigo=codigo,tipo=tipo,descripcion=descripcion,capacidad=int(capacidad)))
    catalogo.extend(nuevos)
    try: api.guardar(u,'Parámetros de clubes registrados')
    except Exception:
        if nuevos: del catalogo[-len(nuevos):]
        raise

def editar_sesion(api,u,indice,campos):
    api.permiso(u,'Coordinador'); clubes=api.s.centro['clubes']; anterior=clubes[indice]
    nuevo=preparar_club(api,u,campos,[c for i,c in enumerate(clubes) if i!=indice])
    if anterior['inscritos']: raise ValueError('No se puede editar una sesión con estudiantes inscritos; gestione primero sus inscripciones')
    clubes[indice]=nuevo
    try: api.guardar(u,'Sesión de club editada')
    except Exception: clubes[indice]=anterior; raise

def eliminar_sesion(api,u,indice):
    api.permiso(u,'Coordinador'); clubes=api.s.centro['clubes']
    if clubes[indice]['inscritos']: raise ValueError('La sesión tiene estudiantes inscritos')
    anterior=clubes.pop(indice)
    try: api.guardar(u,'Sesión de club eliminada')
    except Exception: clubes.insert(indice,anterior); raise