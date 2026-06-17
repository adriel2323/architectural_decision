#!/usr/bin/env python3
"""Valida que los servicios propios de un intake existan como ficha en catalog/.

Uso:
    python3 tools/check_catalog.py <intake.json>

Exit 0 si todos los slugs de servicios_propios.{obligatorios,en_flujo} tienen su
archivo catalog/<slug>.md. Exit 1 (y lista los faltantes) si alguno no existe.
"""
import json
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def main():
    if len(sys.argv) != 2:
        print(__doc__)
        sys.exit(2)
    with open(sys.argv[1], encoding="utf-8") as f:
        intake = json.load(f)

    sp = intake.get("servicios_propios", {}) or {}
    slugs = list(sp.get("obligatorios", []) or []) + list(sp.get("en_flujo", []) or [])

    faltantes = [s for s in slugs if not os.path.isfile(os.path.join(ROOT, "catalog", f"{s}.md"))]
    if faltantes:
        print(f"  slugs sin ficha en catalog/: {', '.join(faltantes)}")
        sys.exit(1)
    sys.exit(0)


if __name__ == "__main__":
    main()
