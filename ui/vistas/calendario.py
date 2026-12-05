# Presentación gráfica y eventos de interacción.
"""Vista semanal: presentación independiente de los servicios (SOLID: SRP)."""
from modelos.horarios import minutos


# Calcula posiciones temporales y carriles de sesiones simultáneas para el calendario.
def bloques(rows, inicio='07:00', fin='18:00'):
    """Calcula posiciones en minutos, incluyendo sesiones parciales y simultáneas."""
    from servicios.colores_horario import DIAS
    dias=DIAS
    inicio,fin=minutos(inicio),minutos(fin)
    # Recorre rows y procesa cada elemento.
    for r in rows:
        inicio=min(inicio,minutos(r[1])); fin=max(fin,minutos(r[2]))
    inicio=inicio//60*60; fin=(fin+59)//60*60
    resultado=[]
    # Recorre dias y procesa cada elemento.
    for dia in dias:
        grupo=sorted((r for r in rows if r[0]==dia),key=lambda r:minutos(r[1]))
        finales=[]; cluster=[]
        # Operación de cerrar: utiliza el estado o los datos del contexto actual.
        def cerrar():
            resultado.extend((r,dias.index(dia),a,b,l,len(finales)) for r,a,b,l in cluster)
        # Recorre grupo y procesa cada elemento.
        for r in grupo:
            a,b=minutos(r[1]),minutos(r[2])
            # Decisión: ejecuta este bloque si se cumple finales and a >= max(finales).
            if finales and a>=max(finales):
                cerrar(); finales=[]; cluster=[]
            l=next((i for i,f in enumerate(finales) if f<=a),len(finales))
            # Decisión: ejecuta este bloque si se cumple l == len(finales).
            if l==len(finales): finales.append(b)
            else: finales[l]=b
            cluster.append((r,a,b,l))
        # Decisión: ejecuta este bloque si se cumple cluster.
        if cluster: cerrar()
    return dias,inicio,fin,resultado


def detalle_sesion(r, rol):
    """Presenta los campos propios de cada tipo de sesión."""
    base=f'{r[3]}\n{r[1]} – {r[2]}'
    if r[6]=='Personal':
        return base+f'\nLugar: {r[5]}\nTipo: Personal'
    if r[6]=='Club':
        return base+f'\nLugar: {r[5]}\nDía: {r[0]}\nTipo: Club'
    return base+f'\nAula: {r[5]}\nParalelo: {r[7]}\n'+(f'Inscritos: {r[8]}' if rol=='Docente' else f'Docente: {r[4]}')

# Operación de mostrar: recibe parent, rows, rol.
def mostrar(parent, rows, rol, clasificacion=None, fin="18:00"):
    from servicios.colores_horario import segmentos
    import tkinter as tk
    from tkinter import ttk, messagebox
    dias,inicio,fin,items=bloques(rows,fin=fin)
    marco=ttk.Frame(parent); marco.pack(fill='both',expand=True,padx=16,pady=8)
    canvas=tk.Canvas(marco,bg='white',highlightthickness=0,height=490)
    sy=ttk.Scrollbar(marco,orient='vertical',command=canvas.yview)
    sx=ttk.Scrollbar(marco,orient='horizontal',command=canvas.xview)
    canvas.configure(yscrollcommand=sy.set,xscrollcommand=sx.set)
    marco.columnconfigure(0,weight=1); marco.rowconfigure(0,weight=1)
    canvas.grid(row=0,column=0,sticky='nsew'); sy.grid(row=0,column=1,sticky='ns'); sx.grid(row=1,column=0,sticky='ew')
    colores=['#DBEAFE','#DCFCE7','#EDE9FE','#FEF3C7','#FCE7F3']
    materias={m:colores[i%len(colores)] for i,m in enumerate(sorted({r[3] for r in rows}))}
    # Redibuja la cuadrícula y los bloques según el tamaño del lienzo.
    def dibujar(event=None):
        canvas.delete('all'); ancho=max(150,(canvas.winfo_width()-82)/len(dias)); alto=96/60; top=38
        total=82+ancho*len(dias); bottom=top+(fin-inicio)*alto
        # Recorre enumerate(dias) y procesa cada elemento.
        for i,d in enumerate(dias):
            x=82+i*ancho; canvas.create_rectangle(x,0,x+ancho,top,fill='#E4EBF5',outline='white'); canvas.create_text(x+ancho/2,19,text=d,fill='#172B4D',font=('Segoe UI',11,'bold'))
            canvas.create_line(x,top,x,bottom,fill='#DCE3ED')
        # Recorre range(inicio, fin + 1, 60) y procesa cada elemento.
        for h in range(inicio,fin+1,60):
            y=top+(h-inicio)*alto; canvas.create_line(82,y,total,y,fill='#DCE3ED'); canvas.create_text(40,y+9,text=f'{h//60:02}:00',fill='#475569')
        # Recorre enumerate(items) y procesa cada elemento.
        for i,(r,d,a,b,l,n) in enumerate(items):
            w=ancho/n; x=82+d*ancho+l*w+3; y=top+(a-inicio)*alto+2; y2=top+(b-inicio)*alto-2; tag=f'clase{i}'
            detalle=detalle_sesion(r,rol)
            for sa,sb,color in segmentos(r,a,b,clasificacion):
                canvas.create_rectangle(x,top+(sa-inicio)*alto+2,x+w-6,max(top+(sa-inicio)*alto+3,top+(sb-inicio)*alto-2),fill=color,outline='#A6B8D0',tags=tag)
            # En sesiones cortas se muestra un resumen; clic abre todos los datos.
            # Mide cada línea con la fuente real; nunca dibuja fuera del bloque.
            from tkinter.font import Font
            fuente=Font(root=canvas,family='Segoe UI',size=9)
            espacio=max(0,w-16); altura=max(0,y2-y-6)
            paso=fuente.metrics('linespace')
            for j,linea in enumerate(detalle.splitlines()[:int(altura//paso)]):
                if fuente.measure(linea)>espacio:
                    while linea and fuente.measure(linea+'…')>espacio: linea=linea[:-1]
                    linea=linea+'…' if linea else ''
                if linea: canvas.create_text(x+5,y+3+j*paso,anchor='nw',text=linea,font=fuente,fill='#172B4D',tags=tag)
            canvas.tag_bind(tag,'<Button-1>',lambda e,t=detalle:messagebox.showinfo('Detalle de sesión',t,parent=canvas))
        # Decisión: ejecuta este bloque si se cumple not rows.
        if not rows: canvas.create_text(total/2,top+35,text='No tienes horarios asignados',fill='#64748B')
        canvas.configure(scrollregion=(0,0,total,bottom+20))
    canvas.bind('<Configure>',dibujar); dibujar()
    return marco
