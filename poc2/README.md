# POC #2 — Localización + edición sin regresión (codebase existente)

Agrega **un solo confound** sobre el POC #1: ahora el bug vive en un **codebase con varios módulos**.
El sistema debe (a) **localizar** el archivo, (b) arreglar el bug, (c) **no romper** las otras funciones
(regresión — algo que el POC #1 no tenía). Todo lo demás (modelo chico, oráculo de tests, verify-loop)
se mantiene.

## Diseño

- `minilib/` — mini-paquete (5 módulos) con **bugs plantados en edge-cases**: cada función es correcta
  en lo que cubre la suite existente, y buggy en un caso no cubierto. `validation.py` es **distractor**.
- `tests_existing.py` — suite que pasa sobre el código buggy y **debe seguir verde** (anti-regresión).
- `issues.py` — 6 issues: síntoma + reproductor (test que falla) + `target` (archivo correcto).
- `retrieval.py` — localización determinista por keywords → top-K archivos candidatos.
- `run_poc2.py` — flujo: retrieval → el modelo elige y reescribe el archivo completo → se corre
  [reproductor + suite existente]; converge si **ambos** pasan.

## Qué mide (además del POC #1)

- **retrieval recall@K** — ¿el archivo target entró en los candidatos?
- **regresión** — ¿el fix rompió la suite existente?
- (más convergencia, iteraciones, tokens, formato inválido)

## Resultados (esta corrida)

| Modelo | Convergencia | recall@2 | Regresiones | Tokens | Notas |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **gemma4 (~12B)** | **6/6 (100%)** | 6/6 | 0 | ~11k | fixes reales, otras funciones intactas |
| qwen2.5:1.5b | **0/6 (0%)** | 6/6 | — | ~30k | colapsa en el formato/edición (badfmt en todo) |

**Cruce con POC #1:** el 1.5b cae de 75% (escribir una función) a 0% (editar un archivo) — el acantilado
de capacidad medido. gemma4 sostiene ambos.

## Hallazgos honestos

- **Retrieval fue 6/6 porque las historias nombran la función** (realista en un bug report) → el POC
  estresa sobre todo la **edición sin regresión**, no la localización pura. Stress extra pendiente:
  historias **solo-síntoma** (sin nombre de función) y **archivos grandes** (donde reescribir el archivo
  entero arriesga regresiones y excede el contexto de un modelo chico).
- **"Tests = piso, no techo", concreto:** el fix de `parse_duration` de gemma4 pasa todo pero **eliminó
  el `raise ValueError`** del input inválido — un cambio de comportamiento que ningún test cubría. Verde
  ≠ correcto; un review humano lo marcaría.

## Veredicto

**PASA para el modelo de ~12B** como ejecutor: localiza (con retrieval), arregla y no regresiona en
archivos chicos. **Falla para el 1.5b** — debajo del piso para edición estructurada. El siguiente
confound (POC #3) es la **calidad de la spec**: tests generados por modelo en vez de a mano.
