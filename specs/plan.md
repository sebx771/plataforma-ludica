# Plan técnico

## Arquitectura

Capas: `rutas` recibe HTTP y presenta HTML o JSON, `servicios` implementa reglas de juego y progreso, `modelos` representa persistencia y las plantillas generan la interfaz.

## Modelo de datos

```mermaid
erDiagram
    CLASE ||--o{ NINO : contiene
    ACTIVIDAD ||--|{ PREGUNTA : incluye
    NINO ||--o{ INTENTO : realiza
    ACTIVIDAD ||--o{ INTENTO : recibe

    CLASE {
        int id PK
        string nombre
        string codigo UK
    }
    NINO {
        int id PK
        string alias
        string avatar
        int clase_id FK
    }
    ACTIVIDAD {
        int id PK
        string titulo
        string descripcion
        int orden
    }
    PREGUNTA {
        int id PK
        string enunciado
        json opciones
        string respuesta_correcta
        int actividad_id FK
    }
    INTENTO {
        int id PK
        int nino_id FK
        int actividad_id FK
        int aciertos
        int total
        int duracion_segundos
        datetime fecha
    }
```

## Contrato de API

| Método | Ruta | Descripción | Respuesta |
| --- | --- | --- | --- |
| GET | /salud | Estado del servicio | 200 |
| GET | /api/version | Versión de la aplicación | `{"version": "<version>"}` |
| GET | /api/proyecto | Datos de identificación del proyecto | `{"aprendiz": "...", "curso": "...", "mecanica": "...", "version": "..."}` |

Las rutas siguientes son el contrato objetivo derivado de las historias; deben implementarse y probarse antes de considerarlas terminadas:

| Método | Ruta objetivo | Historia |
| --- | --- | --- |
| GET/POST/PUT | `/api/actividades` | H1 |
| POST | `/api/ingreso` | H3 |
| GET | `/api/actividades/{id}/partida` | H4, H5 |
| POST | `/api/intentos` | H4 |
| GET | `/api/ninos/{id}/progreso` | H6 |

Antes de aceptar una actividad se valida: mínimo 5 preguntas, cada pregunta con 3–4 opciones y exactamente una opción correcta.

## Decisiones

Las decisiones importantes se registran como ADR en `specs/adr/`. Las respuestas del cliente son obligatorias y tienen prioridad sobre cualquier supuesto anterior.
