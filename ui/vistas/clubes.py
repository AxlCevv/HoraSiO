"""Presentación de catálogo y planificación de clubes, separada del servicio (SRP)."""
import customtkinter as ctk
from tkinter import filedialog,messagebox
from servicios.clubes import catalogo_clubes,registrar_parametros,guardar_clubes,editar_sesion,eliminar_sesion
from servicios.colores_horario import DIAS
from archivos import importacion_clubes as imp
from archivos.exportaciones import excel
from openpyxl import load_workbook

PARAM=['Nombre','Código','Tipo','Descripción','Capacidad máxima']

def botones(app,parent,acciones):
    bar=ctk.CTkFrame(parent,fg_color='transparent'); bar.pack(pady=8)
    for nombre,fn in acciones: ctk.CTkButton(bar,text=nombre,command=lambda f=fn:app.safe(f)).pack(side='left',padx=4)

def parametros(app):
    ctk.CTkLabel(app.body,text='Configuración de parámetros de clubes',font=('Arial',18,'bold')).pack(pady=8)
    cat=catalogo_clubes(app.s.centro)
    app.table(PARAM,[[x[k] for k in ('nombre','codigo','tipo','descripcion','capacidad')] for x in cat])
    def guardar(*fila): registrar_parametros(app.api,app.u,[fila]); app.abrir_recursos()
    app.form(app.body,[(x,None) for x in PARAM],guardar,'Registrar parámetros')
    def plantilla():
        p=filedialog.asksaveasfilename(defaultextension='.xlsx',initialfile='parametros_clubes.xlsx')
        if p: excel(p,PARAM,[])
    def importar():
        p=filedialog.askopenfilename(filetypes=[('Excel','*.xlsx')])
        if not p:return
        w=load_workbook(p,read_only=True,data_only=True)
        try: filas=list(w.active.values)
        finally:w.close()
        if not filas or list(filas[0])!=PARAM:raise ValueError('Use la plantilla de parámetros')
        datos=[r for r in filas[1:] if any(v is not None for v in r)]
        registrar_parametros(app.api,app.u,datos); app.abrir_recursos()
    botones(app,app.body,[('Importar parámetros',importar),('Plantilla parámetros',plantilla)])

def planificar(app):
    app.api.permiso(app.u,'Coordinador'); app.page('Planificación de horarios'); app.tabs_planificacion(True)
    cat=catalogo_clubes(app.s.centro); nombres=[x['nombre'] for x in cat]; clubes=app.s.centro.setdefault('clubes',[])
    # Distribución equivalente a la planificación institucional.
    stats=ctk.CTkFrame(app.body,fg_color='transparent'); stats.pack(fill='x',padx=12,pady=8)
    for titulo,total in [('Clubes registrados',len(cat)),('Sesiones planificadas',len(clubes))]:
        card=ctk.CTkFrame(stats,fg_color='white'); card.pack(side='left',expand=True,fill='x',padx=5)
        ctk.CTkLabel(card,text=titulo).pack(pady=(10,0)); ctk.CTkLabel(card,text=str(total),font=('Arial',26,'bold')).pack(pady=8)
    area=ctk.CTkFrame(app.body,fg_color='white'); area.pack(fill='both',expand=True,padx=12,pady=8)
    f=ctk.CTkFrame(area,fg_color='#F1F5F9'); f.pack(side='left',fill='y',padx=10,pady=10)
    right=ctk.CTkFrame(area,fg_color='white'); right.pack(side='left',fill='both',expand=True,padx=8,pady=10)
    estado=ctk.CTkLabel(f,text='Nueva sesión',font=('Arial',19,'bold')); estado.pack(pady=10)
    entries=[]; editing=[None]
    for label,opts in [('Club',nombres or ['Sin clubes registrados']),('Día',DIAS),('Inicio HH:MM',None),('Fin HH:MM',None),('Lugar',None)]:
        ctk.CTkLabel(f,text=label).pack(anchor='w',padx=12)
        e=ctk.CTkComboBox(f,values=opts,state='readonly',width=230) if opts else ctk.CTkEntry(f,width=230); e.pack(fill='x',padx=12,pady=4); entries.append(e)
        if opts:e.set(opts[0])
    def seleccionado():
        if len(t.selection())!=1:raise ValueError('Seleccione una sesión')
        return int(t.item(t.selection()[0],'values')[0])
    def cargar(reutilizar=False):
        i=seleccionado(); r=clubes[i]['fila']; editing[0]=None if reutilizar else i
        for e,v in zip(entries,[r[3],*r[:3],r[5]]):
            if isinstance(e,ctk.CTkComboBox):e.set(v)
            else:e.delete(0,'end');e.insert(0,v)
        estado.configure(text='Nueva sesión reutilizada' if reutilizar else 'Editando sesión')
        registrar.configure(state='normal' if reutilizar else 'disabled'); cambios.configure(state='disabled' if reutilizar else 'normal'); cancelar.configure(state='normal')
    def guardar():
        campos=[e.get() for e in entries]
        if campos[0] not in nombres:raise ValueError('Registre primero los parámetros del club')
        if editing[0] is None:guardar_clubes(app.api,app.u,[campos])
        else:editar_sesion(app.api,app.u,editing[0],campos)
        planificar(app)
    registrar=ctk.CTkButton(f,text='Registrar sesión',command=lambda:app.safe(guardar)); registrar.pack(fill='x',padx=12,pady=6)
    acciones=ctk.CTkFrame(f,fg_color='transparent'); acciones.pack(padx=8,pady=4)
    cambios=ctk.CTkButton(acciones,text='Guardar cambios',width=115,state='disabled',command=lambda:app.safe(guardar)); cambios.pack(side='left',padx=2)
    cancelar=ctk.CTkButton(acciones,text='Cancelar edición',width=115,state='disabled',command=lambda:app.safe(lambda:planificar(app))); cancelar.pack(side='left',padx=2)
    def eliminar():
        i=seleccionado()
        if messagebox.askyesno('Confirmar','¿Eliminar sesión?'):eliminar_sesion(app.api,app.u,i);planificar(app)
    def plantilla():
        p=filedialog.asksaveasfilename(defaultextension='.xlsx',initialfile='horarios_clubes.xlsx')
        if p:imp.plantilla(p)
    def importar():
        p=filedialog.askopenfilename(filetypes=[('Excel','*.xlsx')])
        if not p:return
        filas,errores=imp.preparar(app.api,app.u,p); validas=[]
        for r in filas:
            if str(r[0]).strip() in nombres:validas.append(r)
            else:errores.append(f'Club sin parámetros: {r[0]}')
        win=ctk.CTkToplevel(app);win.title('Vista previa de horarios de clubes');win.geometry('850x500');win.transient(app);win.grab_set()
        app.table(imp.HEADERS,validas,parent=win)
        ctk.CTkLabel(win,text=f'Válidos: {len(validas)} | Errores: {len(errores)}').pack()
        if errores:
            txt=ctk.CTkTextbox(win,height=100);txt.pack(fill='x');txt.insert('1.0','\n'.join(errores));txt.configure(state='disabled')
        def confirmar():
            if not validas:raise ValueError('No hay registros válidos')
            guardar_clubes(app.api,app.u,validas);win.destroy();planificar(app)
        botones(app,win,[('Importar válidos',confirmar),('Cancelar',win.destroy)])
    def exportar():
        p=filedialog.asksaveasfilename(defaultextension='.xlsx')
        if p:excel(p,imp.HEADERS,[(c['fila'][3],*c['fila'][:3],c['fila'][5]) for c in clubes])
    botones(app,right,[('Editar horario',cargar),('Reutilizar',lambda:cargar(True)),('Eliminar',eliminar)])
    botones(app,right,[('Importar Excel',importar),('Plantilla Excel',plantilla),('Exportar Excel',exportar)])
    t=app.table(['ID']+imp.HEADERS,[(i,c['fila'][3],*c['fila'][:3],c['fila'][5]) for i,c in enumerate(clubes)],parent=right)
    t.configure(height=15)
