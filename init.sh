#!/usr/bin/env bash
# Verifica que el arnés esté sano antes de arrancar una decisión.
set -euo pipefail
cd "$(dirname "$0")"

ok=0; fail=0
check() { if eval "$2" >/dev/null 2>&1; then echo "  ✓ $1"; ok=$((ok+1)); else echo "  ✗ $1"; fail=$((fail+1)); fi; }

echo "== Estructura =="
for d in docs progress decisions catalog .claude/agents .claude/skills tools; do
  check "dir $d" "[ -d '$d' ]"
done
for f in decision-intake.json docs/depth-modes.md docs/workflow.md docs/intake.schema.md \
         docs/adr-template.md docs/rfc-template.md docs/tradeoff-matrix.md docs/service-template.md \
         catalog/README.md CLAUDE.md AGENTS.md progress/current.md progress/history.md tools/score.py \
         .claude/skills/arch-decision/SKILL.md; do
  check "file $f" "[ -f '$f' ]"
done
for a in arch_lead analyst architect critic secretary; do
  check "agente $a" "[ -f '.claude/agents/$a.md' ]"
done

echo "== Herramientas =="
check "python3 disponible" "command -v python3"

echo "== JSON parsea =="
for j in decision-intake.json decisions/*/intake.json examples/*.json; do
  [ -e "$j" ] || continue
  check "json $j" "python3 -c 'import json,sys; json.load(open(sys.argv[1]))' '$j'"
done

echo "== Servicios propios referenciados existen en catalog/ =="
for j in decisions/*/intake.json examples/*.json; do
  [ -e "$j" ] || continue
  check "slugs de $j" "python3 tools/check_catalog.py '$j'"
done

echo
echo "Resultado: $ok ok, $fail fallos."
if [ "$fail" -gt 0 ]; then echo "Arnés NO listo."; exit 1; fi
echo "Arnés listo. Para puntuar un intake:  python3 tools/score.py <intake.json>"
