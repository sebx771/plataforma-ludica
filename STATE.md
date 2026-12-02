# STATE.md

Estado del proyecto. Léalo al iniciar cada sesión de trabajo y actualícelo al cerrarla.

## Estado actual

Producto mínimo viable (MVP) completo en **versión 1.0.0**. La plataforma cuenta con entrada del niño por código de clase, alias y avatar con sesión firmada (`SessionMiddleware`), pantalla de juego interactiva para **Ciencia** con la mecánica **Memoria de parejas** aislada en `app/servicios/mecanica.py`, autenticación del docente con hash PBKDF2-SHA256 y protección de rutas de gestión, y reporte de progreso por estudiante. Todas las 72 pruebas (unitarias y de aceptación) y `ruff check .` pasan sin errores.

## Decisiones

| Fecha | Decisión | Motivo |
| --- | --- | --- |
| 2026-11-10 | Agregar el endpoint `/api/proyecto` para consultar los datos de identificación del proyecto. | Exponer aprendiz, curso, mecánica y versión desde la API. |
| 2026-11-30 | Mantener validación de mínimo 5 preguntas en `/api/actividades` y borrado explícito de `Pregunta` en SQLite. | Alinear la API con el contrato de aceptación y evitar huérfanos sin `PRAGMA foreign_keys=ON`. |
| 2026-12-02 | Validar respuestas e intentos en el servidor y guardar `fecha` en hora de Colombia (`UTC-5`) con `Column(DateTime)`. | Evitar exposición de respuestas en el navegador y asegurar compatibilidad de SQLModel con fechas sin zona horaria. |
| 2026-12-02 | Almacenar contraseñas de docente con PBKDF2-SHA256 (600 000 iteraciones y sal de 16 bytes) y variable `DOCENTE_CONTRASENA`. | Cumplir buenas prácticas de seguridad sin exponer credenciales en el código fuente. |
| 2026-12-02 | Aislar la mecánica Memoria de parejas en `app/servicios/mecanica.py` con funciones de enganche. | Permitir pruebas directas de la regla de negocio sin acoplar el resto de la aplicación. |

## Siguiente paso

Implementar las actividades extra opcionales (columna con el estado de la mecánica en `/docente/reporte` y exportación del reporte a CSV en `/docente/reporte.csv`).
