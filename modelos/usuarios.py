# Entidades y reglas del dominio académico.
import hashlib, hmac, secrets
from abc import ABC, abstractmethod

# ABSTRACCIÓN: base común que no se instancia directamente; define lo compartido por todos los roles.
# IMPLEMENTACIÓN: POO: Abstracción y encapsulamiento
# Clase abstracta ABC; propiedades y atributos internos controlan los datos.
# Clase base de los roles; concentra identidad y operaciones de credenciales.
class Usuario(ABC):
    # CONSTRUCTOR: recibe los datos comunes y los conserva en atributos internos.
    # IMPLEMENTACIÓN: POO: Constructor
    # Inicializa el estado de la instancia.
    # Inicializa los atributos y dependencias de esta instancia.
    def __init__(self, id, nombre, apellido, correo, contrasena, rol):
        self._id = id
        self.nombre = nombre
        self.apellido = apellido
        self.correo = correo
        self._contrasena = contrasena if contrasena.startswith("pbkdf2_sha256$") else self._hash(contrasena)
        self.rol = rol
        self.activo = True
        self.bloqueado = False
        self.habilitado_sin_clave = False
        self.cambio_obligatorio = False

    # ENCAPSULAMIENTO Y PROPIEDADES: los getters/setters controlan el acceso a los atributos.
    # IMPLEMENTACIÓN: POO: Encapsulamiento y propiedades
    # Expone el atributo mediante un getter.
    # Operación de id: utiliza el estado o los datos del contexto actual.
    @property
    def id(self):
        return self._id

    # IMPLEMENTACIÓN: POO: Encapsulamiento y propiedades
    # Expone el atributo mediante un getter.
    # Operación de nombre: utiliza el estado o los datos del contexto actual.
    @property
    def nombre(self):
        return self._nombre

    # Operación de nombre: recibe valor.
    @nombre.setter
    def nombre(self, valor):
        # Decisión: ejecuta este bloque si se cumple not valor or not valor.strip().
        if not valor or not valor.strip():
            raise ValueError("El nombre no puede estar vacío")
        self._nombre = valor.strip()

    # IMPLEMENTACIÓN: POO: Encapsulamiento y propiedades
    # Expone el atributo mediante un getter.
    # Operación de apellido: utiliza el estado o los datos del contexto actual.
    @property
    def apellido(self):
        return self._apellido

    # Operación de apellido: recibe valor.
    @apellido.setter
    def apellido(self, valor):
        # Decisión: ejecuta este bloque si se cumple not valor or not valor.strip().
        if not valor or not valor.strip():
            raise ValueError("El apellido no puede estar vacío")
        self._apellido = valor.strip()

    # IMPLEMENTACIÓN: POO: Encapsulamiento y propiedades
    # Expone el atributo mediante un getter.
    # Operación de correo: utiliza el estado o los datos del contexto actual.
    @property
    def correo(self):
        return self._correo

    # Operación de correo: recibe valor.
    @correo.setter
    def correo(self, valor):
        # Decisión: ejecuta este bloque si se cumple not valor or '@' not in valor.
        if not valor or "@" not in valor:
            raise ValueError("Ingresa un correo válido")
        self._correo = valor.strip().lower()

    # IMPLEMENTACIÓN: POO: Encapsulamiento y propiedades
    # Expone el atributo mediante un getter.
    # Operación de rol: utiliza el estado o los datos del contexto actual.
    @property
    def rol(self):
        return self._rol

    # Operación de rol: recibe valor.
    @rol.setter
    def rol(self, valor):
        # Decisión: ejecuta este bloque si se cumple not valor or not valor.strip().
        if not valor or not valor.strip():
            raise ValueError("El rol no puede estar vacío")
        self._rol = valor.strip()

    # MÉTODO: autentica comparando correo y contraseña sin exponer el atributo interno.
    # Genera la representación hash de la contraseña.
    @staticmethod
    def _hash(contrasena):
        sal = secrets.token_hex(16)
        digest = hashlib.pbkdf2_hmac("sha256", contrasena.encode(), bytes.fromhex(sal), 600000).hex()
        return f"pbkdf2_sha256${sal}${digest}"

    # Comprueba la contraseña contra la representación almacenada.
    def _verificar(self, contrasena):
        # Intenta la operación y aplica el manejo de excepciones definido abajo.
        try:
            _, sal, esperado = self._contrasena.split("$")
            digest = hashlib.pbkdf2_hmac("sha256", contrasena.encode(), bytes.fromhex(sal), 600000).hex()
            return hmac.compare_digest(digest, esperado)
        except (ValueError, TypeError):
            return False

    # Comprueba las credenciales del usuario.
    def iniciarSesion(self, correo, contrasena):
        return (
            self.correo.casefold() == correo.strip().casefold()
            and self._verificar(contrasena)
        )

    # Gestiona el cambio de contraseña del usuario.
    def cambiarContrasena(self, nueva_contrasena):
        # Decisión: ejecuta este bloque si se cumple len(nueva_contrasena) < 4.
        if len(nueva_contrasena) < 4:
            raise ValueError("La contraseña debe tener al menos 4 caracteres")
        self._contrasena = self._hash(nueva_contrasena)

    # SOBRECARGA FLEXIBLE: los argumentos opcionales permiten actualizar uno o varios datos.
    # Python no define varias versiones del mismo método; aquí se admiten distintas llamadas.
    # IMPLEMENTACIÓN: POO: Sobrecarga flexible
    # Parámetros opcionales; no es sobrecarga clásica por firmas.
    # Actualiza los atributos personales permitidos.
    def actualizarDatos(self, nombre=None, apellido=None, correo=None):
        # Decisión: ejecuta este bloque si se cumple nombre is not None.
        if nombre is not None:
            self.nombre = nombre
        # Decisión: ejecuta este bloque si se cumple apellido is not None.
        if apellido is not None:
            self.apellido = apellido
        # Decisión: ejecuta este bloque si se cumple correo is not None.
        if correo is not None:
            self.correo = correo

    # Define la operación de cierre de sesión del usuario.
    def cerrarSesion(self):
        print("Sesión cerrada")

    # POLIMORFISMO ABSTRACTO: cada clase derivada debe proporcionar su propia implementación.
    # IMPLEMENTACIÓN: POO: Polimorfismo por sobrescritura
    # Contrato de Usuario o implementación específica del rol.
    # Define o especializa el comportamiento del panel según el rol.
    @abstractmethod
    def mostrarPanel(self):
        raise NotImplementedError
