# Carga y almacenamiento del estado del sistema.
from typing import Protocol, TYPE_CHECKING

# Decisión: ejecuta este bloque si se cumple TYPE_CHECKING.
if TYPE_CHECKING:
    from modelos.gestion import SistemaGestion

# INTERFAZ: cualquier estrategia de persistencia debe ofrecer guardar_datos.
# IMPLEMENTACIÓN: POO: Interfaz mediante Protocol; SOLID: segregación de interfaces
# Contrato acotado a cargar y guardar datos.
# Contrato de carga y guardado que permite sustituir la implementación de almacenamiento.
class IPersistencia(Protocol):
    # IMPLEMENTACIÓN: POO: Contrato de persistencia
    # Operación de guardado definida por IPersistencia.
    # Implementa o declara la operación de almacenamiento del estado.
    def guardar_datos(self, sistema: "SistemaGestion") -> None:
        ...
    # IMPLEMENTACIÓN: POO: Contrato de persistencia
    # Operación de carga definida por IPersistencia.
    # Implementa o declara la recuperación del estado persistido.
    def cargar_datos(self, sistema: "SistemaGestion") -> bool: 
        ...