# ADR-0001: Refactorizar citas-api a puertos y adaptadores

- **Estado:** aceptada
- **Fecha:** 2026-12-14
- **Decisores:** responsable de calidad de citas-api

## Contexto

El diagnóstico de la Parte C muestra que `citas-api` es difícil de cambiar con seguridad:

- `servicio_citas.py` es el hotspot del repositorio: 10 de los cambios del historial y una suma
  de complejidad V(G) de 24, con `reservar` en V(G) = 13.
- La clase `ServicioCitas` crea sus propias dependencias (PostgreSQL con `create_engine`, SMTP con
  `smtplib.SMTP` y el reloj con `datetime.now()`), así que no se puede probar sin arrancar Docker
  ni controlar la hora. El mapa del Paso B.4 da 3 flechas rojas.
- No hay ni una prueba automática, y el 80 % del hotspot lo escribió una persona que está a punto
  de irse (bus factor).
- Hay una inyección SQL en `historial()` que ninguna métrica de mantenibilidad señaló.

Fuerzas en juego: hay que poder cambiar el código sin miedo, probar las reglas de negocio sin
infraestructura y dejar la arquitectura documentada antes de que se vaya quien la conoce.

## Opciones consideradas

1. **Puertos y adaptadores (arquitectura hexagonal).** El dominio declara lo que necesita
   mediante puertos; PostgreSQL, SMTP y el reloj se inyectan como adaptadores. Permite probar con
   dobles en memoria.
2. **Capas clásicas sin inversión de dependencias.** Separar en capas, pero sin interfaces: el
   dominio seguiría dependiendo de SQLAlchemy y smtplib, así que no se podría probar aislado.
3. **No refactorizar y probar solo de extremo a extremo.** Mantener `ServicioCitas` y cubrirla con
   pruebas E2E sobre Docker. Pruebas lentas, frágiles y que no aíslan la causa de un fallo.
4. **No hacer nada / reescribir desde cero.** No hacer nada deja el riesgo intacto; reescribir
   desde cero perdería el comportamiento en producción y las reglas que nadie ha documentado.

## Decisión

Elegimos la opción 1, puertos y adaptadores, porque es la única que permite probar las reglas de
negocio sin infraestructura, sustituir el reloj en las pruebas y aislar el dominio de la
tecnología. Es el principio de inversión de dependencias (la D de SOLID) aplicado a toda la
aplicación.

## Consecuencias

- **Positivas:** las reglas se prueban en microsegundos con dobles; cambiar de PostgreSQL o de
  pasarela de SMS no toca el dominio; la arquitectura queda verificable con import-linter (Parte H).
- **Negativas (lo que aceptamos pagar):** más archivos e indirección, una raíz de composición que
  mantener y el coste de la refactorización inicial sin añadir ninguna funcionalidad.
- **Cómo sabremos si nos equivocamos (indicador y umbral):** si tras la refactorización la V(G)
  máxima no baja de 10, o si las pruebas de caracterización no quedan en verde sin el código
  heredado, la decisión no habrá dado su resultado.
