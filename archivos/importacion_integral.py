# Intercambio de información mediante archivos.
# ORGANIZACIÓN DEL CÓDIGO: módulo de archivos / importacion_integral.
"""Importación integral: ensayo en SQLite aislado y una sola escritura final."""
from tempfile import TemporaryDirectory
from pathlib import Path
from openpyxl import load_workbook, Workbook
from persistencia.sqlite_store import SQLiteStore
from modelos.gestion import SistemaGestion
from servicios.gestion import Servicio
from archivos.importacion_recursos import importar
from archivos.importacion_usuarios import preparar as usuarios
from archivos.exportaciones import preparar as horarios

HOJAS=('Centro educativo','Asignaturas','Aulas','Paralelos','Estudiantes','Docentes','Horarios')

# Operación de ejecutar: recibe api, admin, path, confirmar.
def ejecutar(api,admin,path,confirmar=False):
    api.permiso(admin,'Administrador')
    raise ValueError('Importación integral no disponible con roles separados. Importe usuarios como administrador y recursos y horarios como coordinador.')
    # Gestiona el recurso mediante un contexto para asegurar su salida.
    with TemporaryDirectory() as tmp:
        root=Path(tmp); store=SQLiteStore(root/'ensayo.db'); store.guardar_datos(api.s)
        s=SistemaGestion(store); a=Servicio(s); u=next(x for x in s.usuarios if x.id==admin.id)
        w=load_workbook(path,read_only=True,data_only=True)
        # Intenta la operación y aplica el manejo de excepciones definido abajo.
        try:
            # Decisión: ejecuta este bloque si se cumple any((n not in w.sheetnames for n in HOJAS)).
            if any(n not in w.sheetnames for n in HOJAS): raise ValueError('Hojas obligatorias: '+', '.join(HOJAS))
            paths={}
            # Recorre enumerate(HOJAS) y procesa cada elemento.
            for i,n in enumerate(HOJAS):
                b=Workbook(); rows=list(w[n].values)
                # Recorre rows y procesa cada elemento.
                for r in rows: b.active.append(r)
                paths[n]=root/f'{i}.xlsx'; b.save(paths[n]); b.close()
                # Decisión: ejecuta este bloque si se cumple i == 0.
                if i==0: centro=rows
        finally: w.close()
        # Decisión: ejecuta este bloque si se cumple not centro or list(centro[0]) != ['Nombre', 'Tipo', 'Carrera o especialidad', 'Semestres o g....
        if not centro or list(centro[0])!=['Nombre','Tipo','Carrera o especialidad','Semestres o grado']: raise ValueError('Centro educativo: encabezados incorrectos')
        rs=[r for r in centro[1:] if any(r)]
        # Decisión: ejecuta este bloque si se cumple not rs or len({r[:2] for r in rs}) != 1.
        if not rs or len({r[:2] for r in rs})!=1: raise ValueError('Centro educativo: indique una sola institución')
        a.configurar_academia(u,str(rs[0][0]),str(rs[0][1]),[(r[2],r[3]) for r in rs])
        result={}
        # Recorre zip(HOJAS[1:4], ('Materia', 'Aula', 'Paralelo')) y procesa cada elemento.
        for n,t in zip(HOJAS[1:4],('Materia','Aula','Paralelo')):
            # Intenta la operación y aplica el manejo de excepciones definido abajo.
            try: result[n]=importar(a,u,paths[n],t)[0]
            except ValueError as e: raise ValueError(f'{n}: {e}') from e
        # Recorre [('Estudiantes', 'Estudiante'), ('Docentes', 'Docente')] y procesa cada elemento.
        for n,rol in [('Estudiantes','Estudiante'),('Docentes','Docente')]:
            rows=usuarios(paths[n],a,u,rol,rol=='Estudiante'); errors=[f'Fila {i}: {e}' for i,_,e in rows if e]
            # Decisión: ejecuta este bloque si se cumple errors.
            if errors: raise ValueError(n+':\n'+'\n'.join(errors))
            # Recorre rows y procesa cada elemento.
            for _,v,_ in rows: a.registrar(u,*v[:3],rol,*v[3:])
            result[n]=len(rows)
        hs=horarios(a,u,paths['Horarios'],oferta=True); s.horario_actual.preasignaciones.extend(hs); s.publicado=False; result['Horarios']=len(hs)
        # Decisión: ejecuta este bloque si se cumple confirmar.
        if confirmar:
            api.s.persistencia.guardar_datos(s)
            original=api.s.persistencia
            api.s.__dict__.update(s.__dict__); api.s.persistencia=original
        return result