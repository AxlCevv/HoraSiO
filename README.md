# HoraSIO - Sistema de Gestión de Horarios Académicos

Avance de proyecto en Python con Programación Orientada a Objetos.

## Estructura

- `main.py`: menú principal y conexión de dependencias.
- `configuracion.py`: archivo reservado para configuración institucional (vacío).
- `modelos/`: entidades, horarios, usuarios y `SistemaGestion`.
- `roles/`: clases de administrador, coordinador, docente y estudiante.
- `patrones/`: módulos vacíos reservados para patrones creacionales, de comportamiento y estructurales.
- `persistencia/`: contrato `IPersistencia` e implementación `GestorPersistencia` en JSON.
- `roles/director_carrera.py`: archivo reservado (vacío).

Los archivos pendientes del esquema se dejaron vacíos. La persistencia JSON existente se conservó.
## Conceptos de POO

- Encapsulamiento y propiedades: Usuario guarda atributos internos con _ y valida los datos mediante propiedades.
- Constructores: cada rol llama a super().__init__() para inicializar la parte común.
- Métodos: inicio de sesión, cambio de contraseña, registro y consulta de horarios.
- Sobrecarga flexible: Coordinador.registrarEstudiante acepta un objeto Estudiante o sus datos; Usuario.actualizarDatos acepta uno o más campos opcionales. Python simula la sobrecarga de esta manera.
- Herencia: Administrador, Coordinador, Docente y Estudiante heredan de Usuario.
- Polimorfismo abstracto: Usuario declara mostrarPanel como abstracto; cada rol lo implementa y main invoca el mismo método.
- Polimorfismo con interfaz: SistemaGestion recibe una implementación que cumple el contrato IPersistencia y la usa mediante guardar_datos.
- Inyección de dependencias: main.py crea GestorPersistencia y lo entrega al constructor de SistemaGestion.

## Persistencia

La opción 2 del menú exporta un respaldo JSON con usuarios (sin contraseñas), materias, aulas, paralelos y asignaciones de horario. Este avance permite guardar/exportar el estado; todavía no carga el archivo JSON al iniciar el programa.

## Usuarios de prueba

- Administrador: admin@horasio.com / 1234
- Coordinador: coord@horasio.com / 1234
- Docente: docente@horasio.com / 1234
- Estudiante: estudiante@horasio.com / 1234

Ejecuta python main.py desde la carpeta del proyecto.

