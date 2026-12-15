# ADR-0002: La arquitectura como prueba automática (import-linter)

- **Estado:** aceptada
- **Fecha:** 2026-12-15
- **Decisores:** responsable de calidad de citas-api

## Contexto

La [ADR-0001](0001-arquitectura-hexagonal.md) decidió que el dominio no depende de la tecnología:
las reglas de negocio no conocen FastAPI, SQLAlchemy ni smtplib, y los casos de uso solo hablan con
el exterior a través de puertos. Esa decisión se cumple hoy, pero nada impide que se degrade mañana:

- Un `import sqlalchemy` añadido al dominio «para una cosa rápida» no lo detiene ninguna métrica de
  mantenibilidad; en la Parte C, SonarQube ni siquiera vio la inyección SQL.
- La dependencia prohibida puede entrar de forma **transitiva**: la prueba de fuego del Paso H.2
  mostró que un import en `dominio/modelos.py` rompe también el contrato de `aplicacion`, porque los
  casos de uso importan `modelos`. Una revisión manual difícilmente sigue esa cadena.
- Quien escribió la arquitectura está a punto de irse (bus factor): conviene dejar la regla escrita
  de forma que se compruebe sola, no en la memoria de una persona.

Fuerzas en juego: la regla debe comprobarse en segundos, en la máquina de quien programa y en el
pipeline, antes de llegar a la revisión; debe detectar también las violaciones indirectas; y toda
excepción debe quedar justificada.

## Opciones consideradas

1. **Contratos ejecutables con import-linter.** Tres contratos sobre el grafo de imports: capas
   (`api > adaptadores > aplicacion > dominio`) y dos `forbidden` que prohíben al dominio y a los
   casos de uso importar frameworks e infraestructura. `lint-imports` los evalúa en segundos.
2. **Revisión manual en cada PR.** Depende de que el revisor se fije; no sigue las dependencias
   transitivas y no escala a medida que crece el equipo o el código.
3. **Una prueba propia con el módulo `ast`.** Analizar los imports con un script a medida. Reinventa
   lo que import-linter ya hace (grafo, capas, transitividad) y habría que mantenerlo y probarlo.
4. **No hacer nada.** La arquitectura se degrada en silencio y la ADR-0001 queda como una intención
   sin garantía.

## Decisión

Elegimos la opción 1, import-linter. Los contratos viven en `pyproject.toml`, se ejecutan en el
hook de pre-commit (G0) y en el pipeline, de modo que una dependencia prohibida no llega ni a la
revisión. Es el equivalente en Python de lo que ArchUnit hace en Java: convertir una decisión de
arquitectura en una prueba que falla cuando se incumple.

## Consecuencias

- **Positivas:** la regla de la ADR-0001 se comprueba en segundos y detecta violaciones directas e
  indirectas (lo demostró la prueba de fuego); la arquitectura queda documentada de forma
  ejecutable; el coste de añadirla es una sección de configuración, sin código a mantener.
- **Negativas (lo que aceptamos pagar):** una herramienta y una configuración más en el proyecto, y
  la necesidad de `include_external_packages = true` para que los contratos `forbidden` vean los
  paquetes externos.
- **Riesgo que aceptamos:** que alguien silencie un contrato con `ignore_imports` sin justificarlo, y
  la regla pase a mentir. Lo mitigamos exigiendo que toda excepción se documente en una ADR nueva y
  se revise en su PR.
- **Cómo sabremos si nos equivocamos (indicador y umbral):** si en algún PR aparece un
  `ignore_imports` sin ADR que lo justifique, o si los contratos dejan de ejecutarse en el pipeline,
  el control habrá dejado de proteger lo que la ADR-0001 decidió.
