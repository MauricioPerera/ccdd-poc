# POC #4 — El gate "testear los tests" (el fix que el POC #3 pidió)

El POC #3 mostró que un modelo escribiendo los tests degrada el sistema (100%→62%) por tests **rotos**
(flatten: SyntaxError) y **contradictorios** (slugify: café→"caf" en un test y café→"cafe" en otro).
Ambas fallas son **detectables antes** de que el ejecutor gaste ciclos. Este POC construye y mide ese
gate. Es un **contrato híbrido** (estilo CCDD): capa determinista + capa juzgada.

## El gate ([`gate.py`](gate.py))

- **Capa determinista** (barata, sin modelo): el test debe (1) **compilar** (`ast.parse`), (2) tener un
  mínimo de aserciones, (3) **fallar contra un stub trivial** (`return None`) — si lo pasa, no discrimina.
- **Capa juzgada** (un modelo o un humano): ¿existe una única función coherente que satisfaga TODOS los
  tests? Caza contradicciones semánticas que la capa determinista no puede ver.

## Resultados (sobre los tests que gemma4 generó en el POC #3)

| Caso | Determinista | Juez gemma4 (12B) | Juez kimi (fuerte) |
| :--- | :--- | :--- | :--- |
| `flatten` (roto, SyntaxError) | **RECHAZA** ("no compila") | — | — |
| `slugify` (contradictorio) | pasa (compila) | **MISS** (dijo CONSISTENTE) | **RECHAZA** (CONTRADICTORIO, par exacto) |
| `chunk` (sano) | pasa | CONSISTENTE | CONSISTENTE |

## Conclusiones

1. **La capa determinista funciona y es gratis**: caza los tests rotos (flatten) sin un solo token.
   Vale construirla siempre — es el primer filtro.
2. **La capa juzgada NO se puede delegar a un modelo del mismo nivel**: gemma4 (12B, par del ejecutor)
   **rubber-stampeó** su propia suite contradictoria como CONSISTENTE. El catch semántico requiere un
   **modelo fuerte (kimi lo cazó) o el humano**.
3. Es, una vez más, el principio de toda la serie: **la verificación de la spec vive arriba** (modelo
   fuerte + humano), no en un par del ejecutor. El gate es el mecanismo concreto que lo implementa.

## El pipeline v0 que esto sugiere

```
historia → (modelo grande) genera tests
         → GATE: determinista (compila/stub) ──falla→ regenerar / escalar
                 + juez fuerte o humano (consistencia) ──falla→ revisar / regenerar
         → ejecutor (12B) contra los tests gateados (verify-loop)
         → no converge en N → escalar (la spec probablemente está mal)
         → diff → humano aprueba → merge
```

El gate convierte el hallazgo del POC #3 en un componente: **no dejes que el ejecutor grindee contra
una spec que ni compila ni es consistente.**
