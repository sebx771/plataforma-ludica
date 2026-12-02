# AGENTS.md
Contexto y convenciones del proyecto. Léalo antes de cambiar código.

## Proyecto
Plataforma web lúdica para niños. Curso: Ciencias; mecánica: Memoria de parejas. Roles docente y niño; el niño entra con código de clase y avatar, sin correo. Prototipo con inicio, `/salud`, `/api/proyecto`, `/docs` y PWA; aún sin modelos ni servicios.

## Stack y comandos
Python >= 3.11 (CI: 3.13), FastAPI, Jinja2, SQLModel, pytest/TestClient y Ruff. SQLite en desarrollo, PostgreSQL al publicar; CI en GitHub Actions y despliegue en Render.
- Instalar: `pip install -r requirements-dev.txt`
- Ejecutar: `uvicorn app.main:app --reload` (http://127.0.0.1:8000; API en `/docs`)
- Verificar en orden: `ruff check .` y `pytest -v`; CI también consulta `/salud`.
- Prueba puntual: `pytest tests/test_inicio.py::test_salud_responde_ok -v` o `pytest -k <nombre> -v`.
- Hooks: `pre-commit install` (Ruff y `pytest -q`).
- Entrega: copie `entregas/plantilla.md` a `entregas/semana-N.md` y ejecute `python entregar.py N`.

## Arquitectura
- `app/main.py` monta estáticos y routers; `app/rutas/` presenta HTML/API y delega reglas a `app/servicios/`; `app/modelos/` contiene tablas.
- `app/proyecto.py` es fuente única de aprendiz, curso, mecánica, versión y URL pública; no duplique esos datos.
- `/sw.js` debe servirse desde la raíz para controlar todo el sitio; PWA e iconos están en `app/static/`.
- Si cambia un recurso cacheado, actualice la versión de `CACHE` en `sw.js`. `pyproject.toml` configura pytest; no hace falta instalar el paquete.

## Documentación

- Mantenga alineados `README.md`, `specs/spec.md`, `specs/user-flow.md`, `specs/plan.md` y `specs/tasks.md`.
- Criterios observables de `specs/spec.md` deben tener cobertura en `tests/aceptacion/`; ADR nuevos parten de `specs/adr/0000-plantilla.md`.
- Guarde prompts como `prompts/semana-N-tema.md`, con objetivo, herramienta/modelo, prompt exacto y resultado.
- Lea `STATE.md` al iniciar y actualícelo al cerrar.

## Convenciones y entorno

- Use nombres claros en español; preserve la separación rutas → servicios → modelos y pruebe todo comportamiento modificado.
- Cambios pequeños, una tarea por rama. Siga `.github/skills/commit/SKILL.md`; commits Conventional Commits en español, propuestos para aprobación.
- Use secretos desde `.env` (basado en `.env.example`); nunca suba secretos, bases locales ni PDF de `entregas/`.
- No modifique pruebas para hacerlas pasar, no use datos personales reales y verifique paquetes en PyPI antes de agregarlos.
- Revise diferencias con `git diff --ignore-space-at-eol` por posibles finales CRLF. En Windows use `venv/Scripts/`; en Linux/WSL, `.venv`.
- `requirements-dev.txt` usa `httpx2` porque Starlette lo importa; no lo cambie por `httpx`.

## Lecciones aprendidas
Añada aquí una regla concreta cuando un error revele una lección; `entregar.py` lee esta sección.

- **Ejecutar herramientas desde `.venv` en Windows:** Si se corre `uvicorn`, `pytest` o `ruff` sin activar el entorno virtual, falla con `ModuleNotFoundError: No module named 'fastapi'`; usar `.\.venv\Scripts\uvicorn.exe` (o activar `.\.venv\Scripts\Activate.ps1`).
- **Validar cuenta de GitHub en Windows antes de `git push`:** Además de `git config user.email`, confirmar que la sesión guardada en el Administrador de credenciales de Windows corresponda al dueño del repositorio para evitar errores `403 Permission denied`.
- **Inyección de sesión compatible con Ruff (`B008`):** En rutas FastAPI, declarar `Annotated[Session, Depends(obtener_sesion)]` en lugar de usar `Depends(...)` como valor por defecto.
- **Borrado explícito de hijas en SQLite al actualizar o eliminar:** Al reemplazar preguntas en `PUT` o eliminar una actividad en `DELETE`, borrar primero las `Pregunta` asociadas y hacer `flush()` antes de insertar o borrar la `Actividad`, porque SQLite no aplica cascada sin `PRAGMA foreign_keys=ON`.
- **Limpiar datos de prueba manuales en `/docs`:** Probar `POST /api/actividades` con el ejemplo por defecto de Swagger crea registros con `orden=0` y título `"string"` que aparecen antes que las actividades semilla en `GET /api/actividades`.
- **Fechas `datetime` en SQLModel y hora de Colombia:** Los campos `datetime` se declaran con `sa_column=Column(DateTime)` y se guardan en hora de Colombia (`timezone(timedelta(hours=-5))` sin `tzinfo`), porque SQLModel rechaza fechas sin zona horaria en otras columnas.
- **Autenticación y validación en el servidor:** Las sesiones se firman con `SessionMiddleware` (`SECRET_KEY`), las rutas protegidas usan dependencias `nino_actual` o `docente_actual` con `Annotated`, y nunca se escriben contraseñas ni secretos en el código o capturas.
