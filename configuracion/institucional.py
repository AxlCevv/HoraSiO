# Configuración institucional compartida.
# PATRÓN CREACIONAL: SINGLETON
# IMPLEMENTACIÓN: POO: Clase
# Agrupa datos u operaciones relacionadas.
# Define ConfiguracionInstitucional y agrupa sus atributos y operaciones.
class ConfiguracionInstitucional:
    _instancia = None

    # Controla la creación de la instancia de la clase.
    def __new__(cls):
        # Decisión: ejecuta este bloque si se cumple cls._instancia is None.
        if cls._instancia is None:
            cls._instancia = super().__new__(cls)
            cls._instancia.periodo = "2026-2027"
            cls._instancia.hora_inicio = "07:00"
            cls._instancia.hora_fin = "18:00"
            cls._instancia.duracion_bloque = 90
        return cls._instancia
