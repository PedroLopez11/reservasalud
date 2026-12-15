"""Caracterización del horario de inicio (Paso E.3).

Partición de equivalencia y análisis de valores límite de la hora de inicio.
Fija lo que la API HACE hoy: solo valida la hora de INICIO, no la de fin.
"""

from datetime import timedelta

import pytest

from tests.caracterizacion.conftest import dia_laborable, solicitud


@pytest.mark.parametrize(
    ("hora", "minuto", "codigo", "detalle"),
    [
        (7, 45, 422, "Fuera del horario de consulta"),  # justo antes de abrir
        (8, 0, 201, None),  # apertura: límite válido
        (8, 15, 201, None),  # justo después de abrir
        (12, 0, 201, None),  # clase: dentro del horario
        (19, 15, 201, None),  # justo antes del último inicio
        (19, 30, 201, None),  # último inicio permitido: límite válido
        (19, 45, 422, "Fuera del horario de consulta"),  # pasado el último inicio
        (10, 10, 422, "Las citas empiezan cada 15 minutos"),  # minuto no múltiplo de 15
    ],
    ids=["07:45", "08:00", "08:15", "12:00", "19:15", "19:30", "19:45", "10:10-no-multiplo"],
)
def test_horario_de_inicio(cliente, hora, minuto, codigo, detalle):
    inicio = dia_laborable(hora=hora, minuto=minuto).isoformat()

    r = cliente.post("/citas", json=solicitud(inicio=inicio))

    assert r.status_code == codigo
    if detalle is not None:
        assert r.json() == {"detail": detalle}


def test_fin_de_semana_devuelve_422(cliente):
    base = dia_laborable(dias_vista=14)
    sabado = (base + timedelta(days=5 - base.weekday())).replace(hour=10, minute=0)

    r = cliente.post("/citas", json=solicitud(inicio=sabado.isoformat()))

    assert r.status_code == 422
    assert r.json() == {"detail": "La consulta no abre en fin de semana"}


def test_cardiologia_a_las_19_30_termina_fuera_del_horario(cliente):
    # Pregunta incómoda del E.3: la API solo valida la hora de INICIO. Una cita de
    # cardiología (45 min) a las 19:30 se acepta y termina a las 20:15, fuera del
    # horario de consulta. Comportamiento actual, fijado a propósito.
    inicio = dia_laborable(hora=19, minuto=30)

    r = cliente.post(
        "/citas", json=solicitud(especialidad="cardiologia", inicio=inicio.isoformat())
    )

    assert r.status_code == 201
    assert r.json()["fin"] == inicio.replace(hour=20, minute=15).isoformat()
