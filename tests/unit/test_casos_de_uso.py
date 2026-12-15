"""Pruebas unitarias de los casos de uso: sin base de datos, sin red, sin reloj real."""

from datetime import datetime, timedelta

import pytest

from citas_api.aplicacion.citas import CancelarCita, ConsultarHistorial, ReservarCita
from citas_api.dominio.errores import (
    CitaNoEncontrada,
    DatosNoValidos,
    OperacionNoPermitida,
    SinDisponibilidad,
)
from tests.unit.dobles import NotificadorEspia, RelojFijo, RepositorioEnMemoria

AHORA = datetime(2026, 11, 23, 9, 0)  # lunes
LUNES_10 = "2026-11-30T10:00:00"
INICIO_LUNES_10 = datetime(2026, 11, 30, 10, 0)


@pytest.fixture
def repo():
    return RepositorioEnMemoria()


@pytest.fixture
def espia():
    return NotificadorEspia()


@pytest.fixture
def reservar(repo, espia):
    return ReservarCita(repo, espia, RelojFijo(AHORA))


def test_reserva_asigna_primer_profesional_libre_y_notifica(reservar, espia):
    cita = reservar("Paciente Uno", "600 111 222", "dermatologia", LUNES_10)
    assert (cita.id, cita.profesional.nombre) == (1, "Dr. Pablo Santos")
    assert cita.fin == datetime(2026, 11, 30, 10, 30)
    assert espia.enviados == [
        (
            "600111222",
            "Cita confirmada",
            "ReservaSalud: cita de dermatologia el 30/11/2026 a las 10:00"
            " con Dr. Pablo Santos. Ref. 1",
        )
    ]


def test_segunda_reserva_a_la_misma_hora_va_al_siguiente(reservar):
    reservar("A", "600111222", "dermatologia", LUNES_10)
    assert reservar("B", "600111333", "dermatologia", LUNES_10).profesional.id == 5


def test_sin_profesionales_libres_lanza_sindisponibilidad_y_no_notifica(reservar, espia):
    reservar("A", "600111222", "dermatologia", LUNES_10)
    reservar("B", "600111333", "dermatologia", LUNES_10)
    espia.enviados.clear()
    with pytest.raises(SinDisponibilidad):
        reservar("C", "600111444", "dermatologia", LUNES_10)
    assert espia.enviados == []


def test_reserva_en_el_pasado_lanza_datos_no_validos(repo, espia):
    reservar = ReservarCita(repo, espia, RelojFijo(AHORA))
    with pytest.raises(DatosNoValidos):
        reservar("A", "600111222", "dermatologia", "2026-11-16T10:00:00")
    assert espia.enviados == []


def test_cancelar_cita_inexistente_lanza_cita_no_encontrada(repo, espia):
    cancelar = CancelarCita(repo, espia, RelojFijo(AHORA))
    with pytest.raises(CitaNoEncontrada):
        cancelar(999)


def test_cancelar_cita_pasada_lanza_operacion_no_permitida(repo, espia):
    ReservarCita(repo, espia, RelojFijo(AHORA))("A", "600111222", "dermatologia", LUNES_10)
    cancelar = CancelarCita(repo, espia, RelojFijo(datetime(2026, 12, 1, 9, 0)))
    with pytest.raises(OperacionNoPermitida):
        cancelar(1)


@pytest.mark.parametrize(
    ("ahora", "permitida"),
    [
        (INICIO_LUNES_10 - timedelta(hours=24, minutes=1), True),
        (INICIO_LUNES_10 - timedelta(hours=24), True),
        (INICIO_LUNES_10 - timedelta(hours=23, minutes=59), False),
    ],
    ids=["24h-1min-antes", "exactamente-24h", "23h-59min-antes"],
)
def test_regla_de_24_horas_para_cancelar(repo, espia, ahora, permitida):
    ReservarCita(repo, espia, RelojFijo(AHORA))("A", "600111222", "dermatologia", LUNES_10)
    cancelar = CancelarCita(repo, espia, RelojFijo(ahora))
    if permitida:
        cancelar(1)
        assert repo.obtener(1).estado == "cancelada"
    else:
        with pytest.raises(OperacionNoPermitida):
            cancelar(1)


def test_historial_normaliza_espacios_del_telefono(repo, espia):
    ReservarCita(repo, espia, RelojFijo(AHORA))("A", "600 111 222", "dermatologia", LUNES_10)
    citas = ConsultarHistorial(repo)("600 111 222")
    assert len(citas) == 1
    assert citas[0].telefono == "600111222"
