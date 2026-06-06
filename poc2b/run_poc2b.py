"""POC #2b — límite de localización: codebase más grande + historias solo-síntoma.
Demuestra que retrieval recall@K TECHA la convergencia (no se arregla lo que el retrieval no surface).
Uso: POC_K=1 POC_MODEL=gemma4:latest python run_poc2b.py
"""
import os, re, sys, json, subprocess, shutil

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
sys.path.insert(0, os.path.join(ROOT, "poc2"))
from ollama_client import generate     # noqa: E402
from retrieval import retrieve         # noqa: E402
from issues_symptom import ISSUES      # noqa: E402

MODEL = os.environ.get("POC_MODEL", "gemma4:latest")
RETRIES = int(os.environ.get("POC_RETRIES", "4"))
K = int(os.environ.get("POC_K", "1"))
HERE = os.path.dirname(os.path.abspath(__file__))
SRC = os.path.join(HERE, "minilib")
WORK = os.path.join(HERE, "work2b")

SYSTEM = (
    "Sos un dev que arregla bugs en un codebase Python. Te doy uno o más ARCHIVOS CANDIDATOS y un "
    "issue con un test que falla. Identificá CUÁL archivo modificar y devolvé su contenido COMPLETO "
    "corregido, SIN romper las demás funciones.\n"
    "FORMATO EXACTO: 'FILE: minilib/<archivo>' (uno de los candidatos) + bloque ```python con el "
    "archivo entero. Sin red/subprocess/exec/open."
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
    cand = "\n\n".join(f"### CANDIDATO: minilib/{fn}\n```python\n{open(os.path.join(SRC, fn), encoding='utf-8').read()}```" for fn in top)
    user = (f"{cand}\n\n### ISSUE\n{issue['story']}\n\n### TEST QUE DEBE PASAR\n```python\n{issue['reproducer']}```")
    msgs = [{"role": "system", "content": SYSTEM}, {"role": "user", "content": user}]
    iters = tokens = 0
    converged = False
    for attempt in range(1, RETRIES + 1):
        iters = attempt
        try:
            resp, t = generate(MODEL, msgs)
        except Exception:
            continue
        tokens += t
        path, code = parse(resp)
        base = os.path.basename(path) if path else None
        if not code or base not in top or "test" in (path or "").lower() or _FORBID.search(code):
            msgs += [{"role": "assistant", "content": resp},
                     {"role": "user", "content": "Formato/guardrail inválido. FILE: minilib/<candidato> + archivo completo."}]
            continue
        open(os.path.join(d, "minilib", base), "w", encoding="utf-8").write(code)
        ok_r, out_r = runtests(d, "reproducer")
        ok_e, out_e = runtests(d, "tests_existing")
        if ok_r and ok_e:
            converged = True
            break
        msgs += [{"role": "assistant", "content": resp},
                 {"role": "user", "content": (("Reproductor falla:\n"+out_r[-500:]+"\n") if not ok_r else "") +
                  (("Regresión:\n"+out_e[-500:]+"\n") if not ok_e else "") + "Corregí. FILE: + archivo completo."}]
    return {"id": issue["id"], "recall": recall, "converged": converged, "iters": iters, "tokens": tokens, "top": top}


def main():
    print(f"== POC #2b | modelo={MODEL} | K={K} | {len(ISSUES)} issues (solo-síntoma, 9 módulos) ==\n")
    res = []
    for issue in ISSUES:
        r = solve(issue)
        res.append(r)
        print(f"  [{'OK ' if r['converged'] else 'FAIL'}] {r['id']:18} recall@{K}={'Y' if r['recall'] else 'N'} "
              f"iters={r['iters']} toks={r['tokens']} top={r['top']}")
    conv = sum(x["converged"] for x in res)
    rec = sum(x["recall"] for x in res)
    print(f"\n== {MODEL} K={K}: convergencia {conv}/{len(res)} | recall@{K} {rec}/{len(res)} "
          f"-> recall TECHA convergencia ==")


if __name__ == "__main__":
    main()
