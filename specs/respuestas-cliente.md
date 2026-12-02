# Respuestas del cliente: Memoria de parejas

Estas respuestas son obligatorias y prevalecen sobre los supuestos de specs/dudas-encargo.md.

## Para todas las mecánicas

- **Actividad:** grupo de preguntas del curso, con un mínimo de 5. Cada pregunta tiene un enunciado, de 3 a 4 opciones y una sola respuesta correcta.
- **Intento:** registro que se crea cuando un niño termina una actividad completa. Guarda los aciertos, el total de preguntas, la duración en segundos y la fecha.
- **Porcentaje de aciertos:** aciertos dividido por el total de preguntas, multiplicado por 100.
- **Contenido inicial:** al iniciar, la aplicación carga una clase de ejemplo, 3 actividades de 5 preguntas del curso y 3 niños ficticios, solo si la base de datos está vacía.
- **Entrada del niño:** el niño escribe el código de la clase, elige su alias en la lista de niños de esa clase y elige uno de los 6 avatares.
- **Métricas del docente:** el tiempo de juego es la suma de la duración de los intentos; las actividades completadas se cuentan sin repetir.

## Avatares

Los 6 avatares se identifican con estos valores, que se guardan en el campo avatar: colibri, tortuga, delfin, jaguar, buho y rana.

## Regla de la mecánica Memoria de parejas

- Cada pregunta es una pareja: el enunciado y la respuesta correcta son las dos cartas. Las opciones de la pregunta son la respuesta correcta y 2 distractores, como exige el contrato de datos; el tablero solo usa el enunciado y la respuesta correcta.
- Cada actividad es un tablero. El tablero contiene las parejas de esa actividad: con el contenido inicial, 5 parejas, es decir, 10 cartas.
- Cada pareja tiene un contador de fallos por niño. Suma 1 cada vez que se voltea una de sus cartas sin formar la pareja. Resta 1, sin bajar de 0, cada vez que se descubre al primer intento.
- En la siguiente partida de la misma actividad, el tablero repite hasta 3 parejas con fallos: las de más fallos y, si hay empate, las que se crearon primero. Una pareja sin fallos no se repite.
- Al terminar el tablero se registra un intento de la actividad: los aciertos son las parejas descubiertas al primer intento y el total es el número de parejas del tablero.

## Aclaración del cliente (taller 9)

La versión anterior de esta regla pedía un tablero de 6 parejas tomadas de todo el curso. Esa forma no permite registrar el intento de una actividad, que es lo que usan el reporte del docente y el contrato de datos. El cliente aprobó la regla que aparece arriba, en la que cada actividad es un tablero y las parejas falladas se repiten. Esta versión reemplaza a la del taller 8.
