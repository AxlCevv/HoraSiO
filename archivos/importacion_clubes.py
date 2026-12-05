"""Plantilla y lectura de clubes; la validación pertenece al servicio."""
from openpyxl import Workbook, load_workbook
from servicios.clubes import preparar_club
HEADERS=['Club','Día','Inicio','Fin','Lugar']
def plantilla(path):
    w=Workbook(); w.active.append(HEADERS); w.save(path); w.close()
def preparar(api,u,path):
    w=load_workbook(path,read_only=True,data_only=True)
    try: rows=list(w.active.values)
    finally: w.close()
    if not rows or list(rows[0])!=HEADERS: raise ValueError('Use la plantilla de clubes')
    existentes=list(api.s.centro.get('clubes',[])); validas=[]; errores=[]
    for i,r in enumerate(rows[1:],2):
        if not any(r): continue
        try:
            c=preparar_club(api,u,r,existentes); existentes.append(c); validas.append(r)
        except (ValueError,TypeError) as e: errores.append(f'Fila {i}: {e}')
    return validas,errores