"""Demostración DESECHABLE para la prueba de fuego E14a (Semgrep). NO fusionar.

Reintroduce a propósito el patrón de SQL construido por concatenación que la
regla propia `sql-construida-con-cadenas` debe detectar en el gate G1.
"""

from sqlalchemy import text


def historial_inseguro(telefono: str):
    # SQL construido por concatenación de cadenas (inyección): debe bloquearlo Semgrep.
    return text("SELECT * FROM citas WHERE telefono = '" + telefono + "'")
