# Entidades y reglas del dominio académico.
from modelos.horarios import Horario
from persistencia.gestor_json import GestorPersistencia
from persistencia.interfaces import IPersistencia
from patrones.factory import obtener_fabrica
from configuracion.institucional import ConfiguracionInstitucional
from patrones.comportamiento import SistemaNotificaciones, NotificadorConsola, NotificadorBandeja, GestorMemento
from modelos.entidades import Paralelo, Materia, Aula
from roles.coordinador import Coordinador

# IMPLEMENTACIÓN: SOLID: Inversión de dependencias (DIP)
# Recibe IPersistencia por constructor; conserva una implementación JSON por defecto.
# Agrupa usuarios, catálogos, solicitudes y horario; delega el almacenamiento al repositorio recibido.
class SistemaGestion:
    # IMPLEMENTACIÓN: SOLID: Inversión de dependencias e inyección por constructor
    # La persistencia se recibe mediante el contrato IPersistencia.
    # Inicializa los atributos y dependencias de esta instancia.
    def __init__(self, persistencia: IPersistencia | None = None):
        self.centro = {}; self.usuarios = []; self.materias = []; self.aulas = []; self.paralelos = []; self.solicitudes = []
        
        self.config = ConfiguracionInstitucional()
        self.configurar_notificador()
        self.memento = GestorMemento()
        
        self.horario_actual = Horario(1, getattr(self.config, "periodo", "2025-2026"))
        self.persistencia = persistencia if persistencia is not None else GestorPersistencia()
        
        # Decisión: ejecuta este bloque si se cumple not self.persistencia.cargar_datos(self).
        if not self.persistencia.cargar_datos(self): 
            self._cargar_datos_iniciales()

    def configurar_notificador(self):
        self.notificaciones = []
        self.notificador = SistemaNotificaciones()
        self.notificador.agregar_observador(NotificadorConsola())
        self.notificador.agregar_observador(NotificadorBandeja(self))

    # Prepara datos iniciales cuando no se recupera un estado almacenado.
    def _cargar_datos_iniciales(self):
        paralelo = Paralelo(1, "A", "Segundo Nivel"); self.paralelos.append(paralelo)
        self.materias.append(Materia(1, "Programación POO", "POO-202"))
        self.aulas.append(Aula(1, "Lab 1", 30, "Bloque A"))
        
        self.usuarios.extend([
            obtener_fabrica("administrador").crear_usuario(1, "Alex", "Mora", "admin@horasio.com", "1234"),
            obtener_fabrica("coordinador").crear_usuario(2, "Carla", "Vera", "coord@horasio.com", "1234"),
            obtener_fabrica("docente").crear_usuario(3, "Luis", "Paz", "docente@horasio.com", "1234"),
            obtener_fabrica("estudiante").crear_usuario(4, "Sofia", "Loor", "estudiante@horasio.com", "1234", paralelo=paralelo)
        ])

    # Busca una cuenta válida mediante sus credenciales.
    def autenticar(self, correo, contrasena):
        # Recorre self.usuarios y procesa cada elemento.
        for usuario in self.usuarios:
            # Decisión: ejecuta este bloque si se cumple not getattr(usuario, 'bloqueado', False) and getattr(usuario, 'activo', True) and usuario.in....
            if not getattr(usuario,"bloqueado",False) and getattr(usuario,"activo",True) and usuario.iniciarSesion(correo, contrasena): return usuario
        return None

    # Operación de delegarRolCoordinador: recibe usuario.
    def delegarRolCoordinador(self, usuario):
        # Recorre enumerate(self.usuarios) y procesa cada elemento.
        for indice, registrado in enumerate(self.usuarios):
            # Decisión: ejecuta este bloque si se cumple registrado.id == usuario.id.
            if registrado.id == usuario.id:
                # Decisión: ejecuta este bloque si se cumple isinstance(registrado, Coordinador).
                if isinstance(registrado, Coordinador): return registrado
                nuevo = Coordinador(registrado.id, registrado.nombre, registrado.apellido, registrado.correo, registrado._contrasena)
                self.usuarios[indice] = nuevo
                return nuevo
        return None

    # Calcula el siguiente identificador de usuario.
    def generar_id(self):
        return max((u.id for u in self.usuarios), default=0) + 1

    # Delega el guardado al componente de persistencia.
    def guardar_estado(self): self.persistencia.guardar_datos(self)
