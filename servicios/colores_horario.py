"""SRP: clasificación visual y validación temporal compartidas."""
from modelos.horarios import minutos
DIAS=['Lunes','Martes','Miércoles','Jueves','Viernes','Sábado','Domingo']
PRIORIDADES={'Baja':'#DCFCE7','Media':'#DBEAFE','Alta':'#FEF3C7','Muy alta':'#FEE2E2'}
FRANJAS=[(0,420,'#E2E8F0'),(420,720,'#CFFAFE'),(720,840,'#FED7AA'),(840,900,'#E2E8F0'),(900,1380,'#FBCFE8'),(1380,1440,'#E2E8F0')]
# Gestiona la operación de segmentos.
def segmentos(r,a,b,clasificacion=None):
    if r[6]=='Personal': return [(max(a,s),min(b,e),c) for s,e,c in FRANJAS if max(a,s)<min(b,e)]
    if r[6]=='Club': return [(a,b,'#E9D5FF')]
    return [(a,b,PRIORIDADES.get((clasificacion or {}).get(r[3],'Media'),PRIORIDADES['Media']))]
# Gestiona la operación de validar actividad.
def validar_actividad(nombre,dia,inicio,fin,ocupados):
    a,b=minutos(inicio),minutos(fin)
    if not nombre.strip() or dia not in DIAS or a>=b: raise ValueError('Actividad u horario inválido')
    for r in ocupados:
        if r[0]==dia and a<minutos(r[2]) and minutos(r[1])<b:
            # Identifica el tipo de compromiso y propone intervalos libres de igual duración.
            tipo=r[6] if len(r)>6 and r[6] in ('Club','Personal') else 'Institucional'
            duracion=b-a
            libres=[s for s in range(0,1440-duracion,15) if not any(x[0]==dia and s<minutos(x[2]) and minutos(x[1])<s+duracion for x in ocupados)]
            libres.sort(key=lambda s:(abs(s-a),s))
            hora=lambda m:f'{m//60:02}:{m%60:02}'
            sugerencias=', '.join(f'{hora(s)}–{hora(s+duracion)}' for s in libres[:3]) or 'Seleccione otro día o reduzca la duración.'
            raise ValueError(f'Conflicto de horario: {nombre}\nTipo: {tipo}\nActividad ocupada: {r[3]}\nDía: {dia}\nHorario: {r[1]}–{r[2]}\nAlternativas: {sugerencias}')

# Gestiona la operación de filas clubes.
def filas_clubes(centro,usuario):
    return [c['fila'] for c in centro.get('clubes',[]) if str(usuario.id) in c.get('inscritos',[])]