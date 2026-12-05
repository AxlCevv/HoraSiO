# Intercambio de información mediante archivos.
# ORGANIZACIÓN DEL CÓDIGO: módulo de archivos / exportaciones.
from openpyxl import Workbook, load_workbook
from openpyxl.styles import Font, PatternFill
from openpyxl.utils import get_column_letter
from modelos.horarios import Horario, PreAsignacion, FranjaHoraria, minutos
from servicios.gestion import nuevo_id
import unicodedata
# Operación de normal: recibe v.
def normal(v):
    return "".join(c for c in unicodedata.normalize("NFKD"," ".join(str(v if v is not None else "").split()).casefold()) if not unicodedata.combining(c))
CAB=['Asignatura','Docente','Paralelo','Aula','Día','Inicio','Fin','Inscritos']
# Operación de excel: recibe path, headers, rows.
def excel(path,headers,rows):
    w=Workbook(); s=w.active; s.title='Horario'; s.append(headers)
    # Recorre rows y procesa cada elemento.
    for row in rows:
        s.append(row)
        # Recorre s[s.max_row] y procesa cada elemento.
        for c in s[s.max_row]:
            # Decisión: ejecuta este bloque si se cumple isinstance(c.value, str).
            if isinstance(c.value,str): c.data_type='s'
    # Recorre s[1] y procesa cada elemento.
    for c in s[1]: c.font=Font(bold=True,color='FFFFFF'); c.fill=PatternFill('solid',fgColor='172B4D')
    # Recorre s.columns y procesa cada elemento.
    for col in s.columns: s.column_dimensions[get_column_letter(col[0].column)].width=min(45,max(14,max(len(str(c.value or '')) for c in col)+2))
    s.freeze_panes='A2'; s.auto_filter.ref=s.dimensions; w.save(path)
# Operación de resolver paralelo: recibe s, valor, nivel.
def resolver_paralelo(s, valor, nivel=None):
    key=normal(valor); nk=normal(nivel)
    candidatos=[p for p in s.paralelos if key and key in {normal(p.id),normal(p.nombre),normal(p.nivel+' | '+p.nombre),normal(f'{p.id} | {p.nivel} - {p.nombre}')}]
    exactos=[p for p in candidatos if not nk or normal(p.nivel)==nk]
    # Decisión: ejecuta este bloque si se cumple len(exactos) == 1.
    if len(exactos)==1: return exactos[0]
    opciones='; '.join(f'{p.id}: {p.nivel} / {p.nombre}' for p in (candidatos or s.paralelos)[:15]) or 'ninguno'
    raise ValueError(f'Paralelo {"ambiguo" if len(exactos)>1 else "inexistente"}: {valor}; nivel solicitado: {nivel or "sin indicar"}. Disponibles: {opciones}. Abra Coordinador > Recursos académicos > Importar Paralelo (04_paralelos.xlsx). El nivel debe coincidir; no se sustituye por un paralelo histórico.')

# Operación de plantilla horarios: recibe path, s.
def plantilla_horarios(path,s):
    from openpyxl.worksheet.datavalidation import DataValidation
    excel(path,['Asignatura','Nivel','Paralelo','Aula','Día','Inicio','Fin','Inscritos'],[])
    w=load_workbook(path); ws=w.active; ws.title='Datos'
    cat=w.create_sheet('Catálogos'); cat.append(['Código materia','Nivel registrado','ID paralelo','Nombre paralelo','Aula','Día'])
    from servicios.gestion import DIAS
    from itertools import zip_longest
    # Recorre zip_longest([m.codigo for m in s.materias], [p.nivel for p in s.paralelos], [str(p.id) for p... y procesa cada elemento.
    for row in zip_longest([m.codigo for m in s.materias],[p.nivel for p in s.paralelos],[str(p.id) for p in s.paralelos],[p.nombre for p in s.paralelos],[a.numero for a in s.aulas],DIAS): cat.append(row)
    # Recorre [('A', 'A', len(s.materias)), ('B', 'B', len(s.paralelos)), ('C', 'C', len(s.paralelos)), ('... y procesa cada elemento.
    for col,src,count in [('A','A',len(s.materias)),('B','B',len(s.paralelos)),('C','C',len(s.paralelos)),('D','E',len(s.aulas)),('E','F',len(DIAS))]:
        # Decisión: ejecuta este bloque si se cumple count.
        if count:
            dv=DataValidation(type='list',formula1=f'INDIRECT("\'Catálogos\'!${src}$2:${src}${count+1}")',allow_blank=True); dv.showErrorMessage=True; ws.add_data_validation(dv); dv.add(f'{col}2:{col}1001')
    # Recorre 'ABCDEFGH' y procesa cada elemento.
    for col in 'ABCDEFGH': ws.column_dimensions[col].width=28
    # Recorre 'ABCDEF' y procesa cada elemento.
    for col in 'ABCDEF': cat.column_dimensions[col].width=32
    info=w.create_sheet('Instrucciones'); info.append(['Use el ID del paralelo y su nivel exacto de Catálogos.']); info.append(['Los horarios se importan sin docente. No modifique los encabezados.']); info.column_dimensions['A'].width=95
    w.save(path)

# Operación de preparar: recibe api, u, path, oferta.
def preparar(api,u,path,oferta=False):
    api.permiso(u,'Coordinador'); s=api.s; h=s.horario_actual; temp=Horario(h.id,h.periodo); temp.preasignaciones=list(h.preasignaciones)
    # Operación de buscar: recibe xs, v, labels, tipo.
    def buscar(xs,v,labels,tipo):
        key=normal(v)
        matches=[x for x in xs if key and key in [normal(z) for z in labels(x) if z is not None]]
        # Decisión: ejecuta este bloque si se cumple len(matches) != 1.
        if len(matches)!=1: raise ValueError(f'{tipo} {"inexistente" if not matches else "ambiguo"}: {v}. Verifique el registro o use su identificador único.')
        return matches[0]
    aliases=[('asignatura','materia','codigo materia'),('docente','profesor','correo docente','cedula docente'),('paralelo',),('aula',),('dia',),('inicio','hora inicio'),('fin','hora fin')]
    # Operación de header: recibe v.
    def header(v): return ' '.join(normal(v).replace('_',' ').split())
    w=load_workbook(path,read_only=True,data_only=True)
    # Intenta la operación y aplica el manejo de excepciones definido abajo.
    try:
        candidatas=[]; errores=[]; count=0
        # Recorre w.worksheets y procesa cada elemento.
        for ws in w.worksheets:
            # Recorre enumerate(ws.iter_rows(values_only=True), 1) y procesa cada elemento.
            for n,row in enumerate(ws.iter_rows(values_only=True),1):
                keys=[header(v) for v in row]
                indices=[[i for i,k in enumerate(keys) if k in group] for group in aliases]
                # Decisión: ejecuta este bloque si se cumple all((len(x) == 1 or (j == 1 and oferta and (not x)) for j, x in enumerate(indices))).
                if all(len(x)==1 or (j==1 and oferta and not x) for j,x in enumerate(indices)):
                    candidatas.append((ws,n,[x[0] if x else None for x in indices],keys.index('nivel') if 'nivel' in keys else None,keys.index('inscritos') if 'inscritos' in keys else None)); break
        # Decisión: ejecuta este bloque si se cumple not candidatas.
        if not candidatas: raise ValueError('No se encontraron encabezados de horarios. Utilice: '+', '.join(CAB[:7]))
        # Recorre candidatas y procesa cada elemento.
        for ws,n,idx,level,ins in candidatas:
            # Recorre enumerate(ws.iter_rows(min_row=n + 1, values_only=True), n + 1) y procesa cada elemento.
            for i,row in enumerate(ws.iter_rows(min_row=n+1,values_only=True),n+1):
                # Decisión: ejecuta este bloque si se cumple not any((v is not None and str(v).strip() for v in row)).
                if not any(v is not None and str(v).strip() for v in row): continue
                count+=1
                # Intenta la operación y aplica el manejo de excepciones definido abajo.
                try:
                    m,d,p,a,day,start,end=[row[j] if j is not None and j<len(row) else None for j in idx]
                    nivel=row[level] if level is not None and level<len(row) else None
                    m=buscar(s.materias,m,lambda x:[x.id,x.nombre,x.codigo],'Asignatura')
                    d=None if oferta else buscar([x for x in s.usuarios if x.rol=='Docente'],d,lambda x:[x.id,x.correo,x.nombre+' '+x.apellido,getattr(x,'cedula',None)],'Docente')
                    p=resolver_paralelo(s,p,nivel)
                    a=buscar(s.aulas,a,lambda x:[x.id,x.numero],'Aula')
                    from servicios.gestion import DIAS
                    day=next((z for z in DIAS if normal(z)==normal(day)),str(day))
                    # Operación de fmt: recibe v.
                    def fmt(v):
                        t=minutos(v); return f'{t//60:02}:{t%60:02}'
                    x=PreAsignacion(nuevo_id(temp.preasignaciones),m,a,p,d,FranjaHoraria(day,fmt(start),fmt(end)),row[ins] if ins is not None and ins<len(row) else None); api.validar_clase(x,temp); temp.preasignaciones.append(x)
                except Exception as e: errores.append(f'{ws.title}, Fila {i}: {e}')
        # Decisión: ejecuta este bloque si se cumple not count.
        if not count: raise ValueError('La plantilla contiene encabezados, pero ninguna sesión. Guarde el Excel con datos antes de importar.')
        # Decisión: ejecuta este bloque si se cumple errores.
        if errores: raise ValueError('Importación cancelada; no se guardaron cambios.\n'+'\n'.join(errores[:15])+(f'\nOtros errores: {len(errores)-15}' if len(errores)>15 else ''))
    finally: w.close()
    return temp.preasignaciones[len(h.preasignaciones):]
# Operación de pdf: recibe path, user, headers, rows.
def pdf_tabla(path,user,headers,rows):
    from reportlab.platypus import SimpleDocTemplate, Paragraph, Table, TableStyle, Spacer
    from reportlab.lib.pagesizes import A4, landscape
    from reportlab.lib.styles import getSampleStyleSheet
    from reportlab.lib import colors
    from xml.sax.saxutils import escape
    styles=getSampleStyleSheet(); style=styles['BodyText']; style.fontSize=9
    data=[[Paragraph(escape(str(v)),style) for v in row] for row in [headers]+list(rows)]
    t=Table(data,repeatRows=1,colWidths=[(landscape(A4)[0]-72)/len(headers)]*len(headers)); t.setStyle(TableStyle([('BACKGROUND',(0,0),(-1,0),colors.HexColor('#DCE7F5')),('GRID',(0,0),(-1,-1),.3,colors.grey),('VALIGN',(0,0),(-1,-1),'TOP')]))
    SimpleDocTemplate(path,pagesize=landscape(A4)).build([Paragraph('HoraSiO | Horario personal',styles['Title']),Paragraph(escape(user.nombre+' '+user.apellido+' · '+user.rol),styles['Normal']),Spacer(1,16),t])


# Gestiona la operación de pdf.
def pdf(path,user,headers,rows,centro=None,periodo='',titulo='Horario semanal'):
    """Exportación semanal: comparte clasificación y geometría con la vista."""
    from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer
    from reportlab.graphics.shapes import Drawing, Rect, String, Line
    from reportlab.lib.pagesizes import A4, landscape
    from reportlab.lib.styles import getSampleStyleSheet
    from reportlab.lib.colors import HexColor
    from xml.sax.saxutils import escape
    from ui.vistas.calendario import bloques, detalle_sesion
    from servicios.colores_horario import segmentos
    from reportlab.lib.utils import simpleSplit
    centro=centro or {}; rows=list(rows); dias,inicio,fin,items=bloques(rows)
    styles=getSampleStyleSheet(); story=[Paragraph(escape(centro.get('nombre','HoraSiO')),styles['Title']),Paragraph(escape(titulo+' · '+user.nombre+' '+user.apellido+' · '+user.rol+' · '+str(periodo)),styles['Normal']),Spacer(1,12)]
    # Paginación por intervalos de seis horas para conservar legibilidad.
    for base in range(inicio,fin,360):
        limite=min(base+360,fin); w=750; col=100; escala=0.85; h=(limite-base)*escala+25
        d=Drawing(w,h); dark=HexColor('#172944'); grid=HexColor('#CBD5E1')
        for i,dia in enumerate(dias):
            x=50+i*col; d.add(Rect(x,h-25,col,25,fillColor=dark,strokeColor=None)); d.add(String(x+col/2,h-16,dia,fontSize=10,textAnchor='middle',fillColor=HexColor('#FFFFFF'))); d.add(Line(x,0,x,h-25,strokeColor=grid))
        for t in range(base,limite+1,60):
            y=h-25-(t-base)*escala; d.add(Line(50,y,w,y,strokeColor=grid)); d.add(String(4,y+2,f'{t//60:02}:00',fontSize=8))
        for r,day,a,b,l,n in items:
            if b<=base or a>=limite: continue
            x=50+day*col+l*col/n+1; width=col/n-2
            for sa,sb,c in segmentos(r,a,b,centro.get('importancia_materias',{})):
                sa=max(sa,base); sb=min(sb,limite)
                if sa<sb: d.add(Rect(x,h-25-(sb-base)*escala,width,(sb-sa)*escala,fillColor=HexColor(c),strokeColor=grid))
            y=h-25-(max(a,base)-base)*escala-10; bottom=h-25-(min(b,limite)-base)*escala
            for text in detalle_sesion(r,user.rol).splitlines():
                for line in simpleSplit(text,'Helvetica',7,max(5,width-5)):
                    if y<bottom+2: break
                    d.add(String(x+2,y,line,fontSize=7,fillColor=dark)); y-=9
        story.extend([d,Spacer(1,10)])
    SimpleDocTemplate(path,pagesize=landscape(A4),leftMargin=35,rightMargin=35,topMargin=25,bottomMargin=25).build(story)