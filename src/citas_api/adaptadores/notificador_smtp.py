"""Adaptador de notificaciones: cada aviso es un correo que la pasarela convierte en un SMS."""

import smtplib
from email.message import EmailMessage


class NotificadorSMTP:
    def __init__(self, host: str, port: int):
        self._host = host
        self._port = port

    def enviar(self, telefono: str, asunto: str, texto: str) -> None:
        msg = EmailMessage()
        msg["From"] = "avisos@reservasalud.test"
        msg["To"] = telefono.lstrip("+") + "@sms.reservasalud.test"
        msg["Subject"] = asunto
        msg.set_content(texto)
        with smtplib.SMTP(self._host, self._port, timeout=10) as smtp:
            smtp.send_message(msg)
