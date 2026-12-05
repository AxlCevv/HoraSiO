# Punto de entrada de HoraSiO: inicia la aplicación.
# ORGANIZACIÓN DEL CÓDIGO: módulo de HoraSiO / main.
from ui.v2 import App
# Decisión: ejecuta este bloque si se cumple __name__ == '__main__'.
if __name__=='__main__': App().mainloop()
