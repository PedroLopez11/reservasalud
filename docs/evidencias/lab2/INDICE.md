# Índice de evidencias · Lab 2 · E030

| ID | Qué demuestra | Archivo | Commit | Enlace (PR, ejecución del pipeline o Release) |
|---|---|---|---|---|
| E7a | Prueba de inyección SQL en rojo antes de corregir | [E7a_20261214T190356Z.txt](E7a_20261214T190356Z.txt) | `952697d` |  |
| E7b | Prueba de inyección SQL en verde tras la consulta parametrizada | [E7b_20261214T190357Z.txt](E7b_20261214T190357Z.txt) | `80eccbd` |  |
| E6 | Suite de caracterización completa en verde | [E6_20261214T190358Z.txt](E6_20261214T190358Z.txt) | `80eccbd` |  |
| E9 | Refactorización por pasos y caracterización en verde sin el servicio heredado | [E9_20261214T200333Z.txt](E9_20261214T200333Z.txt) | `5d8a3a8` |  |
| E11a | Prueba de fuego: dos contratos rotos | [E11a_20261215T091642Z.txt](E11a_20261215T091642Z.txt) | `a4ae428` |  |
| E11b | Tres contratos de arquitectura cumplidos | [E11b_20261215T091642Z.txt](E11b_20261215T091642Z.txt) | `a4ae428` |  |
| E12a | G0: Gitleaks bloquea un secreto | [E12a_20261215T094302Z.txt](E12a_20261215T094302Z.txt) | `8c6359d` |  |
| E12b | G0: import-linter bloquea un import prohibido | [E12b_20261215T094303Z.txt](E12b_20261215T094303Z.txt) | `8c6359d` |  |
| E13a | G1 SCA: Trivy bloquea la CVE de python-multipart; el quality gate queda en rojo | [E13a_20261215T112755Z.txt](E13a_20261215T112755Z.txt) | `859f3bb` |  |
| E13b | G1 y G2 en verde tras eliminar python-multipart: los cuatro checks del pipeline pasan | [E13b_20261215T113054Z.txt](E13b_20261215T113054Z.txt) | `9e01fdf` |  |
| E14a | G1 SAST: Semgrep bloquea una consulta SQL construida por concatenación (regla sql-construida-con-cadenas) | [E14a_20261215T113659Z.txt](E14a_20261215T113659Z.txt) | `3af6bd8` |  |
| E14b | G3: el ruleset de main exige 1 aprobación y Code Owners; el PR #19 queda bloqueado sin revisión | [E14b_20261215T114639Z.txt](E14b_20261215T114639Z.txt) | `7b197c8` |  |
| E14c | G3: intentar fusionar el #19 sin aprobación es rechazado por el ruleset de main | [E14c_20261215T114641Z.txt](E14c_20261215T114641Z.txt) | `7b197c8` |  |
| E10a | Medición: cinco ejecuciones de cada suite (G.8) | [E10a_20261215T115132Z.txt](E10a_20261215T115132Z.txt) | `86bf040` |  |
| E10b | Pruebas unitarias en verde con Docker parado | [E10b_20261215T115153Z.txt](E10b_20261215T115153Z.txt) | `86bf040` |  |
