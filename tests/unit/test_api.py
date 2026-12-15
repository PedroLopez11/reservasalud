"""Pruebas de la capa API con dobles: la traducción de errores de dominio a HTTP, sin Docker."""

from datetime import datetime

import pytest
from fastapi.testclient import TestClient

from citas_api.api.app import Dependencias, crear_app
from tests.unit.dobles import NotificadorEspia, RelojFijo, RepositorioEnMemoria

AHORA = datetime(2026, 11, 23, 9, 0)
LUNES_10 = "2026-11-30T10:00:00"


@pytest.fixture
def cliente():
    deps = Dependencias(RepositorioEnMemoria(), NotificadorEspia(), RelojFijo(AHORA))
    with TestClient(crear_app(deps)) as c:
        yield c


def test_reservar_devuelve_201(cliente):
    r = cliente.post(
        "/citas",
        json={
            "paciente": "A",
            "telefono": "600111222",
            "especialidad": "dermatologia",
            "inicio": LUNES_10,
        },
    )
    assert r.status_code == 201
    assert r.json()["profesional"] == "Dr. Pablo Santos"


def test_datos_no_validos_se_traducen_a_422(cliente):
    r = cliente.post(
        "/citas",
        json={
            "paciente": "A",
            "telefono": "600111222",
            "especialidad": "pediatria",
            "inicio": LUNES_10,
        },
    )
    assert r.status_code == 422
    assert r.json()["detail"] == "Especialidad desconocida"


def test_cancelar_inexistente_se_traduce_a_404(cliente):
    r = cliente.delete("/citas/999")
    assert r.status_code == 404
    assert r.json()["detail"] == "La cita no existe"
