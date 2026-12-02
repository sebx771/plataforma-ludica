# Plataforma lúdica de cursos para niños

## Descripción

Aplicación web educativa orientada al curso **Ciencia** con la mecánica **Memoria de Parejas**. Está diseñada para estudiantes de primaria, quienes ingresan sin correo electrónico mediante un código de clase, alias y avatar para resolver actividades lúdicas, y para docentes, quienes gestionan las actividades del curso y consultan el progreso individual de los estudiantes.

## Funcionalidades

- **H1. Gestión de actividades:** El docente autenticado crea, consulta, actualiza y elimina actividades de Ciencias con al menos cinco preguntas válidas.
- **H2. Carga inicial del curso:** Al iniciar con la base de datos vacía, se crean automáticamente la clase `CIE101`, tres estudiantes ficticios y tres actividades de Ciencias con cinco preguntas cada una.
- **H3. Entrada del niño:** El estudiante ingresa mediante el código de su clase, selecciona su alias y elige uno de los seis avatares permitidos con sesión firmada.
- **H4. Pantalla de juego:** El estudiante resuelve las actividades, recibe retroalimentación inmediata validada en el servidor y registra sus intentos con fecha en hora de Colombia.
- **H5. Regla de Memoria de parejas:** El tablero presenta parejas de enunciado y respuesta boca abajo, contabiliza los fallos por estudiante y repite hasta tres parejas con fallos en partidas siguientes.
- **H6. Reporte de progreso:** El docente autenticado consulta por cada estudiante sus intentos, actividades completadas distintas y tiempo total de juego en minutos, con filtro por alias.

## Requisitos

- Python 3.11 o superior.
- Git.
- Navegador web moderno.

## Ejecución local

1. Crear y activar el entorno virtual en PowerShell:

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
```

2. Instalar las dependencias de desarrollo y ejecución:

```powershell
pip install -r requirements-dev.txt
```

3. Definir las variables de entorno en PowerShell antes de iniciar el servidor:

```powershell
$env:SECRET_KEY = "[clave secreta aleatoria para firmar sesiones]"
$env:DOCENTE_CONTRASENA = "[contraseña del docente]"
```

4. Iniciar el servidor de desarrollo:

```powershell
uvicorn app.main:app --reload
```

La aplicación queda disponible en `http://127.0.0.1:8000` y la documentación interactiva en `http://127.0.0.1:8000/docs`.

## Pruebas

Para ejecutar la suite completa de pruebas y la verificación de estilo con Ruff:

```powershell
python -m pytest -v
ruff check .
```

## Despliegue

El servicio se despliega de forma continua en **Render** a partir de la rama `main`, utilizando la configuración definida en `render.yaml`. En la pestaña *Environment* de Render se configuran las variables `SECRET_KEY` y `DOCENTE_CONTRASENA` (esta última permite crear el usuario docente inicial si no existe ninguno). Adicionalmente, el flujo de integración continua en `.github/workflows/ci.yml` ejecuta `ruff check .` y `pytest` en cada cambio hacia `main`.

## Dirección pública

[https://plataforma-ludica-27jh.onrender.com](https://plataforma-ludica-27jh.onrender.com)

## Limitaciones conocidas

- En el entorno de Render, la base de datos utilizada es SQLite almacenada en un disco temporal. En el plan gratuito, dicho disco se reinicia con cada despliegue y al reactivarse el servicio tras un periodo de inactividad, por lo que los intentos registrados previamente se pierden y el contenido inicial junto con el usuario docente se crean nuevamente al arrancar.
- El endpoint `GET /api/actividades` permanece público y expone el campo `respuesta_correcta` conforme al contrato inicial de gestión de contenido.
- El conteo de aciertos de cada intento al finalizar una partida es enviado por el navegador y validado por el servidor dentro de los límites posibles.
