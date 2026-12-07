# Carga y almacenamiento del estado del sistema.
# persistencia/gestor_json.py
import json, os
from modelos.entidades import Paralelo, Materia, Aula, Solicitud
from modelos.horarios import Horario, PreAsignacion, FranjaHoraria
from patrones.factory import obtener_fabrica
from patrones.estructurales import AdaptadorJSON

# IMPLEMENTACIÓN: POO: Polimorfismo estructural
# Alternativa JSON con las operaciones del contrato IPersistencia.
# Implementación de persistencia mediante archivos JSON.
class GestorPersistencia:
    # IMPLEMENTACIÓN: POO: Constructor
    # Inicializa el estado de la instancia.
    # Inicializa los atributos y dependencias de esta instancia.
    def __init__(self, carpeta="datos_horasio"):
        self.carpeta = os.path.join(os.path.dirname(__file__), "..", carpeta)
        # Decisión: ejecuta este bloque si se cumple not os.path.exists(self.carpeta).
        if not os.path.exists(self.carpeta):
            os.makedirs(self.carpeta)
            
        # Subcarpeta para los horarios
        self.carpeta_horarios = os.path.join(self.carpeta, "horarios")
        # Decisión: ejecuta este bloque si se cumple not os.path.exists(self.carpeta_horarios).
        if not os.path.exists(self.carpeta_horarios):
            pass  # La carpeta se crea únicamente al exportar datos antiguos.

    # Operación de ruta: recibe nombre_archivo, es_horario.
    def _ruta(self, nombre_archivo, es_horario=False):
        base = self.carpeta_horarios if es_horario else self.carpeta
        return os.path.join(base, f"{nombre_archivo}.json")

    # IMPLEMENTACIÓN: POO: Contrato de persistencia
    # Operación de guardado definida por IPersistencia.
    # Implementa o declara la operación de almacenamiento del estado.
    def guardar_datos(self, sistema):
        os.makedirs(self.carpeta_horarios, exist_ok=True)
        # ---------------------------------------------------------
        # 1. GUARDAR USUARIOS POR ROL (Función original mantenida)
        # ---------------------------------------------------------
        usuarios_por_rol = {
            "administrador": [], 
            "coordinador": [], 
            "docente": [], 
            "estudiante": []
        }
        
        # Clasificamos a los usuarios
        # Recorre sistema.usuarios y procesa cada elemento.
        for u in sistema.usuarios:
            rol_clave = u.rol.lower()
            # Decisión: ejecuta este bloque si se cumple rol_clave in usuarios_por_rol.
            if rol_clave in usuarios_por_rol:
                usuarios_por_rol[rol_clave].append(AdaptadorJSON.adaptar_usuario(u))

        # Guardamos un archivo JSON por cada rol
        # Recorre usuarios_por_rol.items() y procesa cada elemento.
        for rol, lista_usuarios in usuarios_por_rol.items():
            # Gestiona el recurso mediante un contexto para asegurar su salida.
            with open(self._ruta(rol), "w", encoding="utf-8") as f:
                json.dump(lista_usuarios, f, indent=4, ensure_ascii=False)

        # ---------------------------------------------------------
        # 2. GUARDAR DATOS GENERALES (Materias, aulas, paralelos)
        # ---------------------------------------------------------
        datos_generales = {
            "notificaciones": getattr(sistema, "notificaciones", []),
            "materias": [
                {"id": m.id, "nombre": m.nombre, "codigo": m.codigo, 
                 "horas_semanales": getattr(m, 'horas_semanales', 4), 
                 "tipo": getattr(m, 'tipo', 'Teórico')} 
                for m in sistema.materias
            ],
            "aulas": [
                {"id": a.id, "numero": a.numero, "capacidad": a.capacidad, "ubicacion": a.ubicacion} 
                for a in sistema.aulas
            ],
            "paralelos": [
                {"id": p.id, "nombre": p.nombre, "nivel": p.nivel} 
                for p in sistema.paralelos
            ],
            "solicitudes": [
                {"id": s.id, "estudiante_id": s.estudiante.id, "motivo": s.motivo, "estado": s.estado} 
                for s in sistema.solicitudes
            ],
            "horario_meta": {
                "id": sistema.horario_actual.id, 
                "periodo": sistema.horario_actual.periodo
            }
        }
        
        # Gestiona el recurso mediante un contexto para asegurar su salida.
        with open(self._ruta("datos_generales"), "w", encoding="utf-8") as f:
            json.dump(datos_generales, f, indent=4, ensure_ascii=False)

        # ---------------------------------------------------------
        # 3. GUARDAR HORARIOS POR NIVEL Y PARALELO (Función nueva)
        # ---------------------------------------------------------
        # Agrupamos las asignaciones por el ID del paralelo
        asignaciones_por_paralelo = {}
        # Recorre sistema.horario_actual.preasignaciones y procesa cada elemento.
        for pre in sistema.horario_actual.preasignaciones:
            p_id = pre.paralelo.id if pre.paralelo else "sin_paralelo"
            # Decisión: ejecuta este bloque si se cumple p_id not in asignaciones_por_paralelo.
            if p_id not in asignaciones_por_paralelo:
                asignaciones_por_paralelo[p_id] = []
            asignaciones_por_paralelo[p_id].append(AdaptadorJSON.adaptar_asignacion(pre))

        # Creamos un archivo por cada paralelo existente en el sistema
        # Recorre sistema.paralelos y procesa cada elemento.
        for paralelo in sistema.paralelos:
            # Limpiamos el nombre del nivel para que sea un nombre de archivo válido (Ej: SegundoNivel)
            nivel_limpio = paralelo.nivel.replace(' ', '')
            nombre_archivo = f"horario_{nivel_limpio}_{paralelo.nombre}"
            
            # Buscamos si hay asignaciones para este paralelo, si no, guardamos una lista vacía
            asignaciones = asignaciones_por_paralelo.get(paralelo.id, [])
            
            # Gestiona el recurso mediante un contexto para asegurar su salida.
            with open(self._ruta(nombre_archivo, es_horario=True), "w", encoding="utf-8") as f:
                json.dump(asignaciones, f, indent=4, ensure_ascii=False)

        print(f"[PERSISTENCIA] Usuarios guardados por rol y horarios separados por nivel/paralelo.")

    # IMPLEMENTACIÓN: POO: Contrato de persistencia
    # Operación de carga definida por IPersistencia.
    # Implementa o declara la recuperación del estado persistido.
    def cargar_datos(self, sistema):
        # 1. Cargar datos generales
        # Intenta la operación y aplica el manejo de excepciones definido abajo.
        try:
            # Gestiona el recurso mediante un contexto para asegurar su salida.
            with open(self._ruta("datos_generales"), "r", encoding="utf-8") as f: 
                datos_gen = json.load(f)
        except (FileNotFoundError, json.JSONDecodeError): 
            if not os.path.exists(self._ruta('administrador')): return False
            datos_gen = {'horario_meta': {'periodo': '2026-2027'}}

        sistema.notificaciones = datos_gen.get("notificaciones", [])
        sistema.paralelos = [Paralelo(p["id"], p["nombre"], p["nivel"]) for p in datos_gen.get("paralelos", [])]
        sistema.materias = [Materia(m["id"], m["nombre"], m["codigo"], m.get("horas_semanales", 4), m.get("tipo", "Teórico")) for m in datos_gen.get("materias", [])]
        sistema.aulas = [Aula(a["id"], a["numero"], a["capacidad"], a["ubicacion"]) for a in datos_gen.get("aulas", [])]
        
        # 2. Cargar usuarios de cada archivo de rol
        sistema.usuarios = []
        roles = ["administrador", "coordinador", "docente", "estudiante"]
        # Recorre roles y procesa cada elemento.
        for rol in roles:
            # Intenta la operación y aplica el manejo de excepciones definido abajo.
            try:
                # Gestiona el recurso mediante un contexto para asegurar su salida.
                with open(self._ruta(rol), "r", encoding="utf-8") as f:
                    lista_usuarios = json.load(f)
                    # Recorre lista_usuarios y procesa cada elemento.
                    for u in lista_usuarios:
                        fab = obtener_fabrica(rol)
                        # Decisión: ejecuta este bloque si se cumple fab.
                        if fab:
                            paralelo_obj = None
                            # Decisión: ejecuta este bloque si se cumple rol == 'estudiante'.
                            if rol == "estudiante":
                                paralelo_obj = next((p for p in sistema.paralelos if p.id == u.get("paralelo_id")), sistema.paralelos[0] if sistema.paralelos else None)
                            usuario = fab.crear_usuario(u["id"], u["nombre"], u["apellido"], u["correo"], str(u["contrasena"]), paralelo=paralelo_obj)
                            sistema.usuarios.append(usuario)
            except (FileNotFoundError, json.JSONDecodeError):
                pass # Si no existe el archivo de ese rol, lo ignoramos
                
        meta = datos_gen.get("horario_meta", {})
        sistema.horario_actual = Horario(meta.get("id", 1), meta.get("periodo", sistema.config.periodo))
        usuarios = {u.id: u for u in sistema.usuarios}
        materias = {m.id: m for m in sistema.materias}
        aulas = {a.id: a for a in sistema.aulas}
        paralelos = {p.id: p for p in sistema.paralelos}
        # Recorre sistema.paralelos y procesa cada elemento.
        for paralelo in sistema.paralelos:
            ruta = self._ruta(f"horario_{paralelo.nivel.replace(' ', '')}_{paralelo.nombre}", True)
            # Decisión: ejecuta este bloque si se cumple not os.path.exists(ruta).
            if not os.path.exists(ruta): continue
            # Gestiona el recurso mediante un contexto para asegurar su salida.
            with open(ruta, encoding="utf-8") as f:
                # Recorre json.load(f) y procesa cada elemento.
                for a in json.load(f):
                    sistema.horario_actual.preasignaciones.append(PreAsignacion(a["id"], materias[a["materia_id"]], aulas[a["aula_id"]], paralelos[a["paralelo_id"]], usuarios.get(a["docente_id"]), FranjaHoraria(a["dia"], a["hora_inicio"], a["hora_fin"]), a.get("inscritos")))
        sistema.solicitudes = []
        # Recorre datos_gen.get('solicitudes', []) y procesa cada elemento.
        for s in datos_gen.get("solicitudes", []):
            # Decisión: ejecuta este bloque si se cumple s['estudiante_id'] not in usuarios.
            if s["estudiante_id"] not in usuarios: continue
            solicitud = Solicitud(s["id"], usuarios[s["estudiante_id"]], s["motivo"])
            solicitud.estado = s["estado"]
            sistema.solicitudes.append(solicitud)
        return True
