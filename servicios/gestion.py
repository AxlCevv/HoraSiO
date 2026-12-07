# Reglas de negocio y coordinación de operaciones.
from functools import singledispatchmethod
import secrets,hashlib,time
from datetime import datetime, date
from modelos.entidades import Solicitud, Materia,Aula,Paralelo
from modelos.horarios import PreAsignacion,FranjaHoraria,Horario,minutos
from patrones.factory import obtener_fabrica
from patrones.comportamiento import EventoHorario
from modelos.usuarios import Usuario
DIAS=['Lunes','Martes','Miércoles','Jueves','Viernes']
# Operación de ahora: utiliza el estado o los datos del contexto actual.
def ahora(): return datetime.now().isoformat(timespec='seconds')
# Operación de nuevo id: recibe xs.
def nuevo_id(xs): return max((x.id for x in xs),default=0)+1
# IMPLEMENTACIÓN: ARQUITECTURA: Capa de servicios
# Centraliza reglas de negocio y permisos, separadas de la interfaz gráfica.
# Centraliza las reglas de negocio; recibe el contexto académico sobre el que opera.
class Servicio:
    # IMPLEMENTACIÓN: POO: Constructor
    # Inicializa el estado de la instancia.
    # Inicializa los atributos y dependencias de esta instancia.
    def __init__(self,s):
        self.s=s
        # Recorre ('auditoria', 'notificaciones', 'planes') y procesa cada elemento.
        for k in ('auditoria','notificaciones','planes'):
            # Decisión: ejecuta este bloque si se cumple not hasattr(s, k).
            if not hasattr(s,k): setattr(s,k,[])
        # Decisión: ejecuta este bloque si se cumple not hasattr(s, 'publicado').
        if not hasattr(s,'publicado'): s.publicado=False
    # Comprueba que el usuario tiene un rol autorizado para la operación.
    def permiso(self,u,*roles):
        # Decisión: ejecuta este bloque si se cumple u not in self.s.usuarios or getattr(u, 'bloqueado', False) or (not getattr(u, 'activo', True....
        if not any(x is u for x in self.s.usuarios) or getattr(u,'bloqueado',False) or not getattr(u,'activo',True) or u.rol not in roles: raise ValueError('Acceso denegado')
    # Registra o persiste los cambios de la operación actual.
    def guardar(self,u,accion, sesiones=None):
        n = len(self.s.notificaciones)
        try:
            if sesiones is not None:
                destinatarios = {u.id}
                for sesion in sesiones:
                    for cuenta in self.s.usuarios:
                        if not getattr(cuenta, 'activo', True) or getattr(cuenta, 'bloqueado', False):
                            continue
                        paralelo = getattr(cuenta, 'paralelo', None)
                        if (cuenta.rol == 'Docente' and sesion.docente is cuenta) or (
                            cuenta.rol == 'Estudiante' and paralelo and paralelo.id == sesion.paralelo.id
                        ):
                            destinatarios.add(cuenta.id)
                evento = EventoHorario(sorted(destinatarios), ahora(), accion + '. Consulte su horario actualizado.')
                self.s.notificador.notificar(evento)
            self.s.auditoria.append([ahora(),u.id,accion]); self.s.guardar_estado()
        except Exception:
            del self.s.notificaciones[n:]
            raise
        if hasattr(self.s,'directorio') and self.s is not self.s.directorio.base: self.s.directorio.base.guardar_estado()

    def avisos_usuario(self,u):
        self.permiso(u,'Administrador','Coordinador','Docente','Estudiante')
        return [(fecha,mensaje) for uid,fecha,mensaje in reversed(self.s.notificaciones) if uid == u.id]
    # Operación de buscar: recibe xs, id.
    def buscar(self,xs,id):
        return next((x for x in xs if x.id==int(str(id).split(" | ")[0])),None) or self.error('ID inexistente')
    # FUNDAMENTOS DE POO: Sobrecarga de métodos por tipo (despacho simple).
    # Python selecciona la implementación según el tipo del identificador.
    # Localiza una cuenta mediante los criterios de búsqueda admitidos.
    @singledispatchmethod
    def buscar_usuario(self, dato):
        raise TypeError('Identificador de usuario no admitido')

    # Operación de buscar usuario id: recibe dato.
    @buscar_usuario.register(int)
    def _buscar_usuario_id(self, dato):
        return next((x for x in self.s.usuarios if x.id == dato), None)

    # Operación de buscar usuario texto: recibe dato.
    @buscar_usuario.register(str)
    def _buscar_usuario_texto(self, dato):
        dato = dato.strip().lower()
        # Decisión: ejecuta este bloque si se cumple not dato.
        if not dato:
            return None
        return next((x for x in self.s.usuarios if x.correo == dato or getattr(x, 'cedula', None) == dato), None)

    # Operación de error: recibe msg.
    def error(self,msg): raise ValueError(msg)
    # Comprueba la cédula y su disponibilidad según las reglas del servicio.
    def validar_cedula(self,cedula,usuario=None):
        # Decisión: ejecuta este bloque si se cumple cedula is None.
        if cedula is None: return None
        cedula=str(cedula).strip()
        # Decisión: ejecuta este bloque si se cumple len(cedula) != 10 or not cedula.isascii() or (not cedula.isdigit()).
        if len(cedula)!=10 or not cedula.isascii() or not cedula.isdigit(): self.error("La cédula debe tener 10 dígitos")
        # Decisión: ejecuta este bloque si se cumple any((x is not usuario and getattr(x, 'cedula', None) == cedula for x in self.s.usuarios)).
        if any(x is not usuario and getattr(x,"cedula",None)==cedula for x in self.s.usuarios): self.error("Cédula duplicada")
        return cedula
    # Operación de estudiante por cedula: recibe u, cedula.
    def estudiante_por_cedula(self,u,cedula):
        self.permiso(u,"Coordinador")
        return next((x for x in self.s.usuarios if x.rol=="Estudiante" and getattr(x,"cedula",None)==cedula.strip()),None) or self.error("Estudiante no encontrado")
    # Genera un código individual para la cuenta.
    def nuevo_codigo(self,u):
        usados={getattr(x,'codigo',None) for x in self.s.usuarios if x is not u}
        # Repite el bloque mientras se cumpla True.
        while True:
            token=f"{secrets.randbelow(1000000):06d}"; digest=hashlib.sha256(token.encode()).hexdigest()
            # Decisión: ejecuta este bloque si se cumple digest not in usados and (not hasattr(self.s, 'directorio') or self.s.directorio.identidad_d....
            if digest not in usados and (not hasattr(self.s,'directorio') or self.s.directorio.identidad_disponible(self.s,codigo=digest)): return token
    # Emite un código de activación desde una operación administrativa.
    def codigo(self,admin,u):
        self.permiso(admin,'Administrador','Coordinador')
        # Decisión: ejecuta este bloque si se cumple u not in self.s.usuarios or u.rol not in ('Docente', 'Estudiante').
        if u not in self.s.usuarios or u.rol not in ('Docente','Estudiante'): self.error('Rol no activable')
        # Evita códigos individuales duplicados entre cuentas pendientes.
        usados={getattr(x,'codigo',None) for x in self.s.usuarios if x is not u}
        # Repite el bloque mientras se cumpla True.
        while True:
            token=f"{secrets.randbelow(1000000):06d}"
            # Decisión: ejecuta este bloque si se cumple hashlib.sha256(token.encode()).hexdigest() not in usados and (not hasattr(self.s, 'directori....
            if hashlib.sha256(token.encode()).hexdigest() not in usados and (not hasattr(self.s,"directorio") or self.s.directorio.identidad_disponible(self.s,codigo=hashlib.sha256(token.encode()).hexdigest())): break
        u.intentos_codigo=0; u.codigo_visible=token; u.codigo=hashlib.sha256(token.encode()).hexdigest(); u.caduca=time.time()+86400; u.activo=False; u.habilitado_sin_clave=False; u.cambio_obligatorio=False; u.temporal_visible=None; self.guardar(admin,'Código emitido'); return token
    # IMPLEMENTACIÓN: PATRÓN CREACIONAL: Factory Method
    # Utiliza la fábrica correspondiente al rol.
    # Valida los datos y crea una cuenta del rol solicitado.
    def registrar(self,admin,nombre,apellido,correo,rol,cedula=None,academicos=None,paralelo=None,temporal=None):
        self.permiso(admin,'Administrador','Coordinador'); correo=correo.strip().lower()
        # Decisión: ejecuta este bloque si se cumple rol not in ('Docente', 'Estudiante', 'Coordinador') or any((x.correo == correo for x in self....
        if (admin.rol=='Administrador' and rol!='Coordinador') or (admin.rol=='Coordinador' and rol!='Docente'): self.error('Rol no autorizado para registrar esta cuenta')
        if not nombre.strip() or not apellido.strip() or correo.count('@')!=1 or not all(correo.split('@')) or any(c.isspace() for c in correo): self.error('Datos inválidos')
        if rol not in ('Docente','Estudiante','Coordinador') or any(x.correo==correo for x in self.s.usuarios): self.error('Rol o correo duplicado/inválido')
        cedula=self.validar_cedula(cedula)
        # Decisión: ejecuta este bloque si se cumple hasattr(self.s, 'directorio') and (not self.s.directorio.identidad_disponible(self.s, correo....
        if hasattr(self.s,"directorio") and not self.s.directorio.identidad_disponible(self.s,correo,cedula): self.error("Identificación ya registrada en otra institución")
        from servicios.academico import perfil
        datos=perfil(self.s,rol,academicos) if rol!='Coordinador' else []
        u=obtener_fabrica(rol).crear_usuario(nuevo_id(self.s.usuarios),nombre,apellido,correo,secrets.token_urlsafe(24),paralelo=None); u.cedula=cedula; u.academicos=datos
        # Decisión: ejecuta este bloque si se cumple paralelo is not None.
        if paralelo is not None:
            # Decisión: ejecuta este bloque si se cumple rol != 'Estudiante'.
            if rol!='Estudiante': self.error('Paralelo solo para estudiantes')
            self.validar_paralelo(u,paralelo); u._paralelo=paralelo
        if rol=='Coordinador':
            # SRP: el coordinador comparte el generador institucional del docente.
            temporal=self.generar_temporal()
        if rol=='Docente' and temporal is None: temporal=self.generar_temporal()
        if rol=='Docente' and len(temporal)<5: self.error('Establezca una contraseña temporal de al menos 5 caracteres')
        self.s.usuarios.append(u)
        # Decisión: ejecuta este bloque si se cumple rol == 'Coordinador'.
        if rol=='Coordinador':
            u._contrasena=Usuario._hash(temporal); u.temporal_visible=temporal; u.activo=True; u.cambio_obligatorio=True; self.guardar(admin,'Coordinador registrado'); return 'Contraseña inicial: '+temporal
        # Credenciales diferenciadas: el estudiante activa por institución; el docente usa clave temporal.
        u.codigo=None; u.codigo_visible=None; u.caduca=0; u.intentos_codigo=0
        u.activo=rol=='Docente'; u.cambio_obligatorio=rol=='Docente'
        if rol=='Docente': u._contrasena=Usuario._hash(temporal); u.temporal_visible=temporal
        self.guardar(admin,'Usuario registrado'); return 'Registrado'
    # Comprueba la vigencia y correspondencia del código con la cuenta.
    def validar_codigo(self,correo,token,rol=None):
        u=next((x for x in self.s.usuarios if x.correo==correo.strip().lower()),None)
        # Decisión: ejecuta este bloque si se cumple not u or getattr(u, 'bloqueado', False) or u.rol not in ('Docente', 'Estudiante') or (rol an....
        if not u or getattr(u,'bloqueado',False) or u.rol not in ('Docente','Estudiante') or (rol and u.rol!=rol) or getattr(u,'activo',True) or not getattr(u,'codigo',None) or (getattr(u,'caduca',0) or 0)<time.time() or (getattr(u,'intentos_codigo',0) or 0)>=5: self.error('Código inválido, vencido o bloqueado')
        # Decisión: ejecuta este bloque si se cumple not secrets.compare_digest(u.codigo, hashlib.sha256(token.strip().encode()).hexdigest()).
        if not secrets.compare_digest(u.codigo,hashlib.sha256(token.strip().encode()).hexdigest()):
            u.intentos_codigo=(getattr(u,'intentos_codigo',0) or 0)+1; self.s.guardar_estado(); self.error('Código incorrecto; máximo 5 intentos')
        return u
    # SOLID: responsabilidad única; emisión de credenciales institucionales.
    # Genera los códigos institucionales para los roles académicos.
    def codigos_institucion(self, admin, coordinador, codigo):
        self.permiso(admin,'Administrador')
        if coordinador not in self.s.usuarios or coordinador.rol!='Coordinador' or getattr(coordinador,'bloqueado',False): self.error('Seleccione un coordinador activo')
        codigo=codigo.strip()
        if len(codigo)<6: self.error('Código de al menos 6 caracteres')
        self.s.centro['coordinador_id']=coordinador.id
        self.s.centro['codigos_acceso']={'Estudiante':codigo}
        self.guardar(admin,'Código institucional establecido')
        return self.s.centro['codigos_acceso']

    # Gestiona la operación de validar estudiante.
    def validar_estudiante(self, correo, codigo):
        u=next((x for x in self.s.usuarios if x.correo==correo.strip().lower() and x.rol=='Estudiante'),None)
        if not u or u.activo or getattr(u,'bloqueado',False) or (getattr(u,'intentos_codigo',0) or 0)>=5: self.error('Cuenta no disponible para activación')
        esperado=self.s.centro.get('codigos_acceso',{}).get('Estudiante','')
        if not esperado or not secrets.compare_digest(esperado,codigo.strip()):
            u.intentos_codigo=(getattr(u,'intentos_codigo',0) or 0)+1; self.s.guardar_estado(); self.error('Código incorrecto')
        return u

    # Gestiona la operación de activar estudiante.
    def activar_estudiante(self, correo, codigo, clave):
        u=self.validar_estudiante(correo,codigo)
        if len(clave)<6: self.error('Contraseña de al menos 6 caracteres')
        u._contrasena=Usuario._hash(clave); u.activo=True; u.habilitado_sin_clave=False; u.codigo=None; u.codigo_visible=None; u.intentos_codigo=0
        self.guardar(u,'Cuenta estudiantil activada'); return u

    # Gestiona la operación de estado usuario.
    def estado_usuario(self,u):
        if getattr(u,'bloqueado',False): return getattr(u,'estado_restriccion',None) or 'Inactivo'
        return 'Activo' if getattr(u,'activo',True) or getattr(u,'habilitado_sin_clave',False) else 'Pendiente'

    # Gestiona la operación de estados lote.
    def estados_lote(self,actor,usuarios,estado):
        self.permiso(actor,'Coordinador','Administrador')
        if estado not in ('Activo','Pendiente','Inactivo','Bloqueado') or not usuarios or any(u not in self.s.usuarios or u.rol not in ('Docente','Estudiante') for u in usuarios): self.error('Selección o estado inválido')
        for u in usuarios:
            u.bloqueado=estado in ('Inactivo','Bloqueado'); u.estado_restriccion=estado if u.bloqueado else None
            if estado=='Activo':
                if u.rol=='Docente': u.activo=True
                u.habilitado_sin_clave=not u.activo; u.intentos_codigo=0
            elif estado=='Pendiente':
                u.activo=False; u.habilitado_sin_clave=False; u.intentos_codigo=0
                # Conservar la credencial al cambiar el estado; no destruir contraseñas.
                u.cambio_obligatorio=getattr(u,'cambio_obligatorio',False)
        self.guardar(actor,'Estados actualizados: '+estado)

    # SRP: genera credenciales individuales a partir del contexto institucional.
    def generar_temporal(self):
        from servicios.credenciales import codigo_institucional
        return codigo_institucional(self.s.centro.get('nombre','HoraSiO'),self.s.horario_actual.periodo)

    # Gestiona la operación de estado clave.
    def estado_clave(self,u):
        if getattr(u,'cambio_obligatorio',False): return getattr(u,'temporal_visible',None) or 'Temporal (no disponible)'
        return 'Establecida' if getattr(u,'activo',True) else 'Sin establecer'

    # Gestiona la operación de clave docente.
    def clave_docente(self,actor,u,clave=None):
        if clave is None: clave=self.generar_temporal()
        self.permiso(actor,'Coordinador')
        if u not in self.s.usuarios or u.rol!='Docente' or len(clave)<5: self.error('Docente o contraseña inválidos')
        u._contrasena=Usuario._hash(clave); u.activo=True; u.cambio_obligatorio=True; u.codigo=None; u.codigo_visible=None; u.temporal_visible=clave
        self.guardar(actor,'Contraseña temporal establecida')

    # Resuelve el acceso mediante código y aplica las validaciones correspondientes.
    def acceso_codigo(self, rol, token):
        # SOLID: responsabilidad única; valida identidad individual y rol.
        # El centro educativo es el contexto único de esta base SQLite.
        individual=token.strip()
        # Decisión: ejecuta este bloque si se cumple rol not in ('Estudiante', 'Docente').
        if rol not in ('Estudiante','Docente'): self.error('Seleccione Estudiante o Docente')
        # Compatibilidad con códigos compuestos de versiones anteriores.
        # Decisión: ejecuta este bloque si se cumple ':' in individual.
        if ':' in individual:
            institucional, individual=individual.split(':',1)
            esperado=getattr(self.s,'centro',{}).get('codigos_acceso',{}).get(rol)
            # Decisión: ejecuta este bloque si se cumple not esperado or not secrets.compare_digest(esperado, institucional).
            if not esperado or not secrets.compare_digest(esperado,institucional): self.error('Código institucional incorrecto')
        u=self.validar_codigo_solo(individual)
        # Decisión: ejecuta este bloque si se cumple u.rol != rol.
        if u.rol!=rol: self.error('Código no corresponde al rol')
        # Decisión: ejecuta este bloque si se cumple not getattr(u, 'habilitado_sin_clave', False).
        if not getattr(u,'habilitado_sin_clave',False): self.error('Cuenta pendiente: solicite activación al administrador')
        return u,individual

    # Localiza una cuenta mediante el código individual y comprueba su validez.
    def validar_codigo_solo(self,token):
        token=token.strip()
        # Decisión: ejecuta este bloque si se cumple len(token) != 6 or not token.isascii() or (not token.isdigit()).
        if len(token)!=6 or not token.isascii() or not token.isdigit(): self.error('Ingrese un código de seis dígitos')
        digest=hashlib.sha256(token.encode()).hexdigest()
        candidatos=[u for u in self.s.usuarios if u.rol in ('Docente','Estudiante') and not getattr(u,'activo',True) and not getattr(u,'bloqueado',False) and (getattr(u,'caduca',0) or 0)>=time.time() and (getattr(u,'intentos_codigo',0) or 0)<5 and secrets.compare_digest(getattr(u,'codigo',None) or '',digest)]
        # Decisión: ejecuta este bloque si se cumple len(candidatos) != 1.
        if len(candidatos)!=1: self.error('Código inválido, vencido o duplicado. Solicite otro al administrador')
        u=candidatos[0]
        return self.validar_codigo(u.correo,token,u.rol)
    # Establece la contraseña inicial y completa la activación de la cuenta.
    def activar(self,correo,token,password,rol=None):
        u=self.validar_codigo(correo,token,rol)
        # Decisión: ejecuta este bloque si se cumple len(password) < 6.
        if len(password)<6: self.error('Mínimo 6 caracteres')
        u._contrasena=Usuario._hash(password); u.activo=True; u.habilitado_sin_clave=False; u.codigo=None; u.codigo_visible=None; u.caduca=0; self.guardar(u,'Cuenta activada')
    # Aplica la suspensión administrativa de una cuenta.
    def suspender(self,admin,u):
        self.permiso(admin,'Administrador')
        # Decisión: ejecuta este bloque si se cumple u.rol == 'Administrador'.
        if u.rol=='Administrador': self.error('No se puede suspender administrador')
        u.bloqueado=True; self.guardar(admin,'Cuenta suspendida')
    # Gestiona el registro de un recurso académico según su tipo.
    def catalogo(self,u,tipo,campos):
        self.permiso(u,'Coordinador'); s=self.s
        campos=[str(x).strip() for x in campos]
        if not all(campos): self.error('Complete todos los campos')
        if tipo=='Materia':
            xs=s.materias; obj=Materia(nuevo_id(xs),campos[0],campos[1],int(campos[2]),campos[3]); valido=obj.horas_semanales>0 and not any(x.codigo.casefold()==obj.codigo.casefold() for x in xs)
        elif tipo=='Aula':
            xs=s.aulas; obj=Aula(nuevo_id(xs),campos[0],int(campos[1]),campos[2]); valido=obj.capacidad>0 and not any(str(x.numero).casefold()==str(obj.numero).casefold() for x in xs)
        elif tipo=='Paralelo':
            xs=s.paralelos; obj=Paralelo(nuevo_id(xs),campos[0],campos[1]); valido=not any(x.nombre.casefold()==obj.nombre.casefold() and x.nivel==obj.nivel for x in xs)
            if obj.nivel not in s.centro.get('academicos',[]): self.error('Nivel no configurado en Gestión institucional')
        else: self.error('Tipo de recurso inválido')
        if not valido: self.error('Datos inválidos o duplicados')
        xs.append(obj)
        try: self.guardar(u,'Alta '+tipo)
        except Exception: xs.remove(obj); raise
        return obj
    # SRP: catálogo consultable por área, independiente de la inscripción actual.
    def niveles_estudiante(self,u):
        self.permiso(u,'Estudiante')
        from servicios.academico import separar_nivel
        centro=self.s.centro; tipo=centro.get('tipo')
        from servicios.academico import clave_academica
        perfiles=getattr(u,'academicos',[]) or []
        if isinstance(perfiles,str): perfiles=[perfiles]
        perfiles=list(perfiles)
        if u.paralelo: perfiles.append(u.paralelo.nivel)
        catalogo=list(dict.fromkeys((centro.get('academicos') or [])+(centro.get('niveles') or [])+[p.nivel for p in self.s.paralelos]))
        if tipo=='Colegio general': return catalogo
        def area(n): return clave_academica(separar_nivel(n,tipo)[0])
        areas_catalogo={area(n) for n in catalogo if area(n)!=clave_academica('Sin área')}
        explicita=clave_academica(getattr(u,'area_academica',None))
        areas={explicita} if explicita else {area(n) for n in perfiles if area(n) in areas_catalogo}
        # Compatibilidad con perfiles antiguos que guardaban únicamente la carrera.
        if not explicita:
            areas.update(clave_academica(n) for n in perfiles if clave_academica(n) in areas_catalogo)
        # Solo recuperar automáticamente si no existe ambigüedad ni evidencia contradictoria.
        if not areas and not perfiles and len(areas_catalogo)==1:
            areas=areas_catalogo
        claves={clave_academica(n) for n in perfiles}
        return [n for n in catalogo if area(n) in areas or (not explicita and clave_academica(n) in claves)]

    def niveles_con_horario_estudiante(self,u):
        # SRP: la oferta real, no el catálogo teórico, alimenta la selección inicial.
        niveles=self.niveles_estudiante(u)
        disponibles={x.paralelo.nivel for x in self.s.horario_actual.preasignaciones}
        return [n for n in niveles if n in disponibles]

    def aviso_oferta_estudiante(self,u):
        area=getattr(u,'area_academica',None) or 'perfil académico'
        if not self.niveles_con_horario_estudiante(u):
            return f'No hay horarios planificados para {area}. Verifique el código de su carrera o consulte al coordinador.'
        return ''

    def sesiones_consulta_estudiante(self,u,nivel=None,nombre=None):
        grupos=self.filtrar_paralelos_estudiante(u,nivel,nombre)
        ids={p.id for p in grupos}
        return [x for x in self.s.horario_actual.preasignaciones if x.paralelo.id in ids]

    def paralelos_estudiante(self,u,est):
        self.permiso(u,'Estudiante')
        if u is not est: self.error('Acceso denegado')
        niveles=self.niveles_estudiante(est)
        return [p for p in self.s.paralelos if p.nivel in niveles and any(x.paralelo.id==p.id for x in self.s.horario_actual.preasignaciones)]

    def filtrar_paralelos_estudiante(self,u,nivel=None,nombre=None):
        return [p for p in self.paralelos_estudiante(u,u) if (nivel is None or p.nivel==nivel) and (nombre is None or p.nombre==nombre)]

    # Vincula al estudiante con el paralelo seleccionado.
    def asignar_horario_estudiante(self,u,est,p):
        self.permiso(u,'Estudiante')
        if u is not est: self.error('Solo puede seleccionar su propio paralelo')
        # Decisión: ejecuta este bloque si se cumple est not in self.s.usuarios or p not in self.s.paralelos or est.rol != 'Estudiante'.
        if est not in self.s.usuarios or p not in self.s.paralelos or est.rol!='Estudiante': self.error('Seleccione estudiante')
        # Selección autónoma: los cupos y la compatibilidad sustituyen los permisos temporales.
        if p not in self.paralelos_estudiante(u,est): self.error('Paralelo no disponible')
        self.validar_paralelo(est,p)
        est._paralelo=p; self.guardar(u,'Horario estudiantil asignado')
    # Comprueba la compatibilidad académica del paralelo.
    def validar_paralelo(self,est,p):
        # Decisión: ejecuta este bloque si se cumple p not in self.s.paralelos.
        if p not in self.s.paralelos: self.error('Paralelo inexistente')
        if p.nivel not in self.niveles_estudiante(est): self.error('Nivel no compatible con su perfil académico')
        if not any(a.paralelo==p for a in self.s.horario_actual.preasignaciones): self.error('Este paralelo todavía no tiene horarios planificados')
        n=sum(x.rol=='Estudiante' and x is not est and x.paralelo==p for x in self.s.usuarios)+1
        # Decisión: ejecuta este bloque si se cumple any((a.paralelo == p and a.aula.capacidad < n for a in self.s.horario_actual.preasignaciones)).
        if any(a.paralelo==p and min(a.aula.capacidad,a.inscritos if a.inscritos is not None else a.aula.capacidad)<n for a in self.s.horario_actual.preasignaciones): self.error('Capacidad insuficiente')
        # Recorre self.s.horario_actual.preasignaciones y procesa cada elemento.
        for a in self.s.horario_actual.preasignaciones:
            # Decisión: ejecuta este bloque si se cumple a.paralelo == p.
            if a.paralelo==p: self.validar_disponibilidad(est,a.franja)
    # Obtiene las opciones de destino para las solicitudes del estudiante.
    def destinos_estudiante(self,u):
        self.permiso(u,'Estudiante')
        return [p for p in self.s.paralelos if u.paralelo and p!=u.paralelo and p.nivel==u.paralelo.nivel]
    # Recupera las sesiones correspondientes al estudiante.
    def sesiones_estudiante(self,est):
        # Decisión: ejecuta este bloque si se cumple hasattr(self.s, 'directorio') and est not in self.s.usuarios.
        if hasattr(self.s,"directorio") and est not in self.s.usuarios: self.error("Usuario de otra institución")
        p=getattr(est,'paralelo',None)
        return [x for x in self.s.horario_actual.preasignaciones if p and x.paralelo.id==p.id]
    # Obtiene opciones de destino para cambios de asignación docente.
    def destinos_docente(self,u,a):
        # Decisión: ejecuta este bloque si se cumple a.docente != u.
        if a.docente!=u: return []
        h=self.s.horario_actual; resultado=[]
        # Recorre h.preasignaciones y procesa cada elemento.
        for b in h.preasignaciones:
            # Decisión: ejecuta este bloque si se cumple b.docente or b.materia.id != a.materia.id or b.paralelo.nivel != a.paralelo.nivel or (b.para....
            if b.docente or b.materia.id!=a.materia.id or b.paralelo.nivel!=a.paralelo.nivel or b.paralelo.id==a.paralelo.id: continue
            prueba=Horario(h.id,h.periodo)
            prueba.preasignaciones=[x for x in h.preasignaciones if x is not a and x is not b]
            # Intenta la operación y aplica el manejo de excepciones definido abajo.
            try: self.validar_clase(PreAsignacion(b.id,b.materia,b.aula,b.paralelo,u,b.franja),prueba)
            except ValueError: continue
            resultado.append(b)
        return resultado
    # Comprueba las solicitudes pendientes relacionadas con el origen.
    def solicitud_pendiente(self,u,origen):
        return any(r.estado in ('Pendiente','En revisión') and r.estudiante==u and getattr(r,'origen',None)==origen for r in self.s.solicitudes)
    # Prepara la información descriptiva de una solicitud.
    def detalle_solicitud(self,r):
        a=next((x for x in self.s.horario_actual.preasignaciones if x.id==getattr(r,'origen',None)),None)
        p=next((x for x in self.s.paralelos if x.id==getattr(r,'destino',None)),None)
        retiro=getattr(r,'tipo',None)=='retiro'
        return ('Retiro' if retiro else 'Cambio de paralelo',getattr(r,'materia_nombre',None) or (a.materia.nombre if a else ('—' if r.estudiante.rol=='Estudiante' else getattr(r,'detalle','Asignatura no disponible'))),getattr(r,'nivel_origen',None) or (a.paralelo.nivel if a else (p.nivel if p else '—')),getattr(r,'paralelo_origen',None) or (a.paralelo.nombre if a else '—'),'—' if retiro else (getattr(r,'paralelo_destino',None) or (p.nombre if p else 'Destino no disponible')))
    # Registra una petición de retiro de una asignación.
    def solicitar_retiro(self,u,origen,motivo):
        self.permiso(u,'Docente')
        a=self.buscar(self.s.horario_actual.preasignaciones,origen)
        # Decisión: ejecuta este bloque si se cumple a.docente != u or not motivo.strip().
        if a.docente!=u or not motivo.strip(): self.error('Seleccione una clase propia e indique el motivo')
        # Decisión: ejecuta este bloque si se cumple self.solicitud_pendiente(u, a.id).
        if self.solicitud_pendiente(u,a.id): self.error('Ya existe una solicitud pendiente')
        r=Solicitud(nuevo_id(self.s.solicitudes),u,motivo); r.tipo='retiro'; r.materia_nombre=a.materia.nombre; r.nivel_origen=a.paralelo.nivel; r.paralelo_origen=a.paralelo.nombre; r.origen=a.id; r.destino=None; r.detalle=f'{a.materia.nombre} / {a.paralelo.nivel} / {a.paralelo.nombre} / {a.franja.dia} {a.franja.horaInicio}'; r.fecha=ahora(); self.s.solicitudes.append(r)
        # Recorre self.s.usuarios y procesa cada elemento.
        for x in self.s.usuarios:
            # Decisión: ejecuta este bloque si se cumple x.rol == 'Coordinador'.
            if x.rol=='Coordinador': self.s.notificaciones.append([x.id,ahora(),f'Solicitud #{r.id} pendiente'])
        self.guardar(u,'Solicitud de retiro enviada')
    # Retira la vinculación docente de una sesión.
    def retirar_docente(self,u,a):
        self.permiso(u,'Coordinador')
        # Decisión: ejecuta este bloque si se cumple a not in self.s.horario_actual.preasignaciones or not a.docente.
        if a not in self.s.horario_actual.preasignaciones or not a.docente: self.error('Seleccione una sesión con docente')
        self.editar_clase(u,a,a.materia,a.aula,a.paralelo,None,a.franja.dia,a.franja.horaInicio,a.franja.horaFin)
    # Confirma la asignación horaria del estudiante.
    def confirmar_horario_estudiante(self,u,est):
        self.permiso(u,'Coordinador')
        # Decisión: ejecuta este bloque si se cumple not est.paralelo.
        if not est.paralelo: self.error('El estudiante no tiene paralelo registrado')
        # Decisión: ejecuta este bloque si se cumple not self.sesiones_estudiante(est).
        if not self.sesiones_estudiante(est): self.error('No hay sesiones para el paralelo')
        self.asignar_horario_estudiante(u,est,est.paralelo)
    # Crea una solicitud académica con motivo y destino.
    def solicitud(self,u,destino,motivo,origen=None,sesion_destino=None):
        self.permiso(u,'Docente'); self.buscar(self.s.paralelos,destino)
        # Decisión: ejecuta este bloque si se cumple not motivo.strip().
        if not motivo.strip(): self.error('Motivo obligatorio')
        p=self.buscar(self.s.paralelos,destino)
        # Decisión: ejecuta este bloque si se cumple u.rol == 'Estudiante'.
        if u.rol=='Estudiante':
            # Decisión: ejecuta este bloque si se cumple self.solicitud_pendiente(u, None).
            if self.solicitud_pendiente(u,None): self.error('Ya existe una solicitud pendiente')
            # Decisión: ejecuta este bloque si se cumple p not in self.destinos_estudiante(u).
            if p not in self.destinos_estudiante(u): self.error('Seleccione otro paralelo del mismo nivel')
            self.validar_paralelo(u,p)
        # Decisión: ejecuta este bloque si se cumple u.rol == 'Docente'.
        if u.rol=='Docente':
            a=self.buscar(self.s.horario_actual.preasignaciones,origen)
            # Decisión: ejecuta este bloque si se cumple a.docente != u.
            if a.docente!=u: self.error('Clase no pertenece al docente')
            # Decisión: ejecuta este bloque si se cumple self.solicitud_pendiente(u, a.id).
            if self.solicitud_pendiente(u,a.id): self.error('Ya existe una solicitud pendiente para esta asignación')
            candidatos=[b for b in self.destinos_docente(u,a) if b.paralelo.id==p.id and (sesion_destino is None or b.id==sesion_destino)]
            # Decisión: ejecuta este bloque si se cumple len(candidatos) != 1.
            if len(candidatos)!=1: self.error('Seleccione una sesión destino compatible y sin docente')
            b=candidatos[0]
        r=Solicitud(nuevo_id(self.s.solicitudes),u,motivo); r.destino=int(str(destino).split(" | ")[0]); r.origen=int(str(origen).split(" | ")[0]) if origen else None; r.fecha=ahora(); r.tipo='cambio'; r.paralelo_destino=p.nombre; r.nivel_origen=p.nivel
        # Decisión: ejecuta este bloque si se cumple u.rol == 'Docente'.
        if u.rol=='Docente': r.materia_nombre=a.materia.nombre; r.paralelo_origen=a.paralelo.nombre; r.sesion_destino=b.id
        else: r.paralelo_origen=u.paralelo.nombre if u.paralelo else '—'
        self.s.solicitudes.append(r)
        # Recorre self.s.usuarios y procesa cada elemento.
        for x in self.s.usuarios:
            # Decisión: ejecuta este bloque si se cumple x.rol == 'Coordinador'.
            if x.rol=='Coordinador': self.s.notificaciones.append([x.id,ahora(),f'Solicitud #{r.id} pendiente'])
        self.guardar(u,'Solicitud enviada')
    # Procesa la aprobación o rechazo de una solicitud.
    def resolver(self,u,r,aprobar,respuesta):
        self.permiso(u,'Coordinador')
        # Decisión: ejecuta este bloque si se cumple r.estado != 'Pendiente' or not respuesta.strip().
        if r.estado not in ('Pendiente','En revisión') or not respuesta.strip(): self.error('Estado o respuesta inválidos')
        # Decisión: ejecuta este bloque si se cumple r not in self.s.solicitudes.
        if r not in self.s.solicitudes or r.estudiante.rol!='Docente': self.error('Solicitud docente inexistente')
        # Decisión: ejecuta este bloque si se cumple aprobar and getattr(r, 'tipo', None) == 'retiro'.
        if aprobar and getattr(r,'tipo',None)=='retiro':
            a=self.buscar(self.s.horario_actual.preasignaciones,r.origen)
            # Decisión: ejecuta este bloque si se cumple a.docente != r.estudiante.
            if a.docente!=r.estudiante: self.error('La asignación ya cambió')
            self.retirar_docente(u,a)
        elif aprobar:
            p=self.buscar(self.s.paralelos,r.destino)
            # Decisión: ejecuta este bloque si se cumple r.estudiante.rol == 'Estudiante'.
            if r.estudiante.rol=='Estudiante': self.asignar_horario_estudiante(u,r.estudiante,p)
            else:
                a=self.buscar(self.s.horario_actual.preasignaciones,r.origen)
                # Decisión: ejecuta este bloque si se cumple a.docente != r.estudiante.
                if a.docente!=r.estudiante: self.error('Clase no pertenece al docente')
                candidatos=[b for b in self.destinos_docente(r.estudiante,a) if b.paralelo.id==p.id and (getattr(r,'sesion_destino',None) is None or b.id==r.sesion_destino)]
                # Decisión: ejecuta este bloque si se cumple len(candidatos) != 1.
                if len(candidatos)!=1: self.error('La sesión destino ya no es compatible o no es única')
                self.cambiar_asignacion_docente(u,a,candidatos[0])
        r.estado='Aprobada' if aprobar else 'Rechazada'; r.respuesta=respuesta; r.resuelta=ahora(); self.s.notificaciones.append([r.estudiante.id,ahora(),f'Solicitud #{r.id}: {r.estado}']); self.guardar(u,'Solicitud resuelta')
    # Comprueba las franjas de disponibilidad aplicables.
    def validar_disponibilidad(self,u,f):
        franjas=getattr(u,'franjas',None) or []
        dias=getattr(u,'disponibilidad',None) or []
        # Decisión: ejecuta este bloque si se cumple dias and f.dia not in dias.
        if dias and f.dia not in dias: self.error(f'{u.nombre} {u.apellido}: día no disponible')
        # Decisión: ejecuta este bloque si se cumple franjas and (not any((d == f.dia and minutos(i) <= minutos(f.horaInicio) < minutos(f.horaFin....
        if franjas and not any(d==f.dia and minutos(i)<=minutos(f.horaInicio)<minutos(f.horaFin)<=minutos(t) for d,i,t in franjas):
            self.error(f'{u.nombre} {u.apellido}: fuera de su franja disponible ({f.dia} {f.horaInicio}-{f.horaFin})')
    # Actualiza las franjas de disponibilidad del docente.
    def establecer_franjas(self,coord,u,franjas):
        self.permiso(coord,'Coordinador')
        # Decisión: ejecuta este bloque si se cumple u not in self.s.usuarios or u.rol not in ('Docente', 'Estudiante').
        if u not in self.s.usuarios or u.rol not in ('Docente','Estudiante'): self.error('Usuario inválido')
        nuevas=[]
        # Recorre franjas y procesa cada elemento.
        for d,i,f in franjas:
            # Decisión: ejecuta este bloque si se cumple d not in DIAS or not minutos(self.s.config.hora_inicio) <= minutos(i) < minutos(f) <= minuto....
            if d not in DIAS or not minutos(self.s.config.hora_inicio)<=minutos(i)<minutos(f)<=minutos(self.s.config.hora_fin): self.error('Franja inválida o fuera de jornada')
            nuevas.append([d,i,f])
        anterior=getattr(u,'franjas',None); dias=getattr(u,'disponibilidad',None); u.franjas=nuevas; u.disponibilidad=[]
        # Intenta la operación y aplica el manejo de excepciones definido abajo.
        try:
            # Recorre self.s.horario_actual.preasignaciones y procesa cada elemento.
            for a in self.s.horario_actual.preasignaciones:
                # Decisión: ejecuta este bloque si se cumple u.rol == 'Docente' and a.docente == u or (u.rol == 'Estudiante' and a.paralelo == u.paralelo).
                if (u.rol=='Docente' and a.docente==u) or (u.rol=='Estudiante' and a.paralelo==u.paralelo): self.validar_disponibilidad(u,a.franja)
            self.guardar(coord,'Disponibilidad actualizada')
        except Exception:
            u.franjas=anterior; u.disponibilidad=dias; raise
    # Comprueba las restricciones de la sesión antes de incorporarla.
    def validar_clase(self,a,h):
        # Decisión: ejecuta este bloque si se cumple hasattr(self.s, 'directorio') and (not any((x is a.materia for x in self.s.materias)) or not....
        if hasattr(self.s,"directorio") and (not any(x is a.materia for x in self.s.materias) or not any(x is a.aula for x in self.s.aulas) or not any(x is a.paralelo for x in self.s.paralelos) or (a.docente is not None and not any(x is a.docente for x in self.s.usuarios))): self.error("Recurso de otra institución")
        estudiantes=[x for x in self.s.usuarios if x.rol=='Estudiante' and x.paralelo==a.paralelo]
        # Decisión: ejecuta este bloque si se cumple max(len(estudiantes), a.cantidad_inscritos(self.s.usuarios)) > a.aula.capacidad.
        if max(len(estudiantes),a.cantidad_inscritos(self.s.usuarios))>a.aula.capacidad: self.error('Capacidad insuficiente')
        if a.inscritos is not None and a.inscritos<len(estudiantes): self.error('Cupo previsto inferior a inscritos reales')
        h.validar(a)
        # Decisión: ejecuta este bloque si se cumple a.docente is not None.
        if a.docente is not None:
            self.compatibilidad(a.docente,a.paralelo); self.validar_disponibilidad(a.docente,a.franja)
        # Recorre estudiantes y procesa cada elemento.
        for x in estudiantes:
            self.compatibilidad(x,a.paralelo); self.validar_disponibilidad(x,a.franja)
    # Construye y registra una sesión tras aplicar las validaciones.
    def clase(self,u,m,a,p,d,dia,inicio,fin,inscritos=None):
        self.permiso(u,'Coordinador'); h=self.s.horario_actual; x=PreAsignacion(nuevo_id(h.preasignaciones),m,a,p,d,FranjaHoraria(dia,inicio,fin),inscritos); self.validar_clase(x,h); h.preasignaciones.append(x); self.s.publicado=False; self.guardar(u,'Clase asignada',[x])
    # Busca una alternativa de horario para los parámetros recibidos.
    def generar(self,u,m,p,d,duracion=60):
        self.permiso(u,'Coordinador'); h=self.s.horario_actual; temp=Horario(h.id,h.periodo); temp.preasignaciones=list(h.preasignaciones)
        restante=m.horas_semanales*60-sum(minutos(x.franja.horaFin)-minutos(x.franja.horaInicio) for x in temp.preasignaciones if x.materia==m and x.paralelo==p)
        # Decisión: ejecuta este bloque si se cumple duracion <= 0 or restante < 0 or restante % duracion.
        if duracion<=0 or restante<0 or restante%duracion: self.error('Duración incompatible con carga restante')
        # Operación de fmt: recibe t.
        def fmt(t): return f'{t//60:02}:{t%60:02}'
        # Recorre DIAS y procesa cada elemento.
        for dia in DIAS:
            # Recorre range(minutos(self.s.config.hora_inicio), minutos(self.s.config.hora_fin) - duracion + 1, du... y procesa cada elemento.
            for t in range(minutos(self.s.config.hora_inicio),minutos(self.s.config.hora_fin)-duracion+1,duracion):
                # Decisión: ejecuta este bloque si se cumple not restante.
                if not restante: break
                # Recorre self.s.aulas y procesa cada elemento.
                for aula in self.s.aulas:
                    x=PreAsignacion(nuevo_id(temp.preasignaciones),m,aula,p,d,FranjaHoraria(dia,fmt(t),fmt(t+duracion)))
                    # Intenta la operación y aplica el manejo de excepciones definido abajo.
                    try: self.validar_clase(x,temp)
                    except ValueError: continue
                    temp.preasignaciones.append(x); restante-=duracion; break
        # Decisión: ejecuta este bloque si se cumple restante.
        if restante: self.error('No se encontró una solución completa; no se guardaron cambios')
        nuevas=temp.preasignaciones[len(h.preasignaciones):]; h.preasignaciones=temp.preasignaciones; self.s.publicado=False; self.guardar(u,'Generación automática',nuevas)

    # Valida y modifica los datos y el estado de una cuenta.
    def editar_usuario(self,admin,u,nombre,apellido,correo,cedula=None,habilitado=None,academicos=None,estado=None):
        self.permiso(admin,'Administrador','Coordinador'); correo=correo.strip().lower()
        # Decisión: ejecuta este bloque si se cumple admin.rol == 'Coordinador' and (u.rol not in ('Docente', 'Estudiante') or estado is not None....
        if admin.rol=='Coordinador' and (u.rol not in ('Docente','Estudiante') or habilitado is not None): self.error('Acceso denegado')
        # Decisión: ejecuta este bloque si se cumple u not in self.s.usuarios or u.rol not in ('Docente', 'Estudiante', 'Coordinador', 'Administr....
        if u not in self.s.usuarios or u.rol not in ('Docente','Estudiante','Coordinador','Administrador'): self.error('Usuario no editable')
        # Decisión: ejecuta este bloque si se cumple u.rol in ('Administrador', 'Coordinador') and estado == 'Pendiente'.
        if u.rol in ('Administrador','Coordinador') and estado=='Pendiente': self.error('Estado no permitido para este rol')
        # Decisión: ejecuta este bloque si se cumple u is admin and (estado == 'Inactivo' or habilitado is False).
        if u is admin and (estado=='Inactivo' or habilitado is False): self.error('No puede desactivar su propia cuenta')
        # Decisión: ejecuta este bloque si se cumple not nombre.strip() or not apellido.strip() or '@' not in correo or any((x is not u and x.cor....
        if not nombre.strip() or not apellido.strip() or '@' not in correo or any(x is not u and x.correo==correo for x in self.s.usuarios): self.error('Datos inválidos o correo duplicado')
        # Decisión: ejecuta este bloque si se cumple estado not in (None, 'Pendiente', 'Activo', 'Inactivo').
        if estado not in (None,"Pendiente","Activo","Inactivo","Bloqueado"): self.error("Estado inválido")
        cedula_validada=self.validar_cedula(cedula,u) if cedula is not None else None
        # Decisión: ejecuta este bloque si se cumple hasattr(self.s, 'directorio') and u.rol != 'Administrador' and (not self.s.directorio.identi....
        if hasattr(self.s,"directorio") and u.rol!="Administrador" and not self.s.directorio.identidad_disponible(self.s,correo,cedula_validada): self.error("Identificación ya registrada en otra institución")
        # Decisión: ejecuta este bloque si se cumple academicos is not None.
        if academicos is not None:
            from servicios.academico import perfil
            datos=perfil(self.s,u.rol,academicos)
            # Decisión: ejecuta este bloque si se cumple any(((a.docente == u or (u.rol == 'Estudiante' and a.paralelo == u.paralelo)) and a.paralelo....
            if any((a.docente==u or (u.rol=='Estudiante' and a.paralelo==u.paralelo)) and a.paralelo.nivel not in datos for a in self.s.horario_actual.preasignaciones): self.error('Perfil incompatible con horarios existentes')
            # Decisión: ejecuta este bloque si se cumple u.rol == 'Estudiante' and u.paralelo and (u.paralelo.nivel not in datos).
            if u.rol=='Estudiante' and u.paralelo and u.paralelo.nivel not in datos: self.error('Perfil incompatible con paralelo actual')
            u.academicos=datos
        # Decisión: ejecuta este bloque si se cumple cedula is not None.
        if cedula is not None: u.cedula=cedula_validada
        u.actualizarDatos(nombre,apellido,correo)
        # Decisión: ejecuta este bloque si se cumple habilitado is not None.
        if habilitado is not None: u.bloqueado=not habilitado
        temporal=None
        if estado and u.rol in ('Docente','Estudiante'):
            if estado!=self.estado_usuario(u): self.estados_lote(admin,[u],estado)
        elif estado: u.bloqueado=estado in ('Inactivo','Bloqueado')
        self.guardar(admin,'Usuario actualizado'+(' · Estado '+estado if estado else ''))
        return temporal
    # POO: encapsulamiento; modifica la credencial sin exponer el hash.
    # Gestiona el cambio de contraseña desde el perfil.
    def cambiar_clave_perfil(self,u,actual,nueva):
        self.permiso(u,'Administrador','Coordinador','Docente','Estudiante')
        # Decisión: ejecuta este bloque si se cumple not u._verificar(actual).
        if not u._verificar(actual): self.error('Contraseña actual incorrecta')
        # Decisión: ejecuta este bloque si se cumple len(nueva) < 6.
        if len(nueva)<6: self.error('Mínimo 6 caracteres')
        if getattr(u,'cambio_obligatorio',False): return self.cambiar_temporal(u,actual,nueva)
        u.cambiarContrasena(nueva)
        # Decisión: ejecuta este bloque si se cumple u.rol == 'Administrador' and hasattr(self.s, 'directorio').
        if u.rol=='Administrador' and hasattr(self.s,'directorio'): self.s.directorio.base.guardar_estado()
        self.guardar(u,'Contraseña modificada')

    # Gestiona la sustitución de una contraseña temporal.
    def cambiar_temporal(self,u,actual,nueva):
        self.permiso(u,'Coordinador','Docente','Estudiante')
        # Decisión: ejecuta este bloque si se cumple not getattr(u, 'cambio_obligatorio', False) or not u._verificar(actual).
        if not getattr(u,'cambio_obligatorio',False) or not u._verificar(actual): self.error('Credencial temporal inválida')
        # Decisión: ejecuta este bloque si se cumple len(nueva) < 6 or nueva == actual.
        if len(nueva)<6 or nueva==actual: self.error('Use una contraseña nueva de al menos 6 caracteres')
        u.cambiarContrasena(nueva); u.cambio_obligatorio=False; u.temporal_visible=None; self.guardar(u,'Contraseña temporal reemplazada')
    # Actualiza una sesión existente y comprueba sus restricciones.
    def editar_clase(self,u,original,m,a,p,d,dia,inicio,fin,inscritos=...):
        self.permiso(u,'Coordinador'); h=self.s.horario_actual
        x=PreAsignacion(original.id,m,a,p,d,FranjaHoraria(dia,inicio,fin),original.inscritos if inscritos is ... else inscritos); i=h.preasignaciones.index(original); h.preasignaciones.pop(i)
        # Intenta la operación y aplica el manejo de excepciones definido abajo.
        try: self.validar_clase(x,h)
        except Exception: h.preasignaciones.insert(i,original); raise
        h.preasignaciones.insert(i,x); publicado=self.s.publicado; self.s.publicado=False
        auditoria=len(self.s.auditoria)
        # Intenta la operación y aplica el manejo de excepciones definido abajo.
        try: self.guardar(u,'Clase editada',[original,x])
        except Exception:
            h.preasignaciones[i]=original; self.s.publicado=publicado; del self.s.auditoria[auditoria:]; raise
    # Elimina una sesión mediante las reglas del servicio.
    def eliminar_clase(self,u,x):
        self.permiso(u,'Coordinador'); self.s.horario_actual.preasignaciones.remove(x); self.s.publicado=False; self.guardar(u,'Clase eliminada',[x])

    # Registra una sesión de oferta académica sin exigir docente asignado.
    def registrar_oferta(self,u,m,a,p,dia,inicio,fin,inscritos=None):
        self.permiso(u,'Coordinador'); self.clase(u,m,a,p,None,dia,inicio,fin,inscritos)
    # Actualiza los datos de una sesión de oferta académica.
    def editar_oferta(self,u,x,m,a,p,dia,inicio,fin,inscritos=...):
        self.permiso(u,'Coordinador'); self.editar_clase(u,x,m,a,p,x.docente,dia,inicio,fin,inscritos)
    # Vincula un docente a una sesión después de validar la asignación.
    def asignar_docente(self,u,x,d):
        self.permiso(u,'Coordinador')
        # Decisión: ejecuta este bloque si se cumple d not in self.s.usuarios or d.rol != 'Docente' or getattr(d, 'bloqueado', False).
        if d not in self.s.usuarios or d.rol!='Docente' or getattr(d,'bloqueado',False): self.error('Docente no disponible')
        self.editar_clase(u,x,x.materia,x.aula,x.paralelo,d,x.franja.dia,x.franja.horaInicio,x.franja.horaFin)
    # SOLID: la validación de lote no modifica el horario persistido.
    def preparar_asignacion_multiple(self,u,sesiones,d):
        self.permiso(u,'Coordinador')
        h=self.s.horario_actual; sesiones=list(sesiones)
        if not sesiones or len({x.id for x in sesiones})!=len(sesiones) or any(not any(x is a for a in h.preasignaciones) for x in sesiones): self.error('Selección inválida')
        if not any(d is x for x in self.s.usuarios) or d.rol!='Docente' or not getattr(d,'activo',True) or getattr(d,'bloqueado',False): self.error('Docente no disponible')
        ids={x.id for x in sesiones}; temporal=Horario(h.id,h.periodo)
        temporal.preasignaciones=[x for x in h.preasignaciones if x.id not in ids]
        cambios={}
        for x in sesiones:
            a=PreAsignacion(x.id,x.materia,x.aula,x.paralelo,d,x.franja,x.inscritos)
            self.validar_clase(a,temporal); temporal.preasignaciones.append(a); cambios[x.id]=a
        return [cambios.get(x.id,x) for x in h.preasignaciones]

    # Gestiona la operación de asignar docentes lote.
    def asignar_docentes_lote(self,u,sesiones,d):
        sesiones=list(sesiones)
        nuevos=self.preparar_asignacion_multiple(u,sesiones,d)
        h=self.s.horario_actual; anterior=h.preasignaciones; publicado=self.s.publicado; n=len(self.s.auditoria)
        h.preasignaciones=nuevos; self.s.publicado=False
        try: self.guardar(u,'Asignación múltiple docente',list(sesiones)+[x for x in nuevos if x.id in {a.id for a in sesiones}])
        except Exception:
            h.preasignaciones=anterior; self.s.publicado=publicado; del self.s.auditoria[n:]; raise

    # Gestiona la operación de revisar solicitud.
    def revisar_solicitud(self,u,r,respuesta):
        self.permiso(u,'Coordinador')
        if r not in self.s.solicitudes or r.estudiante.rol!='Docente' or r.estado not in ('Pendiente','En revisión') or not respuesta.strip(): self.error('Solicitud o respuesta inválida')
        r.estado='En revisión'; r.respuesta=respuesta.strip()
        self.s.notificaciones.append([r.estudiante.id,ahora(),f'Solicitud #{r.id}: En revisión']); self.guardar(u,'Solicitud en revisión')

    # Examina las condiciones de compatibilidad de los docentes.
    def diagnostico_docentes(self,u,x):
        self.permiso(u,'Coordinador')
        resultado=[]
        # Recorre self.s.usuarios y procesa cada elemento.
        for d in self.s.usuarios:
            # Decisión: ejecuta este bloque si se cumple d.rol != 'Docente'.
            if d.rol!='Docente': continue
            # Decisión: ejecuta este bloque si se cumple getattr(d, 'bloqueado', False).
            if getattr(d,'bloqueado',False):
                resultado.append((d,'Cuenta bloqueada')); continue
            # Intenta la operación y aplica el manejo de excepciones definido abajo.
            try:
                self.compatibilidad(d,x.paralelo)
                self.validar_disponibilidad(d,x.franja)
                h=Horario(self.s.horario_actual.id,self.s.horario_actual.periodo)
                h.preasignaciones=[a for a in self.s.horario_actual.preasignaciones if a is not x]
                self.validar_clase(PreAsignacion(x.id,x.materia,x.aula,x.paralelo,d,x.franja,x.inscritos),h)
            except ValueError as e:
                resultado.append((d,str(e))); continue
            resultado.append((d,None))
        return resultado
    # Obtiene los docentes que cumplen las condiciones de asignación.
    def docentes_compatibles(self,u,x):
        return [d for d,m in self.diagnostico_docentes(u,x) if m is None]
    # Gestiona el traslado de una asignación docente.
    def cambiar_asignacion_docente(self,u,origen,destino):
        self.permiso(u,'Coordinador')
        h=self.s.horario_actual
        # Decisión: ejecuta este bloque si se cumple origen not in h.preasignaciones or destino not in h.preasignaciones or origen is destino or ....
        if origen not in h.preasignaciones or destino not in h.preasignaciones or origen is destino or not origen.docente or destino.docente: self.error('Seleccione una clase propia y una clase destino sin docente')
        d=origen.docente; anterior=list(h.preasignaciones); publicado=self.s.publicado
        h.preasignaciones=[PreAsignacion(a.id,a.materia,a.aula,a.paralelo,None,a.franja,a.inscritos) if a is origen else a for a in anterior]
        # Intenta la operación y aplica el manejo de excepciones definido abajo.
        try: self.asignar_docente(u,destino,d)
        except Exception: h.preasignaciones=anterior; self.s.publicado=publicado; raise
    # Actualiza los datos de configuración del centro educativo.
    def configurar_centro(self,u,nombre,tipo,periodo,niveles):
        self.permiso(u,'Administrador')
        niveles=list(dict.fromkeys(x.strip() for x in niveles if x.strip()))
        # Decisión: ejecuta este bloque si se cumple tipo not in ('Universidad', 'Colegio') or not nombre.strip() or (not periodo.strip()) or (no....
        if tipo not in ('Universidad','Colegio') or not nombre.strip() or not periodo.strip() or not niveles: self.error('Complete nombre, tipo, periodo y niveles')
        existentes={p.nivel for p in self.s.paralelos}
        # Decisión: ejecuta este bloque si se cumple existentes - set(niveles).
        if existentes-set(niveles): self.error('Incluya los niveles existentes para conservar los horarios: '+', '.join(sorted(existentes-set(niveles))))
        self.s.centro=dict(nombre=nombre.strip(),tipo=tipo,periodo=periodo.strip(),niveles=niveles)
        self.s.horario_actual.periodo=periodo.strip(); self.guardar(u,'Centro educativo configurado')

    # Comprueba la compatibilidad académica del paralelo.
    def compatibilidad(self,u,p):
        # Decisión: ejecuta este bloque si se cumple getattr(self.s, 'centro', {}).get('academicos') and p.nivel not in (getattr(u, 'academicos',....
        if getattr(self.s,'centro',{}).get('academicos') and p.nivel not in (getattr(u,'academicos',[]) or []):
            # Decisión: ejecuta este bloque si se cumple u.rol == 'Estudiante' and getattr(u, 'paralelo', None) == p and (p.nivel not in self.s.centr....
            if u.rol=='Estudiante' and getattr(u,'paralelo',None)==p and p.nivel not in self.s.centro['academicos'] and not getattr(u,'academicos',[]): return
            self.error(f'{u.nombre}: requiere {p.nivel}; perfil registrado: '+('; '.join(getattr(u,'academicos',[]) or []) or 'sin perfil'))
    # Configura la estructura académica según el tipo de institución.
    def configurar_academia(self,u,nombre,tipo,filas):
        from servicios.academico import niveles
        self.permiso(u,'Administrador')
        ns=niveles(tipo,filas)
        # Decisión: ejecuta este bloque si se cumple not nombre.strip().
        if not nombre.strip(): self.error('Nombre obligatorio')
        usados={n for x in self.s.usuarios for n in (getattr(x,'academicos',[]) or [])}
        # Decisión: ejecuta este bloque si se cumple usados - set(ns).
        if usados-set(ns): self.error('Conserve los perfiles académicos registrados')
        self.s.centro=dict(getattr(self.s,'centro',{}),nombre=nombre.strip(),tipo=tipo,periodo=self.s.horario_actual.periodo,academicos=ns,niveles=list(dict.fromkeys(ns+[p.nivel for p in self.s.paralelos])))
        self.guardar(u,'Estructura académica configurada')

    # Actualiza la vinculación académica del paralelo.
    def migrar_paralelo(self,u,p,nivel):
        self.permiso(u,'Coordinador')
        s=self.s; centro=getattr(s,'centro',{})
        # Decisión: ejecuta este bloque si se cumple p not in s.paralelos or nivel not in centro.get('academicos', []).
        if p not in s.paralelos or nivel not in centro.get('academicos',[]): self.error('Seleccione paralelo y perfil académico configurado')
        # Decisión: ejecuta este bloque si se cumple p.nivel == nivel.
        if p.nivel==nivel: return
        # Decisión: ejecuta este bloque si se cumple any((q is not p and q.nombre.casefold() == p.nombre.casefold() and (q.nivel == nivel) for q ....
        if any(q is not p and q.nombre.casefold()==p.nombre.casefold() and q.nivel==nivel for q in s.paralelos): self.error('Ya existe ese paralelo en el nivel destino')
        vinculados=[x for x in s.usuarios if getattr(x,'paralelo',None)==p or any(a.paralelo==p and a.docente==x for a in s.horario_actual.preasignaciones)]
        # Decisión: ejecuta este bloque si se cumple any((nivel not in (getattr(x, 'academicos', []) or []) for x in vinculados)).
        if any(nivel not in (getattr(x,'academicos',[]) or []) for x in vinculados): self.error('Existen usuarios vinculados sin perfil compatible. Cree un paralelo nuevo para no alterar sus asignaciones.')
        anterior=p.nivel; old=list(centro.get('niveles',[])); p.nivel=nivel
        centro['niveles']=list(dict.fromkeys(centro['academicos']+[q.nivel for q in s.paralelos]))
        # Intenta la operación y aplica el manejo de excepciones definido abajo.
        try: self.guardar(u,'Migración de paralelo '+str(p.id))
        except Exception:
            p.nivel=anterior; centro['niveles']=old; raise

    # SRP: reglas de matrícula persistidas en el contexto institucional SQLite.
    def cupos_paralelo(self,p):
        sesiones=[a for a in self.s.horario_actual.preasignaciones if a.paralelo==p]
        limite=min((min(a.aula.capacidad,a.inscritos if a.inscritos is not None else a.aula.capacidad) for a in sesiones),default=0)
        inscritos=sum(x.rol=='Estudiante' and x.paralelo==p for x in self.s.usuarios)
        return limite,inscritos

    # Encapsulamiento: el docente solo consulta grupos que tiene asignados.
    def inscritos_docente(self,u,materia,paralelo):
        self.permiso(u,'Docente')
        if not any(a.docente is u and a.materia is materia and a.paralelo is paralelo for a in self.s.horario_actual.preasignaciones): self.error('Asignatura no asignada')
        return [x for x in self.s.usuarios if x.rol=='Estudiante' and x.paralelo==paralelo]
