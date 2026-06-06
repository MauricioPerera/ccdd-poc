# POC #2b — El límite de la localización

Estresa el confound que el POC #2 no tensó: **codebase más grande (9 módulos, 4 distractores con
vocabulario solapado) + historias SOLO-SÍNTOMA** (sin nombrar la función). Mide **retrieval recall@K**
(determinista) y demuestra que **el recall TECHA la convergencia**.

## Resultados

**Barrido de recall (keyword retrieval, síntoma):**

| recall@1 | recall@2 | recall@3 |
| :--- | :--- | :--- |
| **4/6 (66%)** | 6/6 | 6/6 |

Dos targets perdieron el rank #1 frente a distractores: `text.py` ⟵ `web.py` (url/identifier/separators)
y `dates.py` ⟵ `parsing.py` (parse/units/combined).

**End-to-end con gemma4 a K=1:** convergencia **4/6 = recall@1**. Donde el retrieval falló (A, F), el
fix fue **imposible** (el modelo recibió el archivo equivocado) y el loop **thrasheó 4 reintentos
quemando ~12-14k tokens cada uno** sin poder converger. Los 4 con recall correcto: OK en iter 1, ~1k tokens.

## Lo que prueba

1. **El cuello de botella es la localización, no el modelo.** gemma4 acierta 4/4 cuando recibe el
   archivo correcto. Los fracasos son 100% del retrieval.
2. **Keyword retrieval no escala**: rompe ya con 9 módulos + síntoma (66% @1). Subir K compensa pero
   cuesta tokens y contexto (peor para un modelo chico).
3. **La no-convergencia es carísima** y silenciosa si no la detectás → el escalado es obligatorio.
4. **Insight clave de arquitectura:** en un pipeline dirigido por tests, el test que falla **importa la
   función** (`from minilib.text import slugify`) → eso **localiza gratis**. La localización difícil
   (síntoma→archivo, sin test) es trabajo del **modelo grande al escribir el test**, no del ejecutor.
   Y keyword retrieval no alcanza para esa etapa: ahí va retrieval semántico / LSP / el modelo grande.

## Veredicto

El ejecutor chico **no es el límite**. El límite de un issue-solver con modelo chico es la **calidad de
la localización**, que vive en la capa de spec (quién escribe el test). Invertí ahí, no en un ejecutor
más grande.
