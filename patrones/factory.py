# Componentes reutilizables de diseño orientado a objetos.
from abc import ABC, abstractmethod

# IMPLEMENTACIÓN: PATRÓN CREACIONAL: Factory Method
# Contrato abstracto de creación de usuarios; las fábricas concretas deciden el tipo.
# Define UsuarioFactory y agrupa sus atributos y operaciones.
class UsuarioFactory(ABC):
    # IMPLEMENTACIÓN: PATRÓN CREACIONAL: Factory Method
    # Contrato o implementación concreta de creación.
    # Construye la instancia concreta de usuario de esta fábrica.
    @abstractmethod
    def crear_usuario(self, id, nombre, apellido, correo, contrasena, **kwargs): pass

# IMPLEMENTACIÓN: PATRÓN CREACIONAL: Factory Method
# Fábrica concreta que implementa el contrato de creación.
# Define AdminFactory y agrupa sus atributos y operaciones.
class AdminFactory(UsuarioFactory):
    # IMPLEMENTACIÓN: PATRÓN CREACIONAL: Factory Method
    # Contrato o implementación concreta de creación.
    # Construye la instancia concreta de usuario de esta fábrica.
    def crear_usuario(self, id, nombre, apellido, correo, contrasena, **kwargs):
        from roles.administrador import Administrador
        return Administrador(id, nombre, apellido, correo, contrasena)

# IMPLEMENTACIÓN: PATRÓN CREACIONAL: Factory Method
# Fábrica concreta que implementa el contrato de creación.
# Define CoordFactory y agrupa sus atributos y operaciones.
class CoordFactory(UsuarioFactory):
    # IMPLEMENTACIÓN: PATRÓN CREACIONAL: Factory Method
    # Contrato o implementación concreta de creación.
    # Construye la instancia concreta de usuario de esta fábrica.
    def crear_usuario(self, id, nombre, apellido, correo, contrasena, **kwargs):
        from roles.coordinador import Coordinador
        return Coordinador(id, nombre, apellido, correo, contrasena)

# IMPLEMENTACIÓN: PATRÓN CREACIONAL: Factory Method
# Fábrica concreta que implementa el contrato de creación.
# Define DocenteFactory y agrupa sus atributos y operaciones.
class DocenteFactory(UsuarioFactory):
    # IMPLEMENTACIÓN: PATRÓN CREACIONAL: Factory Method
    # Contrato o implementación concreta de creación.
    # Construye la instancia concreta de usuario de esta fábrica.
    def crear_usuario(self, id, nombre, apellido, correo, contrasena, **kwargs):
        from roles.docente import Docente
        return Docente(id, nombre, apellido, correo, contrasena)

# IMPLEMENTACIÓN: PATRÓN CREACIONAL: Factory Method
# Fábrica concreta que implementa el contrato de creación.
# Define EstudianteFactory y agrupa sus atributos y operaciones.
class EstudianteFactory(UsuarioFactory):
    # IMPLEMENTACIÓN: PATRÓN CREACIONAL: Factory Method
    # Contrato o implementación concreta de creación.
    # Construye la instancia concreta de usuario de esta fábrica.
    def crear_usuario(self, id, nombre, apellido, correo, contrasena, paralelo=None, **kwargs):
        from roles.estudiante import Estudiante
        return Estudiante(id, nombre, apellido, correo, contrasena, paralelo)

# IMPLEMENTACIÓN: PATRÓN CREACIONAL: Selección de fábrica
# Selecciona la fábrica concreta según el rol.
# Selecciona la fábrica correspondiente al rol solicitado.
def obtener_fabrica(rol: str) -> UsuarioFactory:
    fabricas = {"administrador": AdminFactory(), "coordinador": CoordFactory(), "docente": DocenteFactory(), "estudiante": EstudianteFactory()}
    return fabricas.get(rol.lower(), None)
