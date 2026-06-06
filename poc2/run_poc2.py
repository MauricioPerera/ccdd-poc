"""POC #2 — localización + edición sin regresión sobre un codebase existente.
Flujo por issue: retrieval (top-K archivos) -> el modelo elige y reescribe el archivo correcto ->
se corre [reproductor + suite existente]. Converge si AMBOS pasan.
Mide: retrieval recall@K, convergencia, REGRESIONES (rompió la suite), iteraciones, tokens.
"""
import os, re, sys, json, subprocess, shutil

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from ollama_client import generate  # noqa: E402
from issues import ISSUES          # noqa: E402
from retrieval import retrieve     # noqa: E402

MODEL = os.environ.get("POC_MODEL", "gemma4:latest")
RETRIES = int(os.environ.get("POC_RETRIES", "4"))
HERE = os.path.dirname(os.path.abspath(__file__))
SRC = os.path.join(HERE, "minilib")
WORK = os.path.join(HERE, "work2")
K = 2

SYSTEM = (
    "Sos un dev que arregla bugs en un codebase Python. Te doy uno o más ARCHIVOS CANDIDATOS y un "
    "issue con un test que falla. Identificá CUÁL archivo modificar y devolvé su contenido COMPLETO ya "
    "corregido, SIN romper las demás funciones del archivo.\n"
    "FORMATO EXACTO: primero una línea 'FILE: minilib/<archivo>' (uno de los candidatos), luego un "
    "bloque ```python con el archivo ENTERO corregido. Sin explicaciones fuera del bloque. "
    "PROHIBIDO red/subprocess/exec/open."
)
_FORBID = re.compile(r"\b(import\s+(socket|subprocess|os)\b|os\.system|subprocess|eval\(|exec\(|open\()")


def parse(resp):
    fm = re.search(r"FILE:\s*([^\n`]+)", resp)
    cm = re.search(r"```(?:python|py)?\s*\n(.*?)```", resp, re.S)
    return (fm.group(1).strip() if fm else None), (cm.group(1).strip() if cm else None)


def runtests(workdir, mod):
    p = subprocess.run([sys.executable, "-m", "unittest", mod, "-v"],
                       cwd=workdir, capture_output=True, text=True, timeout=30)
    return p.returncode == 0, ((p.stdout or "") + (p.stderr or "")).strip()


def solve(issue):
    top, _ = retrieve(issue["story"], SRC, K)
    recall = issue["target"] in top
    d = os.path.join(WORK, issue["id"])
    if os.path.exists(d):
        shutil.rmtree(d)
    shutil.copytree(SRC, os.path.join(d, "minilib"))
    shutil.copy(os.path.join(HERE, "tests_existing.py"), d)
    open(os.path.join(d, "reproducer.py"), "w", encoding="utf-8").write(issue["reproducer"])

    cand = "\n\n".join(
        f"### CANDIDATO: minilib/{fn}\n```python\n{open(os.path.join(SRC, fn), encoding='utf-8').read()}```"
        for fn in top)
    user = (f"{cand}\n\n### ISSUE\n{issue['story']}\n\n### TEST QUE DEBE PASAR\n"
            f"```python\n{issue['reproducer']}```\n\nDevolvé 'FILE: minilib/<x>.py' + el archivo completo corregido.")
    msgs = [{"role": "system", "content": SYSTEM}, {"role": "user", "content": user}]

    iters = tokens = bad = 0
    converged = regression = False
    for attempt in range(1, RETRIES + 1):
        iters = attempt
        try:
            resp, t = generate(MODEL, msgs)
        except Exception as e:
            print(f"      (intento {attempt}: error {type(e).__name__})")
            continue
        tokens += t
        path, code = parse(resp)
        base = os.path.basename(path) if path else None
        if not code or base not in top or "test" in (path or "").lower() or _FORBID.search(code):
            bad += 1
            msgs += [{"role": "assistant", "content": resp},
                     {"role": "user", "content": "Formato/guardrail inválido. 'FILE: minilib/<candidato>' + bloque ```python con el archivo COMPLETO. Sin red/exec/open."}]
            continue
        open(os.path.join(d, "minilib", base), "w", encoding="utf-8").write(code)
        ok_r, out_r = runtests(d, "reproducer")
        ok_e, out_e = runtests(d, "tests_existing")
        if ok_r and ok_e:
            converged = True
            break
        regression = ok_r and not ok_e
        fb = ""
        if not ok_r:
            fb += f"El reproductor sigue fallando:\n{out_r[-700:]}\n"
        if not ok_e:
            fb += f"ROMPISTE tests existentes (regresión):\n{out_e[-700:]}\n"
        msgs += [{"role": "assistant", "content": resp},
                 {"role": "user", "content": fb + "Corregí. FILE: minilib/<x>.py + archivo completo."}]
    return {"id": issue["id"], "recall": recall, "converged": converged,
            "regression_seen": regression, "iters": iters, "tokens": tokens,
            "bad_format": bad, "top": top}


def main():
    print(f"== POC #2 (localización) | modelo={MODEL} | {len(ISSUES)} issues | retrieval top-{K} ==\n")
    res = []
    for issue in ISSUES:
        r = solve(issue)
        res.append(r)
        print(f"  [{'OK ' if r['converged'] else 'FAIL'}] {r['id']:18} "
              f"recall={'Y' if r['recall'] else 'N'} iters={r['iters']} toks={r['tokens']} "
              f"regr={'Y' if r['regression_seen'] else '-'} badfmt={r['bad_format']} top={r['top']}")
    conv = sum(x["converged"] for x in res)
    rec = sum(x["recall"] for x in res)
    print(f"\n== {MODEL}: convergencia {conv}/{len(res)} ({100*conv//len(res)}%) | "
          f"retrieval recall@{K} {rec}/{len(res)} | tokens {sum(x['tokens'] for x in res)} ==")
    safe = MODEL.replace(":", "_").replace("/", "_")
    json.dump({"model": MODEL, "results": res}, open(os.path.join(HERE, f"report2_{safe}.json"), "w"), indent=2)


if __name__ == "__main__":
    main()
