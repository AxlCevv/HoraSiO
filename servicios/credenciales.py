"""SRP: formato compartido de credenciales institucionales."""
import re
import unicodedata

# Gestiona la operación de codigo institucional.
def codigo_institucional(nombre, periodo):
    texto=unicodedata.normalize('NFKD',nombre)
    palabras=re.findall(r'[A-Za-z]+',''.join(c for c in texto if not unicodedata.combining(c)))
    siglas=''.join(w[0].upper() for w in palabras if w.lower() not in {'de','del','la','las','el','los','y'})
    anio=re.search(r'\d{4}',str(periodo))
    if not siglas or not anio: raise ValueError('Configure nombre y año del periodo institucional')
    return siglas+anio.group()