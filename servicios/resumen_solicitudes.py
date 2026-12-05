# IMPLEMENTACIÓN SOLID: SRP. Resume solicitudes sin modificar los registros.
def resumen_docente(solicitudes, docente):
    propias = [r for r in solicitudes if r.estudiante.rol == 'Docente' and r.estudiante.id == docente.id]
    pendientes = sum(r.estado in ('Pendiente', 'En revisión') for r in propias)
    if pendientes:
        return 'Pendientes', f'{pendientes} pendiente' + ('s' if pendientes != 1 else '')
    if propias:
        return 'Respondidas', f'{len(propias)} respondida' + ('s' if len(propias) != 1 else '')
    return 'Sin solicitudes', 'Sin solicitudes'