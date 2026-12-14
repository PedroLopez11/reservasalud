"""Caracterización de la reserva de citas (Paso E.2).

Estas pruebas fijan lo que `reservar` HACE hoy, no lo que debería hacer: si una
refactorización cambia el comportamiento, una de ellas se pondrá en rojo.
"""

import pytest

from tests.caracterizacion.conftest import dia_laborable, solicitud


def test_cardiologia_dura_45_minutos(cliente):
    inicio = dia_laborable(hora=9)

    r = cliente.post(
        "/citas", json=solicitud(especialidad="cardiologia", inicio=inicio.isoformat())
    )

    assert r.status_code == 201
    assert r.json()["fin"] == inicio.replace(minute=45).isoformat()
    assert r.json()["profesional"] == "Dra. Lucía Ferrer"


def test_hora_ocupada_asigna_el_siguiente_profesional(cliente):
    inicio = dia_laborable(hora=9).isoformat()

    r1 = cliente.post("/citas", json=solicitud(especialidad="cardiologia", inicio=inicio))
    r2 = cliente.post("/citas", json=solicitud(especialidad="cardiologia", inicio=inicio))

    assert r1.status_code == 201
    assert r2.status_code == 201
    assert r1.json()["profesional"] == "Dra. Lucía Ferrer"
    assert r2.json()["profesional"] == "Dr. Andrés Molina"


def test_sin_profesionales_libres_devuelve_409(cliente):
    # Dermatología tiene dos profesionales: la tercera reserva a la misma hora no cabe.
    inicio = dia_laborable(hora=10).isoformat()

    cliente.post("/citas", json=solicitud(especialidad="dermatologia", inicio=inicio))
    cliente.post("/citas", json=solicitud(especialidad="dermatologia", inicio=inicio))
    r = cliente.post("/citas", json=solicitud(especialidad="dermatologia", inicio=inicio))

    assert r.status_code == 409
    assert r.json() == {"detail": "No hay profesionales libres"}


def test_telefono_con_espacios_se_normaliza_en_el_sms(cliente, buzon_sms):
    r = cliente.post("/citas", json=solicitud(telefono="+34 600 111 222"))

    assert r.status_code == 201
    assert buzon_sms.mensajes()[0]["para"] == "34600111222@sms.reservasalud.test"


def test_texto_exacto_del_sms_de_confirmacion(cliente, buzon_sms):
    inicio = dia_laborable(hora=10)

    r = cliente.post("/citas", json=solicitud(inicio=inicio.isoformat()))

    assert r.status_code == 201
    esperado = (
        "ReservaSalud: cita de dermatologia el "
        + inicio.strftime("%d/%m/%Y")
        + " a las "
        + inicio.strftime("%H:%M")
        + " con Dr. Pablo Santos. Ref. "
        + str(r.json()["id"])
    )
    assert buzon_sms.mensajes()[0]["texto"] == esperado


@pytest.mark.parametrize(
    ("cambios", "detalle"),
    [
        ({"especialidad": "traumatologia"}, "Especialidad desconocida"),
        ({"paciente": ""}, "Faltan datos del paciente"),
        ({"telefono": "12345"}, "Teléfono no válido"),
        ({"telefono": "600-111-222"}, "Teléfono no válido"),
        ({"inicio": "no-es-una-fecha"}, "Fecha no válida"),
        ({"inicio": "2020-01-06T10:00:00"}, "No se puede reservar en el pasado"),
    ],
)
def test_datos_no_validos_devuelven_422_sin_sms(cliente, buzon_sms, cambios, detalle):
    r = cliente.post("/citas", json=solicitud(**cambios))

    assert r.status_code == 422
    assert r.json() == {"detail": detalle}
    assert buzon_sms.mensajes() == []


def test_dos_citas_de_cardiologia_a_las_10_00_y_10_15(cliente):
    # Comportamiento ACTUAL, intencionadamente fijado: la ocupación se comprueba por
    # hora de inicio EXACTA, no por solape. La cita de las 10:15 se asigna de nuevo a
    # la primera profesional, aunque siga ocupada con la de las 10:00 (dura 45 min).
    # No se corrige aquí; se documenta en un Issue (Parte E.2).  TODO: abrir Issue.
    inicio_1 = dia_laborable(hora=10, minuto=0).isoformat()
    inicio_2 = dia_laborable(hora=10, minuto=15).isoformat()

    r1 = cliente.post("/citas", json=solicitud(especialidad="cardiologia", inicio=inicio_1))
    r2 = cliente.post("/citas", json=solicitud(especialidad="cardiologia", inicio=inicio_2))

    assert r1.json()["profesional"] == "Dra. Lucía Ferrer"
    assert r2.json()["profesional"] == "Dra. Lucía Ferrer"
