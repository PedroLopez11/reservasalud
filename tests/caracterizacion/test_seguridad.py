"""Regresión de seguridad (Paso E.5): el historial no debe ser vulnerable a inyección SQL.

Reproduce el ataque del Paso C.5: un «teléfono» con comillas no puede devolver las
citas de otro paciente. Falla en rojo contra el código heredado y pasa a verde cuando
`historial` usa una consulta parametrizada.
"""

from tests.caracterizacion.conftest import solicitud


def test_historial_no_es_vulnerable_a_inyeccion_sql(cliente):
    cliente.post("/citas", json=solicitud(telefono="+34600111222"))

    r = cliente.get("/pacientes/x' OR '1'='1/citas")

    assert r.status_code == 200
    assert r.json() == []
