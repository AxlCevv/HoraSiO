from modelos.horarios import Horario
from configuracion.institucional import ConfiguracionInstitucional

class HorarioBuilder:
    def __init__(self): self._horario = Horario(id=1, periodo=None)
    
    def definir_periodo(self, periodo):
        self._horario.periodo = periodo
        return self

    def agregar_asignacion(self, asignacion):
        self._horario.agregarAsignacion(asignacion)
        return self

    def construir(self):
        # Decisión: ejecuta este bloque si se cumple not self._horario.periodo.
        if not self._horario.periodo: raise ValueError("Falta el periodo.")
        return self._horario