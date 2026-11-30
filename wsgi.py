# -*- coding: utf-8 -*-
"""Punto de entrada para gunicorn (Render)."""
import os
import sys

# dbadapter.py vive en la raiz del repo (compartido con IKIGAI);
# en el repo dedicado de espacio-bambu esta en la misma carpeta.
BASE = os.path.dirname(os.path.abspath(__file__))
RAIZ = os.path.dirname(BASE)
for p in (BASE, RAIZ):
    if p not in sys.path:
        sys.path.append(p)

from app import app, init_db  # noqa: E402

# crea las tablas si no existen (idempotente)
try:
    init_db()
except Exception as e:  # noqa: BLE001
    print("INIT_DB:", e)

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=int(os.environ.get("PORT", 5001)))
