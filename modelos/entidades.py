# Entidades y reglas del dominio académico.
# IMPLEMENTACIÓN: POO: Abstracción
# Representa una entidad del dominio académico.
# Define Paralelo y agrupa sus atributos y operaciones.
class Paralelo:
    # IMPLEMENTACIÓN: POO: Constructor
    # Inicializa el estado de la instancia.
    # Inicializa los atributos y dependencias de esta instancia.
    def __init__(self, id, nombre, nivel):
        self.id = id; self.nombre = nombre; self.nivel = nivel

# modelos/entidades.py
# IMPLEMENTACIÓN: POO: Abstracción
# Representa una entidad del dominio académico.
# Define Materia y agrupa sus atributos y operaciones.
class Materia:
    # IMPLEMENTACIÓN: POO: Constructor
    # Inicializa el estado de la instancia.
    # Inicializa los atributos y dependencias de esta instancia.
    def __init__(self, id, nombre, codigo, horas_semanales=4, tipo="Teórico"):
        self.id = id
        self.nombre = nombre
        self.codigo = codigo
        self.horas_semanales = horas_semanales # NUEVO
        self.tipo = tipo # NUEVO (Teórico, Laboratorio, etc.)
# IMPLEMENTACIÓN: POO: Abstracción
# Representa una entidad del dominio académico.
# Define Aula y agrupa sus atributos y operaciones.
class Aula:
    # IMPLEMENTACIÓN: POO: Constructor
    # Inicializa el estado de la instancia.
    # Inicializa los atributos y dependencias de esta instancia.
    def __init__(self, id, numero, capacidad, ubicacion):
        self.id = id; self.numero = numero; self.capacidad = capacidad; self.ubicacion = ubicacion

# IMPLEMENTACIÓN: POO: Abstracción
# Representa una entidad del dominio académico.
# Define Perfil y agrupa sus atributos y operaciones.
class Perfil:
    # IMPLEMENTACIÓN: POO: Constructor
    # Inicializa el estado de la instancia.
    # Inicializa los atributos y dependencias de esta instancia.
    def __init__(self, usuario): self.usuario = usuario

# IMPLEMENTACIÓN: POO: Abstracción
# Representa una entidad del dominio académico.
# Define Solicitud y agrupa sus atributos y operaciones.
class Solicitud:
    # IMPLEMENTACIÓN: POO: Constructor
    # Inicializa el estado de la instancia.
    # Inicializa los atributos y dependencias de esta instancia.
    def __init__(self, id, estudiante, motivo, tipo="Cambio de Paralelo"):
        self.id = id; self.estudiante = estudiante; self.motivo = motivo; self.tipo = tipo; self.estado = "Pendiente"
