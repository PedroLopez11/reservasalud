# Bitácora del Lab 2 · ReservaSalud

Una entrada por sesión: qué hice, qué medí, qué me bloqueó y cómo lo resolví.
Las cifras que pide la guía se copian aquí; el anexo de evidencias las referencia.

## Sesión 1 (Partes 0 a C)

## Reglas de negocio

`reservar`:

- La especialidad es cardiología, dermatología o medicina general. Error: 422 Especialidad desconocida
- Paciente y teléfono no están vacíos. Error: 422 Faltan datos del paciente
- El teléfono tiene solo dígitos (admite `+` inicial y espacios) y al menos 9. Error: 422 Teléfono no válido
- La fecha tiene formato ISO. Error: 422 Fecha no válida
- La cita no está en el pasado. Error: 422 No se puede reservar en el pasado
- Es de lunes a viernes. Error: 422 La consulta no abre en fin de semana
- Empieza en un múltiplo de 15 minutos, sin segundos. Error: 422 Las citas empiezan cada 15 minutos
- Empieza entre las 8:00 y las 19:30, ambas incluidas. Error: 422 Fuera del horario de consulta
- Hay un profesional de la especialidad sin otra cita activa a esa hora de inicio. Error: 409 No hay profesionales libres

`cancelar`:

- La cita existe. Error: 404 La cita no existe
- Sigue activa. Error: 409 La cita ya estaba cancelada
- No ha pasado. Error: 409 La cita ya ha pasado
- Faltan al menos 24 horas. Error: 409 Solo se puede cancelar con 24 horas de antelación

## Mapa de componentes de `reservar`

```mermaid
flowchart LR
    C["Navegador o curl"]
    M["main.py<br/>(FastAPI)"]
    S["ServicioCitas<br/>reservar()"]
    P[("PostgreSQL")]
    T["Servidor SMTP<br/>(Mailpit)"]
    R["Reloj del sistema"]

    C -->|"POST /citas"| M
    M -->|"servicio.reservar(datos)"| S
    S -->|"create_engine: SELECT e INSERT"| P
    S -->|"smtplib.SMTP: aviso al paciente"| T
    S -->|"datetime.now()"| R


Salen 3 flechas rojas de `ServicioCitas` hacia algo que no es Python puro: PostgreSQL, el servidor SMTP y el reloj del sistema.

Qué significa para probar `reservar` sin arrancar Docker:

- No se puede: el constructor ya se conecta a PostgreSQL para crear las tablas y falla antes de llegar a ninguna regla.
- El reloj no depende de Docker, pero una prueba con fecha fija deja de funcionar cuando esa fecha pasa.
- La causa es la misma: la clase crea sus dependencias en vez de recibirlas, y no se pueden sustituir por dobles.

## Análisis en SonarQube Cloud 
Lines of Code:	622	Solo 296 son Python; el resto es YAML, shell y Docker
Maintainability: rating e issues	A, 0 issues	Ver el primer aviso
Technical Debt:	36 min	Son 18 avisos de 2 minutos cada uno
Technical Debt Ratio:	0,2 %	36 / (622 × 30 min) = 0,19 %
Security issues y Security Hotspots:	9 y 0	Rating de seguridad E, el peor
Duplications:	0,0 %	No hay bloques duplicados

## Ruff y la complejidad ciclomática

`ruff check src` encuentra un solo problema: B904 en `servicio_citas.py`, línea 79 (falta `raise ... from`).

| Función | V(G) según Ruff |
|---|---|
| `reservar` | 13 |
| `cancelar` | 5 |
| `crear_tablas` | 3 |
| `historial` | 2 |

Cálculo de `cancelar`:

- Decisiones: 4 `if` (no existe, no está activa, ya ha pasado, faltan menos de 24 h), P = 4.
- V(G) = P + 1 = 4 + 1 = 5. Coincide con Ruff.
- Hacen falta al menos 5 pruebas. Solo 2 no dependen del reloj: «no existe» y «ya cancelada».

Umbral propuesto para el código nuevo: 10, el valor por defecto de Ruff. `reservar` (13) no lo cumpliría y `cancelar` (5) sí.

## Hotspots y bus factor

| Archivo | Cambios (commits) | Suma de V(G) de sus funciones | Cambios × V(G) |
|---|---|---|---|
| `src/citas_api/servicio_citas.py` | 10 | 24 | 240 |
| `src/citas_api/main.py` | 3 | 5 | 15 |

Ruff no lista las funciones con V(G) = 1, pero también suman: `servicio_citas.py` = 1 + 3 + 13 + 5 + 2 = 24; `main.py` = 5 funciones × 1 = 5.

- Hotspot: `servicio_citas.py`, con 16 veces la puntuación de `main.py` (240 / 15).
- Bus factor: Marta Ruiz hizo 8 de los 10 cambios (80 %) y Óscar Lema, los otros 2. El riesgo es que el conocimiento está concentrado en una persona que está a punto de irse.
- Conventional Commits: 4 de los 15 mensajes los siguen (`fix:`, `docs:`, `feat(dominio):` y `chore:`).

## Ratio de deuda técnica

- Datos: D = 36 min, L = 622 líneas, c = 30 min/línea.
- Ratio = D / (c × L) = 36 / (30 × 622) = 36 / 18 660 = 0,00193 = 0,19 %.
- Calificación: A (hasta el 5 %). Coincide, redondeado, con el 0,2 % de la E4.

¿Refleja la calificación el miedo del equipo a tocar este código? No:

- Los 36 minutos salen de los scripts de shell, no de la API.
- El ratio no ve que `reservar` tiene V(G) 13, que el 80 % de los cambios son de una persona ni que faltan pruebas.
- Tampoco cuenta como deuda que el reloj, la base de datos y el SMTP estén dentro de la clase.

## Sesión 2 (Partes D a F)

## Sesión 3 (Partes G y H)

## Sesión 4 (Partes I y J)
