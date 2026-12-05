# Intercambio de información mediante archivos.
# ORGANIZACIÓN DEL CÓDIGO: módulo de archivos / importacion_usuarios.
"""Previsualización sin escrituras y plantillas compatibles con Excel anterior."""
from servicios.academico import perfil, etiqueta
from openpyxl import Workbook, load_workbook
from openpyxl.styles import Font, PatternFill
import unicodedata

# Operación de normal: recibe v.
def normal(v):
    return ''.join(c for c in unicodedata.normalize('NFD',str(v or '').strip().lower()) if unicodedata.category(c)!='Mn')

# Operación de plantilla: recibe path, s, rol.
def plantilla(path,s,rol=None):
    w=Workbook(); ws=w.active; ws.title='Usuarios'
    opciones=s.centro.get('academicos',[]) if hasattr(s,'centro') else []
    headers=['Nombre','Apellido','Correo','Cédula']+(['Perfil'] if opciones else [])
    # Decisión: ejecuta este bloque si se cumple rol == 'Estudiante'.
    # El estudiante selecciona su paralelo después de activar su cuenta.
    ws.append(headers); ws.freeze_panes='A2'
    # Recorre ws[1] y procesa cada elemento.
    for c in ws[1]: c.font=Font(bold=True,color='FFFFFF'); c.fill=PatternFill('solid',fgColor='305BDF'); ws.column_dimensions[c.column_letter].width=25 if c.column!=5 else 55
    ws.column_dimensions['D'].number_format='@'
    # Decisión: ejecuta este bloque si se cumple opciones.
    if opciones:
        cat=w.create_sheet('Perfiles permitidos'); cat.append([etiqueta(s.centro['tipo'])]); cat.column_dimensions['A'].width=60
        # Recorre opciones y procesa cada elemento.
        for p in opciones: cat.append([p])
        cat['C1']='Docentes: separar perfiles completos con punto y coma (;).'; cat['C2']='Estudiantes: un solo perfil.'
    # Decisión: ejecuta este bloque si se cumple rol == 'Estudiante'.
    if rol=='Estudiante':
        cat=w.create_sheet('Paralelos'); cat.append(['ID','Nivel','Paralelo'])
        # Recorre getattr(s, 'paralelos', []) y procesa cada elemento.
        for p in getattr(s,'paralelos',[]): cat.append([p.id,p.nivel,p.nombre])
    w.save(path); w.close()

# Operación de preparar: recibe path, api, admin, rol, exigir_paralelo.
def preparar(path,api,admin,rol,exigir_paralelo=False):
    api.permiso(admin,'Coordinador')
    if rol not in ('Docente','Estudiante'): raise ValueError('Rol no autorizado')
    w=load_workbook(path,read_only=True,data_only=True)
    # Intenta la operación y aplica el manejo de excepciones definido abajo.
    try: rows=list(w.active.values)
    finally: w.close()
    # Decisión: ejecuta este bloque si se cumple not rows.
    if not rows: raise ValueError('Archivo vacío')
    h=[normal(x) for x in rows[0]]; required=['nombre','apellido','correo','cedula']
    # Decisión: ejecuta este bloque si se cumple any((h.count(k) != 1 for k in required)).
    if any(h.count(k)!=1 for k in required): raise ValueError('Encabezados requeridos: Nombre, Apellido, Correo, Cédula')
    idx=[h.index(k) for k in required]; pi=next((h.index(k) for k in ('perfil','perfil academico') if k in h),None)
    qi=h.index('paralelo') if 'paralelo' in h else None
    emails={x.correo.lower() for x in api.s.usuarios}; ids={getattr(x,'cedula',None) for x in api.s.usuarios}; result=[]
    # Recorre enumerate(rows[1:], 2) y procesa cada elemento.
    for i,row in enumerate(rows[1:],2):
        # Decisión: ejecuta este bloque si se cumple not any((v is not None and str(v).strip() for v in row)).
        if not any(v is not None and str(v).strip() for v in row): continue
        # Operación de cell: recibe j.
        def cell(j): return str(row[j]).strip() if j is not None and j<len(row) and row[j] is not None else ''
        n,a,c,ced=[cell(j) for j in idx]; c=c.lower(); ps=[v.strip() for v in cell(pi).split(';') if v.strip()]
        paralelo=None
        # Intenta la operación y aplica el manejo de excepciones definido abajo.
        try:
            # Decisión: ejecuta este bloque si se cumple not n or not a or '@' not in c or (not c.split('@')[0]) or (not c.split('@')[-1]) or (c.coun....
            if not n or not a or '@' not in c or not c.split('@')[0] or not c.split('@')[-1] or c.count('@')!=1 or any(v.isspace() for v in c): raise ValueError('Nombre, apellido o correo inválido')
            # Decisión: ejecuta este bloque si se cumple c in emails.
            if c in emails: raise ValueError('Correo duplicado')
            api.validar_cedula(ced)
            # Decisión: ejecuta este bloque si se cumple ced in ids.
            if ced in ids: raise ValueError('Cédula duplicada')
            # Decisión: ejecuta este bloque si se cumple hasattr(api.s, 'directorio') and (not api.s.directorio.identidad_disponible(api.s, c, ced)).
            if hasattr(api.s,'directorio') and not api.s.directorio.identidad_disponible(api.s,c,ced): raise ValueError('Identificación registrada en otra institución')
            perfil(api.s,rol,ps)
            paralelo=None
            # Decisión: ejecuta este bloque si se cumple rol == 'Estudiante' and (exigir_paralelo or qi is not None).
            if rol=='Estudiante' and exigir_paralelo:
                from archivos.exportaciones import resolver_paralelo
                from types import SimpleNamespace
                # Decisión: ejecuta este bloque si se cumple not cell(qi).
                if not cell(qi): raise ValueError('Paralelo obligatorio')
                paralelo=resolver_paralelo(api.s,cell(qi),ps[0] if ps else None)
                api.validar_paralelo(SimpleNamespace(rol=rol,nombre=n,academicos=ps,paralelo=None),paralelo)
            emails.add(c); ids.add(ced); error=''
        except ValueError as e: error=str(e)
        result.append((i,(n,a,c,ced,ps,paralelo) if exigir_paralelo or qi is not None else (n,a,c,ced,ps),error))
    return result