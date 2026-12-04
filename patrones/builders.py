# Componentes reutilizables de diseño orientado a objetos.
from modelos.horarios import Horario
from configuracion.institucional import ConfiguracionInstitucional

# IMPLEMENTACIÓN: PATRÓN CREACIONAL: Builder
# Construcción incremental de un horario; integración en flujo principal no demostrada.
# Define HorarioBuilder y agrupa sus atributos y operaciones.
class HorarioBuilder:
    # IMPLEMENTACIÓN: POO: Constructor
    # Inicializa el estado de la instancia.
    # Inicializa los atributos y dependencias de esta instancia.
    def __init__(self): self._horario = Horario(id=1, periodo=None)

    # Operación de definir periodo: recibe periodo.
    def definir_periodo(self, periodo):
        self._horario.periodo = periodo
        return self

    # Operación de agregar asignacion: recibe asignacion.
    def agregar_asignacion(self, asignacion):
        self._horario.agregarAsignacion(asignacion)
        return self

    # Operación de construir: utiliza el estado o los datos del contexto actual.
    def construir(self):
        # Decisión: ejecuta este bloque si se cumple not self._horario.periodo.
        if not self._horario.periodo: raise ValueError("Falta el periodo.")
        return self._horario
