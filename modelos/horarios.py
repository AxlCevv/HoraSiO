# Entidades y reglas del dominio académico.
import copy
from configuracion.institucional import ConfiguracionInstitucional

# Convierte una hora HH:MM a minutos para comparar y calcular intervalos.
def minutos(valor):
    partes = str(valor).split(":")
    # Decisión: ejecuta este bloque si se cumple len(partes) not in (2, 3).
    if len(partes) not in (2, 3): raise ValueError("Hora inválida")
    h, m = map(int, partes[:2])
    # Decisión: ejecuta este bloque si se cumple not (0 <= h < 24 and 0 <= m < 60) or (len(partes) == 3 and int(partes[2]) != 0).
    if not (0 <= h < 24 and 0 <= m < 60) or (len(partes) == 3 and int(partes[2]) != 0): raise ValueError("Hora inválida")
    return h * 60 + m


# IMPLEMENTACIÓN: PATRÓN CREACIONAL: Prototype
# Contrato de clonación; no es una ABC formal.
# Define Prototipo y agrupa sus atributos y operaciones.
class Prototipo:
    # IMPLEMENTACIÓN: PATRÓN CREACIONAL: Prototype
    # Contrato o implementación de copia del objeto.
    # Crea una copia del objeto conforme al patrón Prototype.
    def clonar(self, **kwargs): raise NotImplementedError

# IMPLEMENTACIÓN: POO: Herencia; PATRÓN CREACIONAL: Prototype
# Implementa clonación superficial de la franja.
# Define FranjaHoraria y agrupa sus atributos y operaciones.
class FranjaHoraria(Prototipo):
    # IMPLEMENTACIÓN: POO: Constructor
    # Inicializa el estado de la instancia.
    # Inicializa los atributos y dependencias de esta instancia.
    def __init__(self, dia, horaInicio, horaFin):
        self.dia = dia; self.horaInicio = horaInicio; self.horaFin = horaFin

    # IMPLEMENTACIÓN: PATRÓN CREACIONAL: Prototype
    # Contrato o implementación de copia del objeto.
    # Crea una copia del objeto conforme al patrón Prototype.
    def clonar(self, nuevo_dia=None):
        clon = copy.copy(self)
        # Decisión: ejecuta este bloque si se cumple nuevo_dia.
        if nuevo_dia: clon.dia = nuevo_dia
        return clon

# IMPLEMENTACIÓN: POO: Asociación entre clases
# Relaciona materia, aula, paralelo, docente y franja horaria.
# Define PreAsignacion y agrupa sus atributos y operaciones.
class PreAsignacion:
    # IMPLEMENTACIÓN: POO: Constructor
    # Inicializa el estado de la instancia.
    # Inicializa los atributos y dependencias de esta instancia.
    def __init__(self, id, materia, aula, paralelo, docente, franja, inscritos=None):
        self.id = id; self.materia = materia; self.aula = aula
        self.paralelo = paralelo; self.docente = docente; self.franja = franja
        # POO: encapsula el aforo declarado; None conserva el cálculo automático.
        # Decisión: ejecuta este bloque si se cumple inscritos is None or str(inscritos).strip() == ''.
        if inscritos is None or str(inscritos).strip() == '': self.inscritos = None
        elif str(inscritos).strip().isascii() and str(inscritos).strip().isdigit(): self.inscritos = int(inscritos)
        else: raise ValueError('Inscritos debe ser un entero no negativo')

    # Obtiene la cantidad de inscritos de la sesión.
    def cantidad_inscritos(self, usuarios):
        return self.inscritos if self.inscritos is not None else sum(u.rol == 'Estudiante' and u.paralelo == self.paralelo for u in usuarios)

    # Operación de mostrar: utiliza el estado o los datos del contexto actual.
    def mostrar(self):
        docente_nombre = self.docente.nombre if self.docente else "Sin docente"
        print(f"[{self.franja.dia} {self.franja.horaInicio}-{self.franja.horaFin}] Materia: {self.materia.nombre} | Aula: {self.aula.numero} | Docente: {docente_nombre}")

# IMPLEMENTACIÓN: POO: Herencia y relaciones; PATRÓN CREACIONAL: Prototype
# Clonación profunda y agregación de preasignaciones; valida conflictos.
# Define Horario y agrupa sus atributos y operaciones.
class Horario(Prototipo):
    # IMPLEMENTACIÓN: POO: Constructor
    # Inicializa el estado de la instancia.
    # Inicializa los atributos y dependencias de esta instancia.
    def __init__(self, id, periodo):
        self.id = id; self.periodo = periodo; self.preasignaciones = []

    # IMPLEMENTACIÓN: PATRÓN CREACIONAL: Prototype
    # Contrato o implementación de copia del objeto.
    # Crea una copia del objeto conforme al patrón Prototype.
    def clonar(self, nuevo_periodo=None):
        clon = copy.deepcopy(self)
        # Decisión: ejecuta este bloque si se cumple nuevo_periodo.
        if nuevo_periodo: clon.periodo = nuevo_periodo
        return clon

    # Incorpora una asignación al horario.
    def agregarAsignacion(self, nueva):
        self.validar(nueva)
        self.preasignaciones.append(nueva)
        return True

    # IMPLEMENTACIÓN: POO: Método de dominio
    # Comprueba reglas de horarios antes de agregar asignaciones.
    # Operación de validar: recibe nueva.
    def validar(self, nueva):
        f = nueva.franja
        inicio, fin = minutos(f.horaInicio), minutos(f.horaFin)
        config = ConfiguracionInstitucional()
        # Decisión: ejecuta este bloque si se cumple f.dia not in ('Lunes', 'Martes', 'Miércoles', 'Jueves', 'Viernes').
        if f.dia not in ("Lunes", "Martes", "Miércoles", "Jueves", "Viernes"):
            raise ValueError("Día no laborable o inválido")
        # Decisión: ejecuta este bloque si se cumple not minutos(config.hora_inicio) <= inicio < fin <= minutos(config.hora_fin).
        if not minutos(config.hora_inicio) <= inicio < fin <= minutos(config.hora_fin):
            raise ValueError("Bloque inválido o fuera de jornada")
        # Decisión: ejecuta este bloque si se cumple nueva.docente is not None and nueva.docente.rol != 'Docente'.
        if nueva.docente is not None and nueva.docente.rol != "Docente":
            raise ValueError("Seleccione un docente válido")
        total = fin - inicio
        # Recorre self.preasignaciones y procesa cada elemento.
        for actual in self.preasignaciones:
            a = actual.franja
            ai, af = minutos(a.horaInicio), minutos(a.horaFin)
            # Decisión: ejecuta este bloque si se cumple actual.materia.id == nueva.materia.id and actual.paralelo.id == nueva.paralelo.id.
            if actual.materia.id == nueva.materia.id and actual.paralelo.id == nueva.paralelo.id:
                total += af - ai
            # Decisión: ejecuta este bloque si se cumple a.dia == f.dia and inicio < af and (ai < fin).
            if a.dia == f.dia and inicio < af and ai < fin:
                # Recorre ('docente', 'aula', 'paralelo') y procesa cada elemento.
                for campo in ("docente", "aula", "paralelo"):
                    # Decisión: ejecuta este bloque si se cumple getattr(actual, campo) and getattr(nueva, campo) and (getattr(actual, campo).id == getattr(n....
                    if getattr(actual, campo) and getattr(nueva, campo) and getattr(actual, campo).id == getattr(nueva, campo).id:
                        raise ValueError(f"Conflicto de {campo}: {a.horaInicio}-{a.horaFin}")
        # Decisión: ejecuta este bloque si se cumple total > nueva.materia.horas_semanales * 60.
        if total > nueva.materia.horas_semanales * 60:
            raise ValueError("Se supera la carga semanal de la materia en este paralelo")

    # Presenta la representación del horario.
    def visualizar(self):
        # Decisión: ejecuta este bloque si se cumple not self.preasignaciones.
        if not self.preasignaciones:
            print("El horario está vacío.")
        # Recorre self.preasignaciones y procesa cada elemento.
        for pre in self.preasignaciones: pre.mostrar()
