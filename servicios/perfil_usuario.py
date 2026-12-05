"""SOLID (SRP): prepara exclusivamente los datos visibles del perfil."""

# Gestiona la operación de datos perfil.
def datos_perfil(s, u):
    datos = [('Nombre', f'{u.nombre} {u.apellido}'), ('Correo', u.correo)]
    if getattr(u, 'cedula', None):
        datos.append(('Cédula', u.cedula))
    estado = 'Inactivo' if getattr(u, 'bloqueado', False) else ('Activo' if getattr(u, 'activo', True) else 'Pendiente')
    datos.extend([('Rol', u.rol), ('Estado', estado)])
    if u.rol == 'Administrador':
        return datos + [('Ámbito de gestión', 'Administración general')]
    centro = getattr(s, 'centro', {})
    if centro.get('nombre'):
        datos.append(('Institución', centro['nombre']))
    # Los docentes también pueden tener perfiles académicos registrados.
    academicos = getattr(u, 'academicos', None) or []
    if u.rol == 'Docente' and academicos:
        datos.append(('Perfil académico', '\n'.join(academicos)))
    if u.rol == 'Estudiante':
        paralelo = getattr(u, 'paralelo', None)
        from servicios.academico import campos_academicos, separar_nivel
        tipo=centro.get('tipo')
        area=getattr(u,'area_academica',None)
        if not area and getattr(paralelo,'nivel',None):
            area=separar_nivel(paralelo.nivel,tipo)[0]
        if not area or area=='Sin área':
            areas={separar_nivel(n,tipo)[0] if ' / ' in n else n for n in academicos}
            area=next(iter(areas)) if len(areas)==1 else 'Sin registrar'
        datos.append((campos_academicos(centro)[0] if tipo else 'Carrera',area))
        if paralelo:
            datos.append(('Paralelo', paralelo.nombre))
            if getattr(paralelo,'nivel',None):
                from servicios.academico import campos_academicos, separar_nivel
                datos.append((campos_academicos(centro)[1], separar_nivel(paralelo.nivel,centro.get('tipo'))[1]))
        periodo = getattr(getattr(s, 'horario_actual', None), 'periodo', None)
        if periodo:
            datos.append(('Periodo académico', periodo))
    return datos