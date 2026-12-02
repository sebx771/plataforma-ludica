"""Pruebas de aceptación: mecánica Memoria de parejas (anexo A.4 y aclaración del cliente).

Este archivo no se modifica. El código del proyecto debe hacer pasar todas las pruebas.
"""

from sqlmodel import select

from app.modelos import Actividad, Nino, Pregunta
from app.servicios.mecanica import (
    fallos_de,
    registrar_acierto_primer_intento,
    registrar_fallo,
    seleccionar_parejas,
)


def preparar(sesion):
    actividad = sesion.exec(select(Actividad)).one()
    preguntas = [
        p.id
        for p in sesion.exec(
            select(Pregunta).where(Pregunta.actividad_id == actividad.id).order_by(Pregunta.id)
        ).all()
    ]
    ninos = {n.alias: n.id for n in sesion.exec(select(Nino)).all()}
    return actividad.id, preguntas, ninos


def test_los_fallos_suman_y_restan_sin_bajar_de_cero(sesion, clase):
    _, preguntas, ninos = preparar(sesion)
    nino = ninos["Colibrí"]
    assert fallos_de(sesion, nino, preguntas[0]) == 0
    registrar_fallo(sesion, nino, preguntas[0])
    registrar_fallo(sesion, nino, preguntas[0])
    assert fallos_de(sesion, nino, preguntas[0]) == 2
    registrar_acierto_primer_intento(sesion, nino, preguntas[0])
    assert fallos_de(sesion, nino, preguntas[0]) == 1
    registrar_acierto_primer_intento(sesion, nino, preguntas[0])
    registrar_acierto_primer_intento(sesion, nino, preguntas[0])
    assert fallos_de(sesion, nino, preguntas[0]) == 0


def test_sin_fallos_el_tablero_tiene_las_parejas_de_la_actividad(sesion, clase):
    actividad_id, preguntas, ninos = preparar(sesion)
    assert seleccionar_parejas(sesion, ninos["Colibrí"], actividad_id) == preguntas


def test_las_parejas_falladas_se_repiten_en_el_tablero(sesion, clase):
    actividad_id, preguntas, ninos = preparar(sesion)
    nino = ninos["Colibrí"]
    registrar_fallo(sesion, nino, preguntas[0])
    registrar_fallo(sesion, nino, preguntas[2])
    registrar_fallo(sesion, nino, preguntas[2])
    esperadas = preguntas + [preguntas[2], preguntas[0]]
    assert seleccionar_parejas(sesion, nino, actividad_id) == esperadas


def test_se_repiten_como_maximo_3_parejas_y_el_empate_va_por_orden_de_creacion(sesion, clase):
    actividad_id, preguntas, ninos = preparar(sesion)
    nino = ninos["Colibrí"]
    for pregunta_id in preguntas[1:]:
        registrar_fallo(sesion, nino, pregunta_id)
    registrar_fallo(sesion, nino, preguntas[4])
    esperadas = preguntas + [preguntas[4], preguntas[1], preguntas[2]]
    assert seleccionar_parejas(sesion, nino, actividad_id) == esperadas


def test_los_fallos_son_de_cada_nino(sesion, clase):
    actividad_id, preguntas, ninos = preparar(sesion)
    registrar_fallo(sesion, ninos["Tortuga"], preguntas[0])
    assert seleccionar_parejas(sesion, ninos["Colibrí"], actividad_id) == preguntas


def test_resultado_y_tablero_en_la_api(cliente_nino, sesion):
    actividad_id, preguntas, _ = preparar(sesion)
    respuesta = cliente_nino.post(
        "/api/memoria/resultado", json={"pregunta_id": preguntas[1], "primer_intento": False}
    )
    assert respuesta.status_code == 200
    assert respuesta.json() == {"pregunta_id": preguntas[1], "fallos": 1}
    tablero = cliente_nino.get(f"/api/actividades/{actividad_id}/tablero")
    assert tablero.status_code == 200
    parejas = tablero.json()["parejas"]
    assert [p["pregunta_id"] for p in parejas] == preguntas + [preguntas[1]]
    assert set(parejas[0]) == {"pregunta_id", "enunciado", "respuesta"}
    assert cliente_nino.get("/api/progreso").json() == {"fallos": {str(preguntas[1]): 1}}


def test_progreso_sin_ingreso_responde_401(cliente, clase):
    assert cliente.get("/api/progreso").status_code == 401
