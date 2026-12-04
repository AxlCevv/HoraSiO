from abc import ABC, abstractmethod
class UsuarioFactory(ABC):
    @abstractmethod
    def crear_usuario(self, id, nombre, apellido, correo, contrasena, **kwargs): pass

class AdminFactory(UsuarioFactory):
    def crear_usuario(self, id, nombre, apellido, correo, contrasena, **kwargs):
        from roles.administrador import Administrador
        return Administrador(id, nombre, apellido, correo, contrasena)
    
class CoordFactory(UsuarioFactory):
    def crear_usuario(self, id, nombre, apellido, correo, contrasena, **kwargs):
        from roles.coordinador import Coordinador
        return Coordinador(id, nombre, apellido, correo, contrasena)

class DocenteFactory(UsuarioFactory):
    def crear_usuario(self, id, nombre, apellido, correo, contrasena, **kwargs):
        from roles.docente import Docente
        return Docente(id, nombre, apellido, correo, contrasena)

class EstudianteFactory(UsuarioFactory):
    def crear_usuario(self, id, nombre, apellido, correo, contrasena, paralelo=None, **kwargs):
        from roles.estudiante import Estudiante
        return Estudiante(id, nombre, apellido, correo, contrasena, paralelo)

def obtener_fabrica(rol: str) -> UsuarioFactory:
    fabricas = {"administrador": AdminFactory(), "coordinador": CoordFactory(), "docente": DocenteFactory(), "estudiante": EstudianteFactory()}
    return fabricas.get(rol.lower(), None)