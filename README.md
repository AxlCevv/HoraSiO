# HoraSiO

Sistema de escritorio para organizar horarios institucionales. Está desarrollado en Python y permite gestionar instituciones, usuarios, recursos académicos y horarios desde una interfaz gráfica.

## Funciones

- Administración de instituciones y perfiles de administrador, coordinador, docente y estudiante.
- Gestión de asignaturas, aulas, paralelos, horarios e inscripciones.
- Importación y exportación de información mediante archivos Excel y PDF.
- Almacenamiento de datos en SQLite.

## Requisitos

Python y las siguientes bibliotecas:

```bash
python -m pip install "customtkinter>=5.2,<6" "Pillow>=10" "pandas>=2,<4" "openpyxl>=3.1" "xlrd>=2" "reportlab>=4"
```

## Ejecución

Desde la carpeta `HoraSiO`, ejecuta:

```bash
python main.py
```

## Acceso inicial del administrador

- Correo: `admin@horasio.com`
- Contraseña: `1234`

Estas son las credenciales iniciales. Si la contraseña ya fue cambiada, utiliza la actual.

## Carpetas principales

- `ui/`: interfaz gráfica.
- `modelos/` y `servicios/`: datos y lógica del sistema.
- `persistencia/`: almacenamiento SQLite y JSON.
- `archivos/`: importación y exportación.
- `pruebas/`: pruebas automatizadas.

## Datos

La base de datos se guarda en `datos_horasio/horasio.db`. Haz una copia de seguridad con la aplicación cerrada y evita compartir credenciales o datos reales.

