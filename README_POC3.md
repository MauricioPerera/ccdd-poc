# POC #3 — El techo de la spec (tests generados por modelo)

El riesgo central del diseño de dos niveles: en producción los tests NO se escriben a mano, los
**genera el modelo** desde la historia. ¿El sistema converge a código correcto, o converge contra
**tests malos**? Este POC lo mide.

## Diseño

Por tarea (las 8 funciones puras del POC #1):
1. El modelo **genera** una suite de tests desde la **historia** (la spec en lenguaje natural).
2. El **ejecutor** escribe código para pasar **esos** tests (verify-loop).
3. El código convergido se evalúa contra una suite de **REFERENCIA oculta, escrita a mano** (ground truth).

**Métrica de oro:** `false_done` = convergió contra los tests generados pero **falla la referencia**
(el sistema "cree que terminó" con código incorrecto).

## Resultado

| | gemma4 ejecutor |
| :--- | :--- |
| POC #1 (tests a mano) | **8/8 (100%)** |
| POC #3 (tests generados por gemma4) | **5/8 (62%)** |

`false_done = 0/8`, pero apareció el modo de falla inverso: **specs rotas/insatisfacibles bloquean
código correcto y hacen thrashear el loop** (4 reintentos por tarea → ~100 min de cómputo).

## Los dos mecanismos (con evidencia)

1. **Tests rotos.** `03_flatten`: el test generado tenía `[1,[2,[3,[4,[5]]]]]]` (un `]` de más) →
   `SyntaxError` → el oráculo no compila → el ejecutor nunca converge, **aunque su código era correcto**
   (pasaba la referencia).
2. **Tests contradictorios.** `04_slugify`: la suite generada afirma `slugify("café")=="caf"` Y
   `slugify("hello café")=="hello-cafe"` — el mismo input a dos salidas distintas. **Spec lógicamente
   inconsistente** → insatisfacible → empuja al ejecutor a código incorrecto (falla la referencia).
   gemma4 acertó slugify en POC #1; acá falló, solo por la calidad de los tests.

## Conclusión

El ejecutor (~12B) es sólido. El **techo del sistema es la calidad de la spec**, y un modelo del mismo
nivel escribiendo los tests **no alcanza**: baja la correctitud de 100% a 62% con tests rotos y
contradictorios. Remedios que el POC señala:

- **Test-writer más fuerte** que el ejecutor (poné tu mejor modelo en la spec).
- **Revisión humana de los tests** — un humano caza el `]` de más y la contradicción café→caf/cafe al
  instante (lee assertions, no código). Barato y de alto valor.
- **Gate "testear los tests"**: exigir que la suite generada **compile** y sea **auto-consistente**
  antes de que el ejecutor gaste ciclos.
