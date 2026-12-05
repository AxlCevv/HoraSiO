# Reglas de negocio y coordinación de operaciones.
"""Contextos académicos independientes en un único archivo SQLite."""
import sqlite3, json, uuid, hashlib, secrets, unicodedata
from contextlib import closing
from modelos.gestion import SistemaGestion
from modelos.horarios import Horario
from persistencia.sqlite_store import SQLiteStore
from servicios.gestion import Servicio
from servicios.academico import niveles

# SOLID: responsabilidad única; administra contextos, no horarios ni vistas.
# Administra contextos académicos separados dentro del mismo archivo SQLite.
class Instituciones:
    # Inicializa los atributos y dependencias de esta instancia.
    def __init__(self, store):
        self.store=store
        self.base=SistemaGestion(store)
        self.base.guardar_estado()
        self.base.directorio=self
        self.sincronizar_codigos()

    # Consulta los identificadores y nombres de instituciones almacenadas.
    def lista(self):
        # Gestiona el recurso mediante un contexto para asegurar su salida.
        with closing(sqlite3.connect(self.store.path)) as c:
            return [(i,json.loads(d)['centro']['nombre']) for i,d in c.execute('SELECT id,datos FROM instituciones ORDER BY id')]

    # SRP: migra exclusivamente los códigos institucionales, sin tocar usuarios.
    def sincronizar_codigos(self):
        from servicios.credenciales import codigo_institucional
        with closing(sqlite3.connect(self.store.path)) as c, c:
            c.execute('BEGIN IMMEDIATE')
            filas=[(i,json.loads(d)) for i,d in c.execute('SELECT id,datos FROM instituciones ORDER BY id')]
            bases={i:codigo_institucional(d['centro']['nombre'],d['periodo']) for i,d in filas}
            usados=set(bases.values()); asignados=set()
            for i,d in sorted(filas,key=lambda item: (item[1]['centro'].get('codigos_acceso',{}).get('Estudiante') != bases[item[0]],item[0])):
                base=bases[i]; codigo=base; n=2
                while codigo in asignados or (codigo != base and codigo in usados):
                    codigo=f'{base}-{n}'; n+=1
                asignados.add(codigo)
                codigos=d['centro'].setdefault('codigos_acceso',{})
                if codigos.get('Estudiante')!=codigo:
                    codigos['Estudiante']=codigo
                    c.execute('UPDATE instituciones SET datos=? WHERE id=?',(json.dumps(d,ensure_ascii=False),i))

    # Gestiona la operación de codigo nuevo.
    def codigo_nuevo(self, nombre, periodo=None):
        from servicios.credenciales import codigo_institucional
        base=codigo_institucional(nombre,periodo or self.base.horario_actual.periodo)
        with closing(sqlite3.connect(self.store.path)) as c:
            usados={json.loads(r[0]).get('centro',{}).get('codigos_acceso',{}).get('Estudiante') for r in c.execute('SELECT datos FROM instituciones')}
        codigo=base; n=2
        while codigo in usados:
            codigo=f'{base}-{n}'; n+=1
        return codigo

    # Carga el contexto SQLite de una institución y vincula el administrador general.
    def abrir(self, identificador):
        # Decisión: ejecuta este bloque si se cumple identificador not in dict(self.lista()).
        if identificador not in dict(self.lista()): raise ValueError('Institución inexistente')
        self.sincronizar_codigos()
        s=SistemaGestion(SQLiteStore(self.store.path,ambito=identificador))
        # El administrador general tiene una única credencial, no una por institución.
        s.usuarios=[u for u in s.usuarios if u.rol!='Administrador']+[u for u in self.base.usuarios if u.rol=='Administrador']
        s.directorio=self
        return s

    # Crea un contexto institucional vacío con identificador propio y lo guarda.
    def crear(self, admin, nombre, tipo, filas):
        Servicio(self.base).permiso(admin,'Administrador')
        nombre=nombre.strip(); ns=niveles(tipo,filas)
        # Decisión: ejecuta este bloque si se cumple not nombre or any((n.casefold() == nombre.casefold() for _, n in self.lista())).
        if not nombre or any(n.casefold()==nombre.casefold() for _,n in self.lista()): raise ValueError('Nombre vacío o institución duplicada')
        ident=uuid.uuid4().hex
        s=SistemaGestion.__new__(SistemaGestion)
        s.config=self.base.config; s.notificador=self.base.notificador; s.memento=type(self.base.memento)()
        s.persistencia=SQLiteStore(self.store.path,ambito=ident)
        s.usuarios=[admin]; s.materias=[]; s.aulas=[]; s.paralelos=[]; s.solicitudes=[]
        s.horario_actual=Horario(1,self.base.horario_actual.periodo)
        s.centro=dict(nombre=nombre,tipo=tipo,periodo=s.horario_actual.periodo,academicos=ns,niveles=ns[:],codigos_acceso={"Estudiante":self.codigo_nuevo(nombre,s.horario_actual.periodo)})
        Servicio(s); s.guardar_estado()
        return self.abrir(ident)

    # SRP: registra y verifica la cuenta en el contexto institucional seleccionado.
    def registrar_coordinador(self, admin, s, nombre, apellido, correo):
        Servicio(self.base).permiso(admin,'Administrador')
        if s is self.base or not s.persistencia.ambito:
            raise ValueError('Seleccione una institución antes de registrar un coordinador')
        contexto=self.abrir(s.persistencia.ambito)
        mensaje=Servicio(contexto).registrar(admin,nombre,apellido,correo,'Coordinador')
        guardado=self.abrir(contexto.persistencia.ambito)
        if not any(u.rol=='Coordinador' and u.correo==correo.strip().lower() for u in guardado.usuarios):
            raise ValueError('No se pudo verificar el registro institucional')
        return mensaje

    # Copia al contexto institucional un coordinador disponible del registro base.
    def vincular_coordinador(self, admin, s, correo):
        Servicio(self.base).permiso(admin,'Administrador')
        # Decisión: ejecuta este bloque si se cumple s is self.base.
        if s is self.base: raise ValueError('Seleccione una institución')
        u=next((x for x in self.base.usuarios if x.rol=='Coordinador' and x.correo==correo and not getattr(x,'bloqueado',False)),None)
        # Decisión: ejecuta este bloque si se cumple not u or not self.identidad_disponible(s, correo) or any((x.correo == correo for x in s.usua....
        if not u or not self.identidad_disponible(s,correo) or any(x.correo==correo for x in s.usuarios): raise ValueError('Coordinador no disponible')
        from patrones.factory import obtener_fabrica
        nuevo=obtener_fabrica('Coordinador').crear_usuario(s.generar_id(),u.nombre,u.apellido,u.correo,u._contrasena)
        nuevo.activo=True; nuevo.cambio_obligatorio=getattr(u,'cambio_obligatorio',False); nuevo.cedula=getattr(u,'cedula',None); s.usuarios.append(nuevo)
        Servicio(s).guardar(admin,'Coordinador inicial vinculado')
        return nuevo

    # Carga los contextos de las instituciones registradas.
    def contextos(self):
        return [self.abrir(i) for i,_ in self.lista()]

    # Comprueba que correo, cédula o código no identifiquen otra cuenta institucional.
    def identidad_disponible(self, s, correo=None, cedula=None, codigo=None):
        # Las credenciales de acceso deben identificar una sola cuenta globalmente.
        # Recorre self.contextos() y procesa cada elemento.
        for otro in self.contextos():
            # Decisión: ejecuta este bloque si se cumple otro.persistencia.ambito == s.persistencia.ambito.
            if otro.persistencia.ambito==s.persistencia.ambito: continue
            # Recorre otro.usuarios y procesa cada elemento.
            for u in otro.usuarios:
                # Decisión: ejecuta este bloque si se cumple correo and u.correo == correo or (cedula and getattr(u, 'cedula', None) == cedula) or (codig....
                if (correo and u.correo==correo) or (cedula and getattr(u,'cedula',None)==cedula) or (codigo and getattr(u,'codigo',None)==codigo): return False
        return not any(u.rol=='Administrador' and correo==u.correo for u in self.base.usuarios)

    # Busca una cuenta válida mediante sus credenciales.
    def autenticar(self, correo, clave):
        u=self.base.autenticar(correo,clave)
        # Decisión: ejecuta este bloque si se cumple u and u.rol == 'Administrador'.
        if u and u.rol=='Administrador': return self.base,u
        candidatos=[]
        # Recorre self.contextos() y procesa cada elemento.
        for s in self.contextos():
            u=s.autenticar(correo,clave)
            # Decisión: ejecuta este bloque si se cumple u and u.rol != 'Administrador'.
            if u and u.rol!='Administrador': candidatos.append((s,u))
        # Decisión: ejecuta este bloque si se cumple len(candidatos) != 1.
        if len(candidatos)!=1:
            # Recorre self.contextos() y procesa cada elemento.
            for s in self.contextos():
                # Recorre s.usuarios y procesa cada elemento.
                for x in s.usuarios:
                    # Decisión: ejecuta este bloque si se cumple x.correo == correo.strip().lower() and (not getattr(x, 'activo', True)).
                    if x.correo==correo.strip().lower() and not getattr(x,'activo',True): raise ValueError('Cuenta pendiente: solicite activación o use Crear cuenta')
            raise ValueError('Credenciales incorrectas o cuenta inactiva')
        return candidatos[0]

    # Resuelve el acceso mediante código y aplica las validaciones correspondientes.
    def acceso_codigo(self, rol, codigo):
        digest=hashlib.sha256(codigo.strip().encode()).hexdigest()
        candidatos=[s for s in self.contextos() if any(getattr(u,'codigo',None)==digest for u in s.usuarios)]
        # Decisión: ejecuta este bloque si se cumple len(candidatos) != 1.
        if len(candidatos)!=1: raise ValueError('Código inválido o duplicado')
        s=candidatos[0]; u,token=Servicio(s).acceso_codigo(rol,codigo)
        return s,u,token

    # Gestiona la operación de acceso estudiante.
    def acceso_estudiante(self, correo, codigo):
        candidatos=[s for s in self.contextos() if any(u.correo==correo.strip().lower() and u.rol=='Estudiante' for u in s.usuarios)]
        if len(candidatos)!=1: raise ValueError('Cuenta estudiantil no registrada')
        s=candidatos[0]; return s,Servicio(s).validar_estudiante(correo,codigo),codigo

    # Autorregistro: valida el código de la institución elegida, no una cuenta preexistente.
    def validar_autorregistro(self, identificador, correo, codigo):
        import re
        s=self.abrir(identificador)
        correo=correo.strip().lower()
        if not re.fullmatch(r'[^\s@]+@[^\s@]+\.[^\s@]+',correo): raise ValueError('Correo electrónico inválido')
        from servicios.academico import codigos_estudiantiles, opciones_academicas
        base=s.centro.get('codigos_acceso',{}).get('Estudiante','')
        codigos=codigos_estudiantiles(s.centro,base)
        area=next((a for a,c in codigos.items() if secrets.compare_digest(c,codigo.strip())),None)
        if area is None: raise ValueError('El código no corresponde a la institución o área académica')
        s.niveles_autorregistro=[k for (a,n),k in opciones_academicas(s.centro).items() if not area or a==area]
        s.area_autorregistro=area
        if any(u.correo==correo for u in s.usuarios) or not self.identidad_disponible(s,correo): raise ValueError('Correo ya registrado')
        return s

    # Factory Method: crea una cuenta activa y conserva el perfil académico institucional.
    def autorregistrar(self, identificador, correo, codigo, nombre, apellido, cedula, nivel, clave):
        from patrones.factory import obtener_fabrica
        from servicios.academico import perfil
        s=self.validar_autorregistro(identificador,correo,codigo)
        api=Servicio(s); correo=correo.strip().lower()
        if not nombre.strip() or not apellido.strip() or not cedula: raise ValueError('Complete los datos personales')
        cedula=api.validar_cedula(cedula)
        if not self.identidad_disponible(s,correo,cedula): raise ValueError('Identificación ya registrada')
        if len(clave)<6: raise ValueError('Contraseña de al menos 6 caracteres')
        if nivel is not None and nivel not in s.niveles_autorregistro: raise ValueError('Perfil académico inválido')
        u=obtener_fabrica('Estudiante').crear_usuario(s.generar_id(),nombre.strip(),apellido.strip(),correo,clave,paralelo=None)
        u.cedula=cedula; u.academicos=list(s.niveles_autorregistro); u.area_academica=s.area_autorregistro;  u.activo=True; u.cambio_obligatorio=False
        s.usuarios.append(u); api.guardar(u,'Autorregistro estudiantil')
        return u