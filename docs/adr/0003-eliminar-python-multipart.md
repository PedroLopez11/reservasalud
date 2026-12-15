# ADR-0003: Eliminar python-multipart

- **Estado:** aceptada
- **Fecha:** 2026-12-15
- **Decisores:** responsable de calidad de citas-api

## Contexto

El gate G1 (Trivy, SCA) bloquea el pipeline: `python-multipart 0.0.17` arrastra cuatro
vulnerabilidades altas, la más antigua de 2024 (CVE-2024-53981). Antes de reaccionar comprobamos
cómo se usa:

- No hay ningún uso en `src/`: ni `python-multipart`, ni `Form(...)`, ni `UploadFile` de FastAPI.
- Nada depende de ella de forma transitiva (`pip show` → *Required-by* vacío).
- El historial dice por qué entró: «se añadió para subir justificantes médicos (funcionalidad
  aplazada)». Esa funcionalidad no llegó a implementarse.

Fuerzas en juego: una dependencia que no se usa solo aporta superficie de ataque y ruido de CVE;
mantenerla «por si acaso» tiene un coste de seguridad real y ninguna ventaja hoy.

## Opciones consideradas

1. **Eliminarla.** Quitarla de `requirements.in` y regenerar el lockfile. Reduce la superficie de
   ataque a cero para esa librería y hace desaparecer las cuatro CVE.
2. **Actualizarla a una versión corregida** (la vía que propone Dependabot). Mantiene una
   dependencia que no se usa; volvería a aparecer en el radar con la próxima CVE.
3. **Aceptar el riesgo con `ignore-unfixed` o una excepción documentada.** Deja el riesgo vivo sin
   ninguna contrapartida, porque el código no la necesita.

## Decisión

Elegimos la opción 1, eliminarla. Se borra de `requirements.in`, se regenera `requirements.txt` con
`pip-compile --strip-extras` y se desinstala del entorno. Las pruebas (caracterización y unitarias)
siguen en verde sin ella.

Dependabot ha abierto un PR para subirla de versión (opción 2). No se fusiona: se cierra con un
comentario que enlaza esta ADR. Al fusionar nuestro PR, las alertas se cierran solas porque la
dependencia ya no está en el lockfile. La herramienta propone; la ingeniería decide.

## Consecuencias

- **Positivas:** desaparecen cuatro CVE altas y una superficie de ataque que no aportaba nada; el
  gate G1 pasa a verde por la causa correcta, no por un parche.
- **Negativas (lo que aceptamos pagar):** si algún día se retoma la subida de justificantes, habrá
  que volver a añadir la dependencia y su configuración.
- **Cómo sabremos si nos equivocamos (indicador y umbral):** si en las próximas semanas aparece una
  necesidad real de formularios multipart en la API, la eliminación habrá sido prematura y se
  revertirá con su propia ADR.
