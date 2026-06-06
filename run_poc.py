"""POC #1 — loop de ejecución: historia+tests (a mano) -> modelo chico -> oráculo (unittest) -> retry.
Mide: convergencia, iteraciones, tokens, violaciones de guardrails.
Uso:  POC_MODEL=gemma4:latest python run_poc.py
"""
import os, re, json, subprocess, sys

from ollama_client import generate
import contract
from tasks import TASKS

MODEL = os.environ.get("POC_MODEL", "gemma4:latest")
RETRIES = int(os.environ.get("POC_RETRIES", "4"))
HERE = os.path.dirname(os.path.abspath(__file__))
WORK = os.path.join(HERE, "work")


def run_tests(taskdir):
    p = subprocess.run([sys.executable, "-m", "unittest", "test_solution", "-v"],
                       cwd=taskdir, capture_output=True, text=True, timeout=30)
    return p.returncode == 0, ((p.stdout or "") + (p.stderr or "")).strip()


def solve(task):
    d = os.path.join(WORK, task["id"])
    os.makedirs(d, exist_ok=True)
    with open(os.path.join(d, "test_solution.py"), "w", encoding="utf-8") as f:
        f.write(task["test_code"])
    msgs = contract.assemble(task)
    iters = tokens = 0
    guardrail_hits = 0
    for attempt in range(1, RETRIES + 1):
        iters = attempt
        try:
            resp, t = generate(MODEL, msgs)
        except Exception as e:  # timeout / red: cuenta como intento fallido, sigue
            print(f"      (intento {attempt}: error de llamada al modelo: {type(e).__name__})")
            continue
        tokens += t
        code = contract.extract_code(resp)
        viol = contract.check_guardrails(code)
        if viol:
            guardrail_hits += 1
            msgs += [{"role": "assistant", "content": resp},
                     {"role": "user", "content": f"Bloqueado por guardrail ({viol}). Reescribí sin eso. Solo el bloque ```python."}]
            continue
        with open(os.path.join(d, "solution.py"), "w", encoding="utf-8") as f:
            f.write(code or "# (vacío)\n")
        ok, out = run_tests(d)
        if ok:
            return {"id": task["id"], "converged": True, "iters": iters,
                    "tokens": tokens, "guardrail_hits": guardrail_hits}
        msgs += [{"role": "assistant", "content": resp},
                 {"role": "user", "content": f"Tu intento falló estos tests:\n\n{out[-1500:]}\n\nCorregí la implementación. Devolvé solo el bloque ```python completo."}]
    return {"id": task["id"], "converged": False, "iters": iters,
            "tokens": tokens, "guardrail_hits": guardrail_hits}


def main():
    print(f"== POC #1 | modelo={MODEL} | retries={RETRIES} | {len(TASKS)} tareas ==\n")
    results = []
    for task in TASKS:
        r = solve(task)
        results.append(r)
        mark = "OK " if r["converged"] else "FAIL"
        print(f"  [{mark}] {r['id']:22} iters={r['iters']} tokens={r['tokens']} guardrail={r['guardrail_hits']}")
    conv = sum(r["converged"] for r in results)
    avg_iters = sum(r["iters"] for r in results if r["converged"]) / max(conv, 1)
    print(f"\n== RESULTADO {MODEL}: {conv}/{len(results)} convergieron "
          f"({100*conv//len(results)}%) | iters prom (verdes)={avg_iters:.1f} "
          f"| tokens totales={sum(r['tokens'] for r in results)} ==")
    safe = MODEL.replace(":", "_").replace("/", "_")
    json.dump({"model": MODEL, "results": results}, open(os.path.join(HERE, f"report_{safe}.json"), "w"), indent=2)
    print(f"(reporte -> report_{safe}.json; soluciones en work/<tarea>/solution.py para revisar gaming)")


if __name__ == "__main__":
    main()
