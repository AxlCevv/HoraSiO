class ConfiguracionInstitucional:
    _instancia = None
    def __new__(cls):
        if cls._instancia is None:
            cls._instancia = super().__new__(cls)
            cls._instancia.periodo = "2026-2027"
            cls._instancia.hora_inicio = "07:00"
            cls._instancia.hora_fin = "18:00"
            cls._instancia.duracion_bloque = 90
        return cls._instancia
