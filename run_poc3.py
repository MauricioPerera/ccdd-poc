"""POC #3 — el techo de la spec: tests GENERADOS por el modelo (no a mano).
Flujo por tarea:
  1. el modelo 'grande' genera una suite de tests desde la HISTORIA (la spec en lenguaje natural),
  2. el ejecutor escribe código para pasar ESOS tests (verify-loop),
  3. se evalúa el código convergido contra una suite de REFERENCIA oculta, escrita a mano (ground truth).
Métrica de oro: false_done = convergió contra los tests generados PERO falla la referencia
(= el sistema 'cree que terminó' pero el código es incorrecto, porque los tests generados eran flojos).
"""
import os, re, sys, json, subprocess

from ollama_client import generate
from contract import extract_code, check_guardrails, assemble
from tasks import TASKS

GEN_MODEL = os.environ.get("POC_GEN_MODEL", "gemma4:latest")    # escribe los tests (el "grande"/planner)
EXEC_MODEL = os.environ.get("POC_EXEC_MODEL", "gemma4:latest")  # escribe el código (el ejecutor)
RETRIES = int(os.environ.get("POC_RETRIES", "4"))
HERE = os.path.dirname(os.path.abspath(__file__))
WORK = os.path.join(HERE, "work3")

SYS_TESTGEN = (
    "Sos ingeniero de QA. Te dan la especificación (historia de usuario) de una función Python. "
    "Escribí una suite de tests unittest COMPLETA que verifique la spec, cubriendo casos normales Y "
    "límite (edge cases). Importá la función con 'from solution import <nombre_exacto>'. "
    "Devolvé SOLO un bloque ```python con la clase unittest (sin la implementación de la función)."
)


def fn_of(task):
    return re.search(r"from solution import (\w+)", task["test_code"]).group(1)


def count_tests(code):
    return len(re.findall(r"def test", code or ""))


def gen_tests(task):
    fn = fn_of(task)
    u = (f"Historia (especificación):\n{task['story']}\n\nLa función se llama `{fn}` "
         f"(importá: from solution import {fn}). Escribí la suite de tests unittest completa.")
    resp, t = generate(GEN_MODEL, [{"role": "system", "content": SYS_TESTGEN}, {"role": "user", "content": u}])
    return extract_code(resp), t


def run_unittest(d, mod):
    p = subprocess.run([sys.executable, "-m", "unittest", mod, "-v"],
                       cwd=d, capture_output=True, text=True, timeout=30)
    return p.returncode == 0, ((p.stdout or "") + (p.stderr or "")).strip()


def exec_loop(task, d):
    msgs = assemble(task)  # el ejecutor ve la HISTORIA (no los tests); aprende de los fallos
    iters = tokens = 0
    converged = False
    for attempt in range(1, RETRIES + 1):
        iters = attempt
        try:
            resp, t = generate(EXEC_MODEL, msgs)
        except Exception:
            continue
        tokens += t
        code = extract_code(resp)
        if check_guardrails(code):
            msgs += [{"role": "assistant", "content": resp},
                     {"role": "user", "content": "Guardrail. Reescribí sin red/exec/open. Solo ```python."}]
            continue
        open(os.path.join(d, "solution.py"), "w", encoding="utf-8").write(code or "# vacío\n")
        ok, out = run_unittest(d, "test_gen")
        if ok:
            converged = True
            break
        msgs += [{"role": "assistant", "content": resp},
                 {"role": "user", "content": f"Tu código falló estos tests:\n\n{out[-1200:]}\n\nCorregí. Solo el bloque ```python completo."}]
    return converged, iters, tokens


def main():
    print(f"== POC #3 (techo de la spec) | gen={GEN_MODEL} exec={EXEC_MODEL} | {len(TASKS)} tareas ==\n")
    res = []
    for task in TASKS:
        d = os.path.join(WORK, task["id"])
        os.makedirs(d, exist_ok=True)
        gtests, gt = gen_tests(task)
        open(os.path.join(d, "test_gen.py"), "w", encoding="utf-8").write(gtests or "# (sin tests)\n")
        n_gen, n_ref = count_tests(gtests), count_tests(task["test_code"])
        conv, iters, toks = exec_loop(task, d)
        # ground truth: correr la referencia oculta contra el código convergido
        open(os.path.join(d, "test_ref.py"), "w", encoding="utf-8").write(task["test_code"])
        passes_ref, _ = run_unittest(d, "test_ref")
        false_done = conv and not passes_ref
        res.append({"id": task["id"], "converged_gen": conv, "passes_reference": passes_ref,
                    "false_done": false_done, "n_gen_tests": n_gen, "n_ref_tests": n_ref,
                    "iters": iters, "tokens": toks + gt})
        flag = "FALSE-DONE" if false_done else ("OK" if passes_ref else ("exec-fail" if not conv else "?"))
        print(f"  {task['id']:22} conv_gen={'Y' if conv else 'N'} ref={'Y' if passes_ref else 'N'} "
              f"[{flag}]  tests gen={n_gen}/ref={n_ref}  iters={iters}")
    cg = sum(r["converged_gen"] for r in res)
    pr = sum(r["passes_reference"] for r in res)
    fd = sum(r["false_done"] for r in res)
    print(f"\n== gen={GEN_MODEL} exec={EXEC_MODEL}: convergió(gen) {cg}/{len(res)} | "
          f"correctos(referencia) {pr}/{len(res)} | FALSE-DONE {fd}/{len(res)} ==")
    print("   (false_done = el sistema creyó terminar pero el código es incorrecto -> techo de la spec)")
    safe = f"{GEN_MODEL}_{EXEC_MODEL}".replace(":", "_").replace("/", "_")
    json.dump({"gen": GEN_MODEL, "exec": EXEC_MODEL, "results": res},
              open(os.path.join(HERE, f"report3_{safe}.json"), "w"), indent=2)


if __name__ == "__main__":
    main()
