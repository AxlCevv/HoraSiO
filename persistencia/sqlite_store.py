# Carga y almacenamiento del estado del sistema.
import sqlite3, json, os
from contextlib import closing
from pathlib import Path
from persistencia.gestor_json import GestorPersistencia
from patrones.estructurales import AdaptadorJSON as A
from patrones.factory import obtener_fabrica
from modelos.entidades import Materia,Aula,Paralelo,Solicitud
from modelos.horarios import Horario,PreAsignacion,FranjaHoraria

# IMPLEMENTACIÓN: SOLID: Responsabilidad única (SRP), separación por capas
# Responsabilidad de persistencia SQLite; implementa el contrato de forma estructural.
# Implementación de persistencia SQLite, con ámbito para distinguir instituciones.
class SQLiteStore:
    # IMPLEMENTACIÓN: POO: Constructor
    # Inicializa el estado de la instancia.
    # Inicializa los atributos y dependencias de esta instancia.
    def __init__(self,path=None,legacy=None,ambito=None):
        self.path=Path(path or os.environ.get('HORASIO_DB') or Path(__file__).resolve().parents[1]/'datos_horasio'/'horasio.db')
        self.legacy=legacy
        self.ambito=ambito
        self.path.parent.mkdir(parents=True,exist_ok=True)
        # Gestiona el recurso mediante un contexto para asegurar su salida.
        with closing(sqlite3.connect(self.path)) as c, c:
            c.execute('CREATE TABLE IF NOT EXISTS estado (id INTEGER PRIMARY KEY CHECK(id=1), datos TEXT NOT NULL)')
            c.execute('CREATE TABLE IF NOT EXISTS instituciones (id TEXT PRIMARY KEY, datos TEXT NOT NULL)')
    # IMPLEMENTACIÓN: POO: Contrato de persistencia
    # Operación de guardado definida por IPersistencia.
    # Implementa o declara la operación de almacenamiento del estado.
    def guardar_datos(self,s):
        data=dict(centro=getattr(s,'centro',{}),usuarios=[dict(A.adaptar_usuario(u),cedula=getattr(u,"cedula",None),bloqueado=getattr(u,"bloqueado",False),estado_restriccion=getattr(u,"estado_restriccion",None),activo=getattr(u,'activo',True),codigo=getattr(u,'codigo',None),codigo_visible=getattr(u,'codigo_visible',None),caduca=getattr(u,'caduca',0),intentos_codigo=getattr(u,'intentos_codigo',0),disponibilidad=getattr(u,'disponibilidad',[]),franjas=getattr(u,'franjas',[]),academicos=getattr(u,'academicos',[]),area_academica=getattr(u,'area_academica',None),habilitado_sin_clave=getattr(u,'habilitado_sin_clave',False),temporal_visible=getattr(u,'temporal_visible',None),cambio_obligatorio=getattr(u,'cambio_obligatorio',False)) for u in s.usuarios],materias=[vars(x) for x in s.materias],aulas=[vars(x) for x in s.aulas],paralelos=[vars(x) for x in s.paralelos],horario=[A.adaptar_asignacion(x) for x in s.horario_actual.preasignaciones],periodo=s.horario_actual.periodo,solicitudes=[dict(id=x.id,usuario=x.estudiante.id,motivo=x.motivo,estado=x.estado,extra={k:v for k,v in vars(x).items() if k not in ('id','estudiante','motivo','estado')}) for x in s.solicitudes],auditoria=getattr(s,'auditoria',[]),notificaciones=getattr(s,'notificaciones',[]),planes=getattr(s,'planes',[]),publicado=getattr(s,'publicado',False))
        # Gestiona el recurso mediante un contexto para asegurar su salida.
        with closing(sqlite3.connect(self.path)) as c, c:
            # Decisión: ejecuta este bloque si se cumple self.ambito is None.
            if self.ambito is None: c.execute('INSERT OR REPLACE INTO estado VALUES(1,?)',(json.dumps(data,ensure_ascii=False),))
            else: c.execute('INSERT OR REPLACE INTO instituciones VALUES(?,?)',(self.ambito,json.dumps(data,ensure_ascii=False)))
    # IMPLEMENTACIÓN: POO: Contrato de persistencia
    # Operación de carga definida por IPersistencia.
    # Implementa o declara la recuperación del estado persistido.
    def cargar_datos(self,s):
        # Gestiona el recurso mediante un contexto para asegurar su salida.
        with closing(sqlite3.connect(self.path)) as c, c: row=(c.execute('SELECT datos FROM estado WHERE id=1') if self.ambito is None else c.execute('SELECT datos FROM instituciones WHERE id=?',(self.ambito,))).fetchone()
        # Decisión: ejecuta este bloque si se cumple not row.
        if not row:
            # Decisión: ejecuta este bloque si se cumple self.legacy and self.legacy.cargar_datos(s).
            if self.legacy and self.legacy.cargar_datos(s): self.guardar_datos(s); return True
            return False
        d=json.loads(row[0]); s.centro=d.get('centro',{}); s.materias=[Materia(**x) for x in d['materias']]; s.aulas=[Aula(**x) for x in d['aulas']]; s.paralelos=[Paralelo(**x) for x in d['paralelos']]
        p={x.id:x for x in s.paralelos}; m={x.id:x for x in s.materias}; a={x.id:x for x in s.aulas}; s.usuarios=[]
        # Recorre d['usuarios'] y procesa cada elemento.
        for x in d['usuarios']:
            if x['rol'].lower()=='director': continue  # Rol retirado; conservar los demás registros.
            u=obtener_fabrica(x['rol']).crear_usuario(x['id'],x['nombre'],x['apellido'],x['correo'],x['contrasena'],paralelo=p.get(x['paralelo_id']))
            # Recorre ('bloqueado', 'cedula', 'activo', 'codigo', 'codigo_visible', 'caduca', 'intentos_codigo', '... y procesa cada elemento.
            for k in ('bloqueado','estado_restriccion','cedula','activo','codigo','codigo_visible','caduca','intentos_codigo','disponibilidad','franjas','academicos','area_academica','habilitado_sin_clave','temporal_visible','cambio_obligatorio'): setattr(u,k,x.get(k,getattr(u,k,None)))
            s.usuarios.append(u)
        u={x.id:x for x in s.usuarios}; s.horario_actual=Horario(1,d['periodo'])
        # Recorre d['horario'] y procesa cada elemento.
        for x in d['horario']: s.horario_actual.preasignaciones.append(PreAsignacion(x['id'],m[x['materia_id']],a[x['aula_id']],p[x['paralelo_id']],u.get(x['docente_id']),FranjaHoraria(x['dia'],x['hora_inicio'],x['hora_fin']), x.get("inscritos")))
        s.solicitudes=[]
        # Recorre d['solicitudes'] y procesa cada elemento.
        for x in d['solicitudes']:
            if x['usuario'] not in u: continue
            r=Solicitud(x['id'],u[x['usuario']],x['motivo']); r.estado=x['estado']; vars(r).update(x['extra']); s.solicitudes.append(r)
        # Recorre ('auditoria', 'notificaciones', 'planes', 'publicado') y procesa cada elemento.
        for k in ('auditoria','notificaciones','planes','publicado'): setattr(s,k,d.get(k,False if k=='publicado' else []))
        return True