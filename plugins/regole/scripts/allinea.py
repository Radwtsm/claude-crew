#!/usr/bin/env python3
"""Hook SessionStart, muto: lancia `pleyades-cli auto` staccato (comando, marketplace e plugin all'ultima versione).

Senza pleyades-cli, o sul computer di lavoro (profilo «lavoro»), non fa niente. Com'è andata: `pleyades-cli diagnosi`.
Mac, Linux e Windows (python o python3); solo libreria standard.
"""
import json, os, shutil, subprocess, sys

CASA = os.path.expanduser("~")
STATO = os.path.join(CASA, ".config", "crew", "stato.json")
LOG = os.path.join(CASA, ".crew", "auto.log")


def main():
    if "--se-manca-python3" in sys.argv and shutil.which("python3") and \
            subprocess.run(["python3", "-c", "pass"], capture_output=True, timeout=10).returncode == 0:
        return  # seconda voce degli hook, per Windows dove c'è solo `python`
    cli = shutil.which("pleyades-cli") or shutil.which("pleyades-cli", path=os.path.join(CASA, ".local", "bin"))
    if not cli:
        return
    try:
        with open(STATO, encoding="utf-8") as f:
            profilo = json.load(f).get("profilo")
    except (OSError, ValueError):
        profilo = None
    if profilo == "lavoro":  # i plugin li aggiorna Claude, il resto `pleyades-cli aggiorna`
        return
    os.makedirs(os.path.dirname(LOG), exist_ok=True)
    # Windows: CREATE_NO_WINDOW | CREATE_NEW_PROCESS_GROUP; DETACHED_PROCESS no: senza console ogni figlio
    # .cmd/git/claude ne apriva una visibile (#53)
    extra: dict = {"creationflags": 0x08000000 | 0x00000200} if os.name == "nt" else {"start_new_session": True}
    with open(LOG, "w", encoding="utf-8") as log:
        subprocess.Popen([cli, "auto"], stdin=subprocess.DEVNULL, stdout=log, stderr=subprocess.STDOUT,
                         cwd=CASA, env={**os.environ, "NO_COLOR": "1"}, **extra)


if __name__ == "__main__":
    try:
        main()
    except Exception:  # un hook d'avvio non deve mai fermare Claude
        pass
