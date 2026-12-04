# Especializaciones de Usuario según responsabilidades.
from modelos.usuarios import Usuario

# HERENCIA: Estudiante es un Usuario y agrega el dato específico de su paralelo.
# IMPLEMENTACIÓN: POO: Herencia y especialización
# Hereda Usuario y define el comportamiento del rol.
# Define Estudiante y agrupa sus atributos y operaciones.
class Estudiante(Usuario):
    # CONSTRUCTOR: inicializa los datos comunes con super() y añade paralelo.
    # IMPLEMENTACIÓN: POO: Constructor
    # Inicializa el estado de la instancia.
    # Inicializa los atributos y dependencias de esta instancia.
    def __init__(self, id, nombre, apellido, correo, contrasena, paralelo):
        super().__init__(id, nombre, apellido, correo, contrasena, "Estudiante")
        self._paralelo = paralelo

    # IMPLEMENTACIÓN: POO: Encapsulamiento y propiedades
    # Expone el atributo mediante un getter.
    # Operación de paralelo: utiliza el estado o los datos del contexto actual.
    @property
    def paralelo(self):
        return self._paralelo

    # POLIMORFISMO: Estudiante implementa el mismo método abstracto con su panel.
    # IMPLEMENTACIÓN: POO: Polimorfismo por sobrescritura
    # Contrato de Usuario o implementación específica del rol.
    # Define o especializa el comportamiento del panel según el rol.
    def mostrarPanel(self):
        print(f"Panel de estudiante: {self.nombre} {self.apellido}")

    # Operación de visualizarHorario: recibe horarios.
    def visualizarHorario(self, horarios):
        # Recorre horarios y procesa cada elemento.
        for horario in horarios:
            # Recorre horario.preasignaciones y procesa cada elemento.
            for pre in horario.preasignaciones:
                # Decisión: ejecuta este bloque si se cumple pre.paralelo.id == self.paralelo.id.
                if pre.paralelo.id == self.paralelo.id:
                    pre.mostrar()

