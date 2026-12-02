# Contrato de la mecánica: Memoria de parejas

Las reglas están en specs/respuestas-cliente.md, que para esta mecánica se reemplaza por la versión con la aclaración del cliente del paquete del taller 9. Este contrato fija los nombres que usan la prueba tests/aceptacion/test_mecanica_memoria.py y el resto del código.

## Modelo nuevo en app/modelos/__init__.py

| Entidad | Campos | Reglas |
|---|---|---|
| FalloPareja | id, nino_id, pregunta_id, fallos | nino_id y pregunta_id son claves foráneas; fallos es un entero, 0 por defecto |

Hay como máximo un registro por niño y pregunta.

## Funciones de app/servicios/mecanica.py

- `fallos_de(sesion, nino_id, pregunta_id) -> int`: fallos acumulados de la pareja para el niño; 0 si no hay registro.
- `registrar_fallo(sesion, nino_id, pregunta_id) -> int`: suma 1 y devuelve el nuevo valor.
- `registrar_acierto_primer_intento(sesion, nino_id, pregunta_id) -> int`: resta 1 sin bajar de 0 y devuelve el nuevo valor.
- `seleccionar_parejas(sesion, nino_id, actividad_id) -> list[int]`: id de las preguntas del tablero. Primero todas las preguntas de la actividad, ordenadas por id. Después se repiten hasta 3 preguntas de la actividad con fallos mayores que 0, de la de más fallos a la de menos y, en empate, por id.
- `al_registrar_intento(sesion, nino_id) -> None`: no hace nada.
- `progreso(sesion, nino_id) -> dict`: devuelve `{"fallos": {"7": 2}}` con las parejas del niño que tienen fallos mayores que 0. La clave es el id de la pregunta como texto.

## Endpoints

- GET /api/progreso: 200 con el resultado de `progreso`, o 401 sin sesión.
- POST /api/memoria/resultado con `{"pregunta_id": 7, "primer_intento": false}`: si primer_intento es false registra un fallo; si es true registra un acierto al primer intento. Responde 200 con `{"pregunta_id": 7, "fallos": 1}`, 401 sin sesión o 404 si la pregunta no existe.
- GET /api/actividades/{id}/tablero: 200 con `{"parejas": [{"pregunta_id": 7, "enunciado": "...", "respuesta": "..."}]}` en el orden de `seleccionar_parejas`, 401 sin sesión o 404 si la actividad no existe.

## Pantalla /juego/{id}

- El tablero muestra boca abajo dos cartas por cada elemento de `parejas`: una con el enunciado y otra con la respuesta, mezcladas al azar.
- El niño voltea dos cartas. Si son el enunciado y la respuesta de la misma pregunta, la pareja queda descubierta. Si no, las dos cartas se vuelven a ocultar y se envía un fallo para cada una de las dos preguntas involucradas.
- Cuando se descubre una pareja cuyas cartas no han fallado en esa partida, se envía un acierto al primer intento.
- Al descubrir todas las parejas se registra el intento con POST /api/intentos: aciertos es el número de parejas descubiertas al primer intento y total es el número de parejas del tablero.
