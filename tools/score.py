#!/usr/bin/env python3
"""Calcula el stakes_score y el modo sugerido desde un intake.json.

Uso:
    python3 tools/score.py decisions/<id>/intake.json
    python3 tools/score.py decision-intake.json   # plantilla (saldrá incompleto)

Implementa la rúbrica de docs/depth-modes.md. Es la fuente de verdad ejecutable
del cálculo de profundidad; el arch_lead la corre y copia el resultado al intake.
"""
import json
import sys

PESOS = {
    "reversibilidad": 3,
    "coste_de_error": 3,
    "escala": 2,
    "horizonte_vida": 2,
    "acoplamiento": 1,
    "incertidumbre": 1,
}

REVERSIBILIDAD = {"reversible": 0, "costosa": 3, "irreversible": 5}
COSTE_ERROR = {"bajo": 0, "medio": 2, "alto": 4, "critico": 5}
ESCALA = {"plano": 0, "lineal": 2, "fuerte": 4, "10x+": 5}
HORIZONTE = {"descartable": 0, "corto_1_2": 3, "largo_3+": 5}
INCERTIDUMBRE = {"baja": 0, "media": 3, "alta": 5}
ALCANCE = {"un_equipo": 0, "pocos_2_3": 3, "muchos_4+": 5}


def calcular(intake):
    riesgo = intake.get("riesgo", {})

    valores = {
        "reversibilidad": REVERSIBILIDAD.get(riesgo.get("reversibilidad", "")),
        "coste_de_error": COSTE_ERROR.get(riesgo.get("coste_de_error", "")),
        "escala": ESCALA.get(intake.get("escala_esperada", "")),
        "horizonte_vida": HORIZONTE.get(riesgo.get("horizonte_vida", "")),
        "acoplamiento": ALCANCE.get(intake.get("alcance_organizacional", "")),
        "incertidumbre": INCERTIDUMBRE.get(riesgo.get("incertidumbre", "")),
    }

    faltantes = [k for k, v in valores.items() if v is None]
    presentes = {k: v for k, v in valores.items() if v is not None}

    num = sum(v * PESOS[k] for k, v in presentes.items())
    den = sum(PESOS[k] * 5 for k in presentes)
    score = round(num / den * 100, 1) if den else None

    return score, valores, faltantes


def modo_por_score(score):
    if score is None:
        return None
    if score <= 34:
        return "express"
    if score <= 64:
        return "standard"
    return "scale"


def main():
    if len(sys.argv) != 2:
        print(__doc__)
        sys.exit(1)
    with open(sys.argv[1], encoding="utf-8") as f:
        intake = json.load(f)

    score, valores, faltantes = calcular(intake)
    modo = modo_por_score(score)

    print(f"== {sys.argv[1]} ==")
    print("Desglose (valor 0-5 x peso):")
    for k, v in valores.items():
        marca = "  ?" if v is None else f"  {v}"
        print(f"  {k:16s} peso {PESOS[k]} ->{marca}")
    if faltantes:
        print(f"\n[!] Dimensiones sin dato: {', '.join(faltantes)} "
              f"(score parcial, completá el intake)")
    print(f"\nstakes_score: {score}")
    print(f"modo sugerido: {modo}")

    # Recordatorio del tie-breaker de urgencia (no afecta el score, sí el plan).
    urgencia = intake.get("urgencia", "")
    if urgencia in ("ajustado", "para_ayer") and modo == "scale":
        print(f"\n[tie-breaker] urgencia='{urgencia}' + modo scale: "
              f"NO degradar a express. Proponer scale time-boxed y registrar "
              f"deuda de decisión (ver depth-modes.md §3).")


if __name__ == "__main__":
    main()
