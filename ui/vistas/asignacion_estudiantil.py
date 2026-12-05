# Presentación gráfica y eventos de interacción.
# ORGANIZACIÓN DEL CÓDIGO: módulo de vistas / asignacion_estudiantil.
"""Vista de asignación: el perfil registrado no se modifica aquí."""
import customtkinter as ctk

# Operación de mostrar: recibe cedula.
def mostrar(self, cedula=None):
    self.page('Asignación de horario estudiantil')
    es=[x for x in self.s.usuarios if x.rol=='Estudiante']
    # Operación de nivel: recibe x.
    def nivel(x):
        return '; '.join(getattr(x,'academicos',[]) or []) or (x.paralelo.nivel if x.paralelo else 'Sin registrar')
    tabla=self.table(['ID','Estudiante','Cédula','Nivel','Paralelo'],[(x.id,x.nombre+' '+x.apellido,getattr(x,'cedula',None) or 'Sin registrar',nivel(x),x.paralelo.nombre if x.paralelo else 'Sin asignar') for x in es])
    f=ctk.CTkFrame(self.body,fg_color='white'); f.pack(fill='x',padx=16,pady=12)
    ctk.CTkLabel(f,text='Número de cédula').pack(pady=5)
    e=ctk.CTkEntry(f,width=320); e.pack()
    info=ctk.CTkLabel(f,text='',wraplength=650); info.pack(pady=5)
    perfil=ctk.CTkLabel(f,text='Nivel académico: —',wraplength=650); perfil.pack(pady=5)
    aviso=ctk.CTkLabel(f,text='',wraplength=650); aviso.pack(pady=5)
    elegido=[None]; opciones={}
    combo=ctk.CTkLabel(f,text='Paralelo registrado: —'); combo.pack(pady=8)
    # Operación de vista: recibe _.
    def vista(_=None):
        p=elegido[0].paralelo if elegido[0] else None; sesiones=self.api.sesiones_estudiante(elegido[0]) if elegido[0] else []; save.configure(state='normal' if sesiones else 'disabled')
        preview.delete(*preview.get_children())
        # Recorre enumerate(sesiones) y procesa cada elemento.
        for i,a in enumerate(sesiones):
            # Decisión: ejecuta este bloque si se cumple p is not None.
            if p is not None:
                preview.insert('','end',values=(a.paralelo.nivel,a.paralelo.nombre,a.materia.nombre,a.docente.nombre if a.docente else 'Sin asignar',a.franja.dia,a.franja.horaInicio,a.franja.horaFin,a.aula.numero),tags=('even' if i%2==0 else 'odd',))
    # Operación de limpiar: utiliza el estado o los datos del contexto actual.
    def limpiar():
        elegido[0]=None; opciones.clear(); info.configure(text=''); perfil.configure(text='Nivel académico: —'); aviso.configure(text=''); combo.configure(text='Paralelo registrado: —'); vista()
    # Operación de cargar: recibe x.
    def cargar(x):
        elegido[0]=x; p=x.paralelo
        e.delete(0,'end'); e.insert(0,getattr(x,'cedula',None) or '')
        info.configure(text=f'{x.nombre} {x.apellido} | {x.correo} | Paralelo actual: '+(p.nombre if p else 'Sin asignar'))
        perfil.configure(text='Nivel académico registrado: '+nivel(x))
        opciones.clear(); opciones.update({p.nombre:p} if p else {})
        combo.configure(text='Paralelo registrado: '+(p.nombre if p else 'Sin asignar'))
        aviso.configure(text='' if self.api.sesiones_estudiante(x) else 'No hay sesiones registradas para este paralelo.')
        vista()
    # Operación de buscar: utiliza el estado o los datos del contexto actual.
    def buscar():
        ced=e.get(); limpiar(); cargar(self.api.estudiante_por_cedula(self.u,ced))
    # Registra o persiste los cambios de la operación actual.
    def guardar():
        x=elegido[0]; p=x.paralelo if x else None
        # Decisión: ejecuta este bloque si se cumple x is None or p is None.
        if x is None or p is None: raise ValueError('Seleccione estudiante y paralelo compatible')
        self.api.confirmar_horario_estudiante(self.u,x); self.horario_estudiantil(getattr(x,'cedula',None))
    ctk.CTkButton(f,text='Buscar estudiante',command=lambda:self.safe(buscar)).pack(pady=5)
    save=ctk.CTkButton(f,text='Asignar horario',state='disabled',command=lambda:self.safe(guardar)); save.pack(pady=8)
    ctk.CTkLabel(self.body,text='Horario del paralelo seleccionado').pack()
    preview=self.table(['Nivel','Paralelo','Materia','Docente','Día','Inicio','Fin','Aula'],[])
    # Recorre preview.master.winfo_children() y procesa cada elemento.
    for widget in preview.master.winfo_children():
        # Decisión: ejecuta este bloque si se cumple isinstance(widget, ctk.CTkLabel).
        if isinstance(widget,ctk.CTkLabel): widget.destroy()
    e.bind('<KeyRelease>',lambda _:limpiar())
    tabla.bind('<<TreeviewSelect>>',lambda _: self.safe(lambda:cargar(self.api.buscar(es,tabla.item(tabla.selection()[0],'values')[0]))) if tabla.selection() else None)
    # Decisión: ejecuta este bloque si se cumple cedula.
    if cedula: e.insert(0,cedula); self.safe(buscar)
