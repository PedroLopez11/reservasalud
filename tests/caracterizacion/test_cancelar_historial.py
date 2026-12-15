"""Caracterización de la cancelación y el historial (Paso E.4).

La regla de las 24 horas NO se prueba aquí: para que una cita esté a menos de 24 h
tendría que empezar mañana, y mañana puede ser sábado o ya pueden ser las 20:00, así
que la prueba pasaría o fallaría según el día y la hora de ejecución (no determinista).
Se anota en la bitácora; en la Parte G esa regla se hará probable a cualquier hora.
"""

from tests.caracterizacion.conftest import dia_laborable, solicitud


def _reservar(cliente, **cambios):
    r = cliente.post("/citas", json=solicitud(**cambios))
    assert r.status_code == 201
    return r.json()


def test_cancelar_con_antelacion_devuelve_204_y_envia_sms(cliente, buzon_sms):
    cita = _reservar(cliente)  # 7 días vista por defecto: más de 24 h
    buzon_sms.limpiar()  # descartamos el SMS de confirmación

    r = cliente.delete(f"/citas/{cita['id']}")

    assert r.status_code == 204
    sms = buzon_sms.mensajes()
    assert len(sms) == 1
    assert sms[0]["asunto"] == "Cita cancelada"


def test_cancelar_dos_veces_devuelve_409(cliente):
    cita = _reservar(cliente)

    assert cliente.delete(f"/citas/{cita['id']}").status_code == 204
    r = cliente.delete(f"/citas/{cita['id']}")

    assert r.status_code == 409
    assert r.json() == {"detail": "La cita ya estaba cancelada"}


def test_cancelar_cita_inexistente_devuelve_404(cliente):
    r = cliente.delete("/citas/9999")

    assert r.status_code == 404
    assert r.json() == {"detail": "La cita no existe"}


def test_cancelar_libera_el_hueco(cliente):
    inicio = dia_laborable(hora=9).isoformat()
    # Dermatología tiene dos profesionales: ocupamos ambos.
    c1 = _reservar(cliente, especialidad="dermatologia", inicio=inicio)
    _reservar(cliente, especialidad="dermatologia", inicio=inicio)
    sin_hueco = cliente.post("/citas", json=solicitud(especialidad="dermatologia", inicio=inicio))
    assert sin_hueco.status_code == 409

    assert cliente.delete(f"/citas/{c1['id']}").status_code == 204

    de_nuevo = cliente.post("/citas", json=solicitud(especialidad="dermatologia", inicio=inicio))
    assert de_nuevo.status_code == 201
    assert de_nuevo.json()["profesional"] == c1["profesional"]


def test_historial_ordenado_por_fecha_con_estado(cliente):
    tel = "600999888"  # sin «+»: así coincide con la ruta del historial
    temprano = dia_laborable(dias_vista=8, hora=9).isoformat()
    tarde = dia_laborable(dias_vista=15, hora=12).isoformat()
    _reservar(cliente, telefono=tel, inicio=tarde)  # la más tardía, reservada primero
    cancelada = _reservar(cliente, telefono=tel, inicio=temprano)
    cliente.delete(f"/citas/{cancelada['id']}")

    r = cliente.get(f"/pacientes/{tel}/citas")

    assert r.status_code == 200
    historial = r.json()
    assert [c["inicio"] for c in historial] == [temprano, tarde]
    assert [c["estado"] for c in historial] == ["cancelada", "activa"]


def test_paciente_sin_citas_recibe_lista_vacia(cliente):
    r = cliente.get("/pacientes/600000000/citas")

    assert r.status_code == 200
    assert r.json() == []


def test_especialidades_devuelve_las_tres_con_duracion(cliente):
    r = cliente.get("/especialidades")

    assert r.status_code == 200
    assert r.json() == [
        {"especialidad": "cardiologia", "duracion_min": 45},
        {"especialidad": "dermatologia", "duracion_min": 30},
        {"especialidad": "medicina_general", "duracion_min": 30},
    ]
