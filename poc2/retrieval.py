"""Localización determinista: ranking de archivos por solapamiento de keywords con el issue.
Es el paso que descarga la localización del modelo chico (su punto débil)."""
import os
import re


def retrieve(story, src_dir, k=2):
    words = set(re.findall(r'[a-zA-Z_]{4,}', story.lower()))
    scored = []
    for fn in sorted(os.listdir(src_dir)):
        if not fn.endswith(".py") or fn == "__init__.py":
            continue
        content = open(os.path.join(src_dir, fn), encoding="utf-8").read().lower()
        score = sum(1 for w in words if w in content)
        scored.append((score, fn))
    scored.sort(reverse=True)
    return [fn for _, fn in scored[:k]], scored
