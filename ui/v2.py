# Presentación gráfica y eventos de interacción.
import customtkinter as ctk
from tkinter import messagebox,filedialog,ttk
from servicios.gestion import Servicio,DIAS
from persistencia.sqlite_store import SQLiteStore
from persistencia.gestor_json import GestorPersistencia
from modelos.gestion import SistemaGestion
from pathlib import Path
from servicios.instituciones import Instituciones
from ui.estilos import COLOR_FONDO, COLOR_PRIMARIO, COLOR_SIDEBAR, COLOR_TARJETA, COLOR_TEXTO

# IMPLEMENTACIÓN: POO: Herencia e inyección de dependencias
# Hereda CTk y conecta SQLiteStore, SistemaGestion y Servicio.
# Ventana principal: conecta la interfaz CustomTkinter con los servicios y el directorio institucional.
class InstitucionRequerida(Exception):
    pass

class App(ctk.CTk):
    # IMPLEMENTACIÓN: POO: Constructor
    # Inicializa el estado de la instancia.
    # Inicializa los atributos y dependencias de esta instancia.
    def __init__(self):
        ctk.set_appearance_mode('light'); super().__init__(); self.title('HoraSiO | Gestor de horarios'); self.geometry('1200x760'); self.minsize(900,600)
        self.directorio=Instituciones(SQLiteStore(legacy=GestorPersistencia())); self.s=self.directorio.base; self.api=Servicio(self.s); self.u=None; self.login()
    # Destruye los widgets actuales antes de construir otra pantalla.
    def clear(self):
        # Recorre self.winfo_children() y procesa cada elemento.
        for w in self.winfo_children(): w.destroy()
    # Ejecuta una acción y presenta las excepciones mediante un diálogo de error.
    def safe(self,fn):
        # Intenta la operación y aplica el manejo de excepciones definido abajo.
        try: fn()
        except InstitucionRequerida: self.centro_educativo()
        except Exception as e: messagebox.showerror('HoraSiO',str(e))
    # Construye un formulario reutilizable y entrega sus valores a la función recibida.
    def form(self,parent,fields,fn,button='Guardar'):
        f=ctk.CTkFrame(parent); f.pack(fill='x',padx=16,pady=8); entries=[]; secretos=[]
        # Recorre fields y procesa cada elemento.
        for label,opts in fields:
            ctk.CTkLabel(f,text=label).pack(anchor='w',padx=12)
            e=ctk.CTkComboBox(f,values=opts,state='readonly') if isinstance(opts,list) and opts else ctk.CTkEntry(f,show='*' if opts=='password' else '')
            e.pack(fill='x',padx=12,pady=(0,6)); entries.append(e)
            if opts=='password': secretos.append(e)
            # Decisión: ejecuta este bloque si se cumple isinstance(opts, list) and opts.
            if isinstance(opts,list) and opts: e.set(opts[0])
        # Decisión: ejecuta este bloque si se cumple button == 'Registrar y generar código' and fields[-1][0].startswith('Paralelo') and (len(ent....
        if button=='Registrar y generar código' and fields[-1][0].startswith('Paralelo') and len(entries)>5:
            # Operación de filtrar: recibe nivel.
            def filtrar(nivel):
                opts=[f'{p.id} | {p.nivel} - {p.nombre}' for p in self.s.paralelos if p.nivel==nivel]
                entries[-1].configure(values=opts or ['Sin paralelos']); entries[-1].set(opts[0] if opts else 'Sin paralelos')
            entries[-2].configure(command=filtrar); filtrar(entries[-2].get())
        if secretos:
            visible=ctk.BooleanVar(value=False)
            ctk.CTkCheckBox(f,text='Mostrar contraseñas',variable=visible,command=lambda:[e.configure(show='' if visible.get() else '*') for e in secretos]).pack(anchor='w',padx=12,pady=5)
        ctk.CTkButton(f,text=button,command=lambda:self.safe(lambda:fn(*[e.get() for e in entries]))).pack(pady=12)
    # Dibuja la marca y los datos institucionales del panel de autenticación.
    def crear_panel_izquierdo(self):
        left=ctk.CTkFrame(self,fg_color=COLOR_SIDEBAR,corner_radius=0,width=440)
        left.pack(side='left',fill='both',expand=True)
        left.pack_propagate(False)
        brand=ctk.CTkFrame(left,fg_color='transparent'); brand.place(relx=.5,rely=.5,anchor='center')
        ctk.CTkLabel(brand,text='📚 ⏰',font=('Segoe UI',60),text_color='white').pack(pady=12)
        ctk.CTkLabel(brand,text='HoraSiO',font=('Segoe UI',48,'bold'),text_color='white').pack()
        ctk.CTkLabel(brand,text='Sistema Organizador y Gestor de Horarios\nInstitucionales',font=('Segoe UI',16),text_color='#D1D5DB').pack(pady=12)
        centro=getattr(self.s,'centro',{})
        ctk.CTkLabel(brand,text=centro.get('nombre','HoraSiO')+' · '+str(self.s.horario_actual.periodo),text_color='#93C5FD',wraplength=360).pack(pady=8)

    # Construye el login y coordina la validación del código y la activación en la misma interfaz.
    def login(self):
        self.clear(); self.u=None; self.s=self.directorio.base; self.api=Servicio(self.s); self.geometry('1100x700'); self.crear_panel_izquierdo()
        right=ctk.CTkFrame(self,fg_color=COLOR_FONDO,corner_radius=0); right.pack(side='left',fill='both',expand=True)
        card=ctk.CTkFrame(right,fg_color=COLOR_TARJETA,corner_radius=18,border_width=1,border_color='#E5E7EB'); card.pack(fill='both',expand=True,padx=28,pady=28)
        mode=ctk.StringVar(value='Iniciar sesión')
        tabs=ctk.CTkSegmentedButton(card,values=['Iniciar sesión','Crear cuenta'],variable=mode,selected_color=COLOR_PRIMARIO); tabs.pack(fill='x',padx=22,pady=18)
        form=ctk.CTkScrollableFrame(card,fg_color='transparent'); form.pack(fill='both',expand=True,padx=20,pady=(0,16))
        title=ctk.CTkLabel(form,text='Iniciar sesión',font=('Segoe UI',26,'bold'),text_color=COLOR_TEXTO); title.pack(pady=(12,4))
        hint=ctk.CTkLabel(form,text='',wraplength=340,text_color='#64748B'); hint.pack(pady=(0,18))
        # SRP: controles de autenticación y autorregistro por etapas.
        from servicios.academico import campos_academicos, opciones_academicas
        state={'contexto':None,'fallos':0}
        def entry(text,secret=False):
            return ctk.CTkEntry(form,placeholder_text=text,placeholder_text_color='#64748B',height=38,**({'show':'*'} if secret else {}))
        instituciones=dict((n,i) for i,n in self.directorio.lista())
        inst=ctk.CTkComboBox(form,values=list(instituciones) or ['Sin instituciones'],state='readonly'); inst.set('Seleccione institución')
        email=entry('Correo electrónico'); code=entry('Código institucional'); nombre=entry('Nombres'); apellido=entry('Apellidos'); cedula=entry('Cédula'); pwd=entry('Contraseña',True); confirm=entry('Confirmar contraseña',True)
        area=ctk.CTkComboBox(form,values=['Seleccione'],state='readonly'); nivel=ctk.CTkComboBox(form,values=['Seleccione'],state='readonly')
        visible=ctk.BooleanVar(value=False)
        show=ctk.CTkCheckBox(form,text='Mostrar contraseñas',variable=visible,command=lambda:[e.configure(show='' if visible.get() else '*') for e in (pwd,confirm)])
        def filtrar(a):
            opts=[n for x,n in opciones_academicas(state['contexto'].centro) if x==a]
            nivel.configure(values=opts or ['Seleccione']); nivel.set(opts[0] if opts else 'Seleccione')
        area.configure(command=filtrar)
        # Etiquetas persistentes: no dependen del placeholder ni del foco.
        etiquetas={w:ctk.CTkLabel(form,text=t,anchor='w',text_color=COLOR_TEXTO) for w,t in [(inst,'Institución'),(email,'Correo electrónico'),(code,'Código institucional'),(nombre,'Nombres'),(apellido,'Apellidos'),(cedula,'Cédula'),(pwd,'Contraseña'),(confirm,'Confirmar contraseña')]}
        def render(*_):
            for w in (*etiquetas.values(),inst,email,code,nombre,apellido,cedula,area,nivel,pwd,confirm,show,btn,link): w.pack_forget()
            creando=mode.get()=='Crear cuenta'; contexto=state['contexto']
            title.configure(text='Datos del estudiante' if creando and contexto else mode.get())
            hint.configure(text=('Código validado · '+contexto.centro['nombre']+'\n'+ (contexto.area_autorregistro or 'Colegio general')) if creando and contexto else 'Seleccione institución, correo personal y código institucional.' if creando else 'Ingrese correo y contraseña.')
            widgets=(nombre,apellido,cedula,pwd,confirm,show) if creando and contexto else (inst,email,code) if creando else (email,pwd,show)
            for w in widgets:
                if w in etiquetas: etiquetas[w].pack(fill='x',pady=(5,0))
                w.pack(fill='x',pady=(0,5))
            btn.configure(text='Crear cuenta' if creando and contexto else 'Validar código' if creando else 'Iniciar sesión'); btn.pack(fill='x',pady=10)
            link.configure(text='Cancelar registro' if creando else 'Crear cuenta'); link.pack(pady=5)
        def refresh(*_):
            state['contexto']=None
            for e in (email,code,nombre,apellido,cedula,pwd,confirm): e.delete(0,'end')
            render()
        def switch():
            mode.set('Iniciar sesión' if mode.get()=='Crear cuenta' else 'Crear cuenta'); refresh()
        def submit():
            if mode.get()=='Crear cuenta':
                if inst.get() not in instituciones: raise ValueError('Seleccione una institución')
                ident=instituciones[inst.get()]
                if state['contexto'] is None:
                    if state['fallos']>=5: raise ValueError('Demasiados intentos en esta sesión')
                    try: contexto=self.directorio.validar_autorregistro(ident,email.get(),code.get())
                    except ValueError: state['fallos']+=1; raise
                    state['contexto']=contexto
                    opts=list(dict.fromkeys(a for a,n in opciones_academicas(contexto.centro)))
                    area.configure(values=opts or ['Seleccione']); area.set(opts[0] if opts else 'Seleccione'); filtrar(area.get()); render(); return
                if pwd.get()!=confirm.get(): raise ValueError('Las contraseñas no coinciden')
                clave=None
                self.directorio.autorregistrar(ident,email.get(),code.get(),nombre.get(),apellido.get(),cedula.get(),clave,pwd.get())
                messagebox.showinfo('Registro exitoso','Cuenta creada correctamente para '+(state['contexto'].area_autorregistro or state['contexto'].centro['nombre'])+'. Ya puede iniciar sesión y consultar los horarios planificados de su área.'); mode.set('Iniciar sesión'); refresh(); return
            self.s,self.u=self.directorio.autenticar(email.get(),pwd.get()); self.api=Servicio(self.s); self.geometry('1200x760'); self.panel()
        btn=ctk.CTkButton(form,text='Iniciar sesión',command=lambda:self.safe(submit))
        link=ctk.CTkButton(form,text='',fg_color='transparent',text_color=COLOR_PRIMARIO,command=switch)
        tabs.configure(command=refresh,height=40); refresh()
    # Construye la navegación y el contenido principal según el rol autenticado.
    def panel(self):
        self.clear(); nav=ctk.CTkFrame(self,width=220,fg_color='#172B4D'); nav.pack(side='left',fill='y'); self.body=ctk.CTkScrollableFrame(self,fg_color="#F0F4FA"); self.body.pack(side='left',fill='both',expand=True,padx=12,pady=12)
        ctk.CTkLabel(nav,text='HoraSiO\n'+self.u.nombre+' · '+self.u.rol,text_color='white',font=('Arial',18,'bold')).pack(pady=25,padx=15)
        menus={'Administrador':[('Gestión de coordinadores',self.coordinadores),('Gestión de usuarios',self.ver_usuarios),('Gestión institucional',self.centro_educativo)], 'Coordinador':[('Registro docente',self.registro_usuarios),('Asignación docente',self.asignacion_docente),('Recursos académicos',self.abrir_recursos),('Planificación de horarios',self.planificar),('Horarios académicos',self.horarios_registrados),('Gestión de solicitudes',self.solicitudes),('Gestión docente',self.ver_usuarios)], 'Docente':[('Horario',self.horario)], 'Estudiante':[('Horario',self.horario)]}
        # La navegación común mantiene el cierre de sesión anclado abajo en todos los roles.
        pie=ctk.CTkFrame(nav,fg_color='transparent'); pie.pack(side='bottom',fill='x',padx=10,pady=12)
        ctk.CTkFrame(pie,height=1,fg_color='#58708C').pack(fill='x',pady=(0,10))
        ctk.CTkButton(pie,text='Cerrar sesión',anchor='w',fg_color='#29415E',hover_color='#405B7A',command=lambda:self.safe(self.login)).pack(fill='x')
        avisos = [('Notificaciones', self.ver_notificaciones)] if self.u.rol in ('Coordinador', 'Docente', 'Estudiante') else []
        for name,fn in [('Panel de control',self.inicio)]+menus[self.u.rol]+avisos+[('Perfil',self.mi_perfil)]:
            ctk.CTkButton(nav,text=name,anchor='w',command=lambda f=fn:self.safe(f),state='disabled' if getattr(self.u,'cambio_obligatorio',False) and name!='Panel de control' else 'normal').pack(fill='x',padx=10,pady=4)
        self.inicio()
    def ver_notificaciones(self):
        self.page('Notificaciones')
        ctk.CTkLabel(self.body,text='Avisos de horarios y solicitudes de tu cuenta',text_color='#64748B').pack(anchor='w',padx=16)
        self.table(['Fecha','Mensaje'],self.api.avisos_usuario(self.u))

    # Presenta los datos del usuario y la opción de gestionar su contraseña.
    def mi_perfil(self):
        self.page('Perfil'); u=self.u
        from servicios.perfil_usuario import datos_perfil
        datos=datos_perfil(self.s,u)
        # Perfil: encabezado personalizado y datos agrupados en tarjetas.
        cab=ctk.CTkFrame(self.body,fg_color='#172B4D'); cab.pack(fill='x',padx=16,pady=8)
        ctk.CTkLabel(cab,text=(u.nombre[:1]+u.apellido[:1]).upper(),font=('Segoe UI',30,'bold'),text_color='white',fg_color='#398BC5',corner_radius=30,width=65,height=65).pack(side='left',padx=18,pady=18)
        ctk.CTkLabel(cab,text=u.nombre+' '+u.apellido+'\n'+u.rol+' · '+u.correo,text_color='white',font=('Segoe UI',16),justify='left').pack(side='left',padx=8)
        tarjetas=ctk.CTkFrame(self.body,fg_color='transparent'); tarjetas.pack(fill='x',padx=16,pady=8)
        for i,(k,v) in enumerate(datos):
            tarjetas.grid_columnconfigure(i%2,weight=1,uniform='perfil')
            tarjeta=ctk.CTkFrame(tarjetas,fg_color='white'); tarjeta.grid(row=i//2,column=i%2,sticky='nsew',padx=4,pady=4)
            ctk.CTkLabel(tarjeta,text=k,text_color='#64748B').pack(anchor='w',padx=12,pady=(8,0))
            ctk.CTkLabel(tarjeta,text=str(v or '—'),wraplength=280,font=('Segoe UI',14,'bold')).pack(anchor='w',padx=12,pady=(0,8))
        ctk.CTkLabel(self.body,text='Seguridad de la cuenta',font=('Segoe UI',18,'bold')).pack(anchor='w',padx=16,pady=8)
        # Operación de cambiar: recibe actual, nueva, confirmar.
        def cambiar(actual,nueva,confirmar):
            # Decisión: ejecuta este bloque si se cumple nueva != confirmar.
            if nueva!=confirmar: raise ValueError('Las contraseñas no coinciden')
            self.api.cambiar_clave_perfil(u,actual,nueva); messagebox.showinfo('Perfil','Contraseña actualizada'); self.mi_perfil()
        self.form(self.body,[('Contraseña actual','password'),('Nueva contraseña','password'),('Confirmar contraseña','password')],cambiar,'Cambiar contraseña')
    # Prepara el área de contenido para una nueva vista.
    def page(self,title):
        # Decisión: ejecuta este bloque si se cumple self.u and self.u.rol == 'Administrador' and (self.s is self.directorio.base) and (title not....
        if self.u and self.u.rol=="Administrador" and self.s is self.directorio.base and title not in ("Gestión institucional","Perfil") and not title.startswith("Panel de control"): raise InstitucionRequerida()
        # Recorre self.body.winfo_children() y procesa cada elemento.
        for w in self.body.winfo_children(): w.destroy()
        centro=getattr(self.s,'centro',{}) if self.s is not self.directorio.base else {}
        ctk.CTkLabel(self.body,text=centro.get('nombre','Administración general'),text_color='#526781',font=('Segoe UI',13,'bold')).pack(anchor='w',padx=16,pady=(8,0))
        ctk.CTkLabel(self.body,text=title,font=('Arial',26,'bold')).pack(anchor='w',padx=16,pady=12)
    # Configura la apariencia de las tablas ttk.
    def style_table(self,t):
        style=ttk.Style(self)
        style.theme_use('clam')
        style.configure('Hora.Treeview',background='white',fieldbackground='white',foreground='#152640',rowheight=32,font=('Segoe UI',10),borderwidth=0)
        style.configure('Hora.Treeview.Heading',background='#E4EBF5',foreground='#304C77',font=('Segoe UI',10,'bold'),padding=7)
        style.map('Hora.Treeview',background=[('selected','#305BDF')],foreground=[('selected','white')])
        t.configure(style='Hora.Treeview')
        t.tag_configure('even',background='#F1F5FA'); t.tag_configure('odd',background='white')
    # Construye una tabla con encabezados y filas recibidos.
    def table(self,headers,rows,parent=None,empty_notice=True):
        frame=ctk.CTkFrame(parent if parent is not None else self.body,fg_color='white'); frame.pack(fill='x',padx=16,pady=8)
        visible=[str(i) for i,h in enumerate(headers) if not h.strip().upper().startswith('ID')]
        t=ttk.Treeview(frame,columns=[str(i) for i in range(len(headers))],displaycolumns=visible,show='headings',height=min(14,max(3,len(rows))))
        self.style_table(t)
        # Recorre enumerate(headers) y procesa cada elemento.
        for i,h in enumerate(headers): t.heading(i,text=h,anchor='center'); t.column(i,anchor='center',width=310 if h in ('Nivel','Perfil académico') else (125 if h not in ('Correo','Motivo','Respuesta') else 220),minwidth=75,stretch=True)
        # Recorre enumerate(rows) y procesa cada elemento.
        for i,r in enumerate(rows): t.insert('', 'end',values=r,tags=('even' if i%2==0 else 'odd',))
        t.pack(fill='x'); scroll=ttk.Scrollbar(frame,orient='horizontal',command=t.xview); scroll.pack(fill='x'); t.configure(xscrollcommand=scroll.set)
        # Decisión: ejecuta este bloque si se cumple not rows.
        if not rows and empty_notice: ctk.CTkLabel(frame,text='No hay registros disponibles',text_color='#64748B').pack(pady=10)
        return t
    # Presenta el resumen inicial correspondiente al usuario.
    def inicio(self):
        from modelos.horarios import minutos
        self.page('Panel de control · '+self.u.nombre)
        centro=getattr(self.s,'centro',{}) if self.s is not self.directorio.base else {}; ctk.CTkLabel(self.body,text=centro.get('nombre','HoraSiO')+' | '+centro.get('tipo','Centro educativo')).pack(anchor='w',padx=18)
        role=self.u.rol; h=self.s.horario_actual; xs=list(h.preasignaciones)
        ctk.CTkLabel(self.body,text='Panel de '+role.lower()+'  |  Periodo '+h.periodo,text_color='#64748B',font=('Segoe UI',13)).pack(anchor='w',padx=18)
        if getattr(self.u,'cambio_obligatorio',False):
            ctk.CTkLabel(self.body,text='Actualización de contraseña obligatoria',font=('Arial',20,'bold')).pack(pady=12)
            ctk.CTkLabel(self.body,text='Establece tu contraseña personal para habilitar las funciones.').pack(pady=8)
            # Gestiona la operación de actualizar.
            def actualizar(actual,nueva,confirmar):
                if nueva!=confirmar: raise ValueError('Las contraseñas no coinciden')
                self.api.cambiar_temporal(self.u,actual,nueva); self.panel(); messagebox.showinfo('HoraSiO','La contraseña se actualizó correctamente.')
            self.form(self.body,[('Contraseña temporal','password'),('Nueva contraseña','password'),('Confirmar contraseña','password')],actualizar,'Guardar contraseña')
            return
        us=self.s.usuarios
        # Decisión: ejecuta este bloque si se cumple role == 'Administrador' and self.s is self.directorio.base.
        if role=='Administrador' and self.s is self.directorio.base: us=[x for x in us if x.rol=='Administrador']; xs=[]
        requests=[r for r in self.s.solicitudes if r.estudiante.rol=='Docente' and (role=='Coordinador' or r.estudiante==self.u)]
        # Decisión: ejecuta este bloque si se cumple role == 'Administrador'.
        if role=='Administrador':
            xs=[]
            stats=[('Usuarios',len(us)),('Docentes',sum(x.rol=='Docente' for x in us)),('Estudiantes',sum(x.rol=='Estudiante' for x in us)),('Sesiones',len(xs))]
            links=[('Gestión de coordinadores',self.coordinadores),('Gestión de usuarios',self.ver_usuarios),('Gestión institucional',self.centro_educativo)]
        elif role=='Coordinador':
            stats=[('Sesiones',len(xs)),('Docentes',sum(x.rol=='Docente' for x in us)),('Paralelos activos',len({x.paralelo.id for x in xs})),('Solicitudes pendientes',sum(r.estado=='Pendiente' for r in requests))]
            links=[('Registro docente',self.registro_usuarios),('Asignación docente',self.asignacion_docente),('Recursos académicos',self.abrir_recursos),('Planificación de horarios',self.planificar),('Horarios académicos',self.horarios_registrados),('Gestión de solicitudes',self.solicitudes)]
        elif role=='Estudiante':
            from servicios.resumen_estudiante import resumen_estudiante
            stats, filas_semana, *_ = resumen_estudiante(self.api,self.u)
            links=[('Horario',self.horario),('Mi propio horario',self.horario_personal)]
        else:
            xs=[x for x in xs if (x.docente==self.u if role=='Docente' else x.paralelo==self.u.paralelo)]
            hours=sum(minutos(x.franja.horaFin)-minutos(x.franja.horaInicio) for x in xs)/60
            stats=[('Mis clases',len(xs)),('Asignaturas',len({x.materia.id for x in xs})),('Horas semanales',f'{hours:g}'),('Solicitudes pendientes',sum(r.estado=='Pendiente' for r in requests))]
            links=[('Horario',self.horario)]
        grid=ctk.CTkFrame(self.body,fg_color='transparent'); grid.pack(fill='x',padx=12,pady=18)
        # Recorre enumerate(stats) y procesa cada elemento.
        for i,(label,value) in enumerate(stats):
            grid.grid_columnconfigure(i%2,weight=1,uniform='stats')
            card=ctk.CTkFrame(grid,fg_color='white',corner_radius=14); card.grid(row=i//2,column=i%2,sticky='nsew',padx=6,pady=6)
            accent=['#305BDF','#09856C','#8253CB','#BD790E'][i]
            ctk.CTkFrame(card,width=5,fg_color=accent).pack(side='left',fill='y',padx=(12,0),pady=15)
            ctk.CTkLabel(card,text=label,text_color='#64748B',font=('Segoe UI',13)).pack(anchor='w',padx=18,pady=(15,0))
            ctk.CTkLabel(card,text=str(value),text_color='#152640',font=('Segoe UI',30,'bold')).pack(anchor='w',padx=18,pady=(0,15))
        quick=ctk.CTkFrame(self.body,fg_color='white',corner_radius=14); quick.pack(fill='x',padx=18,pady=(0,16))
        ctk.CTkLabel(quick,text='Accesos rápidos',font=('Segoe UI',18,'bold'),text_color='#152640').grid(row=0,column=0,columnspan=2,sticky='w',padx=16,pady=12)
        # Recorre enumerate(links) y procesa cada elemento.
        for i,(label,fn) in enumerate(links):
            quick.grid_columnconfigure(i%2,weight=1)
            ctk.CTkButton(quick,text=label,anchor='w',height=42,fg_color='#E8EFFA',hover_color='#D6E3F7',text_color='#244B91',command=lambda f=fn:self.safe(f)).grid(row=1+i//2,column=i%2,sticky='ew',padx=12,pady=8)
        ctk.CTkLabel(self.body,text='Resumen semanal de sesiones' if role in ('Administrador','Coordinador') else 'Mis clases de la semana',font=('Segoe UI',18,'bold'),text_color='#152640').pack(anchor='w',padx=18,pady=(8,0))
        if role=='Estudiante':
            self.table(['Día','Inicio','Fin','Actividad','Tipo','Lugar / Aula','Docente'],filas_semana)
            return
        self.table(['Día','Inicio','Fin','Asignatura','Docente','Aula','Nivel','Paralelo'],[(x.franja.dia,x.franja.horaInicio,x.franja.horaFin,x.materia.nombre,(x.docente.nombre if x.docente else 'Sin asignar'),x.aula.numero,x.paralelo.nivel,x.paralelo.nombre) for x in sorted(xs,key=lambda x:(DIAS.index(x.franja.dia),minutos(x.franja.horaInicio)))])
    # Operación de ids: recibe xs.
    def ids(self,xs): return [str(x.id)+' | '+str(getattr(x,'nombre',getattr(x,'numero',getattr(getattr(x,'materia',None),'nombre','')))) for x in xs]
    # Presenta el listado de usuarios y las acciones administrativas disponibles.
    def ver_usuarios(self):
        from servicios.resumen_solicitudes import resumen_docente
        self.api.permiso(self.u,'Administrador','Coordinador'); self.page('Gestión de usuarios' if self.u.rol=='Administrador' else 'Gestión docente')
        admin=self.u.rol=='Administrador'
        xs=[x for x in self.s.usuarios if (admin and x.rol in ('Coordinador','Docente')) or x.rol=='Docente']
        bar=ctk.CTkFrame(self.body); bar.pack(fill='x',padx=16,pady=8)
        q=ctk.CTkEntry(bar,placeholder_text='Buscar nombre, correo o cédula'); q.pack(side='left',fill='x',expand=True,padx=8,pady=8)
        role=ctk.CTkComboBox(bar,values=['Todos']+(['Coordinador','Docente'] if admin else ['Docente']),state='readonly'); role.set('Todos'); role.pack(side='left',padx=8)
        headers=['ID','Nombre','Cédula','Correo','Rol','Estado','Perfil académico','Contraseña']+([] if admin else ['Solicitudes'])
        filtro=None
        if not admin:
            filtro=ctk.CTkComboBox(bar,values=['Todas las solicitudes','Pendientes','Respondidas','Sin solicitudes'],state='readonly',width=180); filtro.set('Todas las solicitudes'); filtro.pack(side='left',padx=8)
        def resumen(x): return resumen_docente(self.s.solicitudes,x)
        def coincide(x):
            return filtro is None or filtro.get()=='Todas las solicitudes' or filtro.get()==resumen(x)[0]
        # Operación de row: recibe x.
        def row(x):
            base=[x.id,x.nombre+' '+x.apellido,getattr(x,'cedula',None) or 'Sin registrar',x.correo,x.rol,self.api.estado_usuario(x)]
            return base+['; '.join(getattr(x,'academicos',[]) or []) or 'Pendiente']+[self.api.estado_clave(x)]+([] if admin else [resumen(x)[1]])
        t=self.table(headers,[row(x) for x in xs])
        # Operación de refresh: utiliza el estado o los datos del contexto actual.
        def refresh(*_):
            t.delete(*t.get_children())
            # Recorre enumerate((x for x in xs if (role.get() == 'Todos' or x.rol == role.get()) and q.get().casef... y procesa cada elemento.
            for i,x in enumerate(x for x in xs if (role.get()=='Todos' or x.rol==role.get()) and coincide(x) and q.get().casefold() in ' '.join(map(str,row(x)[1:5])).casefold()): t.insert('','end',values=row(x),tags=('even' if i%2==0 else 'odd',))
        q.bind('<KeyRelease>',refresh); role.configure(command=refresh)
        if filtro is not None: filtro.configure(command=refresh)
        # Operación de selected: utiliza el estado o los datos del contexto actual.
        def selected():
            # Decisión: ejecuta este bloque si se cumple not t.selection().
            if not t.selection(): raise ValueError('Seleccione un usuario')
            return self.api.buscar(xs,t.item(t.selection()[0],'values')[0])
        # Operación de reset: utiliza el estado o los datos del contexto actual.
        def reset():
            x=selected()
            # Decisión: ejecuta este bloque si se cumple messagebox.askyesno('Restablecer', '¿Emitir nuevo código e invalidar el acceso anterior?').
            if messagebox.askyesno('Restablecer','¿Emitir nuevo código e invalidar el acceso anterior?'):
                messagebox.showinfo('Código',self.api.codigo(self.u,x)); refresh()
        # Operación de change: utiliza el estado o los datos del contexto actual.
        def change():
            x=selected()
            # Decisión: ejecuta este bloque si se cumple x.rol == 'Estudiante'.
            if x.rol=='Estudiante': self.horario_estudiantil(getattr(x,'cedula',None))
            else: self.perfil_docente(x)
        acciones=ctk.CTkFrame(self.body,fg_color="transparent")
        acciones.pack(pady=12)
        if not admin:
            ctk.CTkButton(acciones,text='Ver solicitudes',command=lambda:self.safe(lambda:self.solicitudes(selected(),solo_consulta=True))).pack(side='left',padx=6,pady=8)
            ctk.CTkButton(acciones,text='Ver asignaciones',command=lambda:self.safe(change)).pack(side='left',padx=6,pady=8)
        # Decisión: ejecuta este bloque si se cumple admin or self.u.rol == 'Coordinador'.
        if admin: ctk.CTkButton(acciones,text='Actualizar Datos',command=lambda:self.safe(lambda:self.editar_datos_usuario(selected(),self.ver_usuarios))).pack(side="left",padx=6,pady=8)
        # Decisión: ejecuta este bloque si se cumple not admin.
        if not admin: ctk.CTkButton(acciones,text='Responder solicitud',command=lambda:self.safe(lambda:self.solicitudes(selected()))).pack(side="left",padx=6,pady=8)
    # Abre los controles de disponibilidad horaria del docente.
    def editar_franjas(self,x):
        win=ctk.CTkToplevel(self); win.title('Disponibilidad horaria'); win.geometry('620x460'); win.transient(self); win.grab_set()
        ctk.CTkLabel(win,text=x.nombre+' '+x.apellido,font=('Arial',20,'bold')).pack(pady=12)
        ctk.CTkLabel(win,text='Una franja por línea: Lunes, 07:00, 12:00\nVacío = jornada institucional. Puede incluir varias franjas por día.').pack(pady=8)
        text=ctk.CTkTextbox(win); text.pack(fill='both',expand=True,padx=16,pady=8)
        text.insert('1.0','\n'.join(', '.join(f) for f in (getattr(x,'franjas',None) or [])))
        # Registra o persiste los cambios de la operación actual.
        def guardar():
            rows=[tuple(v.strip() for v in line.split(',')) for line in text.get('1.0','end').splitlines() if line.strip()]
            # Decisión: ejecuta este bloque si se cumple any((len(r) != 3 for r in rows)).
            if any(len(r)!=3 for r in rows): raise ValueError('Use Día, Inicio, Fin en cada línea')
            self.api.establecer_franjas(self.u,x,rows); win.destroy(); self.ver_usuarios()
        ctk.CTkButton(win,text='Guardar disponibilidad',command=lambda:self.safe(guardar)).pack(pady=12)
    # Abre la sección de registro de usuarios.
    def registro_usuarios(self):
        self.usuarios(True)
    # Dirige el registro al formulario correspondiente al rol.
    def selector_registro(self,rol):
        bar=ctk.CTkFrame(self.body); bar.pack(fill='x',padx=16,pady=4)
        # Recorre [('Estudiante', lambda: self.usuarios(True)), ('Docente', lambda: self.usuarios(True)), ('C... y procesa cada elemento.
        for nombre,fn in ([('Coordinador',self.coordinadores)] if self.u.rol=='Administrador' else [('Docente',lambda:self.usuarios(True))]):
            ctk.CTkButton(bar,text=nombre,fg_color='#2563EB' if nombre==rol else '#388BC5',command=lambda f=fn:self.safe(f)).pack(side='left',padx=8,pady=8)
    # Presenta el formulario de modificación de los datos de una cuenta.
    def editar_datos_usuario(self,u,volver):
        self.api.permiso(self.u,'Administrador','Coordinador')
        win=ctk.CTkToplevel(self); win.title('Editar usuario'); win.geometry('520x650'); win.transient(self); win.grab_set()
        entradas=[]
        # Recorre [('Nombre', u.nombre), ('Apellido', u.apellido), ('Correo', u.correo), ('Cédula', getattr(u,... y procesa cada elemento.
        for label,value in [('Nombre',u.nombre),('Apellido',u.apellido),('Correo',u.correo),('Cédula',getattr(u,'cedula',None) or '')]:
            ctk.CTkLabel(win,text=label).pack(); e=ctk.CTkEntry(win,width=350); e.insert(0,value); e.pack(pady=5); entradas.append(e)
        ctk.CTkLabel(win,text="Estado de acceso").pack()
        estado=ctk.CTkComboBox(win,values=["Pendiente","Activo","Inactivo","Bloqueado"] if u.rol in ("Docente","Estudiante") else ["Activo","Inactivo"],state="readonly"); estado.pack(pady=5); estado.set(self.api.estado_usuario(u))
        # Decisión: ejecuta este bloque si se cumple self.u.rol == 'Coordinador'.
        # El coordinador puede gestionar estados de estudiantes y docentes.
        perfil_entry=None
        # Decisión: ejecuta este bloque si se cumple u.rol in ('Docente', 'Estudiante') and self.campos_perfil(u.rol == 'Docente').
        if u.rol in ('Docente','Estudiante') and self.campos_perfil(u.rol=='Docente'):
            ctk.CTkLabel(win,text='Perfil académico (separe con ;)').pack(); perfil_entry=ctk.CTkEntry(win,width=350); perfil_entry.insert(0,'; '.join(getattr(u,'academicos',[]) or [])); perfil_entry.pack()
        # Operación de save: utiliza el estado o los datos del contexto actual.
        def save():
            token=self.api.editar_usuario(self.u,u,*[e.get() for e in entradas[:3]],cedula=entradas[3].get() or None,estado=estado.get(),academicos=self.parse_perfil(perfil_entry.get()) if perfil_entry else None)
            # Decisión: ejecuta este bloque si se cumple token.
            if token: messagebox.showinfo('Credencial inicial','Código de activación: '+token,parent=win)
            win.destroy(); volver()
        ctk.CTkButton(win,text='Guardar cambios',command=lambda:self.safe(save)).pack(pady=15)
    # Presenta la gestión de cuentas de coordinador.
    def coordinadores(self):
        self.api.permiso(self.u,'Administrador'); self.page('Gestión de usuarios · Coordinadores'); self.selector_registro('Coordinador')
        self.table(['Nombre','Correo'],[(x.nombre+' '+x.apellido,x.correo) for x in self.s.usuarios if x.rol=='Coordinador'])
        # Valida los datos y crea una cuenta del rol solicitado.
        def registrar(n,a,c):
            # Registrar en el contexto seleccionado y verificar el guardado antes de anunciar éxito.
            mensaje=self.directorio.registrar_coordinador(self.u,self.s,n,a,c)
            self.s=self.directorio.abrir(self.s.persistencia.ambito); self.api=Servicio(self.s)
            self.coordinadores(); messagebox.showinfo('Acceso',mensaje)
        self.form(self.body,[('Nombre',None),('Apellido',None),('Correo',None)],registrar,'Registrar coordinador')

    # Construye los controles de gestión e importación de usuarios.
    def usuarios(self,docentes=True):
        docentes=True
        self.api.permiso(self.u,'Coordinador'); self.page('Registro docente'); self.selector_registro('Docente' if docentes else 'Estudiante')
        # Decisión: ejecuta este bloque si se cumple not docentes.
        # La matrícula se realiza desde la cuenta del estudiante.
        acciones=ctk.CTkFrame(self.body); acciones.pack(fill='x',padx=16,pady=4)
        ctk.CTkButton(acciones,text='Importar Excel',command=lambda:self.safe(importar)).pack(side='left',padx=8,pady=8)
        ctk.CTkButton(acciones,text='Descargar plantilla',command=lambda:self.safe(descargar)).pack(side='left',padx=8,pady=8)
        usuarios=[x for x in self.s.usuarios if x.rol==('Docente' if docentes else 'Estudiante')]; tabla=self.table(['ID','Nombre','Cédula','Correo','Rol','Estado','Perfil académico','Contraseña' if docentes else 'Paralelo'],[(x.id,x.nombre+' '+x.apellido,getattr(x,'cedula',None) or 'Sin registrar',x.correo,x.rol,self.api.estado_usuario(x),'; '.join(getattr(x,'academicos',[]) or []) or 'Pendiente',self.api.estado_clave(x) if docentes else getattr(getattr(x,'paralelo',None),'nombre','—')) for x in usuarios])
        tabla.configure(selectmode='extended')
        controles=ctk.CTkFrame(self.body,fg_color='white'); controles.pack(fill='x',padx=16,pady=8)
        estado_lote=ctk.CTkComboBox(controles,values=['Activo','Inactivo','Pendiente','Bloqueado'],state='readonly'); estado_lote.pack(side='left',padx=8,pady=8); estado_lote.set('Activo')
        # Gestiona la operación de aplicar.
        def aplicar():
            self.api.estados_lote(self.u,[self.api.buscar(usuarios,tabla.item(i,'values')[0]) for i in tabla.selection()],estado_lote.get()); self.usuarios(docentes)
        ctk.CTkButton(controles,text='Estado',command=lambda:self.safe(aplicar)).pack(side='left',padx=8)
        ctk.CTkButton(controles,text='Seleccionar todos',command=lambda:tabla.selection_set(tabla.get_children())).pack(side='left',padx=8)
        if docentes:
            # Gestiona la operación de manual.
            def manual():
                win=ctk.CTkToplevel(self); win.title('Registro manual docente'); win.geometry('600x650'); win.transient(self); win.grab_set()
                # Gestiona la operación de guardar.
                def guardar(n,a,c,ced,perfil):
                    self.api.registrar(self.u,n,a,c,'Docente',ced,self.parse_perfil(perfil)); win.destroy(); self.usuarios(True)
                self.form(win,[('Nombre',None),('Apellido',None),('Correo',None),('Cédula',None),('Perfil académico (separe con ;)',None)],guardar,'Registrar docente')
            ctk.CTkButton(acciones,text='Registro manual',command=manual).pack(side='left',padx=8)
        # Operación de editar: utiliza el estado o los datos del contexto actual.
        def editar():
            # Decisión: ejecuta este bloque si se cumple not tabla.selection().
            if len(tabla.selection())!=1: raise ValueError('Seleccione exactamente un usuario de la tabla')
            self.editar_datos_usuario(self.api.buscar(usuarios,tabla.item(tabla.selection()[0],'values')[0]),lambda:self.usuarios(docentes))
        ctk.CTkButton(controles,text='Editar Datos',command=lambda:self.safe(editar)).pack(side='left',padx=8)
        # Operación de descargar: utiliza el estado o los datos del contexto actual.
        def descargar():
            from archivos.importacion_usuarios import plantilla
            path=filedialog.asksaveasfilename(defaultextension='.xlsx',filetypes=[('Excel','*.xlsx')],initialfile='plantilla_docentes.xlsx' if docentes else 'plantilla_estudiantes.xlsx')
            # Decisión: ejecuta este bloque si se cumple path.
            if path: plantilla(path,self.s,'Docente' if docentes else 'Estudiante')
        # Operación de importar: utiliza el estado o los datos del contexto actual.
        def importar():
            from archivos.importacion_usuarios import preparar
            path=filedialog.askopenfilename(filetypes=[('Excel','*.xlsx')])
            # Decisión: ejecuta este bloque si se cumple not path.
            if not path:return
            rol='Docente' if docentes else 'Estudiante'
            filas=preparar(path,self.api,self.u,rol,exigir_paralelo=False)
            validas=[(i,d) for i,d,e in filas if not e]
            win=ctk.CTkToplevel(self); win.title('Vista previa de importación'); win.geometry('850x480'); win.transient(self); win.grab_set()
            ctk.CTkLabel(win,text=f'Válidos: {len(validas)} | Con errores: {len(filas)-len(validas)}').pack(pady=12)
            frame=ctk.CTkFrame(win); frame.pack(fill='both',expand=True,padx=12)
            t=ttk.Treeview(frame,columns=('fila','correo','estado'),show='headings'); self.style_table(t)
            # Recorre [('fila', 'Fila', 60), ('correo', 'Correo', 260), ('estado', 'Validación', 450)] y procesa cada elemento.
            for k,label,width in [('fila','Fila',60),('correo','Correo',260),('estado','Validación',450)]: t.heading(k,text=label,anchor='center'); t.column(k,width=width,anchor='center')
            horizontal=ttk.Scrollbar(win,orient='horizontal',command=t.xview); horizontal.pack(fill='x',padx=12); t.configure(xscrollcommand=horizontal.set); t.column('estado',width=max(450, min(1600, max((len(str(e or 'Válido'))*7+30 for _,_,e in filas), default=450))),stretch=False)
            scroll=ttk.Scrollbar(frame,command=t.yview); scroll.pack(side='right',fill='y'); t.configure(yscrollcommand=scroll.set); t.pack(fill='both',expand=True)
            # Recorre filas y procesa cada elemento.
            for i,d,e in filas: t.insert('','end',values=(i,d[2],e or 'Válido'))
            # Operación de confirmar: utiliza el estado o los datos del contexto actual.
            def confirmar():
                temporal=None
                resultados=[]
                # Recorre validas y procesa cada elemento.
                for i,d in validas:
                    c=d[2]
                    # Intenta la operación y aplica el manejo de excepciones definido abajo.
                    try: resultados.append((c,self.api.registrar(self.u,*d[:3],rol,*d[3:],temporal=temporal)))
                    except Exception as e: resultados.append((c,str(e)))
                win.destroy(); self.usuarios(docentes); self.table(['Correo','Resultado'],resultados)
            acciones=ctk.CTkFrame(win,fg_color='transparent'); acciones.pack(pady=8)
            ctk.CTkButton(acciones,text='Importar registros válidos',state='normal' if validas else 'disabled',command=lambda:self.safe(confirmar)).pack(side='left',padx=8)
            ctk.CTkButton(acciones,text='Cancelar',command=win.destroy).pack(side='left',padx=8)
    # Muestra las operaciones registradas en la auditoría.
    def auditoria(self): self.page('Auditoría'); self.table(['Fecha','Usuario','Acción'],self.s.auditoria)
    # Abre la gestión de recursos académicos.
    def abrir_recursos(self):
        self.page('Recursos académicos'); self.recursos()
    # Presenta los catálogos académicos y sus operaciones.
    def recursos(self):
        ctk.CTkLabel(self.body,text='Importe primero materias, aulas y paralelos. Después docentes y horarios.',wraplength=900).pack(pady=8)
        self.api.permiso(self.u,'Coordinador')
        # Recorre [('Materia', self.s.materias, ['Nombre', 'Código', 'Horas semanales', 'Tipo'], [(x.id, x.nom... y procesa cada elemento.
        for tipo,xs,fields,rows in [('Materia',self.s.materias,['Nombre','Código','Horas semanales','Tipo'],[(x.id,x.nombre,x.codigo,x.horas_semanales,x.tipo) for x in self.s.materias]),('Aula',self.s.aulas,['Número','Capacidad','Ubicación'],[(x.id,x.numero,x.capacidad,x.ubicacion) for x in self.s.aulas]),('Paralelo',self.s.paralelos,['Nombre','Nivel'],[(x.id,x.nombre,x.nivel) for x in self.s.paralelos])]:
            if tipo=='Paralelo':
                from servicios.academico import campos_academicos, separar_nivel, opciones_academicas
                centro=self.s.centro; a_label,n_label=campos_academicos(centro); opciones=opciones_academicas(centro)
                ctk.CTkLabel(self.body,text='Paralelos',font=('Arial',18,'bold')).pack()
                self.table(['ID','Paralelo',a_label,n_label],[(x.id,x.nombre,*separar_nivel(x.nivel,centro.get('tipo'))) for x in xs])
                f=ctk.CTkFrame(self.body); f.pack(fill='x',padx=16,pady=8)
                ctk.CTkLabel(f,text='Nombre del paralelo').pack(anchor='w',padx=12); nombre=ctk.CTkEntry(f); nombre.pack(fill='x',padx=12)
                ctk.CTkLabel(f,text=a_label).pack(anchor='w',padx=12); areas=list(dict.fromkeys(a for a,n in opciones)); area=ctk.CTkComboBox(f,values=areas or ['Sin registros'],state='readonly'); area.pack(fill='x',padx=12)
                ctk.CTkLabel(f,text=n_label).pack(anchor='w',padx=12); nivel=ctk.CTkComboBox(f,values=['Sin registros'],state='readonly'); nivel.pack(fill='x',padx=12)
                def filtrar(a):
                    ns=[n for x,n in opciones if x==a]; nivel.configure(values=ns or ['Sin registros']); nivel.set(ns[0] if ns else 'Sin registros')
                area.configure(command=filtrar); area.set(areas[0] if areas else 'Sin registros'); filtrar(area.get())
                ctk.CTkButton(f,text='Añadir paralelo',command=lambda:self.safe(lambda:(self.api.catalogo(self.u,'Paralelo',[nombre.get(),opciones.get((area.get(),nivel.get()),'')]),self.abrir_recursos()))).pack(pady=12)
            else:
                ctk.CTkLabel(self.body,text=tipo,font=('Arial',18,'bold')).pack(); self.table(['ID']+fields,rows); self.form(self.body,[(f,None) for f in fields],lambda *a,t=tipo:(self.api.catalogo(self.u,t,a),self.abrir_recursos()),'Añadir '+tipo)
        from servicios.colores_horario import PRIORIDADES
        from ui.vistas.clubes import parametros
        parametros(self)
        importancia=self.s.centro.setdefault('importancia_materias',{})
        self.table(['Asignatura','Importancia'],[(m.nombre,importancia.get(m.nombre,'Media')) for m in self.s.materias])
        # Gestiona la operación de clasificar.
        def clasificar(materia,nivel):
            self.api.permiso(self.u,'Coordinador')
            if materia not in [m.nombre for m in self.s.materias] or nivel not in PRIORIDADES: raise ValueError('Clasificación inválida')
            importancia[materia]=nivel; self.api.guardar(self.u,'Importancia académica actualizada'); self.abrir_recursos()
        if self.s.materias: self.form(self.body,[('Asignatura',[m.nombre for m in self.s.materias]),('Importancia académica',list(PRIORIDADES))],clasificar,'Guardar importancia')
        # Decisión: ejecuta este bloque si se cumple self.u.rol == 'Administrador'.
        if self.u.rol=='Coordinador':
            from archivos.importacion_recursos import plantilla, preparar, importar
            # Operación de cargar: recibe tipo.
            def cargar(tipo):
                path=filedialog.askopenfilename(filetypes=[('Excel','*.xlsx')])
                # Decisión: ejecuta este bloque si se cumple not path.
                if not path: return
                nuevos,omitidos=preparar(self.api,self.u,path,tipo)
                # Decisión: ejecuta este bloque si se cumple messagebox.askyesno('Vista previa', f'{tipo}: {len(nuevos)} nuevos, {len(omitidos)} existent....
                if messagebox.askyesno('Vista previa',f'{tipo}: {len(nuevos)} nuevos, {len(omitidos)} existentes idénticos. ¿Importar?'):
                    n,o=importar(self.api,self.u,path,tipo); messagebox.showinfo('HoraSiO',f'Importados: {n}; omitidos: {o}'); self.abrir_recursos()
            # Operación de descargar: recibe tipo.
            def descargar(tipo):
                path=filedialog.asksaveasfilename(defaultextension='.xlsx',filetypes=[('Excel','*.xlsx')])
                # Decisión: ejecuta este bloque si se cumple path.
                if path: plantilla(path,tipo)
            # Recorre ('Materia', 'Aula', 'Paralelo') y procesa cada elemento.
            for tipo in ('Materia','Aula','Paralelo'):
                bar=ctk.CTkFrame(self.body); bar.pack(fill='x',padx=12,pady=4,before=self.body.winfo_children()[0])
                ctk.CTkButton(bar,text='Importar '+tipo,command=lambda t=tipo:self.safe(lambda:cargar(t))).pack(side='left',padx=5)
                ctk.CTkButton(bar,text='Plantilla '+tipo,command=lambda t=tipo:self.safe(lambda:descargar(t))).pack(side='left',padx=5)
        # Decisión: ejecuta este bloque si se cumple self.u.rol == 'Administrador' and getattr(self.s, 'centro', {}).get('academicos').
        if self.u.rol=='Coordinador' and getattr(self.s,'centro',{}).get('academicos'):
            # Operación de migrar: recibe origen, destino.
            def migrar(origen,destino):
                p=self.api.buscar(self.s.paralelos,int(origen.split(' | ')[0]))
                # Decisión: ejecuta este bloque si se cumple messagebox.askyesno('Migrar paralelo', f'¿Cambiar {p.nivel} / {p.nombre} a {destino}?').
                if messagebox.askyesno('Migrar paralelo',f'¿Cambiar {p.nivel} / {p.nombre} a {destino}?'):
                    self.api.migrar_paralelo(self.u,p,destino); self.abrir_recursos()
            self.form(self.body,[('Paralelo histórico',[f'{p.id} | {p.nivel} - {p.nombre}' for p in self.s.paralelos]),('Nivel destino',self.s.centro['academicos'])],migrar,'Migrar nivel del paralelo')
    # Delega la vista de asignación de horario a estudiantes.
    def horario_estudiantil(self,cedula=None):
        from ui.vistas.asignacion_estudiantil import mostrar
        mostrar(self,cedula)
    # Construye la pantalla administrativa de registro y edición de sesiones.
    def tabs_planificacion(self,clubes=False):
        bar=ctk.CTkFrame(self.body,fg_color='transparent'); bar.pack(fill='x',padx=16,pady=4)
        for nombre,fn,activo in [('Horario institucional',self.planificar,not clubes),('Horario de clubes',self.planificar_clubes,clubes)]:
            ctk.CTkButton(bar,text=nombre,fg_color='#225B80' if activo else '#3689C3',command=lambda f=fn:self.safe(f)).pack(side='left',padx=5)
    def planificar_clubes(self):
        from ui.vistas.clubes import planificar
        planificar(self)
    def planificar(self):
        self.api.permiso(self.u,'Coordinador'); self.page('Planificación de horarios'); self.tabs_planificacion()
        h=self.s.horario_actual; ds=[x for x in self.s.usuarios if x.rol=='Docente']; b=self.api.buscar
        stats=ctk.CTkFrame(self.body,fg_color='transparent'); stats.pack(fill='x',padx=12,pady=8)
        # Recorre [('Sesiones asignadas', len(h.preasignaciones)), ('Paralelos activos', len({x.paralelo.id fo... y procesa cada elemento.
        for label,value in [('Sesiones asignadas',len(h.preasignaciones)),('Paralelos activos',len({x.paralelo.id for x in h.preasignaciones})),('Docentes',len(ds))]:
            card=ctk.CTkFrame(stats,fg_color='white'); card.pack(side='left',expand=True,fill='x',padx=5); ctk.CTkLabel(card,text=label).pack(pady=(10,0)); ctk.CTkLabel(card,text=str(value),font=('Arial',26,'bold')).pack(pady=8)
        area=ctk.CTkFrame(self.body,fg_color='white'); area.pack(fill='both',expand=True,padx=12,pady=8)
        left=ctk.CTkFrame(area,fg_color='#F1F5F9',width=270); left.pack(side='left',fill='y',padx=10,pady=10)
        right=ctk.CTkFrame(area,fg_color='white'); right.pack(side='left',fill='both',expand=True,padx=8,pady=10)
        mode=ctk.CTkLabel(left,text='Nueva sesión',font=('Arial',19,'bold')); mode.pack(pady=10)
        editing=[None]
        niveles=list(dict.fromkeys(p.nivel for p in self.s.paralelos))
        fields=[('Asignatura',self.ids(self.s.materias)),('Nivel',niveles),('Paralelo',[]),('Aula',self.ids(self.s.aulas)),('Día',DIAS),('Inicio HH:MM',None),('Fin HH:MM',None),('Estudiantes previstos (opcional)',None)]
        entries=[]
        # Recorre fields y procesa cada elemento.
        for label,opts in fields:
            ctk.CTkLabel(left,text=label).pack(anchor='w',padx=12); e=ctk.CTkComboBox(left,values=opts or ['Sin registros'],state='readonly',width=230) if opts is not None else ctk.CTkEntry(left,width=230); e.pack(padx=12,pady=(0,5)); entries.append(e)
            # Decisión: ejecuta este bloque si se cumple opts.
            if opts: e.set(opts[0])
        # Gestiona la operación de filtrar.
        def filtrar(nivel):
            opciones=[f'{p.id} | {p.nombre}' for p in self.s.paralelos if p.nivel==nivel]
            entries[2].configure(values=opciones or ['Sin registros']); entries[2].set(opciones[0] if opciones else 'Sin registros')
        entries[1].configure(command=filtrar); filtrar(entries[1].get())
        headers=['Asignatura','Nivel','Docente','Paralelo','Aula','Día','Inicio','Fin','Inscritos']; tree=ttk.Treeview(right,columns=headers,show='headings',height=15)
        self.style_table(tree)
        # Recorre headers y procesa cada elemento.
        for k in headers: tree.heading(k,text=k); tree.column(k,anchor='center',width=165 if k in ('Asignatura','Nivel','Docente') else 90,minwidth=65)
        rows=[]
        # Recorre h.preasignaciones y procesa cada elemento.
        for x in h.preasignaciones:
            row=(x.materia.nombre,x.paralelo.nivel,((x.docente.nombre if x.docente else 'Sin asignar')+' '+x.docente.apellido if x.docente else 'Sin asignar'),x.paralelo.nombre,x.aula.numero,x.franja.dia,x.franja.horaInicio,x.franja.horaFin,x.cantidad_inscritos(self.s.usuarios)); rows.append(row); tree.insert('', 'end',iid=str(x.id),values=row,tags=('even' if len(rows)%2 else 'odd',))
        bar=ctk.CTkFrame(right,fg_color='transparent'); bar.pack(fill='x'); tree.pack(fill='both',expand=True); scroll=ttk.Scrollbar(right,orient='horizontal',command=tree.xview); scroll.pack(fill='x'); tree.configure(xscrollcommand=scroll.set)
        # Operación de selected: utiliza el estado o los datos del contexto actual.
        def selected():
            # Decisión: ejecuta este bloque si se cumple not tree.selection().
            if not tree.selection(): raise ValueError('Seleccione una sesión')
            return b(h.preasignaciones,tree.selection()[0])
        # Operación de values: utiliza el estado o los datos del contexto actual.
        def values():
            m,nivel,p,a,day,i,f,n=[e.get() for e in entries]; return b(self.s.materias,m),b(self.s.aulas,a),b(self.s.paralelos,p),day,i,f,n
        # Operación de load: utiliza el estado o los datos del contexto actual.
        def load(reuse=False):
            x=selected()
            editing[0]=None if reuse else x
            mode.configure(text="Reutilizar horario" if reuse else "Editar horario")
            register.configure(state="normal" if reuse else "disabled")
            edit_button.configure(state="disabled" if reuse else "normal")
            filtrar(x.paralelo.nivel)
            cancel.configure(state="normal")
            # Recorre zip(entries, [self.ids([x.materia])[0], f'{x.paralelo.id} | {x.paralelo.nivel} - {x.paralelo... y procesa cada elemento.
            for e,v in zip(entries,[self.ids([x.materia])[0],x.paralelo.nivel,f'{x.paralelo.id} | {x.paralelo.nombre}',self.ids([x.aula])[0],x.franja.dia,x.franja.horaInicio,x.franja.horaFin, str(x.inscritos) if x.inscritos is not None else ""]):
                # Decisión: ejecuta este bloque si se cumple isinstance(e, ctk.CTkComboBox).
                if isinstance(e,ctk.CTkComboBox): e.set(v)
                else: e.delete(0,'end'); e.insert(0,v)
        # Operación de save: utiliza el estado o los datos del contexto actual.
        def save(): self.api.registrar_oferta(self.u,*values()); self.planificar()
        # Operación de edit: utiliza el estado o los datos del contexto actual.
        def edit():
            # Decisión: ejecuta este bloque si se cumple editing[0] is None.
            if editing[0] is None: raise ValueError("Seleccione y cargue un horario para editar")
            self.api.editar_oferta(self.u,editing[0],*values()); self.planificar(); messagebox.showinfo("HoraSiO","Horario actualizado correctamente. Consulte Notificaciones.")
        # Operación de delete: utiliza el estado o los datos del contexto actual.
        def delete():
            x=selected()
            # Decisión: ejecuta este bloque si se cumple messagebox.askyesno('Eliminar', '¿Eliminar esta sesión?').
            if messagebox.askyesno('Eliminar','¿Eliminar esta sesión?'): self.api.eliminar_clase(self.u,x); self.planificar()
        # Operación de export: utiliza el estado o los datos del contexto actual.
        def export():
            from openpyxl import Workbook
            path=filedialog.asksaveasfilename(defaultextension='.xlsx')
            # Decisión: ejecuta este bloque si se cumple path.
            if path:
                w=Workbook(); w.active.append(headers)
                # Recorre rows y procesa cada elemento.
                for row in rows: w.active.append(row)
                w.save(path)
        # Recorre [('Editar horario', load), ('Eliminar', delete), ('Exportar Excel', export)] y procesa cada elemento.
        for label,fn in [('Editar horario',load),('Reutilizar',lambda:load(True)),('Eliminar',delete),('Exportar Excel',export)]: ctk.CTkButton(bar,text=label,width=95,command=lambda f=fn:self.safe(f)).pack(side='left',padx=3,pady=5)
        actions=ctk.CTkFrame(left,fg_color='transparent'); actions.pack(fill='x',padx=8,pady=6)
        actions.grid_columnconfigure(0,weight=1); actions.grid_columnconfigure(1,weight=1)
        register=ctk.CTkButton(actions,text='Registrar sesión',command=lambda:self.safe(save)); register.grid(row=0,column=0,columnspan=2,sticky='ew',padx=3,pady=3)
        edit_button=ctk.CTkButton(actions,text='Guardar cambios',width=110,state='disabled',command=lambda:self.safe(edit)); edit_button.grid(row=1,column=0,sticky='ew',padx=3,pady=3)
        cancel=ctk.CTkButton(actions,text='Cancelar edición',width=110,state='disabled',command=self.planificar); cancel.grid(row=1,column=1,sticky='ew',padx=3,pady=3)
        tree.bind('<Double-1>',lambda event:self.safe(load))
        # Decisión: ejecuta este bloque si se cumple self.u.rol == 'Administrador'.
        if self.u.rol=='Coordinador':
            from archivos.exportaciones import excel, preparar, CAB, plantilla_horarios
            # Operación de plantilla: utiliza el estado o los datos del contexto actual.
            def plantilla():
                path=filedialog.asksaveasfilename(defaultextension='.xlsx',filetypes=[('Excel','*.xlsx')])
                # Decisión: ejecuta este bloque si se cumple path.
                if path: plantilla_horarios(path,self.s)
            # Operación de importar: utiliza el estado o los datos del contexto actual.
            def importar():
                path=filedialog.askopenfilename(filetypes=[('Excel','*.xlsx')])
                # Decisión: ejecuta este bloque si se cumple not path.
                if not path: return
                nuevas=preparar(self.api,self.u,path,oferta=True)
                # Decisión: ejecuta este bloque si se cumple not nuevas.
                if not nuevas: raise ValueError('El archivo no contiene filas de horarios. Complete la plantilla y guárdela antes de importar.')
                win=ctk.CTkToplevel(self); win.title('Vista previa'); win.geometry('850x420'); win.transient(self); win.grab_set()
                t=ttk.Treeview(win,columns=list(range(8)),show='headings')
                self.style_table(t)
                # Recorre enumerate(['Asignatura', 'Nivel', 'Paralelo', 'Aula', 'Día', 'Inicio', 'Fin', 'Inscritos']) y procesa cada elemento.
                for i,label in enumerate(['Asignatura','Nivel','Paralelo','Aula','Día','Inicio','Fin','Inscritos']): t.heading(i,text=label); t.column(i,anchor='center',width=110)
                # Recorre nuevas y procesa cada elemento.
                for x in nuevas: t.insert('', 'end',values=(x.materia.nombre,x.paralelo.nivel,x.paralelo.nombre,x.aula.numero,x.franja.dia,x.franja.horaInicio,x.franja.horaFin,x.cantidad_inscritos(self.s.usuarios)))
                t.pack(fill='both',expand=True)
                # Operación de confirmar: utiliza el estado o los datos del contexto actual.
                def confirmar():
                    from modelos.horarios import Horario
                    temp=Horario(h.id,h.periodo); temp.preasignaciones=list(h.preasignaciones)
                    # Recorre nuevas y procesa cada elemento.
                    for x in nuevas:
                        self.api.validar_clase(x,temp); temp.preasignaciones.append(x)
                    h.preasignaciones.extend(nuevas)
                    # Intenta la operación y aplica el manejo de excepciones definido abajo.
                    try: self.api.guardar(self.u,'Importación de horarios',nuevas)
                    except Exception: del h.preasignaciones[-len(nuevas):]; raise
                    win.destroy(); self.planificar()
                ctk.CTkButton(win,text='Confirmar importación',command=lambda:self.safe(confirmar)).pack(pady=10)
            excel_bar=ctk.CTkFrame(right,fg_color='transparent'); excel_bar.pack(fill='x',before=tree)
            # Recorre [('Importar Excel', importar), ('Plantilla Excel', plantilla)] y procesa cada elemento.
            for label,fn in [('Importar Excel',importar),('Plantilla Excel',plantilla)]: ctk.CTkButton(excel_bar,text=label,width=95,command=lambda f=fn:self.safe(f)).pack(side='left',padx=3,pady=5)
    # Presenta el horario personal con selector de calendario o tabla y opciones de descarga.
    def horario(self):
        self.page('Horario'); self.tabs_horario('Semanal'); xs=self.s.horario_actual.preasignaciones
        # Decisión: ejecuta este bloque si se cumple self.u.rol == 'Docente'.
        if self.u.rol=='Docente': xs=[x for x in xs if x.docente==self.u]
        # Decisión: ejecuta este bloque si se cumple self.u.rol == 'Estudiante'.
        if self.u.rol=='Estudiante': xs=self.api.sesiones_estudiante(self.u)
        rows=[(x.id,x.franja.dia,x.franja.horaInicio,x.franja.horaFin,x.materia.nombre,(x.docente.nombre if x.docente else 'Sin asignar'),x.aula.numero,x.paralelo.nivel,x.paralelo.nombre,x.cantidad_inscritos(self.s.usuarios)) for x in sorted(xs,key=lambda x:(DIAS.index(x.franja.dia),x.franja.horaInicio))]; headers=['Día','Inicio','Fin','Materia','Docente','Aula','Nivel','Paralelo','Estudiantes']; rows=[r[1:] for r in rows]
        # Decisión: ejecuta este bloque si se cumple self.u.rol in ('Docente', 'Estudiante').
        if self.u.rol in ('Docente','Estudiante'):
            from ui.vistas.calendario import mostrar
            selector=ctk.CTkFrame(self.body,fg_color='transparent'); selector.pack(fill='x',padx=16)
            zona=ctk.CTkFrame(self.body,fg_color='transparent'); zona.pack(fill='both',expand=True)
            # Operación de vista: recibe opcion.
            def vista(opcion):
                # Recorre zona.winfo_children() y procesa cada elemento.
                for w in zona.winfo_children(): w.destroy()
                # Decisión: ejecuta este bloque si se cumple opcion == 'Semanal'.
                if opcion=='Semanal': mostrar(zona,rows,self.u.rol,self.s.centro.get('importancia_materias',{}))
                else: self.table(headers,rows,parent=zona)
            control=ctk.CTkSegmentedButton(selector,values=['Semanal','Tabla'],command=vista); control.pack(side='left'); control.set('Semanal'); vista('Semanal')
            if self.u.rol=='Estudiante':
                from servicios.academico import campos_academicos, separar_nivel
                opciones=self.api.paralelos_estudiante(self.u,self.u)
                tipo=self.s.centro.get('tipo')
                niveles=self.api.niveles_estudiante(self.u)
                etiquetas={separar_nivel(n,tipo)[1]:n for n in niveles}
                if len(etiquetas)!=len(niveles): etiquetas={n:n for n in niveles}
                actual=self.u.paralelo
                aviso=self.api.aviso_oferta_estudiante(self.u)
                if aviso: ctk.CTkLabel(self.body,text=aviso,wraplength=850).pack(pady=5)
                nivel=ctk.CTkComboBox(selector,values=['Todos']+list(etiquetas),state='readonly',width=190)
                paralelo=ctk.CTkComboBox(selector,values=['Todos'],state='readonly',width=120)
                ctk.CTkLabel(selector,text=campos_academicos(self.s.centro)[1]+':').pack(side='left',padx=(12,4)); nivel.pack(side='left')
                ctk.CTkLabel(selector,text='Paralelo:').pack(side='left',padx=(12,4)); paralelo.pack(side='left')
                def consultar(_=None):
                    sesiones=self.api.sesiones_consulta_estudiante(self.u,etiquetas.get(nivel.get()),None if paralelo.get()=='Todos' else paralelo.get())
                    rows[:]=[(x.franja.dia,x.franja.horaInicio,x.franja.horaFin,x.materia.nombre,x.docente.nombre if x.docente else 'Sin asignar',x.aula.numero,x.paralelo.nivel,x.paralelo.nombre,x.cantidad_inscritos(self.s.usuarios)) for x in sorted(sesiones,key=lambda x:(DIAS.index(x.franja.dia),x.franja.horaInicio))]
                    vista(control.get())
                def cambiar_nivel(_=None):
                    nombres=list(dict.fromkeys(p.nombre for p in self.api.filtrar_paralelos_estudiante(self.u,etiquetas.get(nivel.get()))))
                    paralelo.configure(values=['Todos']+nombres); paralelo.set('Todos'); consultar()
                nivel.configure(command=cambiar_nivel); paralelo.configure(command=consultar)
                nivel.set(next((k for k,v in etiquetas.items() if actual and v==actual.nivel),'Todos'))
                cambiar_nivel()
                if actual and actual in opciones:
                    paralelo.set(actual.nombre)
                    rows[:]=[(x.franja.dia,x.franja.horaInicio,x.franja.horaFin,x.materia.nombre,x.docente.nombre if x.docente else 'Sin asignar',x.aula.numero,x.paralelo.nivel,x.paralelo.nombre,x.cantidad_inscritos(self.s.usuarios)) for x in sorted(self.api.sesiones_estudiante(self.u),key=lambda x:(DIAS.index(x.franja.dia),x.franja.horaInicio))]
                    vista(control.get())
        else: self.table(headers,rows)
        # Operación de exportar: utiliza el estado o los datos del contexto actual.
        def exportar():
            from openpyxl import Workbook
            p=filedialog.asksaveasfilename(defaultextension='.xlsx');
            # Decisión: ejecuta este bloque si se cumple p.
            if p:
                w=Workbook(); w.active.append(headers)
                # Recorre rows y procesa cada elemento.
                for r in rows:w.active.append(r)
                w.save(p)

        # Decisión: ejecuta este bloque si se cumple self.u.rol in ('Docente', 'Estudiante').
        if self.u.rol in ('Docente','Estudiante'):
            from archivos.exportaciones import excel,pdf
            # Operación de descargar: recibe ext.
            def descargar(ext):
                # Decisión: ejecuta este bloque si se cumple not rows.
                if not rows: raise ValueError('No tienes horarios asignados')
                path=filedialog.asksaveasfilename(defaultextension=ext,filetypes=[('Horario','*'+ext)])
                # Decisión: ejecuta este bloque si se cumple path.
                if path:
                    # Decisión: ejecuta este bloque si se cumple ext == '.pdf'.
                    if ext=='.pdf': pdf(path,self.u,headers,rows,self.s.centro,self.s.horario_actual.periodo)
                    else: excel(path,headers,rows)
            acciones=ctk.CTkFrame(self.body,fg_color='transparent'); acciones.pack(pady=8)
            # Recorre ('.xlsx', '.pdf') y procesa cada elemento.
            for ext in ('.xlsx','.pdf'): ctk.CTkButton(acciones,width=155,text='Descargar '+('Excel' if ext=='.xlsx' else 'PDF'),command=lambda e=ext:self.safe(lambda:descargar(e))).pack(side='left',padx=6)
        # Decisión: ejecuta este bloque si se cumple self.u.rol == 'Coordinador'.
        if self.u.rol=='Coordinador':
            # Operación de borrar: recibe i.
            def borrar(i): self.api.eliminar_clase(self.u,self.api.buscar(xs,i)); self.horario()
            self.form(self.body,[('ID clase',self.ids(xs))],borrar,'Eliminar clase')
    # Presenta las operaciones de solicitudes según el rol.
    def solicitudes(self,usuario=None,solo_consulta=False):
        self.api.permiso(self.u,'Coordinador','Docente'); self.page('Gestión de solicitudes' if self.u.rol=='Coordinador' else 'Solicitudes'); self.tabs_horario('Solicitudes') if self.u.rol=='Docente' else None; xs=[r for r in self.s.solicitudes if r.estudiante.rol=='Docente' and (self.u.rol=='Coordinador' or r.estudiante==self.u)]; xs=[r for r in xs if usuario is None or r.estudiante==usuario]
        t=self.table(['ID','Solicitante','Tipo','Asignatura','Nivel','Origen','Destino','Motivo','Estado','Respuesta'],[(r.id,r.estudiante.nombre,*self.api.detalle_solicitud(r),r.motivo,r.estado,getattr(r,'respuesta','')) for r in xs])
        # Decisión: ejecuta este bloque si se cumple self.u.rol == 'Coordinador'.
        if self.u.rol=='Coordinador':
            if usuario is not None:
                ctk.CTkButton(self.body,text='Volver a Gestión docente',command=self.ver_usuarios).pack(pady=8)
            if solo_consulta: return
            # Procesa la aprobación o rechazo de una solicitud.
            def resolver(d,respuesta):
                # Decisión: ejecuta este bloque si se cumple not t.selection().
                if not t.selection(): raise ValueError('Seleccione una solicitud en la tabla')
                r=self.api.buscar(xs,t.item(t.selection()[0],'values')[0]); self.api.revisar_solicitud(self.u,r,respuesta) if d=='En revisión' else self.api.resolver(self.u,r,d=='Aprobar',respuesta); self.solicitudes(usuario)
            self.form(self.body,[('Decisión',['En revisión','Aprobar','Rechazar']),('Respuesta',None)],resolver)
        else:
            # Decisión: ejecuta este bloque si se cumple self.u.rol == 'Estudiante'.
            if self.u.rol=='Estudiante':
                ps=self.api.destinos_estudiante(self.u)
                opciones={p.nombre:p.id for p in ps}
                self.table(['Nivel','Paralelo'],[(p.nivel,p.nombre) for p in ps])
                # Decisión: ejecuta este bloque si se cumple not opciones.
                if not opciones:
                    ctk.CTkLabel(self.body,text='No hay otros paralelos del mismo nivel').pack(pady=12)
                    return
                self.form(self.body,[('Paralelo destino',list(opciones)),('Motivo',None)],lambda p,m:(self.api.solicitud(self.u,opciones[p],m),self.solicitudes()),'Enviar solicitud')
            else:
                propias=[x for x in self.s.horario_actual.preasignaciones if x.docente==self.u]
                opciones={self.etiqueta_sesion(x):x.id for x in propias}
                # Decisión: ejecuta este bloque si se cumple not opciones.
                if not opciones:
                    ctk.CTkLabel(self.body,text='No tiene asignaciones docentes').pack(pady=12)
                    return
                f=ctk.CTkFrame(self.body); f.pack(fill='x',padx=16,pady=8)
                # Operación de combo: recibe label, values.
                def combo(label,values):
                    ctk.CTkLabel(f,text=label).pack(anchor='w',padx=12)
                    c=ctk.CTkComboBox(f,values=values,state='readonly'); c.pack(fill='x',padx=12,pady=6); c.set(values[0]); return c
                tipo=combo('Tipo de solicitud',['Retiro de asignación','Cambio de paralelo'])
                origen=combo('Asignatura asignada',list(opciones))
                destino=combo('Paralelo destino / sesión',['No aplica'])
                ctk.CTkLabel(f,text='Motivo').pack(anchor='w',padx=12)
                motivo=ctk.CTkEntry(f); motivo.pack(fill='x',padx=12,pady=6)
                destinos={}
                # Operación de actualizar: utiliza el estado o los datos del contexto actual.
                def actualizar(*_):
                    destinos.clear(); a=self.api.buscar(propias,opciones[origen.get()]); cambio=tipo.get()=='Cambio de paralelo'
                    # Decisión: ejecuta este bloque si se cumple cambio.
                    if cambio:
                        # Recorre self.api.destinos_docente(self.u, a) y procesa cada elemento.
                        for b in self.api.destinos_docente(self.u,a): destinos[f'{b.paralelo.nombre} | {b.franja.dia} {b.franja.horaInicio}-{b.franja.horaFin} | {b.aula.numero}']=b
                    valores=list(destinos) or (['Sin destinos compatibles'] if cambio else ['No aplica'])
                    destino.configure(values=valores,state='readonly' if destinos else 'disabled'); destino.set(valores[0]); enviar.configure(state='normal' if destinos or not cambio else 'disabled')
                # Operación de submit: utiliza el estado o los datos del contexto actual.
                def submit():
                    a=opciones[origen.get()]
                    # Decisión: ejecuta este bloque si se cumple tipo.get() == 'Retiro de asignación'.
                    if tipo.get()=='Retiro de asignación': self.api.solicitar_retiro(self.u,a,motivo.get())
                    else:
                        b=destinos[destino.get()]; self.api.solicitud(self.u,b.paralelo.id,motivo.get(),a,b.id)
                    self.solicitudes()
                enviar=ctk.CTkButton(f,text='Enviar solicitud',command=lambda:self.safe(submit)); enviar.pack(pady=12)
                tipo.configure(command=actualizar); origen.configure(command=actualizar); actualizar()

    # Construye una etiqueta legible para identificar una sesión.
    def etiqueta_sesion(self,x):
        return f'{x.materia.nombre} / {x.paralelo.nivel} / {x.paralelo.nombre} / {x.franja.dia} {x.franja.horaInicio}-{x.franja.horaFin}'
    # Presenta información académica del docente.
    def perfil_docente(self,d):
        self.api.permiso(self.u,'Coordinador'); self.page('Asignaciones de '+d.nombre+' '+d.apellido)
        xs=[x for x in self.s.horario_actual.preasignaciones if x.docente==d]
        t=self.table(['ID','Materia','Nivel','Paralelo','Día','Inicio','Fin'],[(x.id,x.materia.nombre,x.paralelo.nivel,x.paralelo.nombre,x.franja.dia,x.franja.horaInicio,x.franja.horaFin) for x in xs])
        # Operación de retirar: utiliza el estado o los datos del contexto actual.
        def retirar():
            # Decisión: ejecuta este bloque si se cumple not t.selection().
            if not t.selection(): raise ValueError('Seleccione una sesión')
            x=self.api.buscar(xs,t.item(t.selection()[0],'values')[0])
            # Decisión: ejecuta este bloque si se cumple messagebox.askyesno('Retirar docente', '¿Retirar al docente de esta sesión sin eliminar el h....
            if messagebox.askyesno('Retirar docente','¿Retirar al docente de esta sesión sin eliminar el horario?'):
                self.api.retirar_docente(self.u,x); self.perfil_docente(d)
        ctk.CTkButton(self.body,text='Retirar asignación seleccionada',command=lambda:self.safe(retirar)).pack(pady=8)
        ctk.CTkButton(self.body,text='Responder solicitud',command=lambda:self.solicitudes(d)).pack(pady=8)

    # Presenta los controles para asignar docentes a sesiones.
    def asignacion_docente(self):
        self.api.permiso(self.u,'Coordinador'); self.page('Asignación de horario docente')
        ctk.CTkLabel(self.body,text='Selecciona varias sesiones y un docente compatible',font=('Arial',15)).pack(anchor='w',padx=16)
        xs=self.s.horario_actual.preasignaciones
        t=self.table(['ID','Asignatura','Nivel','Paralelo','Aula','Día','Inicio','Fin','Docente'],[(x.id,x.materia.nombre,x.paralelo.nivel,x.paralelo.nombre,x.aula.numero,x.franja.dia,x.franja.horaInicio,x.franja.horaFin,x.docente.nombre+' '+x.docente.apellido if x.docente else 'Sin asignar') for x in xs])
        t.configure(selectmode='extended')
        ds={}
        barra=ctk.CTkFrame(self.body,fg_color='white'); barra.pack(fill='x',padx=16,pady=8)
        combo=ctk.CTkComboBox(barra,values=['Seleccione horarios'],state='readonly',width=320); combo.pack(pady=10)
        diagnostico=ctk.CTkLabel(barra,text='',wraplength=750); diagnostico.pack(pady=5)
        # Gestiona la operación de elegidos.
        def elegidos(): return [self.api.buscar(xs,t.item(i,'values')[0]) for i in t.selection()]
        # Gestiona la operación de seleccionar.
        def seleccionar(_=None):
            ds.clear(); errores=[]; seleccion=elegidos()
            if seleccion:
                for d in self.s.usuarios:
                    if d.rol!='Docente': continue
                    try: self.api.preparar_asignacion_multiple(self.u,seleccion,d)
                    except ValueError as e: errores.append(f'{d.nombre}: {e}')
                    else: ds[f'{d.nombre} {d.apellido} | {d.correo}']=d
            combo.configure(values=list(ds) or ['Sin docentes compatibles']); combo.set(next(iter(ds),'Sin docentes compatibles'))
            diagnostico.configure(text=f'{len(seleccion)} horarios seleccionados · {len(ds)} docentes compatibles\n'+'; '.join(errores))
        t.bind('<<TreeviewSelect>>',seleccionar)
        botones=ctk.CTkFrame(barra,fg_color='transparent'); botones.pack(pady=8)
        ctk.CTkButton(botones,text='Seleccionar todos',command=lambda:(t.selection_set(t.get_children()),seleccionar())).pack(side='left',padx=5)
        ctk.CTkButton(botones,text='Limpiar selección',command=lambda:(t.selection_remove(*t.selection()),seleccionar())).pack(side='left',padx=5)
        # Gestiona la operación de guardar.
        def guardar():
            if combo.get() not in ds: raise ValueError('Seleccione horarios y docente compatible')
            self.api.asignar_docentes_lote(self.u,elegidos(),ds[combo.get()]); self.asignacion_docente()
        ctk.CTkButton(barra,text='Asignar horarios seleccionados',command=lambda:self.safe(guardar)).pack(pady=10)
        # Operación de mover: recibe o, d.
        def mover(o,d):
            self.api.cambiar_asignacion_docente(self.u,self.api.buscar(xs,o),self.api.buscar(xs,d)); self.asignacion_docente()
        self.form(self.body,[('Clase origen',[f'{x.id} | {x.materia.nombre} / {x.paralelo.nivel} / {x.paralelo.nombre} / {x.franja.dia}' for x in xs if x.docente]),('Clase destino sin docente',[f'{x.id} | {x.materia.nombre} / {x.paralelo.nivel} / {x.paralelo.nombre} / {x.franja.dia}' for x in xs if not x.docente])],mover,'Cambiar asignación de materia')
    # Divide el texto separado por punto y coma y elimina elementos vacíos.
    def parse_perfil(self,text): return [v.strip() for v in text.split(';') if v.strip()]
    # Prepara los campos académicos del formulario.
    def campos_perfil(self,docentes):
        from servicios.academico import etiqueta
        c=getattr(self.s,'centro',{}); ns=c.get('academicos',[])
        # Decisión: ejecuta este bloque si se cumple not ns.
        if not ns:return []
        # Decisión: ejecuta este bloque si se cumple docentes.
        if docentes:
            ctk.CTkLabel(self.body,text='Perfiles disponibles: '+ '; '.join(ns),wraplength=800).pack()
        return [(etiqueta(c.get('tipo'))+(' (separe con ;)' if docentes else ''),None if docentes else ns)]
    # Procesa el registro institucional desde la interfaz.
    def guardar_institucion(self,nombre,tipo,filas):
        # Decisión: ejecuta este bloque si se cumple self.s is self.directorio.base.
        if self.s is self.directorio.base:
            self.s=self.directorio.crear(self.u,nombre,tipo,filas); self.api=Servicio(self.s)
        else:
            # Decisión: ejecuta este bloque si se cumple nombre.strip() != self.s.centro['nombre'].
            if nombre.strip()!=self.s.centro['nombre']: raise ValueError('Para otro centro use Nueva institución')
            self.api.configurar_academia(self.u,nombre,tipo,filas)
    # Presenta la gestión y selección de instituciones y códigos de acceso.
    def centro_educativo(self):
        from servicios.academico import TIPOS,etiqueta
        self.page('Gestión institucional'); c=getattr(self.s,'centro',{})
        opciones={nombre:ident for ident,nombre in self.directorio.lista()}
        # Carga el contexto SQLite de una institución y vincula el administrador general.
        def abrir(nombre):
            self.s=self.directorio.abrir(opciones[nombre]); self.api=Servicio(self.s); self.centro_educativo()
        # Decisión: ejecuta este bloque si se cumple opciones.
        barra=ctk.CTkFrame(self.body,fg_color='white'); barra.pack(fill='x',padx=16,pady=8)
        if opciones:
            selector=ctk.CTkComboBox(barra,values=list(opciones),state='readonly'); selector.pack(side='left',fill='x',expand=True,padx=8,pady=8)
            ctk.CTkButton(barra,text='Seleccionar institución',command=lambda:self.safe(lambda:abrir(selector.get()))).pack(side='left',padx=6)
        # Operación de nueva: utiliza el estado o los datos del contexto actual.
        def nueva():
            self.s=self.directorio.base; self.api=Servicio(self.s); self.centro_educativo()
        ctk.CTkButton(barra,text='Nueva institución',command=nueva).pack(side='left',padx=6,pady=8)
        # Decisión: ejecuta este bloque si se cumple self.s is self.directorio.base.
        if self.s is self.directorio.base: c={}
        ctk.CTkLabel(self.body,text='Nombre de la institución').pack(anchor='w',padx=20)
        n=ctk.CTkEntry(self.body,placeholder_text='Nombre de la institución'); n.pack(fill='x',padx=20,pady=8); n.insert(0,c.get('nombre',''))
        t=ctk.CTkComboBox(self.body,values=TIPOS,state='readonly'); t.pack(pady=8); t.set(c.get('tipo') if c.get('tipo') in TIPOS else TIPOS[0])
        info=ctk.CTkLabel(self.body,text='',wraplength=800); info.pack(pady=8)
        box=ctk.CTkTextbox(self.body,height=150); box.pack(fill='x',padx=20)
        # Operación de cambiar: utiliza el estado o los datos del contexto actual.
        def cambiar(*_):
            info.configure(text={'Universidad':'Una carrera por línea: Ingeniería de Software; 8','Colegio general':'Un grado por línea: Octavo de Básica','Colegio técnico':'Una especialidad y grado por línea: Informática; Primero de Bachillerato','Colegio especializado':'Una especialidad y grado por línea: Música; Primero de Bachillerato'}[t.get()])
        t.configure(command=cambiar); cambiar()
        ns=c.get('academicos',[])
        # Decisión: ejecuta este bloque si se cumple t.get() == 'Universidad'.
        if t.get()=='Universidad':
            areas={}
            # Recorre ns y procesa cada elemento.
            for v in ns:
                a,_,b=v.partition(' / Semestre ')
                # Decisión: ejecuta este bloque si se cumple b.isdigit().
                if b.isdigit():areas[a]=max(areas.get(a,0),int(b))
            box.insert('1.0','\n'.join(f'{a}; {b}' for a,b in areas.items()))
        else: box.insert('1.0','\n'.join(v.replace(' / ','; ',1) for v in ns))
        # Registra o persiste los cambios de la operación actual.
        def guardar():
            filas=[]
            # Recorre box.get('1.0', 'end').splitlines() y procesa cada elemento.
            for line in box.get('1.0','end').splitlines():
                # Decisión: ejecuta este bloque si se cumple not line.strip().
                if not line.strip():continue
                filas.append(('',line) if t.get()=='Colegio general' else tuple(line.split(';',1)))
            self.guardar_institucion(n.get(),t.get(),filas); self.centro_educativo()
        ctk.CTkButton(self.body,text='Guardar configuración',command=lambda:self.safe(guardar)).pack(pady=8)
        # Decisión: ejecuta este bloque si se cumple self.s is not self.directorio.base.
        if self.s is not self.directorio.base:
            libres=[x.correo for x in self.directorio.base.usuarios if x.rol=='Coordinador' and self.directorio.identidad_disponible(self.s,x.correo) and not any(y.correo==x.correo for y in self.s.usuarios)]
            # Decisión: ejecuta este bloque si se cumple libres.
            if libres:
                # Operación de vincular: recibe correo.
                def vincular(correo):
                    self.directorio.vincular_coordinador(self.u,self.s,correo); self.centro_educativo()
                self.form(self.body,[('Coordinador inicial disponible',libres)],vincular,'Vincular coordinador')
        if self.s is not self.directorio.base:
            from servicios.academico import codigos_estudiantiles
            self.table(['Institución','Carrera / Especialidad','Código estudiantil'],[(c.get('nombre',''),a or 'General',v) for a,v in codigos_estudiantiles(c,c.get('codigos_acceso',{}).get('Estudiante','')).items()])
        self.table([etiqueta(t.get())],[(v,) for v in ns])
        # Operación de plantilla: utiliza el estado o los datos del contexto actual.
        def plantilla():
            from archivos.exportaciones import excel
            p=filedialog.asksaveasfilename(defaultextension='.xlsx')
            # Decisión: ejecuta este bloque si se cumple p.
            if p:excel(p,['Nombre','Tipo','Carrera o especialidad','Semestres o grado'],[])
        # Operación de importar: utiliza el estado o los datos del contexto actual.
        def importar():
            from openpyxl import load_workbook
            p=filedialog.askopenfilename(filetypes=[('Excel','*.xlsx')])
            # Decisión: ejecuta este bloque si se cumple not p.
            if not p:return
            w=load_workbook(p,read_only=True,data_only=True)
            # Intenta la operación y aplica el manejo de excepciones definido abajo.
            try: rows=list(w.active.values)
            finally:w.close()
            # Decisión: ejecuta este bloque si se cumple not rows or list(rows[0]) != ['Nombre', 'Tipo', 'Carrera o especialidad', 'Semestres o grado'].
            if not rows or list(rows[0])!=['Nombre','Tipo','Carrera o especialidad','Semestres o grado']:raise ValueError('Use la plantilla nueva')
            rs=[r for r in rows[1:] if any(r)]
            # Decisión: ejecuta este bloque si se cumple not rs or len({r[:2] for r in rs}) != 1.
            if not rs or len({r[:2] for r in rs})!=1:raise ValueError('Indique una sola institución')
            self.guardar_institucion(str(rs[0][0]),str(rs[0][1]),[(r[2],r[3]) for r in rs]); self.centro_educativo()
        # Recorre [('Descargar plantilla', plantilla), ('Importar institución', importar)] y procesa cada elemento.
        archivos=ctk.CTkFrame(self.body,fg_color='transparent'); archivos.pack(pady=8)
        for label,fn in [('Descargar plantilla',plantilla),('Importar institución',importar)]:ctk.CTkButton(archivos,text=label,command=lambda f=fn:self.safe(f)).pack(side='left',padx=6)


    # Vista administrativa: delega las reglas y los indicadores al servicio (SRP).
    def seleccionar_paralelo(self, modo='Institucional'):
        from servicios.clubes import validar_inscripcion, confirmar_inscripcion
        from servicios.academico import campos_academicos, separar_nivel
        from ui.vistas.calendario import mostrar
        self.page('Horario · Registrarme'); self.tabs_horario('Registrarme')
        ps=self.api.paralelos_estudiante(self.u,self.u)
        filtro=ctk.CTkSegmentedButton(self.body,values=['Institucional','Clubes'],command=self.seleccionar_paralelo); filtro.pack(anchor='w',padx=16); filtro.set(modo)
        clubes=self.s.centro.get('clubes',[])
        t=None; tc=None; seleccion=None
        if modo=='Institucional':
            actual=self.u.paralelo
            ctk.CTkLabel(self.body,text='Paralelo actual: '+getattr(actual,'nombre','Sin seleccionar')).pack(pady=8)
            ctk.CTkLabel(self.body,text='Área académica: '+(getattr(self.u,'area_academica',None) or 'General')).pack(pady=4)
            tipo=self.s.centro.get('tipo'); niveles=self.api.niveles_estudiante(self.u)
            etiquetas={separar_nivel(n,tipo)[1]:n for n in niveles}
            if len(etiquetas)!=len(niveles): etiquetas={n:n for n in niveles}
            barra=ctk.CTkFrame(self.body,fg_color='transparent'); barra.pack(fill='x',padx=16)
            ctk.CTkLabel(barra,text=campos_academicos(self.s.centro)[1]).pack(side='left',padx=5)
            nivel=ctk.CTkComboBox(barra,values=['Todos']+list(etiquetas),state='readonly'); nivel.pack(side='left')
            ctk.CTkLabel(barra,text='Paralelo').pack(side='left',padx=8)
            paralelo=ctk.CTkComboBox(barra,values=['Todos'],state='readonly'); paralelo.pack(side='left')
            def fila(p):
                limite,inscritos=self.api.cupos_paralelo(p)
                return (p.id,p.nivel,p.nombre,limite,inscritos,max(0,limite-inscritos),'Registrado' if actual and p.id==actual.id else 'Disponible' if limite>inscritos else 'Sin cupos')
            t=self.table(['ID','Nivel','Paralelo','Límite','Inscritos','Libres','Estado'],[fila(p) for p in ps],empty_notice=False); t.configure(selectmode='browse')
            aviso=ctk.CTkLabel(self.body,text=''); aviso.pack()
            def actualizar_tabla():
                for item in t.get_children(): t.delete(item)
                disponibles=self.api.filtrar_paralelos_estudiante(self.u,etiquetas.get(nivel.get()),None if paralelo.get()=='Todos' else paralelo.get())
                for i,p in enumerate(disponibles):
                    item=t.insert('', 'end',values=fila(p),tags=('even' if i%2==0 else 'odd',))
                    if actual and p.id==actual.id: t.selection_set(item); t.see(item)
                aviso.configure(text='' if disponibles else ('Perfil académico sin identificar. Verifique su carrera o especialidad.' if not niveles else (self.api.aviso_oferta_estudiante(self.u) or 'No hay paralelos planificados para este filtro')))
                t.configure(height=min(14,max(3,len(disponibles))))
                limpiar()
            def filtrar(_=None):
                disponibles=self.api.filtrar_paralelos_estudiante(self.u,etiquetas.get(nivel.get()))
                paralelo.configure(values=['Todos']+list(dict.fromkeys(p.nombre for p in disponibles))); paralelo.set('Todos')
                actualizar_tabla()
            def elegir_combo(_=None):
                actualizar_tabla()
                items=t.get_children()
                if len(items)==1: t.selection_set(items[0])
            def elegir_tabla(_=None):
                limpiar()
                p=elegido()
                if actual and p and p.id==actual.id: mostrar_registrado()
            nivel.configure(command=filtrar); paralelo.configure(command=elegir_combo); t.bind('<<TreeviewSelect>>',elegir_tabla)
        else:
            indicador=ctk.CTkLabel(self.body,text='Clubes seleccionados: Sin seleccionar'); indicador.pack(pady=6)
            tc=self.table(['ID','Club','Día','Inicio','Fin','Lugar','Estado'],[(i,c['fila'][3],*c['fila'][:3],c['fila'][5],'Registrado' if str(self.u.id) in c['inscritos'] else 'Disponible') for i,c in enumerate(clubes)]); tc.configure(selectmode='extended')
            def actualizar(_=None):
                nombres=list(dict.fromkeys(clubes[i]['fila'][3] for i in indices()))
                indicador.configure(text='Clubes seleccionados: '+(', '.join(nombres) if nombres else 'Sin seleccionar')); limpiar()
            tc.bind('<<TreeviewSelect>>',actualizar)
        zona=ctk.CTkFrame(self.body); zona.pack(fill='x',padx=12,pady=8)
        def limpiar():
            for w in zona.winfo_children(): w.destroy()
        def elegido():
            return self.api.buscar(ps,t.item(t.selection()[0],'values')[0]) if t is not None and t.selection() else None
        def indices(): return [int(tc.item(i,'values')[0]) for i in tc.selection()] if tc is not None else []
        def mostrar_registrado():
            # Recuperación de la inscripción persistida: consultar no vuelve a inscribir.
            if modo=='Institucional':
                filas=[(x.franja.dia,x.franja.horaInicio,x.franja.horaFin,x.materia.nombre,x.docente.nombre if x.docente else 'Sin asignar',x.aula.numero,x.paralelo.nivel,x.paralelo.nombre,x.cantidad_inscritos(self.s.usuarios)) for x in self.api.sesiones_estudiante(self.u)]
            else:
                filas=[c['fila'] for c in clubes if str(self.u.id) in c['inscritos']]
            limpiar()
            if filas: mostrar(zona,filas,'Estudiante',clasificacion=self.s.centro.get('importancia_materias',{}))
        if t is not None:
            nivel.set(next((k for k,v in etiquetas.items() if actual and v==actual.nivel),'Todos')); filtrar()
            if actual and actual in ps: paralelo.set(actual.nombre); elegir_combo(); mostrar_registrado()
        else:
            for item in tc.get_children():
                if str(self.u.id) in clubes[int(tc.item(item,'values')[0])]['inscritos']: tc.selection_add(item)
            actualizar(); mostrar_registrado()
        def seleccion_valida():
            p=elegido(); ids=indices()
            if modo=='Institucional' and p is None: raise ValueError('Seleccione el nivel y paralelo')
            if modo=='Clubes' and not ids: raise ValueError('Seleccione uno o varios clubes')
            return p,ids
        def previa():
            p,ids=seleccion_valida(); filas=validar_inscripcion(self.api,self.u,p,ids); limpiar()
            mostrar(zona,filas,'Estudiante',clasificacion=self.s.centro.get('importancia_materias',{}))
        def confirmar():
            p,ids=seleccion_valida(); nuevos=[i for i in ids if str(self.u.id) not in clubes[i]['inscritos']]
            cambio=p is not None and p!=self.u.paralelo
            if not cambio and not nuevos: raise ValueError('Seleccione un paralelo diferente o un club nuevo')
            validar_inscripcion(self.api,self.u,p,nuevos)
            destinos=([f'paralelo {p.nombre} ({p.nivel})'] if cambio else [])+[f'club {n}' for n in dict.fromkeys(clubes[i]['fila'][3] for i in nuevos)]
            if messagebox.askyesno('Confirmar inscripción','¿Desea registrarse en '+', '.join(destinos)+'?'):
                confirmar_inscripcion(self.api,self.u,p,nuevos)
                for destino in destinos: messagebox.showinfo('Registro exitoso',f'El usuario {self.u.nombre} se ha registrado correctamente en el {destino}.')
                self.horario() if modo=='Institucional' else self.horario_clubes()
        acciones=ctk.CTkFrame(self.body,fg_color='transparent'); acciones.pack(pady=8)
        ctk.CTkButton(acciones,text='Ver horario',command=lambda:self.safe(previa)).pack(side='left',padx=6)
        ctk.CTkButton(acciones,text='Confirmar registro '+('institucional' if modo=='Institucional' else 'de clubes'),command=lambda:self.safe(confirmar)).pack(side='left',padx=6)
        ctk.CTkButton(acciones,text='Cancelar',command=lambda:self.seleccionar_paralelo(modo)).pack(side='left',padx=6)

    # Gestiona la operación de mis asignaturas.
    def mis_asignaturas(self):
        self.api.permiso(self.u,'Docente'); self.page('Horario · Mis asignaturas'); self.tabs_horario('Mis asignaturas')
        grupos={}
        for x in self.s.horario_actual.preasignaciones:
            if x.docente is self.u: grupos.setdefault((x.materia.id,x.paralelo.id),[]).append(x)
        keys=list(grupos)
        t=self.table(['ID','Materia','Nivel','Paralelo','Previstos','Inscritos','Libres'],[(i+1,xs[0].materia.nombre,xs[0].paralelo.nivel,xs[0].paralelo.nombre,min((x.inscritos for x in xs if x.inscritos is not None),default='Sin definir'),len(self.api.inscritos_docente(self.u,xs[0].materia,xs[0].paralelo)),max(0,self.api.cupos_paralelo(xs[0].paralelo)[0]-self.api.cupos_paralelo(xs[0].paralelo)[1])) for i,xs in enumerate(grupos.values())])
        zona=ctk.CTkFrame(self.body); zona.pack(fill='x',padx=12,pady=8)
        # Gestiona la operación de detalle.
        def detalle():
            if not t.selection(): raise ValueError('Seleccione una asignatura')
            x=grupos[keys[int(t.item(t.selection()[0],'values')[0])-1]][0]
            estudiantes=self.api.inscritos_docente(self.u,x.materia,x.paralelo)
            for w in zona.winfo_children(): w.destroy()
            rows=[(e.id,e.nombre+' '+e.apellido,e.correo) for e in estudiantes]
            ctk.CTkLabel(zona,text=x.materia.nombre+' / '+x.paralelo.nombre).pack(pady=8)
            self.table(['ID','Estudiante','Correo'],rows,parent=zona)
            # Gestiona la operación de exportar.
            def exportar():
                from openpyxl import Workbook
                path=filedialog.asksaveasfilename(defaultextension='.xlsx')
                if path:
                    w=Workbook(); w.active.append(['ID','Estudiante','Correo'])
                    for row in rows: w.active.append(row)
                    w.save(path); w.close()
            ctk.CTkButton(zona,text='Exportar inscritos Excel',command=lambda:self.safe(exportar)).pack(pady=8)
        ctk.CTkButton(self.body,text='Ver estudiantes inscritos',command=lambda:self.safe(detalle)).pack(pady=8)

    # Presentación común del espacio de horario, sin duplicar menús laterales.
    def tabs_horario(self,actual):
        opciones=[('Semanal',self.horario)]
        if self.u.rol=='Docente': opciones += [('Mis asignaturas',self.mis_asignaturas),('Solicitudes',self.solicitudes)]
        elif self.u.rol=='Estudiante': opciones += [('Clubes',self.horario_clubes),('Registrarme',self.seleccionar_paralelo),('Mi propio horario',self.horario_personal)]
        else: return
        f=ctk.CTkFrame(self.body,fg_color='white'); f.pack(fill='x',padx=16,pady=8)
        for nombre,fn in opciones: ctk.CTkButton(f,text=nombre,fg_color='#245E89' if nombre==actual else '#398BC5',command=lambda fn=fn:self.safe(fn)).pack(side='left',padx=5,pady=8)

    # Gestiona la operación de horarios registrados.
    def horarios_registrados(self):
        self.api.permiso(self.u,'Coordinador'); self.page('Horarios académicos')
        from ui.vistas.calendario import mostrar
        from archivos.exportaciones import excel,pdf
        from ui.vistas.filtros_horarios import separar_nivel,filtrar_filas,tabla_filas
        xs=self.s.horario_actual.preasignaciones
        institucional=[((x.franja.dia,x.franja.horaInicio,x.franja.horaFin,x.materia.nombre,x.docente.nombre if x.docente else 'Sin asignar',x.aula.numero,x.paralelo.nivel,x.paralelo.nombre,x.cantidad_inscritos(self.s.usuarios)),x.docente.correo if x.docente else 'Sin asignar') for x in xs]
        clubes=[(*c['fila'][:8],len(c.get('inscritos',[]))) for c in self.s.centro.get('clubes',[])]
        tipo=ctk.CTkSegmentedButton(self.body,values=['Institucional','Clubes','Todos']); tipo.pack(anchor='w',padx=16,pady=4); tipo.set('Institucional')
        f=ctk.CTkFrame(self.body,fg_color='white'); f.pack(fill='x',padx=16,pady=8)
        modo=ctk.CTkSegmentedButton(self.body,values=['Semanal','Tabla']); modo.pack(anchor='w',padx=16,pady=8); modo.set('Semanal')
        zona=ctk.CTkFrame(self.body,fg_color='white'); zona.pack(fill='both',expand=True,padx=16)
        filtros={}; rows=[]
        # Actualiza calendario, tabla y exportaciones desde la misma selección.
        def actualizar(*_):
            for w in zona.winfo_children(): w.destroy()
            rows[:]=filtrar_filas(institucional,clubes,tipo.get(),{k:c.get() for k,c in filtros.items()})
            ctk.CTkLabel(zona,text=f'{len(rows)} horarios encontrados').pack(pady=8)
            if modo.get()=='Semanal': mostrar(zona,rows,'Coordinador',self.s.centro.get('importancia_materias',{}))
            else:
                headers,datos=tabla_filas(rows,tipo.get()); self.table(headers,datos,parent=zona)
        # Reconstruye únicamente los filtros pertinentes al tipo de horario.
        def construir(*_):
            for w in f.winfo_children(): w.destroy()
            filtros.clear()
            niveles=[separar_nivel(r[6]) for r,_ in institucional]
            clase=str(self.s.centro.get('tipo','')).lower()
            specs=[]
            if tipo.get()!='Clubes':
                if any(c for c,n in niveles): specs.append(('carrera','Carrera' if 'univers' in clase else 'Especialidad',[c for c,n in niveles if c]))
                specs.extend([('nivel','Semestre' if 'univers' in clase else 'Nivel',[n for c,n in niveles]),('paralelo','Paralelo',[r[7] for r,_ in institucional]),('docente','Docente',[correo for r,correo in institucional])])
            if tipo.get()!='Institucional': specs.extend([('club','Club',[r[3] for r in clubes]),('dia','Día',[r[0] for r in clubes]),('lugar','Lugar',[r[5] for r in clubes])])
            for i,(key,titulo,valores) in enumerate(specs):
                col=ctk.CTkFrame(f,fg_color='transparent'); col.grid(row=i//4,column=i%4,sticky='ew',padx=5,pady=8); f.grid_columnconfigure(i%4,weight=1)
                ctk.CTkLabel(col,text=titulo).pack(); c=ctk.CTkComboBox(col,values=['Todos']+sorted(set(valores)),state='readonly',command=actualizar); c.set('Todos'); c.pack(fill='x'); filtros[key]=c
            def limpiar():
                for c in filtros.values(): c.set('Todos')
                actualizar()
            ctk.CTkButton(f,text='Limpiar filtros',command=limpiar).grid(row=(len(specs)+3)//4,column=0,padx=5,pady=5,sticky='w')
            actualizar()
        tipo.configure(command=construir); modo.configure(command=actualizar); construir()
        def descargar(ext):
            if not rows: raise ValueError('No hay horarios para exportar')
            path=filedialog.asksaveasfilename(defaultextension=ext)
            if path:
                headers,datos=tabla_filas(rows,tipo.get())
                if ext=='.pdf': pdf(path,self.u,headers,rows,self.s.centro,self.s.horario_actual.periodo,titulo='Horario '+tipo.get().lower())
                else: excel(path,headers,datos)
        bar=ctk.CTkFrame(self.body,fg_color='transparent'); bar.pack(pady=8)
        for ext,n in [('.xlsx','Excel'),('.pdf','PDF')]: ctk.CTkButton(bar,text='Descargar '+n,command=lambda e=ext:self.safe(lambda:descargar(e))).pack(side='left',padx=6)

    # Gestiona la operación de horario personal.
    def horario_personal(self):
        self.api.permiso(self.u,'Estudiante'); self.page('Horario · Mi propio horario'); self.tabs_horario('Mi propio horario')
        from ui.vistas.calendario import mostrar
        from modelos.horarios import minutos
        datos=self.s.centro.setdefault('horarios_personales',{}); items=datos.setdefault(str(self.u.id),[])
        ctk.CTkLabel(self.body,text='Organiza tus actividades personales. No modifica el horario institucional.').pack(pady=8)
        from servicios.colores_horario import validar_actividad, DIAS as dias_personales
        from archivos.exportaciones import pdf,excel
        from servicios.colores_horario import filas_clubes
        academico=[(x.franja.dia,x.franja.horaInicio,x.franja.horaFin,x.materia.nombre,x.docente.nombre if x.docente else 'Sin asignar',x.aula.numero,x.paralelo.nivel,x.paralelo.nombre,0) for x in self.api.sesiones_estudiante(self.u)]
        clubes=filas_clubes(self.s.centro,self.u)
        institucional=academico+clubes
        # El filtro cambia únicamente la presentación; la validación consulta todos los horarios.
        filtros=ctk.CTkFrame(self.body,fg_color='transparent'); filtros.pack(pady=4)
        zona=ctk.CTkFrame(self.body); zona.pack(fill='both',expand=True)
        def descargar_completo():
            path=filedialog.asksaveasfilename(defaultextension='.pdf',filetypes=[('PDF','*.pdf')],initialfile='Horario_completo.pdf')
            if path:
                pdf(path,self.u,['Día','Inicio','Fin','Actividad','Tipo','Lugar','Nivel','Paralelo','Estudiantes'],institucional+items,self.s.centro,self.s.horario_actual.periodo,'Horario completo')
        boton_pdf=ctk.CTkButton(filtros,text='Descargar horario completo PDF',command=lambda:self.safe(descargar_completo))
        # Gestiona la operación de vista.
        def vista(opcion):
            for widget in zona.winfo_children(): widget.destroy()
            filas={'Completo':institucional+items,'Personal':items}[opcion]
            if opcion=='Completo': boton_pdf.pack(side='left',padx=8)
            else: boton_pdf.pack_forget()
            mostrar(zona,filas,'Estudiante',self.s.centro.get('importancia_materias',{}),fin='23:00')
        selector=ctk.CTkSegmentedButton(filtros,values=['Completo','Personal'],command=vista); selector.pack(side='left'); selector.set('Completo'); vista('Completo')
        # Gestiona la operación de guardar.
        def guardar(nombre,dia,inicio,fin,lugar,indice=None):
            validar_actividad(nombre,dia,inicio,fin,institucional+[r for i,r in enumerate(items) if i!=indice])
            r=[dia,inicio,fin,nombre,'Personal',lugar,'Personal','—',0]
            if indice is None: items.append(r)
            else: items[indice]=r
            self.api.guardar(self.u,'Actividad personal guardada'); self.horario_personal()
        campos=[('Actividad',None),('Día',dias_personales),('Inicio HH:MM',None),('Fin HH:MM',None),('Lugar',None)]
        self.form(self.body,campos,guardar,'Crear actividad')
        if items:
            opciones=[f'{i+1} | {r[3]} · {r[0]} {r[1]}' for i,r in enumerate(items)]
            # Gestiona la operación de quitar.
            def quitar(i): items.pop(int(i.split(' | ')[0])-1); self.api.guardar(self.u,'Actividad personal eliminada'); self.horario_personal()
            self.form(self.body,[('Actividad',opciones)],quitar,'Eliminar actividad')
            self.form(self.body,[('Seleccionar',opciones)]+campos,lambda i,*a:guardar(*a,indice=int(i.split(' | ')[0])-1),'Guardar edición')
            # Gestiona la operación de reutilizar.
            def reutilizar(i,dia):
                r=items[int(i.split(' | ')[0])-1]; guardar(r[3],dia,r[1],r[2],r[5])
            self.form(self.body,[('Actividad',opciones),('Nuevo día',dias_personales)],reutilizar,'Reutilizar actividad')
            # Gestiona la operación de descargar.
            def descargar(ext):
                path=filedialog.asksaveasfilename(defaultextension=ext)
                headers=['Día','Inicio','Fin','Actividad','Tipo','Lugar','Nivel','Paralelo','Estudiantes']
                if path: pdf(path,self.u,headers,items,self.s.centro,self.s.horario_actual.periodo,'Horario personal') if ext=='.pdf' else excel(path,headers,items)
            descargas=ctk.CTkFrame(self.body,fg_color='transparent'); descargas.pack(pady=8)
            for ext in ('.pdf','.xlsx'): ctk.CTkButton(descargas,text='Descargar '+ext[1:].upper(),command=lambda e=ext:self.safe(lambda:descargar(e))).pack(side='left',padx=6)

    # Gestiona la operación de horario clubes.
    def horario_clubes(self):
        self.api.permiso(self.u,'Estudiante'); self.page('Horario · Clubes'); self.tabs_horario('Clubes')
        from servicios.colores_horario import filas_clubes,validar_actividad
        from ui.vistas.calendario import mostrar
        from archivos.exportaciones import pdf,excel
        clubes=self.s.centro.get('clubes',[]); uid=str(self.u.id); rows=filas_clubes(self.s.centro,self.u)
        mostrar(self.body,rows,'Estudiante')
        opciones=[f"{i+1} | {c['fila'][3]} · {c['fila'][0]} {c['fila'][1]}" for i,c in enumerate(clubes)]
        # Gestiona la operación de inscribir.
        def inscribir(op):
            c=clubes[int(op.split(' | ')[0])-1]; r=c['fila']
            if uid in c['inscritos']: raise ValueError('Ya está inscrito')
            ocupados=[(x.franja.dia,x.franja.horaInicio,x.franja.horaFin,x.materia.nombre) for x in self.api.sesiones_estudiante(self.u)]+rows+self.s.centro.get('horarios_personales',{}).get(uid,[])
            validar_actividad(r[3],r[0],r[1],r[2],ocupados); c['inscritos'].append(uid); self.api.guardar(self.u,'Inscripción en club'); self.horario_clubes()
        if opciones: self.form(self.body,[('Club',opciones)],inscribir,'Registrarme en club')
        # Gestiona la operación de salir.
        def salir(op):
            c=clubes[int(op.split(' | ')[0])-1]; c['inscritos'].remove(uid); self.api.guardar(self.u,'Retiro de club'); self.horario_clubes()
        inscritos=[op for op,c in zip(opciones,clubes) if uid in c['inscritos']]
        if inscritos: self.form(self.body,[('Club',inscritos)],salir,'Retirarme del club')
        # Gestiona la operación de descargar.
        def descargar(ext,completo=False):
            datos=rows
            if completo: datos=rows+self.s.centro.get('horarios_personales',{}).get(uid,[])+[(x.franja.dia,x.franja.horaInicio,x.franja.horaFin,x.materia.nombre,x.docente.nombre if x.docente else 'Sin asignar',x.aula.numero,x.paralelo.nivel,x.paralelo.nombre,0) for x in self.api.sesiones_estudiante(self.u)]
            if not datos: raise ValueError('No hay horarios')
            path=filedialog.asksaveasfilename(defaultextension=ext); headers=['Día','Inicio','Fin','Actividad','Docente','Lugar','Nivel','Paralelo','Estudiantes']
            if path: pdf(path,self.u,headers,datos,self.s.centro,self.s.horario_actual.periodo,'Horario completo' if completo else 'Horario de clubes') if ext=='.pdf' else excel(path,headers,datos)
        descargas=ctk.CTkFrame(self.body,fg_color='transparent'); descargas.pack(pady=8)
        for ext in ('.pdf','.xlsx'): ctk.CTkButton(descargas,text='Descargar '+ext[1:].upper(),command=lambda e=ext:self.safe(lambda:descargar(e))).pack(side='left',padx=6)
        ctk.CTkButton(descargas,text='Descargar horario completo PDF',command=lambda:self.safe(lambda:descargar('.pdf',True))).pack(side='left',padx=6)
