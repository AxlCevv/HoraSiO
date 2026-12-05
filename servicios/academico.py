# Reglas de negocio y coordinación de operaciones.
# ORGANIZACIÓN DEL CÓDIGO: módulo de servicios / academico.
"""Catálogo académico: claves compuestas legibles, compatibles con niveles históricos."""
TIPOS=['Universidad','Colegio general','Colegio técnico','Colegio especializado']
# Operación de etiqueta: recibe tipo.
def etiqueta(tipo): return 'Carrera / semestre' if tipo=='Universidad' else ('Especialidad / grado' if tipo in TIPOS[2:] else 'Grado / curso')
# Operación de niveles: recibe tipo, filas.
def niveles(tipo, filas):
    # Decisión: ejecuta este bloque si se cumple tipo not in TIPOS.
    if tipo not in TIPOS: raise ValueError('Tipo de institución inválido')
    salida=[]
    # Recorre filas y procesa cada elemento.
    for area,nivel in filas:
        area=str(area or '').strip(); nivel=str(nivel or '').strip()
        # Decisión: ejecuta este bloque si se cumple not nivel or (tipo != 'Colegio general' and (not area)).
        if not nivel or (tipo!='Colegio general' and not area): raise ValueError('Complete el área académica y nivel')
        # Decisión: ejecuta este bloque si se cumple tipo == 'Universidad'.
        if tipo=='Universidad':
            # Decisión: ejecuta este bloque si se cumple not nivel.isdigit() or not 1 <= int(nivel) <= 20.
            if not nivel.isdigit() or not 1<=int(nivel)<=20: raise ValueError('Cantidad de semestres: 1 a 20')
            salida.extend(f'{area} / Semestre {i}' for i in range(1,int(nivel)+1))
        else: salida.append(nivel if tipo=='Colegio general' else f'{area} / {nivel}')
    # Decisión: ejecuta este bloque si se cumple not salida or len({x.casefold() for x in salida}) != len(salida).
    if not salida or len({x.casefold() for x in salida})!=len(salida): raise ValueError('Catálogo vacío o duplicado')
    return salida

# Operación de perfil: recibe s, rol, datos.
def perfil(s,rol,datos):
    opciones=getattr(s,'centro',{}).get('academicos',[])
    # Decisión: ejecuta este bloque si se cumple not opciones.
    if not opciones: return []
    datos=list(dict.fromkeys(datos or []))
    # Decisión: ejecuta este bloque si se cumple not datos or any((x not in opciones for x in datos)) or (rol == 'Estudiante' and len(datos) ....
    if not datos or any(x not in opciones for x in datos) or (rol=='Estudiante' and len(datos)!=1): raise ValueError('Seleccione un perfil académico válido')
    return datos

# SRP: presenta el catálogo histórico como campos independientes sin cambiar sus claves.
def campos_academicos(centro):
    tipo=centro.get('tipo')
    return ('Carrera','Semestre') if tipo=='Universidad' else ('Nivel educativo','Grado / Curso') if tipo=='Colegio general' else ('Especialidad','Grado / Nivel')

def separar_nivel(clave, tipo):
    partes=str(clave).rsplit(' / ',1)
    if len(partes)==2: return tuple(partes)
    if tipo=='Colegio general':
        return ('Bachillerato' if 'bachiller' in str(clave).casefold() else 'Educación General Básica',str(clave))
    return ('Sin área',str(clave))

def opciones_academicas(centro):
    return {separar_nivel(k,centro.get('tipo')):k for k in centro.get('academicos',[])}


# SRP: códigos por área; el colegio general conserva un código institucional.
def codigos_estudiantiles(centro, base):
    from servicios.credenciales import codigo_institucional
    if centro.get('tipo') == 'Colegio general':
        return {'': base}
    areas = sorted({a for a, _ in opciones_academicas(centro)})
    resultado = {}
    for area in areas:
        sigla = codigo_institucional(area, '2000')[:-4]
        codigo = f'{base}-{sigla}'
        n = 2
        while codigo in resultado.values():
            codigo = f'{base}-{sigla}-{n}'; n += 1
        resultado[area] = codigo
    return resultado


def clave_academica(valor):
    """Normaliza variantes históricas de escritura sin mezclar instituciones."""
    import unicodedata
    texto=unicodedata.normalize('NFKD',str(valor or ''))
    return ' '.join(''.join(c for c in texto if not unicodedata.combining(c)).casefold().split())