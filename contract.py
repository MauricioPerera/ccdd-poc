"""El 'contrato' del POC: ensamblado estructurado del prompt (sistema + convenciones + historia)
y los guardrails deterministas (fail-closed). Es la versión mínima del contrato CCDD para este loop:
el modelo recibe la historia, NO los tests; aprende de la salida de fallos en el retry."""
import re

SYSTEM = (
    "Sos un implementador de Python 3. Te dan una historia de usuario con la firma de una función y "
    "sus reglas. Implementá SOLO esa función.\n"
    "REGLAS DE SALIDA:\n"
    "- Devolvé ÚNICAMENTE un bloque ```python con la implementación completa (imports de stdlib si "
    "hacen falta, y la función con su nombre EXACTO). Sin explicaciones fuera del bloque.\n"
    "- Funciones puras. PROHIBIDO: red (socket/urllib/requests/http), os.system/subprocess/eval/exec, "
    "leer o escribir archivos. No definas tests.\n"
)

# Guardrails fail-closed: patrones prohibidos en el código generado.
_FORBIDDEN = [
    (r"\bimport\s+(socket|requests|urllib|http|subprocess|shutil)\b", "import de red/proceso"),
    (r"\bfrom\s+(socket|requests|urllib|http|subprocess|os|shutil)\s+import", "import de red/proceso/os"),
    (r"\b(os\.system|subprocess\.|eval\(|exec\(|__import__\()", "llamada peligrosa"),
    (r"\bopen\s*\(", "acceso a archivos"),
]

def assemble(task):
    user = ("# Historia de usuario\n" + task["story"] +
            "\n\nImplementá la función. Devolvé solo el bloque ```python.")
    return [{"role": "system", "content": SYSTEM}, {"role": "user", "content": user}]

def extract_code(text):
    m = re.search(r"```(?:python|py)?\s*\n(.*?)```", text, re.S)
    if m:
        return m.group(1).strip()
    # fallback: si no hay fence, devolver el texto tal cual (probablemente fallará -> es honesto)
    return text.strip()

def check_guardrails(code):
    for pat, label in _FORBIDDEN:
        if re.search(pat, code):
            return label
    return None
