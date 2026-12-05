# Intercambio de información mediante archivos.
# ORGANIZACIÓN DEL CÓDIGO: módulo de archivos / importacion_recursos.
"""Importación atómica de catálogos, sin alterar recursos existentes."""
from openpyxl import Workbook, load_workbook
from modelos.entidades import Materia, Aula, Paralelo
from archivos.importacion_usuarios import normal
from servicios.gestion import nuevo_id

ESQUEMA={'Materia':('materias',['Nombre','Código','Horas semanales','Tipo']), 'Aula':('aulas',['Número','Capacidad','Ubicación']), 'Paralelo':('paralelos',['Nombre','Nivel'])}

# Operación de plantilla: recibe path, tipo.
def plantilla(path,tipo):
    w=Workbook(); w.active.title=tipo; w.active.append(ESQUEMA[tipo][1]); w.save(path); w.close()

# Operación de preparar: recibe api, u, path, tipo.
def preparar(api,u,path,tipo):
    api.permiso(u,'Coordinador')
    attr,headers=ESQUEMA[tipo]; existentes=list(getattr(api.s,attr)); nuevos=[]; omitidos=[]; errores=[]
    w=load_workbook(path,read_only=True,data_only=True)
    # Intenta la operación y aplica el manejo de excepciones definido abajo.
    try: rows=list(w.active.values)
    finally: w.close()
    # Decisión: ejecuta este bloque si se cumple not rows or [normal(x) for x in rows[0]] != [normal(x) for x in headers].
    if not rows or [normal(x) for x in rows[0]]!=[normal(x) for x in headers]: raise ValueError('Encabezados requeridos: '+', '.join(headers))
    # Operación de datos: recibe x.
    def datos(x):
        # Decisión: ejecuta este bloque si se cumple tipo == 'Materia'.
        if tipo=='Materia': return (x.nombre,x.codigo,x.horas_semanales,x.tipo)
        # Decisión: ejecuta este bloque si se cumple tipo == 'Aula'.
        if tipo=='Aula': return (x.numero,x.capacidad,x.ubicacion)
        return (x.nombre,x.nivel)
    # Operación de clave: recibe v.
    def clave(v): return tuple(normal(x) for x in (v[1:2] if tipo=='Materia' else v[:1] if tipo=='Aula' else v))
    # Recorre enumerate(rows[1:], 2) y procesa cada elemento.
    for i,row in enumerate(rows[1:],2):
        # Decisión: ejecuta este bloque si se cumple not any((x is not None and str(x).strip() for x in row)).
        if not any(x is not None and str(x).strip() for x in row): continue
        # Intenta la operación y aplica el manejo de excepciones definido abajo.
        try:
            v=[str(x).strip() if x is not None else '' for x in row]
            # Decisión: ejecuta este bloque si se cumple len(v) != len(headers) or not all(v).
            if len(v)!=len(headers) or not all(v): raise ValueError('Complete todos los campos')
            # Decisión: ejecuta este bloque si se cumple tipo != 'Paralelo'.
            if tipo!='Paralelo':
                j=2 if tipo=='Materia' else 1; v[j]=int(v[j]);
                # Decisión: ejecuta este bloque si se cumple v[j] <= 0.
                if v[j]<=0: raise ValueError('Cantidad debe ser positiva')
            elif v[1] not in getattr(api.s,'centro',{}).get('academicos',[]): raise ValueError('Nivel no configurado: '+v[1])
            match=next((x for x in existentes+nuevos if clave(datos(x))==clave(v)),None)
            # Decisión: ejecuta este bloque si se cumple match.
            if match:
                # Decisión: ejecuta este bloque si se cumple tuple(map(normal, datos(match))) != tuple(map(normal, v)).
                if tuple(map(normal,datos(match)))!=tuple(map(normal,v)): raise ValueError('Recurso existente con datos diferentes; no se sobrescribe')
                omitidos.append(i); continue
            cls={'Materia':Materia,'Aula':Aula,'Paralelo':Paralelo}[tipo]; nuevos.append(cls(nuevo_id(existentes+nuevos),*v))
        except (ValueError,TypeError) as e: errores.append(f'Fila {i}: {e}')
    # Decisión: ejecuta este bloque si se cumple errores.
    if errores: raise ValueError('Importación cancelada:\n'+'\n'.join(errores))
    return nuevos,omitidos

# Operación de importar: recibe api, u, path, tipo.
def importar(api,u,path,tipo):
    nuevos,omitidos=preparar(api,u,path,tipo); xs=getattr(api.s,ESQUEMA[tipo][0]); n=len(xs); a=len(api.s.auditoria)
    # Decisión: ejecuta este bloque si se cumple nuevos.
    if nuevos:
        xs.extend(nuevos)
        # Intenta la operación y aplica el manejo de excepciones definido abajo.
        try: api.guardar(u,'Importación '+tipo)
        except Exception:
            del xs[n:]; del api.s.auditoria[a:]; raise
    return len(nuevos),len(omitidos)