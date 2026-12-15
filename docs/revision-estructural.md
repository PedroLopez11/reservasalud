# Revisión estructural de `servicio_citas.py` · Lab 2 · Parte F

## F.1 · Mi revisión estructural (SOLID y code smells)

| Smell o principio | Dónde (línea) | Severidad | Comentario (Conventional Comments) |
|---|---|---|---|
| SRP | `ServicioCitas` (29–201) | Alta | **issue (blocking):** la clase valida, persiste, asigna profesional, envía SMS y lanza errores HTTP. Cinco motivos para cambiar. Propongo separar dominio, casos de uso y adaptadores (ADR-0001). |
| DIP | 35, 80, 131, 172 | Alta | **issue (blocking):** crea sus dependencias (`create_engine`, `datetime.now()`, `smtplib.SMTP`), así que no se pueden sustituir en pruebas. Propongo inyectar motor, reloj y un puerto de notificaciones. |
| Capa HTTP en el dominio | 12, 70–87, 150–156 | Media | **issue:** la lógica de negocio lanza `HTTPException`, de FastAPI. El dominio no debería conocer el framework web. Propongo excepciones de dominio traducidas a HTTP en la API. |
| OCP / dos fuentes de verdad | 15 vs 88–91 | Media | **suggestion:** la duración está en `DURACIONES` y, además, en el `if esp == "cardiologia"` de `reservar`. Una especialidad de 60 min obligaría a tocar dos sitios. Propongo calcular el fin desde `DURACIONES`. |
| DRY | 122–133 y 163–174 | Baja | **suggestion:** el envío de SMS está duplicado en `reservar` y `cancelar`. Propongo extraer `_enviar_sms(...)`. |
| Correctitud (no bloqueante aquí) | 100–106 | Media | **thought (non-blocking):** la ocupación se comprueba por hora de inicio exacta, no por solape (una cita a las 10:15 se asigna a quien está ocupado desde las 10:00). Lo fija una prueba de caracterización; va en un Issue aparte, no se corrige en este lab. |



