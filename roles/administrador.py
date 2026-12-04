# Especializaciones de Usuario según responsabilidades.
from modelos.usuarios import Usuario

# HERENCIA: Administrador reutiliza los atributos y métodos definidos en Usuario.
# IMPLEMENTACIÓN: POO: Herencia y especialización
# Hereda Usuario y define el comportamiento del rol.
# Define Administrador y agrupa sus atributos y operaciones.
class Administrador(Usuario):
    # CONSTRUCTOR: super() inicializa la parte común heredada.
    # IMPLEMENTACIÓN: POO: Constructor
    # Inicializa el estado de la instancia.
    # Inicializa los atributos y dependencias de esta instancia.
    def __init__(self, id, nombre, apellido, correo, contrasena):
        super().__init__(id, nombre, apellido, correo, contrasena, "Administrador")

    # POLIMORFISMO: implementación propia del método abstracto mostrarPanel.
    # IMPLEMENTACIÓN: POO: Polimorfismo por sobrescritura
    # Contrato de Usuario o implementación específica del rol.
    # Define o especializa el comportamiento del panel según el rol.
    def mostrarPanel(self):
        print(f"Panel de {self.rol}: gestión de usuarios y roles.")

    # Operación de delegarRolCoordinador: recibe usuario, sistema.
    def delegarRolCoordinador(self, usuario, sistema):
        nuevo_coordinador = sistema.delegarRolCoordinador(usuario)
        # Decisión: ejecuta este bloque si se cumple nuevo_coordinador.
        if nuevo_coordinador:
            print("Rol de Coordinador delegado correctamente")
        else:
            print("No se pudo delegar el rol.")

    # SOBRECARGA FLEXIBLE: campo es opcional para elegir el criterio de búsqueda.
    # Operación de buscarUsuario: recibe usuarios, criterio, campo.
    def buscarUsuario(self, usuarios, criterio, campo="correo"):
        # Decisión: ejecuta este bloque si se cumple campo not in ('correo', 'nombre', 'apellido', 'id').
        if campo not in ("correo", "nombre", "apellido", "id"):
            raise ValueError("Campo de búsqueda no válido")

        # Recorre usuarios y procesa cada elemento.
        for usuario in usuarios:
            valor = getattr(usuario, campo)
            # Decisión: ejecuta este bloque si se cumple str(valor).casefold() == str(criterio).casefold().
            if str(valor).casefold() == str(criterio).casefold():
                return usuario
        return None

