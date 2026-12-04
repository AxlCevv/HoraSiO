# Componentes reutilizables de diseño orientado a objetos.
# IMPLEMENTACIÓN: PATRÓN ESTRUCTURAL: Adapter (adaptación de datos)
# Convierte objetos a diccionarios utilizados por persistencia JSON y SQLite.
# Define AdaptadorJSON y agrupa sus atributos y operaciones.
class AdaptadorJSON:
    # Operación de adaptar usuario: recibe u.
    @staticmethod
    def adaptar_usuario(u):
        return {"id": u.id, "nombre": u.nombre, "apellido": u.apellido, "correo": u.correo, "contrasena": u._contrasena, "rol": u.rol, "paralelo_id": u.paralelo.id if hasattr(u, 'paralelo') and u.paralelo else None}
    # Operación de adaptar asignacion: recibe a.
    @staticmethod
    def adaptar_asignacion(a):
        return {"id": a.id, "materia_id": a.materia.id, "aula_id": a.aula.id, "paralelo_id": a.paralelo.id, "docente_id": a.docente.id if a.docente else None, "dia": a.franja.dia, "hora_inicio": a.franja.horaInicio, "hora_fin": a.franja.horaFin, "inscritos": a.inscritos}
