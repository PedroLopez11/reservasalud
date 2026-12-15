"""Adaptador de reloj: entrega la hora real del sistema."""

from datetime import datetime


class RelojSistema:
    def ahora(self) -> datetime:
        return datetime.now()
