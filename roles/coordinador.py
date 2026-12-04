# Especializaciones de Usuario según responsabilidades.
from modelos.horarios import PreAsignacion
from roles.estudiante import Estudiante
from modelos.usuarios import Usuario

# HERENCIA: Coordinador comparte el estado y comportamiento común de Usuario.
# IMPLEMENTACIÓN: POO: Herencia y especialización
# Hereda Usuario y define el comportamiento del rol.
# Define Coordinador y agrupa sus atributos y operaciones.
class Coordinador(Usuario):
    # CONSTRUCTOR: super() establece los datos comunes con el rol Coordinador.
    # IMPLEMENTACIÓN: POO: Constructor
    # Inicializa el estado de la instancia.
    # Inicializa los atributos y dependencias de esta instancia.
    def __init__(self, id, nombre, apellido, correo, contrasena):
        super().__init__(id, nombre, apellido, correo, contrasena, "Coordinador")

    # POLIMORFISMO: implementación concreta del método abstracto de Usuario.
    # IMPLEMENTACIÓN: POO: Polimorfismo por sobrescritura
    # Contrato de Usuario o implementación específica del rol.
    # Define o especializa el comportamiento del panel según el rol.
    def mostrarPanel(self):
        print(f"Panel de coordinador: {self.nombre} {self.apellido}")

    # SOBRECARGA FLEXIBLE: recibe un objeto Estudiante existente o sus datos separados.
    # Operación de registrarEstudiante: utiliza el estado o los datos del contexto actual.
    def registrarEstudiante(self, *datos):
        # Decisión: ejecuta este bloque si se cumple len(datos) == 2 and isinstance(datos[0], Estudiante).
        if len(datos) == 2 and isinstance(datos[0], Estudiante):
            estudiante, sistema = datos
        elif len(datos) == 7:
            id, nombre, apellido, correo, contrasena, paralelo, sistema = datos
            estudiante = Estudiante(
                id, nombre, apellido, correo, contrasena, paralelo
            )
        else:
            raise TypeError(
                "Usa (estudiante, sistema) o "
                "(id, nombre, apellido, correo, contraseña, paralelo, sistema)"
            )

        sistema.usuarios.append(estudiante)
        print("Estudiante registrado correctamente")
        return estudiante

    # Operación de crearAsignacion: recibe materia, aula, paralelo, docente, franja, horario.
    def crearAsignacion(self, materia, aula, paralelo, docente, franja, horario):
        preasignacion = PreAsignacion(
            len(horario.preasignaciones) + 1,
            materia,
            aula,
            paralelo,
            docente,
            franja,
        )
        return horario.agregarAsignacion(preasignacion)

