# Plan de ACS · ReservaSalud · v0.1

<!--
Estructura de las diapositivas 3.8.3 y 3.8.4 del Tema 3.
Este documento explica el QUÉ y el PORQUÉ. El CÓMO ejecutable vive en el repositorio:
.github/workflows/, .pre-commit-config.yaml, pyproject.toml, sonar-project.properties...
Cada cambio de este plan se hace por Pull Request, como el código.
-->

| Versión | Fecha | Autor | Cambios |
|---|---|---|---|
| 0.0 | — | — | Plantilla vacía |
| 0.1 | 2026-12-14 | E030 | Primera versión: alcance, línea base del Lab 2, requisitos RC-n, gates G0–G3, riesgos |

## 1. Propósito, alcance y contexto  ·  Lab 2

`citas-api` es la API de reserva de citas de ReservaSalud, una plataforma SaaS de citas médicas
para clínicas privadas. La usan el personal de recepción de las clínicas y, a través del portal,
los pacientes. La escribió el equipo fundador en un fin de semana y está en producción sin
pruebas automáticas.

Características críticas de ISO/IEC 25010:2023 para este servicio: **seguridad**, **fiabilidad**
e **interacción** (del plan del Tema 3), más **mantenibilidad**, porque es lo que el diagnóstico
ha señalado como punto débil.

Línea base medida en la Parte C (commit `211c53a`):

| Medida | Valor |
|---|---|
| Líneas de código | 622 (296 Python) |
| Deuda técnica / ratio / calificación | 36 min · 0,19 % · A |
| Vulnerabilidades (SonarQube) · rating seguridad | 9 · E |
| Complejidad V(G) máxima (`reservar`) | 13 |
| Hotspot | `servicio_citas.py` (10 cambios × V(G) 24) |
| Bus factor | 80 % de los cambios de una sola persona |
| Duplicación | 0,0 % |

Requisitos de calidad medibles:

| ID | Característica · subcaracterística | Requisito medible | Cómo se mide (evidencia) |
|---|---|---|---|
| RC-1 | Seguridad · Confidencialidad | 0 vulnerabilidades altas o críticas abiertas más allá del plazo de §8 | Semgrep y Trivy en G1, SonarQube en G2 |
| RC-2 | Mantenibilidad · Modularidad | 0 contratos de arquitectura rotos en main | import-linter en G0 y G1 |
| RC-3 | Mantenibilidad · Capacidad de ser probado | Cobertura de líneas del código nuevo ≥ 80 % | pytest-cov y «Sonar way» en G2 |
| RC-4 | Mantenibilidad · Analizabilidad | Ratio de deuda del código nuevo ≤ 5 % (calificación A) | SonarQube Cloud en G2 |
| RC-5 | Fiabilidad · Disponibilidad (borrador, se mide en el Lab 5) | SLO del 99,5 % de reservas correctas al mes para «Reservar cita» | Aún no medible: no hay observabilidad en producción |

<!-- RETOCA: elige tú las 2-4 RC propias. RC-3 es de testability; RC-5 es la que aún no se puede medir. -->

## 2. Marco normativo  ·  Lab 2

- **RGPD:** las citas contienen datos de salud, categoría especial (art. 9). Implica datos
  ficticios en pruebas y capturas, no registrar datos personales en logs y no pegar datos reales
  en prompts a una IA.
- **CRA / NIS2:** como SaaS, ReservaSalud entra en el ámbito del Cyber Resilience Act y, según
  tamaño y sector, de NIS2 (enlazar con la Práctica 2).
- **AI Act:** la IA de sugerencia de huecos se clasifica en el plan como de riesgo mínimo
  (Tema 3, §3.8.4); en el Lab 3 se comprobará si esa clasificación es correcta.

## 3. Organización y roles  ·  Lab 2

| Actividad | Autor (E030) | Revisor asignado | Profesor (Tech Lead) |
|---|---|---|---|
| Escribir código y plan | R, A | C | I |
| Revisar y aprobar PR | — | R, A | C |
| Decidir umbrales y excepciones | C | C | A |

<!-- RACI: R responsable, A quien rinde cuentas, C consultado, I informado. RETOCA con el usuario real de tu revisor. -->

## 4. Objetivos de calidad (SLI, SLO y presupuesto de error)  ·  Lab 5
Se completa en el Lab 5.

## 5. Estándares y Definition of Done  ·  Lab 2

Un PR está terminado cuando:
- El título sigue Conventional Commits y hay un Issue enlazado.
- Los gates G0 a G3 están en verde.
- Las pruebas de caracterización siguen pasando (comportamiento preservado).
- El uso de IA está declarado en `docs/lab2-ia.md`.
- El revisor asignado lo ha aprobado.

## 6. Estrategia de pruebas  ·  Lab 2 (inicio) y Lab 3

Pirámide de pruebas: base amplia de pruebas unitarias rápidas sobre el dominio (sin Docker),
una capa media de pruebas de caracterización que usan PostgreSQL y Mailpit reales, y pocas
pruebas de extremo a extremo. Se completa en el Lab 3.

## 7. Quality Gates  ·  Lab 2 (G0–G3), Lab 3 (G5), Lab 4 (G4), Lab 5 (G6)

| Gate | Criterio | Umbral | Acción | Responsable | Evidencia | Estado |
|---|---|---|---|---|---|---|
| G0 | Estilo, secretos y arquitectura antes del commit | Ruff, Gitleaks e import-linter sin hallazgos | Hard (bloquea el commit) | Autor | Salida de pre-commit | En implantación (Lab 2) |
| G1 | Build, pruebas, SAST y SCA en cada PR | pytest verde, Semgrep y Trivy sin hallazgos altos | Hard (bloquea la fusión) | Autor + CI | Checks del PR en Actions | En implantación (Lab 2) |
| G2 | Calidad del código nuevo (Clean as You Code) | «Sonar way»: 0 bugs/vulns nuevos, cobertura ≥ 80 %, deuda nueva ≤ 5 % | Hard | Autor | Panel del PR en SonarQube | En implantación (Lab 2) |
| G3 | Aprobación de un propietario del código | 1 aprobación del code owner | Hard | Revisor | Ruleset + CODEOWNERS | En implantación (Lab 2) |
| G4 | Firma e integridad del artefacto desplegado | Imagen firmada y verificada | Hard | CI/CD | — | Planificado (Lab 4) |
| G5 | Estrategia de pruebas ampliada (mutación, E2E) | Umbral de mutación por definir | Soft → Hard | Autor | — | Planificado (Lab 3) |
| G6 | SLO y presupuesto de error en producción | SLO 99,5 % | Soft | Equipo SRE | — | Planificado (Lab 5) |

## 8. Seguridad y cadena de suministro  ·  Lab 2 y Lab 4

Plazos de corrección (Tema 3, §3.8.4): **crítica 48 h · alta 7 días**. Controles al terminar el
Lab 2: Gitleaks (G0), Semgrep con regla propia y Trivy (G1), SonarQube (G2), Dependabot y avisos
de seguridad privados. La inyección SQL de `historial()` se corrige en la Parte E con una prueba
de regresión.

## 9. Despliegue y gestión de cambios  ·  Lab 4
## 10. Observabilidad e incidentes  ·  Lab 5
## 11. Fiabilidad y resiliencia  ·  Lab 5

## 12. Métricas e informes  ·  Lab 2 (línea base) y Lab 5

| Métrica | Línea base (v0.9, `211c53a`) | v1.0.0 (Parte J) |
|---|---|---|
| Líneas de código | 622 | |
| V(G) máxima (Ruff) | 13 (`reservar`) | |
| Vulnerabilidades (SonarQube) | 9 | |
| Rating de seguridad | E | |
| Ratio de deuda técnica | 0,19 % (A) | |
| Cobertura | sin medir (no hay pruebas) | |

## 13. Riesgos  ·  Lab 2

| Riesgo | Probabilidad | Impacto | Mitigación |
|---|---|---|---|
| Bus factor: el 80 % del hotspot lo escribió una persona que se va | Alta | Alto | Refactorizar a puertos y adaptadores (ADR-0001), pruebas de caracterización y revisión por pares |
| Inyección SQL en `historial()` expone datos de salud | Alta | Crítico | Prueba de regresión + consulta parametrizada (Parte E), regla Semgrep propia (G1) |
| Refactorizar sin red de seguridad rompe el comportamiento | Media | Alto | Pruebas de caracterización en verde antes y después (Partes E y G) |

## 14. Mejora continua y revisión  ·  Lab 2

El plan se revisa al cierre de cada laboratorio y cuando cambia un gate. Lo aprueba el profesor
(Tech Lead). El historial queda en el control de versiones del repositorio: cada cambio entra por
PR y la tabla de versiones de arriba registra cada incremento.
