# STATE.md

Estado del proyecto. Léalo al iniciar cada sesión de trabajo y actualícelo al cerrarla.

## Estado actual

Plantilla creada y desplegada. La página de inicio, la PWA y `/docs` están disponibles. Los endpoints `/salud`, `/api/version` y `/api/proyecto` están en funcionamiento; este último devuelve los datos de identificación del proyecto (aprendiz, curso, mecánica y versión), definidos en `app/proyecto.py`.

Se implementaron el modelo de datos SQLModel (`Clase`, `Nino`, `Actividad`, `Pregunta`, `Intento`) en `app/modelos/__init__.py`, la conexión en `app/db.py`, la carga idempotente de datos iniciales de Ciencias en `app/datos_iniciales.py` (1 clase, 3 niños, 3 actividades y 15 preguntas) y el CRUD REST de actividades en `/api/actividades` (`app/servicios/actividades.py` y `app/rutas/actividades.py`). El conjunto actual de 19 pruebas (`tests/test_inicio.py` y `tests/aceptacion/test_actividades.py`) y `ruff check .` pasan sin errores.

## Decisiones

| Fecha | Decisión | Motivo |
| --- | --- | --- |
| 2026-11-10 | Agregar el endpoint `/api/proyecto` para consultar los datos de identificación del proyecto. | Exponer aprendiz, curso, mecánica y versión desde la API. |
| 2026-11-30 | Mantener validación de mínimo 5 preguntas en `/api/actividades` según `tests/aceptacion/test_actividades.py` y usar borrado explícito de `Pregunta` al actualizar/eliminar en SQLite. | Alinear la API con el contrato de aceptación y evitar huérfanos en SQLite sin `PRAGMA foreign_keys=ON`. |

## Siguiente paso

Implementar las historias pendientes del flujo del niño (H3 ingreso, H4/H5 tablero Memoria de parejas e intentos) y progreso del docente (H6), junto con sus pruebas de aceptación y la limpieza de `echo=True` en `app/db.py` cuando ya no se requiera para capturas.
