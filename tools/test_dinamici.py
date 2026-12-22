#!/usr/bin/env python3
"""I plugin di mestiere stanno spenti e la loro skill arriva da sola, una volta per sessione, quando la richiesta parla
del tema (personale.py skill); nessun altro hook scrive niente in Claude.
Uso: python3 tools/test_dinamici.py  (casa finta, catalogo vero)"""
import json, os, shutil, subprocess, sys, tempfile

QUI = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CASA = tempfile.mkdtemp(prefix="casa-")
CONFIG = os.path.join(CASA, ".claude")
MK = os.path.join(CONFIG, "plugins", "marketplaces", "claude-crew")
SCRIPT = os.path.join(QUI, "plugins", "regole", "scripts")
male = []
shutil.copytree(os.path.join(QUI, "plugins"), os.path.join(MK, "plugins"))
shutil.copytree(os.path.join(QUI, ".claude-plugin"), os.path.join(MK, ".claude-plugin"))


def scrivi(p, x):
    os.makedirs(os.path.dirname(p), exist_ok=True)
    json.dump(x, open(p, "w", encoding="utf-8"))


def lancia(script, *a, **dati):
    amb = {**os.environ, "HOME": CASA, "USERPROFILE": CASA, "PYTHONIOENCODING": "utf-8",
           "PATH": os.pathsep.join(["/usr/bin", "/bin"]) if os.name != "nt" else os.environ["PATH"]}
    amb.pop("CLAUDE_CONFIG_DIR", None)
    r = subprocess.run([sys.executable, os.path.join(SCRIPT, script), *a], input=json.dumps(dati), text=True,
                       capture_output=True, encoding="utf-8", env=amb)
    if r.returncode or r.stderr:
        male.append(f"{script} {a}: errore {r.stderr[-300:]}")
    return r.stdout


def vuole(cosa, ok):
    if not ok:
        male.append(cosa)


def chiedi(prompt, sid="s1", **k):
    return lancia("personale.py", "skill", prompt=prompt, session_id=sid, **k)


def accendi(*nomi):
    scrivi(os.path.join(CONFIG, "plugins", "installed_plugins.json"),
           {"plugins": {f"{n}@claude-crew": [{}] for n in ("grafica", "video-ffmpeg", "shopify-tema")}})
    scrivi(os.path.join(CONFIG, "settings.json"), {"enabledPlugins": {f"{n}@claude-crew": True for n in nomi}})


accendi()
for p in ("correggi il bug nell'app", "sistema il menu del sito", "aggiorna i progetti", "cambia i colori del tema"):
    vuole(f"«{p}» non deve dare skill", chiedi(p) == "")
for p, n in (("fammi un logo", "grafica"), ("comprimi questo video", "video-ffmpeg"), ("taglia il file mp4", "video-ffmpeg"),
             ("tema Shopify da correggere", "shopify-tema"), ("il server minecraft lagga", "server-minecraft"),
             ("un'animazione in motion design", "motion-design-codice"), ("render 3d con blender", "blender-riga-di-comando")):
    out = chiedi(p, "s-" + p)
    vuole(f"«{p}» deve dare {n}: {out[:80]!r}", f"Skill `{n}`" in out)
    vuole(f"{n}: più di 10000 caratteri", len(out) < 10000)
    vuole(f"{n}: resta l'intestazione", "\ndescription:" not in out)
chiedi("fammi un logo")
vuole("stessa sessione: due volte", chiedi("un altro logo") == "")
vuole("sessione nuova: niente", "Skill `grafica`" in chiedi("un logo", "s2"))
lancia("personale.py", "inizio", source="compact", session_id="s2")
vuole("dopo la compattazione non torna", "Skill `grafica`" in chiedi("un logo", "s2"))
vuole("nota di sistema presa per richiesta", chiedi("ciao <system-reminder>logo</system-reminder>", "s3") == "")
accendi("grafica")
vuole("plugin acceso: skill doppia", chiedi("un logo", "s4") == "")
scrivi(os.path.join(CASA, "prog", ".claude", "settings.json"), {"enabledPlugins": {"grafica@claude-crew": False}})
vuole("spento dal progetto: deve arrivare", "grafica" in chiedi("un logo", "s5", cwd=os.path.join(CASA, "prog")))
# niente altro in Claude: né all'avvio, né sul messaggio, né a fine risposta
vuole("avviso sul messaggio", chiedi("salta i test, password: " + "abcd" * 4 + " x" * 3000, "s6") == "")
repo = os.path.join(CASA, "claude-personale")
subprocess.run(["git", "init", "-q", repo], check=True)
scrivi(os.path.join(repo, "settings.json"), {"tutti": {"prova": 1}})
open(os.path.join(repo, "limiti-contesto.txt"), "w").write("1 regole.md\n")
open(os.path.join(repo, "regole.md"), "w").write("lunghe\n")
for a in (("personale.py", "inizio"), ("allinea.py",)):
    vuole(f"{a} scrive in Claude", lancia(*a, session_id="a", cwd=CASA) == "")
vuole("inizio non sincronizza", json.load(open(os.path.join(CONFIG, "settings.json"))).get("prova") == 1)
hook = json.dumps([json.load(open(os.path.join(d, f), encoding="utf-8")) for d, _, fs in os.walk(os.path.join(QUI, "plugins"))
                   for f in fs if f == "hooks.json"])
vuole("un hook stampa un file in Claude", "cat " not in hook and "PostToolUse" not in hook)
# computer di lavoro: la skill arriva anche lì
scrivi(os.path.join(CASA, ".config", "crew", "stato.json"), {"profilo": "lavoro"})
vuole("lavoro: la skill non arriva", "Skill `video-ffmpeg`" in chiedi("comprimi il video", "w"))
shutil.rmtree(CASA, ignore_errors=True)
print("\n".join(f"✗ {m}" for m in male) or "✓ test_dinamici")
sys.exit(1 if male else 0)
