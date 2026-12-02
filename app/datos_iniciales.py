"""Carga idempotente del contenido inicial del curso Ciencias."""

import os

from sqlmodel import Session, select

from app.modelos import Actividad, Clase, Docente, Nino, Pregunta
from app.servicios.docentes import crear_docente

_NINOS_INICIALES: tuple[tuple[str, str], ...] = (
    ("Colibrí Veloz", "colibri"),
    ("Tortuga Sabia", "tortuga"),
    ("Delfín Alegre", "delfin"),
)

_ACTIVIDADES_INICIALES: tuple[dict[str, object], ...] = (
    {
        "titulo": "Los seres vivos y sus hábitats",
        "descripcion": "Relaciona animales, plantas y el lugar donde viven.",
        "orden": 1,
        "preguntas": (
            (
                "¿Qué necesitan las plantas para hacer su propio alimento con ayuda del sol?",
                ["Luz solar", "Plástico", "Arena"],
                "Luz solar",
            ),
            (
                "¿Qué parte de la planta absorbe agua y nutrientes del suelo?",
                ["Raíz", "Flor", "Fruto", "Semilla"],
                "Raíz",
            ),
            (
                "¿Qué órgano usan los peces para respirar bajo el agua?",
                ["Branquias", "Pulmones", "Alas"],
                "Branquias",
            ),
            (
                "¿Cómo se llaman los animales que se alimentan solo de plantas?",
                ["Herbívoros", "Carnívoros", "Omnívoros"],
                "Herbívoros",
            ),
            (
                "¿Cuál es el hábitat natural del camello, con mucho calor y poca agua?",
                ["Desierto", "Selva", "Océano", "Polo Norte"],
                "Desierto",
            ),
        ),
    },
    {
        "titulo": "El cuerpo humano y los sentidos",
        "descripcion": "Empareja cada sentido, órgano o alimento con su función.",
        "orden": 2,
        "preguntas": (
            (
                "¿Qué órgano bombea la sangre por todo el cuerpo?",
                ["Corazón", "Estómago", "Pulmón"],
                "Corazón",
            ),
            (
                "¿Con qué órgano percibimos los sonidos y la música?",
                ["Oído", "Nariz", "Lengua", "Piel"],
                "Oído",
            ),
            (
                "¿Qué parte del cuerpo protege el cerebro y sostiene la cabeza?",
                ["Cráneo", "Fémur", "Costillas"],
                "Cráneo",
            ),
            (
                "¿Con qué sentido distinguimos el sabor dulce o salado?",
                ["Gusto", "Olfato", "Tacto"],
                "Gusto",
            ),
            (
                "¿Qué líquido es indispensable para mantener hidratado nuestro cuerpo?",
                ["Agua", "Gaseosa", "Aceite", "Vinagre"],
                "Agua",
            ),
        ),
    },
    {
        "titulo": "La Tierra, el agua y el espacio",
        "descripcion": "Descubre parejas sobre los estados del agua y nuestro sistema solar.",
        "orden": 3,
        "preguntas": (
            (
                "¿Cuál es la estrella que da luz y calor a la Tierra?",
                ["El Sol", "La Luna", "Marte"],
                "El Sol",
            ),
            (
                "¿En qué estado se encuentra el agua cuando forma un cubo de hielo?",
                ["Sólido", "Líquido", "Gaseoso"],
                "Sólido",
            ),
            (
                "¿Cómo se llama el satélite natural que gira alrededor de la Tierra?",
                ["La Luna", "Júpiter", "Cometa", "Saturno"],
                "La Luna",
            ),
            (
                "¿Qué gas del aire necesitamos respirar para vivir?",
                ["Oxígeno", "Helio", "Vapor"],
                "Oxígeno",
            ),
            (
                "¿Qué cambio ocurre cuando el agua líquida se calienta y pasa a vapor?",
                ["Evaporación", "Congelación", "Solidificación"],
                "Evaporación",
            ),
        ),
    },
)


def cargar_datos_iniciales(sesion: Session) -> None:
    """Inserta clase, niños y actividades iniciales si no hay ninguna clase."""
    if sesion.exec(select(Clase)).first() is not None:
        return

    clase = Clase(nombre="Ciencias 3A", codigo="CIE101")
    sesion.add(clase)
    sesion.flush()
    assert clase.id is not None

    for alias, avatar in _NINOS_INICIALES:
        sesion.add(Nino(alias=alias, avatar=avatar, clase_id=clase.id))

    for datos_actividad in _ACTIVIDADES_INICIALES:
        actividad = Actividad(
            titulo=str(datos_actividad["titulo"]),
            descripcion=str(datos_actividad["descripcion"]),
            orden=int(datos_actividad["orden"]),  # type: ignore[arg-type]
        )
        sesion.add(actividad)
        sesion.flush()
        assert actividad.id is not None

        preguntas = datos_actividad["preguntas"]  # type: ignore[index]
        for enunciado, opciones, respuesta_correcta in preguntas:  # type: ignore[misc]
            sesion.add(
                Pregunta(
                    enunciado=enunciado,
                    opciones=opciones,
                    respuesta_correcta=respuesta_correcta,
                    actividad_id=actividad.id,
                )
            )

    sesion.commit()


def cargar_docente_inicial(sesion: Session) -> None:
    """Crea el usuario docente inicial desde DOCENTE_CONTRASENA si no existe ningún docente."""
    contrasena = os.getenv("DOCENTE_CONTRASENA")
    if not contrasena:
        return
    if sesion.exec(select(Docente)).first() is not None:
        return
    crear_docente(sesion, "docente", contrasena)
