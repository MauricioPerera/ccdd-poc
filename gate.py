"""Gate 'testear los tests' — el safeguard que el POC #3 pidió. Es un contrato HÍBRIDO (estilo CCDD):
una capa DETERMINISTA (barata, mecánica) + una capa JUZGADA (un modelo o un humano).

Capa determinista:
  1. compila (ast.parse)            -> caza tests rotos (p. ej. el SyntaxError de flatten).
  2. mínimo de aserciones.
  3. stub-reject: los tests deben FALLAR contra una implementación trivial (return None) -> si pasan,
     no discriminan (tests vacíos/débiles).

Capa juzgada (opcional): un modelo evalúa si EXISTE una única función coherente que satisfaga todos
los tests -> caza contradicciones semánticas (p. ej. café->'caf' vs café->'cafe' en slugify), que la
capa determinista no puede ver. En tu arquitectura, esta capa es el modelo grande o el humano.
"""
import ast, os, re, sys, subprocess, tempfile, shutil


def gate_deterministic(test_code, fn_name):
    try:
        ast.parse(test_code)
    except SyntaxError as e:
        return False, [f"no compila ({e.msg})"]
    reasons = []
    n = len(re.findall(r"\bself\.assert", test_code))
    if n < 3:
        reasons.append(f"pocas aserciones ({n})")
    # stub-reject
    d = tempfile.mkdtemp()
    try:
        open(os.path.join(d, "solution.py"), "w", encoding="utf-8").write(
            f"def {fn_name}(*a, **k):\n    return None\n")
        open(os.path.join(d, "test_gen.py"), "w", encoding="utf-8").write(test_code)
        p = subprocess.run([sys.executable, "-m", "unittest", "test_gen"],
                           cwd=d, capture_output=True, text=True, timeout=20)
        if p.returncode == 0:
            reasons.append("los tests PASAN contra un stub trivial (no discriminan)")
    finally:
        shutil.rmtree(d, ignore_errors=True)
    return len(reasons) == 0, reasons


JUDGE_SYS = (
    "Sos un revisor de tests. Te doy una suite de tests unittest para UNA función. Tu trabajo: decidir "
    "si EXISTE una única función coherente que pueda pasar TODOS los tests a la vez. Buscá "
    "contradicciones: el mismo tipo de entrada con resultados incompatibles (p. ej. un acento que en un "
    "test se elimina y en otro se transcribe). Respondé en la PRIMERA línea exactamente 'CONSISTENTE' o "
    "'CONTRADICTORIO', y si es contradictorio, listá los pares de tests que chocan."
)


def gate_judge(test_code, generate_fn, model):
    resp, _ = generate_fn(model, [{"role": "system", "content": JUDGE_SYS},
                                  {"role": "user", "content": f"```python\n{test_code}\n```"}])
    first = resp.strip().splitlines()[0].upper() if resp.strip() else ""
    ok = "CONTRADICTORIO" not in first and "CONSISTENTE" in first
    return ok, resp.strip()[:300]
