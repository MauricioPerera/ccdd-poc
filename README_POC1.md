# POC #1 — Loop de ejecución verificado

Prueba **el motor**: *historia + tests (a mano) → modelo chico → oráculo (unittest) → retry*.
Greenfield (funciones puras, sin localización) y specs claras, **a propósito**: aísla *¿un modelo chico
converge contra un oráculo de tests real?* de los confounds duros (localización y calidad de spec, que
se prueban en POC #2 y #3).

## Qué mide

Convergencia (% que llega a verde), iteraciones, tokens, **gaming** (revisión a mano de
`work/<tarea>/solution.py` — el modelo NO ve los tests, solo la historia), guardrails.

## Cómo correr

```bash
POC_MODEL=gemma4:latest python run_poc.py
POC_MODEL=qwen2.5:1.5b  python run_poc.py   # contraste (modelo débil)
```

## Resultados

| Modelo | Convergencia | Iters prom | Tokens | Gaming |
| :--- | :--- | :--- | :--- | :--- |
| **gemma4 (~12B)** | **8/8 (100%)** | 1.0 | ~11.5k | 0 (implementaciones reales) |
| qwen2.5:1.5b | 6/8 (75%) | 1.0 | ~11k | 0 (los fallos no convergen) |

El 1.5b falla en las 2 más exigentes (roman, slugify) quemando los 4 reintentos — **falla visible**.
La métrica discrimina capacidad y por dificultad.

## Veredicto

**PASA.** El motor converge en el caso controlado, con implementaciones genuinas (sin gaming), costo
medible, métrica que distingue modelos. No prueba (por diseño) localización ni calidad de spec — esos
son los POC #2 y #3.
