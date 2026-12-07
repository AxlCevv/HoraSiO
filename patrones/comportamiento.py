# Componentes reutilizables de diseño orientado a objetos.
# --- ITERATOR ---
# IMPLEMENTACIÓN: PATRÓN DE COMPORTAMIENTO: Iterator
# Implementa __iter__ y __next__; uso principal no demostrado.
# Define IteradorPerfil y agrupa sus atributos y operaciones.
class IteradorPerfil:
    # IMPLEMENTACIÓN: POO: Constructor
    # Inicializa el estado de la instancia.
    # Inicializa los atributos y dependencias de esta instancia.
    def __init__(self, perfil):
        self._datos = [f"Nombre: {perfil.usuario.nombre}", f"Rol: {perfil.usuario.rol}"]; self._indice = 0
    # Operación de iter: utiliza el estado o los datos del contexto actual.
    def __iter__(self): return self
    # Operación de next: utiliza el estado o los datos del contexto actual.
    def __next__(self):
        # Decisión: ejecuta este bloque si se cumple self._indice < len(self._datos).
        if self._indice < len(self._datos):
            d = self._datos[self._indice]; self._indice += 1; return d
        raise StopIteration

# --- CHAIN OF RESPONSIBILITY ---
# IMPLEMENTACIÓN: PATRÓN DE COMPORTAMIENTO: Chain of Responsibility
# Delega al siguiente manejador; uso principal no demostrado.
# Define ManejadorSolicitud y agrupa sus atributos y operaciones.
class ManejadorSolicitud:
    # IMPLEMENTACIÓN: POO: Constructor
    # Inicializa el estado de la instancia.
    # Inicializa los atributos y dependencias de esta instancia.
    def __init__(self): self._siguiente = None
    # Operación de set siguiente: recibe manejador.
    def set_siguiente(self, manejador): self._siguiente = manejador; return manejador
    # Operación de manejar: recibe solicitud.
    def manejar(self, solicitud):
        # Decisión: ejecuta este bloque si se cumple self._siguiente.
        if self._siguiente: return self._siguiente.manejar(solicitud)
        return False

# IMPLEMENTACIÓN: POO: Herencia
# Especializa una clase base.
# Define ManejadorDocente y agrupa sus atributos y operaciones.
class ManejadorDocente(ManejadorSolicitud):
    # Operación de manejar: recibe s.
    def manejar(self, s):
        # Decisión: ejecuta este bloque si se cumple 'Nota' in s.motivo.
        if "Nota" in s.motivo: s.estado = "Resuelto por Docente"; return True
        return super().manejar(s)

# IMPLEMENTACIÓN: POO: Herencia
# Especializa una clase base.
# Define ManejadorCoordinador y agrupa sus atributos y operaciones.
class ManejadorCoordinador(ManejadorSolicitud):
    # Operación de manejar: recibe s.
    def manejar(self, s):
        # Decisión: ejecuta este bloque si se cumple 'Paralelo' in s.motivo.
        if "Paralelo" in s.motivo: s.estado = "Resuelto por Coordinador"; return True
        return super().manejar(s)

# IMPLEMENTACIÓN: POO: Herencia
# Especializa una clase base.
# Define ManejadorDirector y agrupa sus atributos y operaciones.
class ManejadorDirector(ManejadorSolicitud):
    # Operación de manejar: recibe s.
    def manejar(self, s): s.estado = "Resuelto por Director"; return True

# --- COMMAND ---
# IMPLEMENTACIÓN: PATRÓN DE COMPORTAMIENTO: Command
# Encapsula la ejecución de una solicitud; uso principal no demostrado.
# Define ComandoSolicitud y agrupa sus atributos y operaciones.
class ComandoSolicitud:
    # IMPLEMENTACIÓN: POO: Constructor
    # Inicializa el estado de la instancia.
    # Inicializa los atributos y dependencias de esta instancia.
    def __init__(self, solicitud, cadena): self.solicitud = solicitud; self.cadena = cadena
    # Operación de ejecutar: utiliza el estado o los datos del contexto actual.
    def ejecutar(self):
        print(f"\n[COMMAND] Procesando solicitud #{self.solicitud.id}")
        # Decisión: ejecuta este bloque si se cumple self.cadena.manejar(self.solicitud).
        if self.cadena.manejar(self.solicitud): print(f"Estado: {self.solicitud.estado}")

# --- OBSERVER ---
# IMPLEMENTACIÓN: PATRÓN DE COMPORTAMIENTO: Observer
# Define la operación común de los observadores.
# Define Observador y agrupa sus atributos y operaciones.
class Observador:
    # Operación de actualizar: recibe m.
    def actualizar(self, m): pass
# IMPLEMENTACIÓN: POO: Herencia
# Especializa una clase base.
# Define NotificadorConsola y agrupa sus atributos y operaciones.
class NotificadorConsola(Observador):
    # Operación de actualizar: recibe m.
    def actualizar(self, m): print(f"[NOTIFICACIÓN] {m}")
# IMPLEMENTACIÓN: PATRÓN DE COMPORTAMIENTO: Observer
# Gestiona observadores; recibe eventos de horarios desde Servicio.
# Define SistemaNotificaciones y agrupa sus atributos y operaciones.
class SistemaNotificaciones:
    # IMPLEMENTACIÓN: POO: Constructor
    # Inicializa el estado de la instancia.
    # Inicializa los atributos y dependencias de esta instancia.
    def __init__(self): self._observadores = []
    # Operación de agregar observador: recibe o.
    def agregar_observador(self, o): self._observadores.append(o)
    # Operación de notificar: recibe m.
    def notificar(self, m):
        # Recorre self._observadores y procesa cada elemento.
        for o in self._observadores: o.actualizar(m)

# Observador concreto: convierte un evento en avisos para la bandeja persistente.
class NotificadorBandeja(Observador):
    def __init__(self, sistema):
        self.sistema = sistema

    def actualizar(self, evento):
        if isinstance(evento, EventoHorario):
            for usuario_id in evento.destinatarios:
                self.sistema.notificaciones.append([usuario_id, evento.fecha, evento.mensaje])


class EventoHorario:
    def __init__(self, destinatarios, fecha, mensaje):
        self.destinatarios = tuple(destinatarios)
        self.fecha = fecha
        self.mensaje = mensaje

    def __str__(self):
        return self.mensaje

# --- MEMENTO ---
# IMPLEMENTACIÓN: PATRÓN DE COMPORTAMIENTO: Memento
# Representa un estado guardado; uso principal no demostrado.
# Define MementoEstado y agrupa sus atributos y operaciones.
class MementoEstado:
    # IMPLEMENTACIÓN: POO: Constructor
    # Inicializa el estado de la instancia.
    # Inicializa los atributos y dependencias de esta instancia.
    def __init__(self, e): self._estado = e
# IMPLEMENTACIÓN: PATRÓN DE COMPORTAMIENTO: Memento
# Mantiene historial; se instancia, pero no se acredita restauración en flujo principal.
# Define GestorMemento y agrupa sus atributos y operaciones.
class GestorMemento:
    # IMPLEMENTACIÓN: POO: Constructor
    # Inicializa el estado de la instancia.
    # Inicializa los atributos y dependencias de esta instancia.
    def __init__(self): self._historial = []
    # Registra o persiste los cambios de la operación actual.
    def guardar(self, s):
        self._historial.append(MementoEstado(str({"usuarios": len(s.usuarios)})))
        print("[MEMENTO] Instantánea guardada.")
