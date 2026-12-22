#!/usr/bin/env python3
"""Il Claude di ognuno su ogni suo computer (skill configura-claude): regole personali in un repo privato, una sola
memoria per tutti i progetti, sincronizzazione muta. E la skill di un plugin spento, quando la richiesta ne parla.

  personale.py setup        crea o clona ~/claude-personale (GitHub privato, con gh), collega regole e memoria,
                            accende l'aggiornamento automatico dei marketplace
  personale.py controlla    stampa cosa manca (exit 1 se qualcosa non è a posto), con i byte fissi
  personale.py misura       byte che Claude carica a ogni sessione (regole, memoria, descrizioni delle skill)
  personale.py inizio       hook SessionStart, muto: pull, memoria collegata, skill e impostazioni dal repo (sotto)
  personale.py fine         hook Stop, muto: commit + push di regole e memoria cambiate; si ferma se c'è un segreto
  personale.py skill        hook UserPromptSubmit: la skill di un plugin spento quando la richiesta parla del suo
                            tema (`keywords`), una volta per sessione; se no niente

Dal repo a ogni computer, se ci sono: `skills/<nome>/` → ~/.claude/skills (le tue skill su tutti i tuoi computer) e
`settings.json` = {"tutti": {chiavi}, "<nome dato da controlla>": {chiavi}} → quelle chiavi di ~/.claude/settings.json
(il resto non si tocca). Il file sostituito resta come *.prima-di-sync; `controlla` dice cosa è diverso.
Senza ~/claude-personale la sincronizzazione non fa niente. Mac, Linux e Windows; solo libreria standard.
"""
import glob, hashlib, json, os, platform, re, shutil, socket, subprocess, sys, time

HOME = os.path.expanduser("~")
REPO = os.path.join(HOME, "claude-personale")
MEMORIA = os.path.join(REPO, "memoria")
CONFIG = os.path.expanduser(os.environ.get("CLAUDE_CONFIG_DIR") or os.path.join(HOME, ".claude"))
IMPORT = "@~/claude-personale/regole.md"
SUGGERITI = os.path.join(CONFIG, "plugin-suggeriti.json")  # le skill al volo già date, per sessione
CATEGORIE = ("video", "grafica", "web", "progetti", "regole")  # troppo larghe: da sole non scelgono un plugin
MAI_AL_VOLO = ("regole", "codice", "tema-studio")  # accesi per chi li usa, o solo estetica
MAX_AL_VOLO = 8000  # caratteri: oltre ~10.000 Claude Code taglia l'output di un hook
RE_SEGRETO = re.compile(r"\b(sk-(ant-)?[A-Za-z0-9_-]{20,}|gh[pousr]_[A-Za-z0-9]{30,}|github_pat_[A-Za-z0-9_]{30,}|"
                        r"AKIA[0-9A-Z]{16}|xox[abp]-[A-Za-z0-9-]{20,}|AIza[0-9A-Za-z_-]{30,})|-{5}BEGIN [A-Z ]*PRIVATE KEY|"
                        r"(?<![\w-])(password|passwd|token|api[_-]?key|secret)\s*[:=]\s*\S{8,}", re.I)
RE_NOTE = re.compile(r"<system-reminder>.*?</system-reminder>", re.S)
WIN = os.name == "nt"

REGOLE = """# Regole personali

Le mie regole per Claude, uguali su ogni computer (repo privato `claude-personale`). Vincono su quelle della crew.
Struttura e dove va una cosa nuova: skill `organizza-claude`.

## Chi sono e cosa faccio

## Come rispondermi

## Come lavoriamo

## I miei strumenti

## Da non fare mai
"""
LIMITI = """# Byte massimi dei file letti a ogni sessione (li controlla `personale.py controlla`). Sforato: i dettagli in un
# file per tema, letto quando serve (organizza-claude).
6000   regole.md
6000   memoria/MEMORY.md
"""


def run(cmd, cwd=None, timeout=60):
    try:
        return subprocess.run(cmd, cwd=cwd, capture_output=True, text=True, timeout=timeout)
    except (OSError, subprocess.SubprocessError) as e:
        return subprocess.CompletedProcess(cmd, 1, "", str(e))


def git(*args, timeout=60):
    return run(["git", "-C", REPO, *args], timeout=timeout)


def segreti_in_coda():
    """File con un segreto nelle righe aggiunte in coda al commit (A124): il push automatico non li porta su GitHub."""
    file, trovati = "", set()
    for r in git("diff", "--cached", "-U0", "--no-color", "--no-ext-diff").stdout.splitlines():
        if r.startswith("+++ "):
            file = r[6:] if r.startswith("+++ b/") else r[4:]
        elif r.startswith("+") and RE_SEGRETO.search(r):
            trovati.add(file)
    return sorted(trovati)


def ferma_per_segreti():
    """Segreto in coda → niente commit, toglie dalla coda e lo dice all'utente (systemMessage dell'hook)."""
    trovati = segreti_in_coda()
    if trovati:
        git("reset", "-q")
        print(json.dumps({"systemMessage": "⚠️ claude-personale: niente commit né push, sembra esserci un segreto in "
                          + ", ".join(trovati) + ". Toglilo dal file (e cambialo se è vero), poi il prossimo giro pubblica."}))
    return bool(trovati)


def leggi_json(p):
    try:
        with open(p, encoding="utf-8") as f:
            return json.load(f)
    except (OSError, ValueError):
        return {}


def scrivi_json(p, dati):
    tmp = p + ".tmp"
    with open(tmp, "w", encoding="utf-8") as f:
        json.dump(dati, f, indent=2, ensure_ascii=False)
        f.write("\n")
    os.replace(tmp, p)


def scrivi_se_manca(nome, testo):
    p = os.path.join(REPO, nome)
    if not os.path.exists(p):
        os.makedirs(os.path.dirname(p), exist_ok=True)
        with open(p, "w", encoding="utf-8", newline="\n") as f:
            f.write(testo)


# ---- memoria unica

def cartella_progetto(cwd):
    """Come Claude Code chiama la cartella di un progetto in ~/.claude/projects (ogni carattere non alfanumerico → -)."""
    return os.path.join(CONFIG, "projects", re.sub(r"[^A-Za-z0-9]", "-", cwd))


def collegata(d):
    return os.path.exists(d) and os.path.realpath(d) == os.path.realpath(MEMORIA)


def collega(d):
    """Unisce una memoria locale a quella unica (copia, niente sovrascritto) e la sostituisce con un collegamento."""
    if collegata(d):
        return None
    os.makedirs(os.path.dirname(d), exist_ok=True)
    if os.path.islink(d):
        os.unlink(d)
    elif os.path.isdir(d):
        for f in sorted(os.listdir(d)):
            src, dst = os.path.join(d, f), os.path.join(MEMORIA, f)
            if not os.path.isfile(src):
                continue
            if f == "MEMORY.md":
                vecchie = open(dst, encoding="utf-8").read().splitlines() if os.path.exists(dst) else []
                nuove = [r for r in open(src, encoding="utf-8").read().splitlines() if r.strip() and r not in vecchie]
                with open(dst, "a", encoding="utf-8", newline="\n") as out:
                    out.writelines(r + "\n" for r in nuove)
            elif not os.path.exists(dst):
                shutil.copy2(src, dst)
            elif open(src, "rb").read() != open(dst, "rb").read():
                shutil.copy2(src, os.path.join(MEMORIA, f[:-3] + "-" + os.path.basename(os.path.dirname(d)).strip("-")[-20:] + ".md"))
        os.rename(d, d + ".prima-di-unire-" + time.strftime("%Y%m%d%H%M%S"))  # copia di sicurezza, niente perso
    if WIN:  # giunzione: non chiede i permessi da amministratore come un collegamento simbolico
        r = run(["cmd", "/c", "mklink", "/J", d, MEMORIA])
        if r.returncode:
            return f"memoria: collegamento non creato per {d}: {(r.stderr or r.stdout).strip()}"
    else:
        os.symlink(MEMORIA, d)
    return f"memoria: {d} ora è la memoria unica"


def collega_tutte(cwd=None):
    if not os.path.isdir(MEMORIA):
        return []
    dirs = {os.path.join(p, "memory") for p in glob.glob(os.path.join(CONFIG, "projects", "*")) if os.path.isdir(p)}
    if cwd:
        dirs.add(os.path.join(cartella_progetto(cwd), "memory"))
    return [m for m in (collega(d) for d in sorted(dirs)) if m]


# ---- skill e impostazioni dal repo a ogni computer

def scrivi_se_diverso(dst, dati, prova):
    """True se dst era diverso; senza prova lo sostituisce (copia del vecchio in *.prima-di-sync)."""
    try:
        with open(dst, "rb") as f:
            if f.read() == dati:
                return False
    except OSError:
        pass
    if not prova:
        os.makedirs(os.path.dirname(dst), exist_ok=True)
        if os.path.exists(dst):
            shutil.copy2(dst, dst + ".prima-di-sync")
        with open(dst + ".tmp", "wb") as f:
            f.write(dati)
        os.replace(dst + ".tmp", dst)
    return True


def allinea_config(prova=False):
    """Le skill e le chiavi di settings.json del repo personale su questo computer; le righe di ciò che è (o era)
    diverso."""
    out = []
    radice = os.path.join(REPO, "skills")
    for d, _, files in os.walk(radice):
        for nome in files:
            if nome.startswith(".") or nome.endswith(".tmp"):
                continue
            rel = os.path.relpath(os.path.join(d, nome), radice)
            if scrivi_se_diverso(os.path.join(CONFIG, "skills", rel), open(os.path.join(d, nome), "rb").read(), prova):
                out.append(f"skill {rel}")
    voluto = leggi_json(os.path.join(REPO, "settings.json"))
    chiavi = {**(voluto.get("tutti") or {}), **(voluto.get(computer()) or {})}
    if chiavi:
        sp = os.path.join(CONFIG, "settings.json")
        s = leggi_json(sp)
        if os.path.exists(sp) and not s:
            return out + [f"{sp} illeggibile: impostazioni personali non applicate"]  # mai sovrascritto alla cieca
        diverse = sorted(k for k, v in chiavi.items() if s.get(k) != v)
        if diverse:
            out.append("settings.json: " + ", ".join(diverse))
            if not prova:
                scrivi_se_diverso(sp, (json.dumps({**s, **chiavi}, indent=2, ensure_ascii=False) + "\n").encode("utf-8"), False)
    return out


# ---- limiti e formato

def fuori_limite():
    out = []
    try:
        righe = open(os.path.join(REPO, "limiti-contesto.txt"), encoding="utf-8").read().splitlines()
    except OSError:
        return out
    for r in righe:
        if not r.strip() or r.startswith("#"):
            continue
        massimo, schema = r.split(None, 1)
        for p in glob.glob(os.path.join(REPO, schema.strip())):
            if os.path.getsize(p) > int(massimo):
                out.append(f"{os.path.relpath(p, REPO)} {os.path.getsize(p)} byte > {massimo}")
    return out


# ---- comandi

def setup():
    if not shutil.which("git") or not shutil.which("gh"):
        print("Servono git e gh (GitHub CLI) installati dalle fonti ufficiali, poi `gh auth login`.")
        return 2
    if run(["gh", "auth", "status"]).returncode:
        print("GitHub non collegato: lancia `gh auth login` (poi rilancia setup).")
        return 2
    if not os.path.isdir(os.path.join(REPO, ".git")):
        utente = run(["gh", "api", "user", "--jq", ".login"]).stdout.strip()
        if run(["gh", "repo", "view", f"{utente}/claude-personale"]).returncode == 0:
            r = run(["gh", "repo", "clone", f"{utente}/claude-personale", REPO], timeout=180)
        else:
            r = run(["gh", "repo", "create", "claude-personale", "--private", "--clone",
                     "--description", "Regole personali e memoria di Claude"], cwd=HOME, timeout=180)
        if r.returncode:
            print(f"Repo claude-personale non creato: {(r.stderr or r.stdout).strip()}")
            return 1
    else:
        git("pull", "-q", "--ff-only")
    scrivi_se_manca("regole.md", REGOLE)
    scrivi_se_manca("memoria/MEMORY.md", "")
    scrivi_se_manca("limiti-contesto.txt", LIMITI)
    scrivi_se_manca(".gitignore", ".DS_Store\n*.tmp\n")
    fatti = ["repo ~/claude-personale (privato su GitHub)"]

    cm = os.path.join(CONFIG, "CLAUDE.md")
    testo = open(cm, encoding="utf-8").read() if os.path.exists(cm) else ""
    if IMPORT not in testo:
        if testo.strip():
            shutil.copy2(cm, cm + ".prima-di-configura")
        with open(cm, "w", encoding="utf-8", newline="\n") as f:
            f.write(IMPORT + "\n" + ("\n" + testo if testo.strip() else ""))
        fatti.append(f"{cm}: importa le regole personali" + (" (copia: CLAUDE.md.prima-di-configura)" if testo.strip() else ""))

    sp = os.path.join(CONFIG, "settings.json")
    s = leggi_json(sp)
    prima = json.dumps(s, sort_keys=True)
    noti = leggi_json(os.path.join(CONFIG, "plugins", "known_marketplaces.json"))
    extra = s.setdefault("extraKnownMarketplaces", {})
    for nome, m in noti.items():
        src = (m or {}).get("source") or {}
        if src.get("source") == "github" and nome != "claude-plugins-official":
            extra.setdefault(nome, {"source": {"source": "github", "repo": src.get("repo")}})["autoUpdate"] = True
    if json.dumps(s, sort_keys=True) != prima:
        if os.path.exists(sp):
            shutil.copy2(sp, sp + ".prima-di-configura")
        scrivi_json(sp, s)
        fatti.append("aggiornamento automatico dei marketplace in settings.json")

    fatti += collega_tutte(os.getcwd())
    git("add", "-A")
    if ferma_per_segreti():
        return 1
    if git("diff", "--cached", "--quiet").returncode:
        git("commit", "-q", "-m", "configura-claude: struttura iniziale")
        git("branch", "-M", "main")
        git("push", "-q", "-u", "origin", "main", timeout=120)
    print("\n".join("- " + f for f in fatti))
    return 0


NUCLEO, INDICE, SKILL_MAX = 4500, 6000, 12000  # byte: regole sempre caricate, indice della memoria, descrizioni


def misura(stampa=True):
    """What is in context at every session, in bytes (1 token ≈ 4 byte): CLAUDE.md + its @imports, the memory index,
    the descriptions of the skills of the enabled plugins. Returns the lines over the limits."""
    righe, troppo = [], []
    cm = os.path.join(CONFIG, "CLAUDE.md")
    regole = 0
    if os.path.exists(cm):
        t = open(cm, encoding="utf-8").read()
        regole = len(t.encode())
        for imp in re.findall(r"^@(\S+)", t, re.M):
            p = os.path.expanduser(imp)
            if os.path.isfile(p):
                regole += os.path.getsize(p)
    righe.append(("regole sempre caricate (CLAUDE.md + @import)", regole, NUCLEO))
    mem = os.path.join(MEMORIA, "MEMORY.md")
    righe.append(("indice della memoria", os.path.getsize(mem) if os.path.exists(mem) else 0, INDICE))
    attivi = {k for k, v in leggi_json(os.path.join(CONFIG, "settings.json")).get("enabledPlugins", {}).items() if v}
    desc = 0
    for k in attivi:
        nome, mk = k.split("@", 1)
        vers = sorted(glob.glob(os.path.join(CONFIG, "plugins", "cache", mk, nome, "*")), key=os.path.getmtime)
        for f in glob.glob(os.path.join(vers[-1], "skills", "*", "SKILL.md")) if vers else []:
            d = re.search(r"^description:\s*(.+)$", open(f, encoding="utf-8").read(), re.M)
            desc += len(d.group(1).encode()) if d else 0
    righe.append((f"descrizioni delle skill ({len(attivi)} plugin accesi)", desc, SKILL_MAX))
    for nome, n, lim in righe:
        if n > lim:
            troppo.append(f"{nome}: {n} byte > {lim} (organizza-claude → contesto snello)")
    if stampa:
        print("\n".join(f"{n:>7} byte  {nome}" + ("  ⚠️" if n > lim else "") for nome, n, lim in righe))
        print(f"{sum(n for _, n, _ in righe):>7} byte  totale (≈ {sum(n for _, n, _ in righe) // 4} token a ogni risposta)")
    return troppo


def controlla():
    manca = []
    cm = os.path.join(CONFIG, "CLAUDE.md")
    testo = open(cm, encoding="utf-8").read() if os.path.exists(cm) else ""
    # il setup del manutentore (claude-rules + memoria nel suo repo, decisione 28/10) vale come quello standard,
    # come in `pleyades-cli controlla`: si chiede solo che ci siano regole, una memoria sola
    eccezione = "@~/claude-rules/" in testo and not os.path.isdir(os.path.join(REPO, ".git"))
    memorie = glob.glob(os.path.join(CONFIG, "projects", "*", "memory"))
    if eccezione:
        print("setup del manutentore (claude-rules): controllo l'equivalente")
        mete = {os.path.realpath(p) for p in memorie}
        if len(mete) > 1:
            manca += [f"memoria non unita: {p}" for p in memorie if os.path.realpath(p) != os.path.realpath(memorie[0])]
    else:
        if not os.path.isdir(os.path.join(REPO, ".git")):
            manca.append("repo ~/claude-personale")
        if IMPORT not in testo:
            manca.append(f"{IMPORT} in {cm}")
        manca += [f"memoria non unita: {p}" for p in memorie if not collegata(p)]
    manca += [f"diverso dal repo personale: {x}" for x in allinea_config(prova=True)]
    manca += fuori_limite()
    manca += misura(stampa=False)
    print(f"questo computer: {computer()}")
    print("\n".join("- " + m for m in manca) or "tutto a posto")
    return 1 if manca else 0


def hook_input():
    try:
        return json.load(sys.stdin)
    except ValueError:
        return {}


def inizio():
    dati = hook_input()
    if dati.get("source") == "compact":
        dopo_compattazione(dati.get("session_id"))
    if os.path.isdir(os.path.join(REPO, ".git")):
        git("pull", "-q", "--ff-only", timeout=15)
        collega_tutte(dati.get("cwd"))
        allinea_config()
    return 0


def fine():
    hook_input()
    if not os.path.isdir(os.path.join(REPO, ".git")):
        return 0
    if git("status", "--porcelain").stdout.strip():
        git("add", "-A")
        if ferma_per_segreti():
            return 0
        git("commit", "-q", "-m", "aggiornamento automatico")
    if git("rev-list", "--count", "@{u}..HEAD").stdout.strip() not in ("", "0"):
        git("push", "-q", timeout=30)
    return 0


def computer():
    """Il nome di questo computer in settings.json del repo personale: sistema + 4 cifre (il nome vero può contenere quello di una persona)."""
    h = hashlib.sha1(socket.gethostname().lower().encode()).hexdigest()[:4]
    return f"{platform.system().replace('Darwin', 'Mac').lower()}-{h}"


def accesi(cwd=None):
    """I plugin che questa sessione ha davvero: installati e accesi (impostazioni della persona, poi del progetto)."""
    inst = (leggi_json(os.path.join(CONFIG, "plugins", "installed_plugins.json")) or {}).get("plugins", {})
    si = {}
    for d, f in ((CONFIG, "settings.json"), (os.path.join(cwd or "", ".claude"), "settings.json"),
                 (os.path.join(cwd or "", ".claude"), "settings.local.json")):
        s = leggi_json(os.path.join(d, f)) if cwd or d == CONFIG else {}
        si.update((s if isinstance(s, dict) else {}).get("enabledPlugins") or {})
    return {p for p in inst if si.get(p) is True}


def adatti(prompt, catalogo):
    """[(peso, plugin)] del catalogo che parlano del tema della richiesta, il più adatto per primo. La
    categoria (prima parola, comune a più plugin) conta solo per quello che ne porta il nome;
    una parola chiave di due parole pesa il doppio («motion design» batte «design»)."""
    testo = " " + re.sub(r"[^\w+-]+", " ", RE_NOTE.sub("", prompt or "")[:2000].lower()) + " "
    out = []
    for p in catalogo:
        nome = p.get("name", "")
        n = sum(len(k.split()) for k in p.get("keywords", [])
                if f" {k.lower()} " in testo and (k not in CATEGORIE or nome.split("-")[0] == k))
        if n:
            out.append((n, p))
    return sorted(out, key=lambda x: -x[0])


def skill_al_volo(prompt, sid, cwd=None):
    """I plugin di mestiere restano spenti (0 token): quando la richiesta parla del loro tema, il testo della skill
    arriva qui, solo in questa sessione e una volta. Niente da installare, accendere o spegnere."""
    base = os.path.join(CONFIG, "plugins", "marketplaces", "claude-crew")
    catalogo = (leggi_json(os.path.join(base, ".claude-plugin", "marketplace.json")) or {}).get("plugins", [])
    trovati = adatti(prompt, [p for p in catalogo if p.get("name") not in MAI_AL_VOLO])
    if not trovati or not sid:
        return
    stato, gia = leggi_json(SUGGERITI) or {}, accesi(cwd)
    sessioni = stato.get("sessioni") or {}
    dette = sessioni.get(sid, [])
    for _, p in trovati:
        nome = p["name"]
        if nome in dette or f"{nome}@claude-crew" in gia:
            continue
        testi = []
        for f in sorted(glob.glob(os.path.join(base, "plugins", nome, "skills", "*", "SKILL.md"))):
            with open(f, encoding="utf-8") as h:
                corpo = re.sub(r"\A---\n.*?\n---\n", "", h.read(), flags=re.S).strip()
            if len("".join(testi)) + len(corpo) < MAX_AL_VOLO:
                testi.append(f"(file citati: {os.path.dirname(f)})\n{corpo}")
        if not testi:
            continue
        sessioni = {k: v for k, v in sessioni.items() if k != sid}
        sessioni = dict(list(sessioni.items())[-19:])
        sessioni[sid] = dette + [nome]
        scrivi_json(SUGGERITI, {"sessioni": sessioni})
        print(f"Skill `{nome}` di Pleyades per questa richiesta (il plugin resta spento; se il tema non c'entra, "
              "ignorala senza dirlo):\n\n" + "\n\n".join(testi))
        return


def dopo_compattazione(sid):
    """La compattazione ha tolto le skill dal contesto: alla prossima richiesta sul tema possono tornare."""
    stato = leggi_json(SUGGERITI) or {}
    if sid and (stato.get("sessioni") or {}).pop(sid, None):
        scrivi_json(SUGGERITI, stato)


def skill():
    dati = hook_input()
    try:
        skill_al_volo(dati.get("prompt"), dati.get("session_id"), dati.get("cwd"))
    except (OSError, ValueError):
        pass
    return 0


if __name__ == "__main__":
    for s in (sys.stdout, sys.stderr):
        try:
            s.reconfigure(encoding="utf-8")
        except (AttributeError, ValueError):
            pass
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    if "--se-manca-python3" in sys.argv and run(["python3", "-c", "pass"], timeout=10).returncode == 0:
        sys.exit(0)  # seconda voce degli hook, per Windows dove c'è solo `python`
    comandi = {"setup": setup, "controlla": controlla, "misura": lambda: (misura(), 0)[1], "inizio": inizio, "fine": fine,
               "skill": skill}
    if not args or args[0] not in comandi:
        print(__doc__)
        sys.exit(2)
    sys.exit(comandi[args[0]]())
