"""Cliente mínimo de Ollama (sin dependencias). Devuelve (texto, tokens)."""
import json, urllib.request, os

URL = os.environ.get("OLLAMA_URL", "http://localhost:11434/api/chat")

def generate(model, messages, timeout=300):
    body = json.dumps({"model": model, "messages": messages, "stream": False,
                       "options": {"temperature": 0.2}}).encode()
    req = urllib.request.Request(URL, body, {"Content-Type": "application/json"})
    data = json.loads(urllib.request.urlopen(req, timeout=timeout).read().decode())
    text = data.get("message", {}).get("content", "")
    toks = int(data.get("prompt_eval_count", 0)) + int(data.get("eval_count", 0))
    return text, toks
