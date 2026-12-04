# Especializaciones de Usuario según responsabilidades.
from modelos.usuarios import Usuario

# HERENCIA: Docente reutiliza la clase base Usuario.
# IMPLEMENTACIÓN: POO: Herencia y especialización
# Hereda Usuario y define el comportamiento del rol.
# Define Docente y agrupa sus atributos y operaciones.
class Docente(Usuario):
    # CONSTRUCTOR: super() inicializa los atributos comunes del usuario.
    # IMPLEMENTACIÓN: POO: Constructor
    # Inicializa el estado de la instancia.
    # Inicializa los atributos y dependencias de esta instancia.
    def __init__(self, id, nombre, apellido, correo, contrasena):
        super().__init__(id, nombre, apellido, correo, contrasena, "Docente")

    # POLIMORFISMO: Docente implementa mostrarPanel de forma propia.
    # IMPLEMENTACIÓN: POO: Polimorfismo por sobrescritura
    # Contrato de Usuario o implementación específica del rol.
    # Define o especializa el comportamiento del panel según el rol.
    def mostrarPanel(self):
        print(f"Panel de docente: {self.nombre} {self.apellido}")

    # Operación de visualizarHorario: recibe horarios.
    def visualizarHorario(self, horarios):
        # Recorre horarios y procesa cada elemento.
        for horario in horarios:
            # Recorre horario.preasignaciones y procesa cada elemento.
            for pre in horario.preasignaciones:
                # Decisión: ejecuta este bloque si se cumple pre.docente.id == self.id.
                if pre.docente.id == self.id:
                    pre.mostrar()

