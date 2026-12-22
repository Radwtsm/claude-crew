#!/usr/bin/env python3
"""stato.json non si perde (17/11: un giro in parallelo lo ha riscritto da zero e un computer ha dimenticato progetti e
profilo): scritture insieme da più processi, e un file illeggibile messo da parte. Uso: python3 tools/test_stato.py"""
import json, os, subprocess, sys, tempfile

CASA = tempfile.mkdtemp(prefix="casa-")
QUI = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
os.environ["HOME"] = os.environ["USERPROFILE"] = CASA
sys.path.insert(0, QUI)
import crew  # noqa: E402

male = []
crew.salva_stato(progetti=["a/b"], profilo="casa")
cod = "import sys; sys.path.insert(0, sys.argv[1]); import crew\nfor i in range(40): crew.salva_stato(**{f'k{sys.argv[2]}_{i}': i})"
for x in [subprocess.Popen([sys.executable, "-c", cod, QUI, str(n)]) for n in range(6)]:
    x.wait()
s = crew.stato()
if s.get("progetti") != ["a/b"] or sum(k.startswith("k") for k in s) != 240:
    male.append(f"scritture insieme: {len(s)} chiavi su 242, progetti {s.get('progetti')}")
with open(crew.STATO, "w", encoding="utf-8") as f:
    f.write('{"progetti": ["a/b"')
crew.salva_stato(x=1)
if '"a/b"' not in open(crew.STATO + ".illeggibile", encoding="utf-8").read() or crew.stato() != {"x": 1}:
    male.append("file illeggibile non messo da parte")
resti = [f for f in os.listdir(os.path.dirname(crew.STATO)) if f.endswith((".tmp", ".blocco"))]
if resti:
    male.append(f"file lasciati in giro: {resti}")
print("\n".join(f"✗ {m}" for m in male) or "✓ test_stato")
sys.exit(1 if male else 0)
