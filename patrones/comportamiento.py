class IteradorPerfil:
    def __init__(self, perfil):
        self._datos = [f"Nombre: {perfil.usuario.nombre}", f"Rol: {perfil.usuario.rol}"]; self._indice = 0
    def __iter__(self): return self
    def __next__(self):
        if self._indice < len(self._datos):
            d = self._datos[self._indice]; self._indice += 1; return d
        raise StopIteration

class ManejadorSolicitud:
    def __init__(self): self._siguiente = None
    def set_siguiente(self, manejador): self._siguiente = manejador; return manejador
    def manejar(self, solicitud):
        if self._siguiente: return self._siguiente.manejar(solicitud)
        return False

class ManejadorDocente(ManejadorSolicitud):
    # Operación de manejar: recibe s.
    def manejar(self, s):
        if "Nota" in s.motivo: s.estado = "Resuelto por Docente"; return True
        return super().manejar(s)

class ManejadorCoordinador(ManejadorSolicitud):
    # Operación de manejar: recibe s.
    def manejar(self, s):
        if "Paralelo" in s.motivo: s.estado = "Resuelto por Coordinador"; return True
        return super().manejar(s)

class ManejadorDirector(ManejadorSolicitud):
    # Operación de manejar: recibe s.
    def manejar(self, s): s.estado = "Resuelto por Director"; return True

class ComandoSolicitud:
    def __init__(self, solicitud, cadena): self.solicitud = solicitud; self.cadena = cadena
    def ejecutar(self):
        print(f"\n[COMMAND] Procesando solicitud #{self.solicitud.id}")
        if self.cadena.manejar(self.solicitud): print(f"Estado: {self.solicitud.estado}")

class Observador:
    def actualizar(self, m): pass
class NotificadorConsola(Observador):
    # Operación de actualizar: recibe m.
    def actualizar(self, m): print(f"[NOTIFICACIÓN] {m}")
class SistemaNotificaciones:
    def __init__(self): self._observadores = []
    def agregar_observador(self, o): self._observadores.append(o)
    def notificar(self, m):
        for o in self._observadores: o.actualizar(m)

class MementoEstado:
    def __init__(self, e): self._estado = e
class GestorMemento:
    def __init__(self): self._historial = []
    def guardar(self, s):
        self._historial.append(MementoEstado(str({"usuarios": len(s.usuarios)})))
        print("[MEMENTO] Instantánea guardada.")
