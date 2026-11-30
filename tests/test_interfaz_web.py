"""Pruebas para la interfaz web de niño y docente y sus endpoints asociados."""

import pytest
from fastapi.testclient import TestClient
from sqlmodel import Session, SQLModel, create_engine, select
from sqlmodel.pool import StaticPool

from app.datos_iniciales import cargar_datos_iniciales
from app.db import obtener_sesion
from app.main import app
from app.modelos import Actividad, Nino


@pytest.fixture
def sesion_web():
    motor = create_engine(
        "sqlite://", connect_args={"check_same_thread": False}, poolclass=StaticPool
    )
    SQLModel.metadata.create_all(motor)
    with Session(motor) as sesion:
        cargar_datos_iniciales(sesion)
        yield sesion


@pytest.fixture
def cliente_web(sesion_web):
    app.dependency_overrides[obtener_sesion] = lambda: sesion_web
    yield TestClient(app)
    app.dependency_overrides.clear()


def test_paginas_html_responden_200(cliente_web):
    inicio = cliente_web.get("/")
    assert inicio.status_code == 200
    assert "/nino" in inicio.text
    assert "/docente" in inicio.text

    nino = cliente_web.get("/nino")
    assert nino.status_code == 200
    assert "/static/juego.js" in nino.text

    docente = cliente_web.get("/docente")
    assert docente.status_code == 200
    assert "/static/docente.js" in docente.text


def test_consultar_clase_por_codigo(cliente_web):
    respuesta = cliente_web.get("/api/clases/CIE101")
    assert respuesta.status_code == 200
    datos = respuesta.json()
    assert datos["codigo"] == "CIE101"
    assert datos["nombre"] == "Ciencias 3A"
    assert datos["total_ninos"] == 3

    # Insensible a mayúsculas/minúsculas
    assert cliente_web.get("/api/clases/cie101").status_code == 200

    # Clase inexistente responde 404
    assert cliente_web.get("/api/clases/NOEXIS").status_code == 404


def test_ingreso_nino_valido_e_invalido(cliente_web):
    clase = cliente_web.get("/api/clases/cie101/ninos")
    assert clase.status_code == 200
    datos_clase = clase.json()
    assert datos_clase["codigo"] == "CIE101"
    assert len(datos_clase["ninos"]) == 3

    assert cliente_web.get("/api/clases/NOEXIS/ninos").status_code == 404

    ok = cliente_web.post(
        "/api/ingreso",
        json={"codigo": "CIE101", "alias": "Colibrí Veloz", "avatar": "jaguar"},
    )
    assert ok.status_code == 200
    assert ok.json()["avatar"] == "jaguar"

    avatar_malo = cliente_web.post(
        "/api/ingreso",
        json={"codigo": "CIE101", "alias": "Colibrí Veloz", "avatar": "dragon"},
    )
    assert avatar_malo.status_code == 422

    alias_ajeno = cliente_web.post(
        "/api/ingreso",
        json={"codigo": "CIE101", "alias": "Otro Alias", "avatar": "rana"},
    )
    assert alias_ajeno.status_code == 404


def test_tablero_partida_y_progreso_docente(cliente_web, sesion_web):
    nino = sesion_web.exec(select(Nino)).first()
    actividad = sesion_web.exec(select(Actividad)).first()
    assert nino is not None and nino.id is not None
    assert actividad is not None and actividad.id is not None

    progreso_vacio = cliente_web.get(f"/api/ninos/{nino.id}/progreso")
    assert progreso_vacio.status_code == 200
    assert progreso_vacio.json()["porcentaje_aciertos"] == 0.0
    assert progreso_vacio.json()["actividades_completadas"] == 0

    partida = cliente_web.get(f"/api/actividades/{actividad.id}/partida")
    assert partida.status_code == 200
    datos_partida = partida.json()
    assert datos_partida["total_parejas"] == 5
    assert len(datos_partida["cartas"]) == 10
    tipos = [c["tipo"] for c in datos_partida["cartas"]]
    assert tipos.count("enunciado") == 5
    assert tipos.count("respuesta") == 5

    # Registrar dos intentos de la misma actividad: completadas únicas debe ser 1
    r1 = cliente_web.post(
        "/api/intentos",
        json={
            "nino_id": nino.id,
            "actividad_id": actividad.id,
            "aciertos": 4,
            "total": 5,
            "duracion_segundos": 20,
        },
    )
    assert r1.status_code == 201

    r2 = cliente_web.post(
        "/api/intentos",
        json={
            "nino_id": nino.id,
            "actividad_id": actividad.id,
            "aciertos": 5,
            "total": 5,
            "duracion_segundos": 30,
        },
    )
    assert r2.status_code == 201

    progreso = cliente_web.get(f"/api/ninos/{nino.id}/progreso").json()
    assert progreso["total_intentos"] == 2
    assert progreso["actividades_completadas"] == 1
    assert progreso["tiempo_juego_segundos"] == 50
    assert progreso["porcentaje_aciertos"] == 90.0
