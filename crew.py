#!/usr/bin/env python3
# versione-firmata: 5
"""pleyades-cli (Pleyades tools): la guida unica per entrare nei progetti, anche per chi non programma.

    pleyades-cli (o pley)           la prima volta la guida; poi un menu
    pleyades-cli guida [OWNER/REPO …] [--studio=INDIRIZZO]   solo l'indispensabile: Claude Code, regole, comando,
                            aggiornamento automatico, app, progetti; si può rilanciare: salta il fatto.
                            Con --studio: accesso allo studio Nextcloud dal browser («Concedi accesso», la password
                            per app si salva da sola) e i progetti condivisi lì, anche senza GitHub
    pleyades-cli completa [OWNER/REPO …]   la guida con anche le cose su richiesta: GitHub, skill del ruolo,
                            stanza Talk, cartelle e app Nextcloud, app Talk, Calendario
    pleyades-cli entra OWNER/REPO   entra in un progetto (clone, plugin, stanza, cartelle)
    pleyades-cli controlla [--talk] solo i controlli, senza installare niente (--talk: riassunto e versioni in ogni stanza)
    pleyades-cli squadra [PROGETTO] chi del progetto è allineato: l'ultimo `controlla --talk` di ognuno nella stanza
                            contro l'ultima versione (comando, commit del progetto, plugin); rosso = da aggiornare
    pleyades-cli aggiorna           pleyades-cli, plugin e progetti all'ultima versione
    pleyades-cli diagnosi           perché questo computer non è allineato: versioni contro le ultime, ultimo `auto` e il
                                    suo log, modifiche non pubblicate; ogni ✗ con il comando che lo sistema (non cambia niente)
    pleyades-cli progetti           i tuoi progetti e a che punto sono
    pleyades-cli token [--giorni=N] quanto costa ogni risposta di Claude qui (dai transcript, ultimi 7 giorni): avvio,
                                    contesto medio, compattazione; exit 1 oltre il budget (anche in `controlla` e `diagnosi`)
    pleyades-cli link               i link giusti (studio, Talk, Dashboard, cartelle)
    pleyades-cli app                l'app dei tuoi progetti (per ora Windows): la installa o la aggiorna dallo studio,
                                    solo se l'impronta corrisponde; `auto` la tiene aggiornata da sola
    pleyades-cli kit                il tuo kit in base al ruolo: skill, cosa leggere, a chi chiedere
    pleyades-cli scelte [--json]    gli interruttori di questo computer (uno per passo e per progetto): spiegazione,
                                    dipendenze, acceso e già presente; l'app Pleiadi li mostra in Tu → Questo computer
    pleyades-cli accendi|spegni ID [--json]   accende o spegne un interruttore (ID da `scelte`, es. talk,
                                    progetto:OWNER/REPO); spegni toglie solo le parti Pleyades; --json: righe per l'app
    pleyades-cli passi [--json]     i passi del setup: obbligatori (contano per «allineato»), facoltativi (proposti,
                                    mai rossi), sistemi e chi li fa; l'app e le skill leggono questo elenco
    pleyades-cli auto [--subito]    (hook d'avvio di regole e «📦 Push» nella stanza, in background) aggiorna tutto, poi
                                    `controlla --talk` solo se il riassunto è cambiato o ha più di 3 giorni
    pleyades-cli pianifica [--togli]   l'attività del sistema che lancia `auto` all'accesso e ogni ora, anche a
                                    Claude chiuso (launchd, Utilità di pianificazione, cron); `auto` la rimette, non dopo --togli
    pleyades-cli disinstalla [--prova] [--si]   toglie ciò che il setup ha messo (attività, comando e PATH, terminale,
                                    chiavi di Claude, icona, portachiavi, ~/.crew); --prova elenca soltanto, --si non
                                    chiede. Restano programmi, plugin, progetti e git config: alla fine come toglierli.
                                    Windows, tutto anche senza Python (app, plugin, installazione a metà): Impostazioni
                                    → App → «Pleyades tools», o disinstalla.ps1 (INSTALLA.md)
    pleyades-cli aspetto --togli    toglie i colori messi dalle versioni di prima (terminale, prompt, salvaschermo,
                                    tema e parole di Claude, colori di Windows): oggi non se ne mettono più
    pleyades-cli hook               (per un hook SessionStart) installa i plugin che il progetto aperto chiede e mancano
    pleyades-cli profilo casa|lavoro   che computer è: «lavoro» = solo le regole comuni e il comando: niente
                                    attività pianificate, progetti, Talk o Nextcloud, niente in più in Claude
    pleyades-cli prendi NOME ["perché"] / pleyades-cli togli NOME   un plugin di Pleyades tools solo su questo computer (per il lavoro),
                            segnato in locale con data e motivo; `pleyades-cli aggiorna` non ne aggiunge mai altri

Un progetto dice cosa gli serve in `.claude/progetto.json` del suo repo (stanza, talk, cartelle, plugin,
marketplace, passi, dopo, primo_prompt, moduli, comando, tipo, allineamento = cartella dello studio dove ogni
computer scrive il suo stato, letta da `squadra` e dall'app); i plugin di `.claude/settings.json` con valore true contano anche loro.
`tipo`: «squadra» (l'agenzia: workflow unificati, regole personali, kit) o «progetto» (solo comunicare su quel
progetto, in automatico); senza `tipo` è squadra chi ha `ruolo` o `cartelle`.
L'indirizzo di Nextcloud viene dal `talk.py` del progetto; `comando` dà un secondo nome allo stesso programma (es. il
nome dello studio): questo file è pubblico e non ne contiene.
Progetti dallo studio: ogni cartella condivisa che contiene `.claude/progetto.json` (copia di sola lettura del repo,
con `.claude-plugin/` e `plugins/`) è un progetto: chi non ha accesso al repo GitHub (`repo` in progetto.json) la
riceve in ~/.crew/studio/ e i suoi plugin come marketplace locale; le proposte vanno nella cartella `proposte`.
Il profilo e i plugin presi stanno solo in ~/.config/crew/stato.json di questo computer: mai inviati a nessuno.
Mac, Linux e Windows (python3 o python). Solo libreria standard. Le funzioni non stampano: la stampa è in
`Terminale`, così un'app con finestra può riusare le stesse funzioni con un'altra interfaccia.
"""
import hashlib, importlib.util, io, json, os, platform, plistlib, re, shutil, subprocess, sys, tarfile, tempfile
import textwrap, threading, time, urllib.error, urllib.parse, urllib.request, uuid, webbrowser
import datetime, xml.etree.ElementTree as ET, zipfile
from concurrent.futures import ThreadPoolExecutor

CREW = "Radwtsm/claude-crew"
ALIAS = "pley"  # il nome corto dello stesso comando
COMPLETO = False  # `pleyades-cli completa`: anche i passi su richiesta (A117: la guida fa solo il minimo)
NOME_CLI = "pleyades-cli"  # il nome che si vede (owner 28/10: tutto Pleyades tools, niente «crew»)
CREW_PY = "https://raw.githubusercontent.com/Radwtsm/claude-crew/main/crew.py"
GH_RELEASE = "cli/cli"
CASA = os.path.expanduser("~")
CARTELLA = os.path.join(CASA, ".crew")  # crew.py installato
LOG_AUTO = os.path.join(CARTELLA, "auto.log")  # l'output dell'ultimo `auto` (hook d'avvio di regole)
LOG_PIANO = os.path.join(CARTELLA, "pianificato.log")  # gli output di `auto` lanciati dall'attività del sistema (in coda)
PIANO = "studio.pleyades.auto"  # nome dell'attività pianificata (launchd; su Windows «Pleyades tools»)
STATO = os.path.join(CASA, ".config", "crew", "stato.json")  # scelte della persona, mai segreti
BIN = os.path.join(CASA, ".local", "bin")
# Budget di token per risposta (`pleyades-cli token`): Claude rilegge tutto il contesto a ogni risposta
TETTO_CONTESTO = 200_000  # autoCompactWindow messo a tutti: oltre, Claude compatta
MAX_FREDDO = 95_000  # avvio: regole, CLAUDE.md, skill, strumenti (30/10 Mac app desktop: mediana 82k)
MAX_MEDIO = 80_000  # contesto medio per risposta (30/10 con la finestra da 1M: 296k)
CODICE = os.path.join(CASA, "code")
WIN, MAC = os.name == "nt", sys.platform == "darwin"
# Windows: da `auto` in background (hook staccato, attività pianificata con pythonw) ogni git/claude aprirebbe una
# finestra nera per un attimo
SENZA_FINESTRA: dict = {"creationflags": 0x08000000} if WIN else {}


def figli_senza_finestra():
    """Windows senza console (pythonw dell'attività pianificata): ogni programma a console lanciato senza
    CREATE_NO_WINDOW ne aprirebbe una visibile (git, claude, .cmd). Qui lo aggiunge a ogni figlio, anche a quelli
    lanciati senza SENZA_FINESTRA (owner 09/11: «cmd che si aprono»). Con una console vera non cambia niente."""
    if not WIN:
        return
    import ctypes
    if ctypes.windll.kernel32.GetConsoleWindow():
        return
    prima = subprocess.Popen.__init__

    def init(self, *a, **k):
        f = k.get("creationflags", 0)
        if not f & (0x08000000 | 0x00000008 | 0x00000010):  # già senza finestra, staccato o con console nuova
            k["creationflags"] = f | 0x08000000
        prima(self, *a, **k)
    subprocess.Popen.__init__ = init
# senza schermo: collegati via ssh, o Linux senza grafica (es. un server): niente browser da aprire qui
SENZA_SCHERMO = bool(os.environ.get("SSH_CONNECTION") or os.environ.get("SSH_TTY")) or \
    (not WIN and not MAC and not (os.environ.get("DISPLAY") or os.environ.get("WAYLAND_DISPLAY")))
SPIEGA_APP_E_CLI = """Claude ha due porte, con le stesse regole, skill e progetti:
  · nel terminale: `claude` nella cartella del progetto (comandi, file, i tool del progetto)
  · nell'app Claude (claude.ai/download), scheda «Code»: scegli la stessa cartella; comoda per leggere e guardare
  Una conversazione per argomento, in tutte e due."""


REGOLE_USO = """Regole d'uso (1 minuto):
  1. Un argomento per conversazione; finito, scrivi /clear.
  2. Frasi brevi: cosa vuoi ottenere. «sì» o «1» bastano per rispondere.
  3. Mai password o codici in chat: Claude te li fa scrivere in un comando.
  4. Di un errore solo la parte che conta, o una foto dello schermo.
  5. Lavora sempre nella cartella del progetto.
  6. Quando Claude chiede prima di cancellare o inviare, rispondi pensandoci."""


# Il registro dei passi (owner 30/10: «onboarding sempre allineato»): ogni Esito di questo file appartiene a un passo,
# col nome scritto come nel codice ({} = parte variabile). `livello`: obbligatorio = conta per «allineato»;
# facoltativo = proposto, mai rosso; stato = come sta il lavoro (non è setup); azione = esito di un comando chiesto.
# `fa` = chi lo esegue (cli, skill:<nome>, app). tools/lint_passi.py (check.sh) fallisce se un Esito non è qui o un
# passo non ha più Esiti: una funzione nuova arriva con il suo passo. App e skill lo leggono con `pleyades-cli passi --json`.
PASSI = [
    {"id": "computer", "nome": "Questo computer (casa o lavoro)", "livello": "obbligatorio", "sistemi": "mac windows linux",
     "fa": "cli", "esiti": ["profilo: casa", "profilo: lavoro", "profilo lavoro"],
     "spiega": "Casa o lavoro: su un computer dell'azienda solo le regole comuni, niente progetti né studio.", "dipende": []},
    {"id": "sistema", "nome": "Python e git", "livello": "obbligatorio", "sistemi": "mac windows linux", "fa": "cli",
     "esiti": ["git", "Python {} e git", "strumenti di Apple (git)", "GitHub raggiungibile"],
     "spiega": "Python e git: servono a pleyades-cli e ai progetti; li mette l'app la prima volta.", "dipende": []},
    {"id": "claude", "nome": "Claude Code e accesso", "livello": "obbligatorio", "sistemi": "mac windows linux",
     "fa": "cli", "esiti": ["Claude Code", "accesso a Claude"],
     "spiega": "Il programma di Claude nel terminale e il tuo accesso (abbonamento Pro o Max): senza, niente regole né skill.", "dipende": []},
    {"id": "github", "nome": "GitHub (solo chi scrive codice)", "livello": "facoltativo", "sistemi": "mac windows linux",
     "fa": "cli", "esiti": ["GitHub", "GitHub come {}", "GitHub CLI"],
     "spiega": "Solo per chi scrive codice: i progetti privati e mandare modifiche. Senza: solo le cose pubbliche.", "dipende": []},
    {"id": "crew", "nome": "Regole e plugin Pleyades", "livello": "obbligatorio",
     "sistemi": "mac windows linux", "fa": "cli",
     "esiti": ["regole comuni", "plugin (marketplace)", "plugin installati ({})", "plugin {}",
               "aggiornamento automatico delle regole comuni"],
     "spiega": "Le regole comuni di Pleyades e il catalogo dei plugin in Claude: tutti i Claude della squadra lavorano allo stesso modo.", "dipende": ["claude"]},
    {"id": "comando", "nome": "Comando nel terminale (pleyades-cli)", "livello": "obbligatorio",
     "sistemi": "mac windows linux", "fa": "cli",
     "esiti": ["comando pleyades-cli", "comando `pleyades-cli` (per la prossima volta)", "pleyades-cli",
               "pleyades-cli aggiornato"],
     "spiega": "Il comando `pleyades-cli` (e `pley`) nel terminale per chi preferisce il terminale.", "dipende": []},
    {"id": "auto", "nome": "Aggiornamento automatico", "livello": "obbligatorio", "sistemi": "mac windows linux",
     "fa": "cli", "esiti": ["aggiornamento automatico pianificato", "aggiornamento automatico (auto)"],
     "spiega": "Ogni ora, anche a Claude chiuso, porta regole, plugin e progetti all'ultima versione: resti allineato senza pensarci.", "dipende": []},
    {"id": "progetti", "nome": "Progetti (repo, plugin, passi, hook)", "livello": "obbligatorio",
     "sistemi": "mac windows linux", "fa": "cli",
     "esiti": ["progetti", "{}", "repo in {}", "{}: plugin", "plugin del progetto ({})", "passi del progetto",
               "progetto", "progetto: dietro"],
     "spiega": "Un interruttore per progetto: scarica il progetto con i suoi plugin e lo tiene aggiornato.", "dipende": ["claude"]},
    {"id": "studio", "nome": "Studio Nextcloud", "livello": "obbligatorio", "sistemi": "mac windows linux",
     "fa": "cli", "esiti": ["invito per lo studio", "accesso allo studio", "progetti dello studio", "copia di «{}»",
                             "copia di «{}» in {}"],
     "spiega": "L'accesso allo studio Nextcloud della squadra (dall'invito) e i progetti condivisi lì, anche senza GitHub.", "dipende": []},
    {"id": "nextcloud", "nome": "Cartelle condivise e app Nextcloud", "livello": "facoltativo",
     "sistemi": "mac windows linux", "fa": "cli",
     "esiti": ["cartelle condivise del progetto", "app Nextcloud", "app Nextcloud sul computer"],
     "spiega": "Le cartelle condivise del progetto sincronizzate sul computer, con l'app Nextcloud ufficiale.", "dipende": ["talk"]},
    {"id": "talk", "nome": "Stanza Talk", "livello": "facoltativo", "sistemi": "mac windows linux", "fa": "cli",
     "esiti": ["stanza Talk", "{}: stanza Talk", "stanza Talk «{}»"],
     "spiega": "La stanza Talk del progetto: il tuo Claude scrive cosa fa e legge cosa fanno gli altri.", "dipende": []},
    {"id": "ruolo", "nome": "Skill del ruolo", "livello": "facoltativo", "sistemi": "mac windows linux", "fa": "cli",
     "esiti": ["skill del tuo ruolo ({})", "{}: skill del ruolo"],
     "spiega": "Le skill del tuo ruolo (es. video, grafica): installate subito invece che proposte quando servono.", "dipende": ["crew"]},
    {"id": "scheda", "nome": "Scheda con gli Ambiti", "livello": "facoltativo", "sistemi": "mac windows linux",
     "fa": "skill:compila-servizi", "esiti": ["{}: scheda con Ambiti"],
     "spiega": "La tua scheda con gli Ambiti: la prepari parlando con Claude.", "dipende": ["claude"]},
    {"id": "regole-personali", "nome": "Regole personali", "livello": "facoltativo", "sistemi": "mac windows linux",
     "fa": "skill:configura-claude", "esiti": ["regole personali (claude-personale)"],
     "spiega": "Le tue regole personali per Claude, in un tuo repo privato: le prepari parlando con Claude.", "dipende": ["claude"]},
    {"id": "app-talk", "nome": "App Nextcloud Talk", "livello": "facoltativo", "sistemi": "mac windows",
     "fa": "cli", "esiti": ["app Nextcloud Talk"],
     "spiega": "L'app Nextcloud Talk sul computer: chat e chiamate del team fuori dal browser.", "dipende": ["talk"]},
    {"id": "calendario", "nome": "Calendario e Contatti", "livello": "facoltativo", "sistemi": "mac",
     "fa": "cli", "esiti": ["Calendario e Contatti del Mac"],
     "spiega": "Calendario e Contatti del Mac collegati allo studio.", "dipende": ["talk"]},
    {"id": "app", "nome": "App del progetto (Pleiadi)", "livello": "obbligatorio", "sistemi": "mac windows",
     "fa": "cli", "esiti": ["app {}", "accesso per l'app Pleiadi"],
     "spiega": "L'app Pleiadi: la installa la riga di installazione e si aggiorna da sola.", "dipende": []},
    {"id": "token", "nome": "Consumo di token (budget per risposta)", "livello": "facoltativo",
     "sistemi": "mac windows linux", "fa": "cli",
     "esiti": ["compattazione a {}", "token all'avvio", "token per risposta"],
     "spiega": "Quanto costa ogni risposta di Claude: un controllo, non installa niente.", "dipende": []},
    {"id": "lavoro-in-corso", "nome": "Lavoro non ancora pubblicato", "livello": "stato",
     "sistemi": "mac windows linux", "fa": "cli", "esiti": ["progetto: modifiche non pubblicate"],
     "spiega": "Modifiche ai progetti non ancora pubblicate.", "dipende": []},
    {"id": "disinstalla", "nome": "Disinstallazione (pleyades-cli disinstalla)", "livello": "azione",
     "sistemi": "mac windows linux", "fa": "cli",
     "esiti": ["aspetto tolto", "disinstalla: attività pianificata", "disinstalla: colori di Windows", "disinstalla: terminale",
               "disinstalla: impostazioni di Claude", "disinstalla: comandi e PATH", "disinstalla: prompt e salvaschermo",
               "disinstalla: icona sul desktop", "disinstalla: accesso allo studio", "disinstalla: portachiavi", "disinstalla: cartelle di pleyades-cli"],
     "spiega": "Cosa ha tolto `pleyades-cli disinstalla`.", "dipende": []},
    {"id": "azioni", "nome": "Esiti di comandi chiesti (prendi, togli, squadra)", "livello": "azione",
     "sistemi": "mac windows linux", "fa": "cli", "esiti": ["{}: {}", "preso: {}", "{} ({})"],
     "spiega": "Esiti dei comandi chiesti a mano.", "dipende": []},
]


def _passo_re(t):
    return re.compile("^" + ".+".join(re.escape(x) for x in t.split("{}")) + "$", re.S)


# il più preciso prima: «plugin installati (3)» è di crew, non di «{} ({})»
_PASSI_RE = sorted(((_passo_re(t), p) for p in PASSI for t in p["esiti"]),
                   key=lambda x: -len(x[0].pattern.replace(".+", "")))


PASSI_ID = {p["id"]: p for p in PASSI}


def passo_di(nome):
    return next((p for r, p in _PASSI_RE if r.match(nome)), {"id": "?", "livello": "obbligatorio"})


def accesi():
    """Gli interruttori accesi su questo computer (A119, dall'app o da `accendi`); None = mai scelto (guida di prima)."""
    return stato().get("accesi")


def spento(i):
    """Spento da una scelta (A119): la guida e `auto` non lo rimettono. Mai scelto = come prima."""
    a = accesi()
    if a is None or i not in INTERRUTTORI:  # i passi fissi (profilo, sistema) non si spengono
        return False
    return i not in a


def livello_di(p):
    """Allineato = gli interruttori accesi (A119): acceso conta come obbligatorio, spento solo proposto."""
    a = accesi()
    if a is None or p["id"] not in INTERRUTTORI and p["id"] != "progetti":
        return p["livello"]
    su = any(x.startswith("progetto:") for x in a) if p["id"] == "progetti" else p["id"] in a
    return "obbligatorio" if su else "facoltativo"


class Esito:
    """cosa = cosa fare se non va (mostrato solo con ❌); nota = dettaglio mostrato con ✅ o ⏭."""
    def __init__(self, nome, ok, cosa="", saltato=False, nota="", riprova=None):
        """riprova = funzione che rifà il passo e torna True se ora va: la guida la offre sul posto (owner 28/10:
        tutto in una volta, non rilanciare il comando)."""
        self.nome, self.ok, self.cosa, self.saltato, self.nota, self.riprova = nome, ok, cosa, saltato, nota, riprova
        self.livello = livello_di(passo_di(nome))

    @property
    def manca(self):
        """Conta per «allineato»: solo i passi obbligatori (owner 30/10: un facoltativo saltato non è indietro)."""
        return not (self.ok or self.saltato) and self.livello == "obbligatorio"

    @property
    def proposto(self):
        return not (self.ok or self.saltato) and self.livello == "facoltativo"


def conta_esiti(esiti):
    """(a posto, totale, nomi che mancano, nomi facoltativi da proporre): totale = solo i passi obbligatori."""
    obbl = [e for e in esiti if e.livello == "obbligatorio"]
    manca = list(dict.fromkeys(e.nome for e in obbl if e.manca))
    return len(obbl) - sum(e.manca for e in obbl), len(obbl), manca, \
        list(dict.fromkeys(e.nome for e in esiti if e.proposto))


# ───────────────────────────── logica (niente stampa) ─────────────────────────────

def run(*cmd, cwd=None, timeout=300, vivo=False):
    """(codice, output). vivo=True: la persona vede e risponde (gh auth login, talk.py collega)."""
    try:
        if vivo:
            tty = None
            if not WIN and sys.stdout.isatty():  # l'input dal terminale vero (/dev/ttys…), non da /dev/tty: Claude
                tty = open(os.ttyname(sys.stdout.fileno()), "rb")  # Code (Bun) su macOS si ferma con «kqueue EINVAL»
            try:
                return subprocess.run(list(cmd), cwd=cwd, stdin=tty).returncode, ""
            finally:
                if tty:
                    tty.close()
        # stdin chiuso: un programma che legge non si prende le risposte della persona né aspetta un tasto
        r = subprocess.run(list(cmd), capture_output=True, text=True, encoding="utf-8", errors="replace", cwd=cwd,
                           timeout=timeout, stdin=subprocess.DEVNULL, **SENZA_FINESTRA)
        return r.returncode, (r.stdout + r.stderr).strip()
    except (OSError, subprocess.SubprocessError) as e:
        return 1, str(e)


LIVE = []  # la riga di stato aperta (ui.attesa): le funzioni lunghe ci scrivono senza stampare


def live(frazione=None, dettaglio=None):
    if LIVE:
        LIVE[-1].avanza(frazione, dettaglio)


def run_live(*cmd, cwd=None, timeout=900):
    """Come run, ma ogni riga del programma (anche quelle con \\r delle barre) va nella riga di stato live, con la
    percentuale se la riga ne ha una. Torna (codice, output)."""
    try:
        p = subprocess.Popen(list(cmd), cwd=cwd, stdin=subprocess.DEVNULL, stdout=subprocess.PIPE, stderr=subprocess.STDOUT)
    except OSError as e:
        return 1, str(e)
    out, resto, fine = [], b"", time.time() + timeout
    while True:
        pezzo = p.stdout.read1(4096)
        if not pezzo:
            break
        righe = re.split(rb"[\r\n]", resto + pezzo)
        resto = righe.pop()
        for r in righe:
            t = re.sub(r"\x1b\[[0-9;?]*[A-Za-z]", "", r.decode("utf-8", "replace")).strip()
            if t:
                out.append(t)
                pc = re.search(r"(\d{1,3})(?:[.,]\d+)?\s?%", t)
                live(int(pc.group(1)) / 100 if pc and int(pc.group(1)) <= 100 else None, t)
        if time.time() > fine:
            p.kill()
            out.append("tempo scaduto")
            break
    return p.wait(), "\n".join(out)


def leggi_json(p, base=None):
    try:
        with open(p, encoding="utf-8") as f:
            return json.load(f)
    except (OSError, ValueError):
        return base


def scrivi_json(p, dati):
    os.makedirs(os.path.dirname(p), exist_ok=True)
    tmp = f"{p}.{os.getpid()}.tmp"  # uno per processo: due giri insieme non si mescolano il file
    with open(tmp, "w", encoding="utf-8", newline="\n") as f:
        json.dump(dati, f, indent=2, ensure_ascii=False)
    for n in range(20):
        try:
            return os.replace(tmp, p)
        except PermissionError:  # Windows: un altro lo sta leggendo
            if n == 19:
                raise
            time.sleep(0.05)


def stato():
    return leggi_json(STATO, {})


MESSI = os.path.join(CASA, ".config", "crew", "messi.txt")  # A126: i programmi installati da Pleyades, uno per riga


def segna_messo(nome):
    """Ricorda che `nome` l'ha installato Pleyades (lo scrive anche installa.ps1 per Git e Python): `disinstalla`
    consiglia di togliere solo questi, mai un programma che c'era già."""
    if nome not in messi():
        os.makedirs(os.path.dirname(MESSI), exist_ok=True)
        with open(MESSI, "a", encoding="utf-8") as f:
            f.write(nome + "\n")


def messi():
    try:  # utf-8-sig: Add-Content -Encoding UTF8 di PowerShell 5.1 mette il BOM
        return [r.strip() for r in open(MESSI, encoding="utf-8-sig") if r.strip()]
    except OSError:
        return []


def ps_testo(s):
    """`s` come stringa PowerShell fra apici: un apostrofo nel percorso (D'Amico) non la chiude (A125)."""
    return "'" + str(s).replace("'", "''") + "'"


def salva_stato(**k):
    """Cambia solo le chiavi date, un processo alla volta. Un file che c'è ma non si legge resta da parte
    (stato.json.illeggibile): il 17/11 riscriverlo da zero ha perso progetti e profilo di un computer."""
    os.makedirs(os.path.dirname(STATO), exist_ok=True)
    blocco, fine, mio = STATO + ".blocco", time.time() + 5, False
    while not mio and time.time() < fine:
        try:
            os.close(os.open(blocco, os.O_CREAT | os.O_EXCL | os.O_WRONLY))
            mio = True
        except OSError:
            try:
                if time.time() - os.path.getmtime(blocco) > 10:  # di un processo morto
                    os.remove(blocco)
                    continue
            except OSError:
                pass
            time.sleep(0.02)
    try:
        s = leggi_json(STATO)
        for _ in range(5):
            if isinstance(s, dict) or not os.path.exists(STATO):
                break
            time.sleep(0.05)
            s = leggi_json(STATO)
        if not isinstance(s, dict):
            if os.path.exists(STATO):
                shutil.copy(STATO, STATO + ".illeggibile")
            s = {}
        s.update(k)
        scrivi_json(STATO, s)
    finally:
        if mio:
            try:
                os.remove(blocco)
            except OSError:
                pass


def path_aggiornato():
    """Ciò che è appena stato installato si trova senza aprire un terminale nuovo."""
    parti = os.environ.get("PATH", "").split(os.pathsep)
    for d in (BIN, "/opt/homebrew/bin", "/usr/local/bin"):
        if os.path.isdir(d) and d not in parti:
            parti.insert(0, d)
    os.environ["PATH"] = os.pathsep.join(parti)


def ha(prog):
    return shutil.which(prog) is not None


def scarica(url, timeout=60):
    req = urllib.request.Request(url, headers={"User-Agent": "pleyades-cli/1.0"})
    with urllib.request.urlopen(req, timeout=timeout) as r:
        tot, dati = int(r.headers.get("Content-Length") or 0), bytearray()
        while True:
            pezzo = r.read(65536)
            if not pezzo:
                return bytes(dati)
            dati += pezzo
            if tot > 1_000_000:  # solo i file grossi: la barra con i MB
                live(len(dati) / tot, f"{len(dati) // 1_000_000}/{tot // 1_000_000} MB")


def release_file(repo):
    """{nome: url} dei file dell'ultima versione, dalle pagine pubbliche: l'API di GitHub ne dà 60 l'ora per IP e
    dietro una rete condivisa (o a prove ripetute) risponde «rate limit exceeded»."""
    req = urllib.request.Request(f"https://github.com/{repo}/releases/latest", headers={"User-Agent": "pleyades-cli/1.0"})
    with urllib.request.urlopen(req, timeout=60) as r:
        tag = r.geturl().rsplit("/tag/", 1)[1]  # rimanda a …/releases/tag/<versione>
    html = scarica(f"https://github.com/{repo}/releases/expanded_assets/{tag}").decode()
    return {u.rsplit("/", 1)[1]: "https://github.com" + u
            for u in re.findall(rf'href="(/{re.escape(repo)}/releases/download/[^"]+)"', html)}


# Claude Code

def installa_claude():
    if WIN:
        cmd = ["powershell", "-NoProfile", "-ExecutionPolicy", "Bypass", "-Command",
               "irm https://claude.ai/install.ps1 | iex"]
    else:
        cmd = ["bash", "-c", "curl -fsSL https://claude.ai/install.sh | bash"]
    out = run_live(*cmd, timeout=900)[1]
    path_aggiornato()
    if ha("claude"):
        segna_messo("Claude Code")
    return ha("claude"), out[-400:]


# GitHub

def gh_collegato():
    return ha("gh") and run("gh", "auth", "status")[0] == 0


def gh_utente():
    return run("gh", "api", "user", "-q", ".login")[1].strip() if gh_collegato() else ""


def installa_gh():
    """GitHub CLI dalla pagina ufficiale delle versioni (cli/cli), controllata con il suo file di checksum."""
    sistema = {"darwin": "macOS", "win32": "windows", "linux": "linux"}.get(sys.platform)
    arch = "arm64" if platform.machine().lower() in ("arm64", "aarch64") else "amd64"
    fine = f"_{sistema}_{arch}" + (".tar.gz" if sistema == "linux" else ".zip")
    if not sistema:
        return False, "sistema non riconosciuto"
    try:
        asset = release_file(GH_RELEASE)
        nome = next(n for n in asset if n.endswith(fine))
        somme = scarica(asset[next(n for n in asset if n.endswith("_checksums.txt"))]).decode()
        dati = scarica(asset[nome], timeout=300)
    except (OSError, ValueError, KeyError, StopIteration) as e:
        return False, f"download non riuscito ({type(e).__name__} {e})"
    atteso = next((r.split()[0] for r in somme.splitlines() if r.endswith(" " + nome)), "")
    if hashlib.sha256(dati).hexdigest() != atteso:
        return False, "il file scaricato non corrisponde al checksum ufficiale: non lo installo"
    exe = "gh.exe" if WIN else "gh"
    if fine.endswith(".zip"):
        arc = zipfile.ZipFile(io.BytesIO(dati))
        membro = next(n for n in arc.namelist() if ("/" + n).endswith("/bin/" + exe))
        contenuto = arc.read(membro)
    else:
        arc = tarfile.open(fileobj=io.BytesIO(dati))
        membro = next(m for m in arc.getmembers() if ("/" + m.name).endswith("/bin/gh"))
        contenuto = arc.extractfile(membro).read()
    os.makedirs(BIN, exist_ok=True)
    dest = os.path.join(BIN, exe)
    with open(dest, "wb") as f:
        f.write(contenuto)
    os.chmod(dest, 0o755)
    path_aggiornato()
    if ha("gh"):
        segna_messo("GitHub CLI")
    return ha("gh"), dest


def repo_accessibile(repo):
    """'si', 'no' (privato o inesistente per te) o 'rete'."""
    if gh_collegato():
        vede = lambda: run("gh", "api", f"repos/{repo}", "-q", ".full_name")[0] == 0
        return "si" if vede() or (accetta_invito(repo) and vede()) else "no"
    codice, out = run("git", "ls-remote", f"https://github.com/{repo}.git", "HEAD", timeout=30)
    return "si" if codice == 0 else ("rete" if "resolve host" in out.lower() else "no")


def accetta_invito(repo):
    """Accetta l'invito GitHub a questo solo repo, se c'è (lo manda Pleiadi a chi è invitato col nome GitHub)."""
    codice, out = run("gh", "api", "user/repository_invitations", "-q",
                      f'.[] | select(.repository.full_name | ascii_downcase == "{repo.lower()}") | .id')
    ids = out.split() if codice == 0 else []
    return bool(ids) and all(run("gh", "api", "-X", "PATCH", f"user/repository_invitations/{i}")[0] == 0
                             for i in ids if i.isdigit())


def progetti_github():
    """I repo che vedi su GitHub e che hanno .claude/progetto.json (= progetti di cui fai parte)."""
    if not gh_collegato():
        return []
    codice, out = run("gh", "api", "user/repos?per_page=100&sort=pushed&affiliation=owner,collaborator,"
                      "organization_member", "-q", ".[].full_name")
    nomi = out.split()[:40] if codice == 0 else []

    def ha_progetto(r):
        return r if run("gh", "api", f"repos/{r}/contents/.claude/progetto.json", "-q", ".name",
                        timeout=30)[0] == 0 else None
    with ThreadPoolExecutor(8) as ex:
        return [r for r in ex.map(ha_progetto, nomi) if r]


# Plugin di Claude Code

def impostazioni_utente(marketplace=()):
    """HTTPS per i plugin (niente chiave SSH di GitHub), aggiornamento automatico dei marketplace dati e compattazione
    a 200k token se nessuno ha scelto altro."""
    p = os.path.join(CASA, ".claude", "settings.json")
    s = leggi_json(p, {})
    prima = json.dumps(s, sort_keys=True)
    s.setdefault("env", {})["CLAUDE_CODE_PLUGIN_PREFER_HTTPS"] = "1"
    # 30/10: con la finestra da 1M il contesto medio era 296k e ogni risposta lo rilegge tutto (74% dei token letti)
    if not lavoro():  # computer non tuo: solo ciò senza cui i plugin non arrivano
        s.setdefault("autoCompactWindow", TETTO_CONTESTO)
    senza_scritte(s)
    for nome in marketplace:
        m = s.get("extraKnownMarketplaces", {}).get(nome)
        if isinstance(m, dict):
            m["autoUpdate"] = True  # `marketplace add` lo toglie: rimesso dopo
    if json.dumps(s, sort_keys=True) != prima:
        if os.path.exists(p) and not os.path.exists(p + ".prima-di-crew"):  # A126: quella di prima del primo giro
            shutil.copy(p, p + ".prima-di-crew")
        scrivi_json(p, s)
    return all(s.get("extraKnownMarketplaces", {}).get(n, {}).get("autoUpdate") for n in marketplace)


def plugin_installati():
    return run("claude", "plugin", "list")[1]


def assicura_plugin(marketplace, plugin):
    """marketplace = {nome: OWNER/REPO}; plugin = ['nome@marketplace']. Torna (mancanti, auto_update)."""
    lista = run("claude", "plugin", "marketplace", "list")[1]
    for nome, src in marketplace.items():
        if nome not in lista:
            run("claude", "plugin", "marketplace", "add", src)
    inst = plugin_installati()
    for i, x in enumerate(plugin):
        if x not in inst:
            live(i / len(plugin), x)
            run("claude", "plugin", "install", x)
    auto = impostazioni_utente(marketplace)
    inst = plugin_installati()
    return [x for x in plugin if x not in inst], auto


# Progetti

def cartella_progetto(repo):
    nome = repo.split("/")[-1]
    for d in (os.path.join(CODICE, nome), os.path.join(CASA, nome)):  # ~/NOME: il vecchio installa.ps1
        if os.path.isdir(os.path.join(d, ".git")):
            return d
    return os.path.join(CODICE, nome)


def clona(repo):
    d = cartella_progetto(repo)
    if gh_collegato():
        run("gh", "auth", "setup-git")  # git usa l'accesso di gh: pull dei repo privati senza altre password
    if os.path.isdir(os.path.join(d, ".git")):
        codice, out = run("git", "-C", d, "pull", "-q", "--ff-only")
        return True, d, ("" if codice == 0 else "non aggiornato: " + out[:200])
    os.makedirs(os.path.dirname(d), exist_ok=True)
    if gh_collegato():
        codice, out = run_live("gh", "repo", "clone", repo, d, "--", "--progress")
    else:
        codice, out = run_live("git", "clone", "--progress", f"https://github.com/{repo}.git", d)
    return codice == 0, d, ("" if codice == 0 else out[-300:])


def config_progetto(d):
    """progetto.json + i plugin attivi in .claude/settings.json del repo."""
    c = leggi_json(os.path.join(d, ".claude", "progetto.json"), {})
    imp = leggi_json(os.path.join(d, ".claude", "settings.json"), {})
    plugin = list(c.get("plugin", [])) + [p for p, on in imp.get("enabledPlugins", {}).items() if on is True]
    c["plugin"] = list(dict.fromkeys(plugin))
    c.setdefault("nome", os.path.basename(d))
    if not c.get("stanza"):
        c["stanza"] = (leggi_json(os.path.join(d, ".claude", "talk.json"), {}) or {}).get("stanza")
    return c


def di_squadra(c):
    """Progetto di squadra (l'agenzia: ruolo, cartelle dello studio) = workflow unificati; altrimenti progetto
    singolo = solo la comunicazione su quel progetto, niente configurazione personale. `tipo` lo dice esplicito."""
    return c.get("tipo") == "squadra" if c.get("tipo") else bool(c.get("ruolo") or c.get("cartelle"))


def marketplace_del_progetto(c):
    m = {"claude-crew": CREW}
    m.update(c.get("marketplace", {}))
    serve = {p.split("@", 1)[1] for p in c["plugin"] if "@" in p}
    return {k: v for k, v in m.items() if k in serve or k in c.get("marketplace", {})}


def moduli_del_progetto(c):
    """Aggancio per l'indice dei moduli di S196 (skill e documenti per appartenenza): quando esisterà, qui si
    calcola la vista della persona e si scaricano solo i moduli cambiati. Oggi: la lista dichiarata, niente sync."""
    return c.get("moduli", [])


def hook_git(d):
    if os.path.isdir(os.path.join(d, ".githooks")):
        run("git", "-C", d, "config", "core.hooksPath", ".githooks")
        return True
    return None


# Nextcloud e Talk (tramite il talk.py del progetto, mai una copia qui)

def modulo_talk(d, c):
    p = os.path.join(d, c.get("talk") or "")
    if not c.get("talk") or not os.path.isfile(p):
        return None
    spec = importlib.util.spec_from_file_location("talk_" + re.sub(r"\W", "_", os.path.basename(d)), p)
    sys.dont_write_bytecode = True  # niente __pycache__ nel repo del progetto
    try:
        t = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(t)
    except Exception:  # un talk.py rotto non deve fermare la guida
        return None
    return t


def stanza_collegata(t, stanza):
    try:
        return t.conf(stanza or t.STANZA)
    except Exception:
        return None


def collega_stanza(d, c):
    args = [sys.executable, os.path.join(d, c["talk"]), "collega"]
    if c.get("stanza"):
        args.append(f"--stanza={c['stanza']}")
    return run(*args, cwd=d, vivo=True)[0] == 0


def cartelle_mancanti(t, conf, cartelle):
    """Le cartelle condivise del progetto che il tuo utente Nextcloud non vede (WebDAV, password per app)."""
    import base64
    auth = base64.b64encode(f"{conf['utente']}:{conf['password']}".encode()).decode()
    manca = []
    for x in cartelle:
        url = f"{t.SERVER}/remote.php/dav/files/{urllib.parse.quote(conf['utente'])}/{urllib.parse.quote(x)}/"
        req = urllib.request.Request(url, method="PROPFIND", headers={
            "Authorization": "Basic " + auth, "Depth": "0", "User-Agent": getattr(t, "AGENTE", "pleyades-cli/1.0")})
        try:
            urllib.request.urlopen(req, timeout=15).close()
        except urllib.error.HTTPError:
            manca.append(x)
        except OSError:
            return None  # rete giù: non si sa
    return manca


def app_nextcloud():
    if MAC:
        return os.path.isdir("/Applications/Nextcloud.app")
    if WIN:
        return any(os.path.isfile(os.path.join(os.environ.get(v, ""), "Nextcloud", "nextcloud.exe"))
                   for v in ("ProgramFiles", "ProgramFiles(x86)", "LOCALAPPDATA"))
    return ha("nextcloud")


NEXTCLOUD_RELEASE = "nextcloud-releases/desktop"
NEXTCLOUD_TEAM = "Developer ID Installer: Nextcloud GmbH (NKUJUXUJ3B)"  # dalla firma del pacchetto ufficiale, 28/10


def installa_nextcloud():
    """L'app Nextcloud ufficiale: Mac = .pkg delle release di Nextcloud, aperto solo se firmato dal team di Nextcloud e
    notarizzato da Apple (l'installer chiede «Continua/Installa»); Windows = winget. (ok, cosa fare)."""
    if WIN:
        ok = run("winget", "install", "-e", "--id", "Nextcloud.NextcloudDesktop", "--accept-package-agreements",
                 "--accept-source-agreements", timeout=900)[0] == 0
        if ok:
            segna_messo("Nextcloud.NextcloudDesktop")
        return ok, "" if ok else "scaricala da nextcloud.com/install («Desktop»)"
    if not MAC:
        return False, "installala con il gestore pacchetti (es. sudo apt install nextcloud-desktop)"
    try:
        url = next(u for n, u in release_file(NEXTCLOUD_RELEASE).items() if re.fullmatch(r"Nextcloud-[\d.]+\.pkg", n))
        pkg = os.path.join(CARTELLA, "Nextcloud.pkg")
        os.makedirs(CARTELLA, exist_ok=True)
        with open(pkg, "wb") as f:
            f.write(scarica(url, timeout=900))
    except (OSError, ValueError, StopIteration) as e:
        return False, f"download non riuscito ({e}): controlla internet"
    firma = run("pkgutil", "--check-signature", pkg)[1]
    if NEXTCLOUD_TEAM not in firma or "trusted by the Apple notary service" not in firma:
        os.remove(pkg)
        return False, "il pacchetto scaricato non ha la firma di Nextcloud: non lo apro (scaricala da nextcloud.com/install)"
    run("open", pkg)
    segna_messo("Nextcloud")
    return True, ""


# Le altre app native della suite (29/10, owner: «app native per tutti»): Talk sul computer, Calendario e Contatti
# del sistema (CalDAV/CardDAV), le app ufficiali sul telefono
TALK_RELEASE = "nextcloud-releases/talk-desktop"
TALK_MAC = "/Applications/Nextcloud Talk.app"
DAV_PROFILO = "org.pleyades.studio.dav"
APP_TELEFONO = [  # verificati 29/10: App Store (Nextcloud GmbH) e Google Play
    ("Nextcloud (file)", "https://apps.apple.com/app/id1125420102", "com.nextcloud.client"),
    ("Nextcloud Talk", "https://apps.apple.com/app/id1296825574", "com.nextcloud.talk2"),
    ("Nextcloud Notes", "https://apps.apple.com/app/id813973264", "it.niedermann.owncloud.notes"),
    ("Deck (solo Android)", None, "it.niedermann.nextcloud.deck.play"),
    ("DAVx⁵ (calendario, Android)", None, "at.bitfire.davdroid"),
]


def app_talk():
    if MAC:
        return os.path.isdir(TALK_MAC)
    if WIN:
        return run("winget", "list", "-e", "--id", "Nextcloud.Talk", "--accept-source-agreements")[0] == 0
    return True  # Linux: flatpak a mano, la guida non la propone


def installa_talk():
    """Nextcloud Talk per il computer: Mac = .dmg delle release, copiato in Applicazioni solo se firmato dal team di
    Nextcloud e notarizzato da Apple; Windows = winget. (ok, cosa fare)."""
    if WIN:
        ok = run("winget", "install", "-e", "--id", "Nextcloud.Talk", "--accept-package-agreements",
                 "--accept-source-agreements", timeout=900)[0] == 0
        if ok:
            segna_messo("Nextcloud.Talk")
        return ok, "" if ok else "scaricala da nextcloud.com/talk («Desktop»)"
    dmg = os.path.join(CARTELLA, "Talk.dmg")
    try:
        url = release_file(TALK_RELEASE)["Nextcloud.Talk-macos-universal.dmg"]
        os.makedirs(CARTELLA, exist_ok=True)
        with open(dmg, "wb") as f:
            f.write(scarica(url, timeout=900))
    except (OSError, ValueError, StopIteration) as e:
        return False, f"download non riuscito ({e}): controlla internet"
    disco = tempfile.mkdtemp(prefix="talk-")
    try:
        if run("hdiutil", "attach", "-nobrowse", "-readonly", "-mountpoint", disco, dmg)[0] != 0:
            return False, "il .dmg non si apre: scaricala da nextcloud.com/talk"
        app = os.path.join(disco, "Nextcloud Talk.app")
        firma = run("codesign", "-dv", app)[1] + run("spctl", "-a", "-vv", "-t", "exec", app)[1]
        if "TeamIdentifier=NKUJUXUJ3B" not in firma or "Notarized Developer ID" not in firma:
            return False, "l'app scaricata non ha la firma di Nextcloud: non la installo (scaricala da nextcloud.com/talk)"
        if run("ditto", app, TALK_MAC)[0] != 0:
            return False, "non riesco a copiarla in Applicazioni: apri ~/.crew/Talk.dmg e trascinala tu"
    finally:
        run("hdiutil", "detach", disco)
        if os.path.isdir(TALK_MAC) and os.path.isfile(dmg):
            os.remove(dmg)
    segna_messo("Talk")
    return True, ""


def profilo_dav_installato():
    return DAV_PROFILO in run("profiles", "list")[1]


def apri_profilo_dav(server, utente):
    """Calendario e Contatti del Mac collegati allo studio: profilo CalDAV + CardDAV SENZA password (la chiede
    Impostazioni di Sistema quando lo installi: una password per app nuova, mai scritta in un file)."""
    host = server.split("//")[-1].rstrip("/")
    principal = f"https://{host}/remote.php/dav/principals/users/{urllib.parse.quote(utente)}/"
    comune = {"PayloadVersion": 1, "PayloadOrganization": "Pleyades Studio"}

    def uid(x):
        return str(uuid.uuid5(uuid.NAMESPACE_DNS, f"{x}.{utente}.{host}")).upper()

    dav = [dict(comune, PayloadType="com.apple.caldav.account", PayloadIdentifier=DAV_PROFILO + ".caldav",
                PayloadUUID=uid("caldav"), PayloadDisplayName="Calendario dello studio",
                CalDAVAccountDescription="Pleyades Studio", CalDAVHostName=host, CalDAVPort=443, CalDAVUseSSL=True,
                CalDAVUsername=utente, CalDAVPrincipalURL=principal),
           dict(comune, PayloadType="com.apple.carddav.account", PayloadIdentifier=DAV_PROFILO + ".carddav",
                PayloadUUID=uid("carddav"), PayloadDisplayName="Contatti dello studio",
                CardDAVAccountDescription="Pleyades Studio", CardDAVHostName=host, CardDAVPort=443,
                CardDAVUseSSL=True, CardDAVUsername=utente, CardDAVPrincipalURL=principal)]
    profilo = dict(comune, PayloadType="Configuration", PayloadIdentifier=DAV_PROFILO, PayloadContent=dav,
                   PayloadUUID=uid("profilo"), PayloadDisplayName="Pleyades Studio: calendario e contatti",
                   PayloadScope="User")
    p = os.path.join(CARTELLA, "studio-calendario.mobileconfig")
    os.makedirs(CARTELLA, exist_ok=True)
    with open(p, "wb") as f:
        plistlib.dump(profilo, f)
    run("open", p)
    return p


def app_native(ui, t, conf):
    """Talk, Calendario/Contatti e app del telefono: ognuno chiesto una volta, saltato se c'è già."""
    if spento("app-talk"):
        pass
    elif (MAC or WIN) and not app_talk() and ui.conferma("Installo l'app Nextcloud Talk (chat e chiamate del team)?",
                                                         "Sì, installala", "Dopo"):
        with ui.attesa("scarico Nextcloud Talk ufficiale (circa 250 MB)"):
            ok, perche = installa_talk()
        ui.esito(Esito("app Nextcloud Talk", ok, perche, riprova=app_talk))
    elif MAC or WIN:
        ui.esito(Esito("app Nextcloud Talk", app_talk(), "pleyades-cli guida (la installa)"))
    if spento("calendario"):
        pass
    elif MAC and not profilo_dav_installato() and ui.conferma(
            "Collego Calendario e Contatti del Mac allo studio?", "Sì, collegali", "Dopo"):
        apri_profilo_dav(t.SERVER, conf["utente"])
        ui.fai("Impostazioni di Sistema → Generali → Gestione dispositivi → «Pleyades Studio: calendario e contatti» "
               "→ «Installa»; quando chiede la password, crea una password per app nuova (Nextcloud → Impostazioni "
               "personali → Sicurezza, nome: Calendario Mac)")
        ui.esito(Esito("Calendario e Contatti del Mac", profilo_dav_installato(), "installa il profilo come sopra",
                       riprova=profilo_dav_installato))
    elif MAC:
        ui.esito(Esito("Calendario e Contatti del Mac", True))
    if WIN:
        ui.info("Calendario su Windows: Outlook non legge CalDAV da solo; usa Thunderbird o il calendario nel browser.")
    ui.info(ui.c("2", "sul telefono (cerca il nome nello store o apri il link):"))
    for nome, ios, android in APP_TELEFONO:
        if ios:
            ui.link(nome + " · iPhone", ios)
        ui.link(nome + " · Android", f"https://play.google.com/store/apps/details?id={android}")
    ui.fai(f"iPhone, calendario e contatti: Impostazioni → App → Calendario → Account calendario → Aggiungi account → "
           f"Altro → «Aggiungi account CalDAV»: server {t.SERVER.split('//')[-1]}, utente {conf['utente']}, password "
           f"per app nuova; poi lo stesso con «Aggiungi account CardDAV» (Contatti). Android: DAVx⁵, stesso server.")


def link_progetto(t, conf, c, d):
    out = [("Cartella del progetto", d)]
    if not t:
        return out
    s = t.SERVER
    out += [("Studio (Nextcloud)", s), ("Dashboard", s + "/apps/dashboard/")]
    if conf and conf.get("stanza"):
        out.append((f"Talk · {c.get('stanza') or t.STANZA}", f"{s}/call/{conf['stanza']}"))
    for x in c.get("cartelle", []):
        out.append((f"Cartella «{x}»", f"{s}/apps/files/files?dir=" + urllib.parse.quote("/" + x)))
    return out


def scrivi_in_stanza(d, c, testo, stato=None):
    """stato=False/True: il messaggio di stato del computer (`talk.py stato`), modificato sul posto senza notifiche;
    True = è cambiato l'esito, se ne scrive uno nuovo. Un talk.py vecchio senza `stato` → messaggio normale."""
    dove = [f"--stanza={c['stanza']}"] if c.get("stanza") else []
    talk = os.path.join(d, c["talk"])
    if stato is not None and run(sys.executable, talk, "stato", testo, *dove, *(["--nuovo"] if stato else []), cwd=d)[0] == 0:
        return True
    return run(sys.executable, talk, "scrivi", testo, *dove, cwd=d)[0] == 0


# Versioni: `controlla --talk` le scrive in ogni stanza, `squadra` le confronta con l'ultima pubblicata

RE_CONTROLLO = re.compile(r"🔎 pleyades-cli controlla \((?P<sis>[^)]*)\): (?P<ok>\d+)/(?P<tot>\d+) a posto"
                          r"(?: · versioni: (?P<ver>[^·]*))?")


def sha7(dati):
    return hashlib.sha1(dati).hexdigest()[:7]


def versioni(d, c):
    """Questo computer per il progetto: comando (hash di crew.py), progetto (commit; * = modifiche o commit non
    pushati in più, sopra l'ultimo commit pubblicato che contiene; «studio» = copia dallo studio), marketplace (commit dei plugin installati del progetto)."""
    f = os.path.join(CARTELLA, "crew.py")
    v = {"cli": sha7(open(f if os.path.isfile(f) else __file__, "rb").read())}
    if os.path.isdir(os.path.join(d, ".git")):
        # il commit pubblicato contenuto qui (owner 30/10: chi ha commit non pushati è avanti, non indietro)
        testa = run("git", "-C", d, "merge-base", "HEAD", "@{u}")[1].strip()[:7] or \
            run("git", "-C", d, "rev-parse", "--short=7", "HEAD")[1].strip()
        sporco = run("git", "-C", d, "status", "--porcelain", "-uno")[1].strip() or \
            run("git", "-C", d, "rev-list", "@{u}..HEAD")[1].strip()
        v["progetto"] = testa + ("*" if sporco else "")
    else:
        v["progetto"] = "studio"
    inst = leggi_json(os.path.join(CASA, ".claude", "plugins", "installed_plugins.json"), {}).get("plugins", {})
    for mk in marketplace_del_progetto(c):
        x = [i[0].get("gitCommitSha", "")[:7] for p, i in inst.items() if p in c["plugin"] and p.endswith("@" + mk) and i]
        v[mk] = x[0] if x else "manca"
    a = versione_app_qui(app_di(c))
    if a:
        v["app"] = a
    return v


def riferimento(d, c, cli):
    """L'ultima versione pubblicata: crew.py su GitHub, il main del progetto, il main di ogni marketplace."""
    def remoto(*a):
        r = run("git", "ls-remote", *a, "HEAD", timeout=30)[1].split()
        return r[0][:7] if r else "?"
    v = {"cli": cli or "?"}
    v["progetto"] = remoto("--", run("git", "-C", d, "remote", "get-url", "origin")[1].strip()) \
        if os.path.isdir(os.path.join(d, ".git")) else "studio"
    for mk, repo in marketplace_del_progetto(c).items():
        v[mk] = remoto(f"https://github.com/{repo}.git")
    a = ultima_app(app_di(c))
    if a:
        v["app"] = a
    return v


def app_indietro(mia, ultima):
    """Solo più vecchia: una build di prova più nuova dell'ultima pubblicata non è indietro."""
    return bool(mia and ultima) and versione(mia) < versione(ultima)


# Studio (Nextcloud) senza GitHub: Login Flow v2 e WebDAV

AGENTE_STUDIO = f"pleyades-cli ({platform.system()})"  # il nome del dispositivo nella pagina «Sicurezza» di Nextcloud
STUDIO_DIR = os.path.join(CARTELLA, "studio")


def studio_url(x):
    x = (x or "").strip().rstrip("/")
    return x if not x or "://" in x else urllib.parse.urlunsplit(("https", x, "", "", ""))


def chiama(url, metodo="GET", dati=None, cred=None, intestazioni=None, timeout=30):
    h = {"User-Agent": AGENTE_STUDIO}  # Cloudflare blocca l'agente predefinito di Python (errore 1010)
    if cred:
        import base64
        h["Authorization"] = "Basic " + base64.b64encode(f"{cred['utente']}:{cred['password']}".encode()).decode()
    h.update(intestazioni or {})
    req = urllib.request.Request(url, data=dati, method=metodo, headers=h)
    with urllib.request.urlopen(req, timeout=timeout) as r:
        return r.read()


def inizia_accesso(server):
    """Login Flow v2: (pagina da aprire nel browser, dati per aspettare la risposta)."""
    r = json.loads(chiama(server + "/index.php/login/v2", "POST"))
    return r["login"], r["poll"]


def aspetta_accesso(poll, minuti=15):
    """{utente, password per app} quando la persona preme «Concedi accesso»; None se non arriva in tempo."""
    corpo = urllib.parse.urlencode({"token": poll["token"]}).encode()
    fine = time.time() + minuti * 60
    while time.time() < fine:
        try:
            d = json.loads(chiama(poll["endpoint"], "POST", corpo,
                                  intestazioni={"Content-Type": "application/x-www-form-urlencoded"}))
            return {"utente": d["loginName"], "password": d["appPassword"]}
        except urllib.error.HTTPError as e:
            if e.code != 404:  # 404 = non ancora concesso
                raise
        except (OSError, ValueError):
            pass
        time.sleep(2)
    return None


def _dav(server, cred, percorso=""):
    base = f"/remote.php/dav/files/{urllib.parse.quote(cred['utente'])}/"
    return server + base + urllib.parse.quote(percorso.strip("/")), urllib.parse.unquote(base)


def dav_elenco(server, cred, percorso=""):
    """[(nome, è_cartella)] del contenuto di `percorso` nei file dell'utente."""
    url, base = _dav(server, cred, percorso)
    xml = chiama(url.rstrip("/") + "/", "PROPFIND", b'<?xml version="1.0"?><d:propfind xmlns:d="DAV:"><d:prop>'
                 b'<d:resourcetype/></d:prop></d:propfind>', cred, {"Depth": "1", "Content-Type": "application/xml"})
    out, io_stesso = [], percorso.strip("/")
    for r in ET.fromstring(xml).findall("{DAV:}response"):
        rel = urllib.parse.unquote(r.findtext("{DAV:}href", "")).split(base, 1)[-1].strip("/")
        if rel == io_stesso:
            continue
        cartella = r.find(".//{DAV:}resourcetype/{DAV:}collection") is not None
        nome = rel.rsplit("/", 1)[-1]
        if nome_sicuro(nome):  # A129: `..` o `a\\b` dal server non escono dalla copia locale
            out.append((nome, cartella))
    return out


def nome_sicuro(nome):
    """Un pezzo di percorso arrivato da fuori (studio, server) usabile come nome di file locale."""
    return nome not in ("", ".", "..") and not re.search(r'[\\/:\x00]', nome)


def dav_leggi(server, cred, percorso):
    return chiama(_dav(server, cred, percorso)[0], cred=cred, timeout=120)


# L'allineamento come dato (owner 30/10): ogni computer scrive il suo file nella cartella `allineamento` di
# progetto.json; l'app Pleiadi e `squadra` leggono gli stessi file (schema: APP-PLEIADI.md → Dati dell'allineamento).
def privato_via(x):
    return (x or "").replace(CASA, "~")  # mai il percorso di casa (nome dell'utente del computer)


def scrivi_allineamento(d, c, esiti, v):
    """True se scritto, False se non serviva (uguale e recente), None se il progetto non lo chiede o lo studio non c'è."""
    cartella, t = c.get("allineamento"), modulo_talk(d, c)
    conf = cartella and t and stanza_collegata(t, c.get("stanza"))
    if not conf:
        return None
    dati = {"persona": conf["utente"], "sistema": platform.system(), "cli": v.get("cli", "?"),
            "versioni": {k: x.rstrip("*") for k, x in v.items() if k != "cli"},
            "avanti": v.get("progetto", "").endswith("*"), "accesi": accesi(),
            "esiti": [{"passo": passo_di(e.nome)["id"], "livello": e.livello, "nome": privato_via(e.nome),
                       "stato": "ok" if e.ok else "saltato" if e.saltato else "manca",
                       "azione": "" if e.ok or e.saltato else privato_via(e.cosa)[:200]} for e in esiti]}
    impronta = sha7(json.dumps(dati, sort_keys=True).encode())
    prima = stato().get("allineamento", {}).get(d, {})
    if prima.get("impronta") == impronta and time.time() - prima.get("t", 0) < 6 * 3600:
        return False  # niente scritture ogni ora: uguale e di meno di 6 ore (vale 24)
    dati["quando"] = datetime.datetime.now().astimezone().isoformat(timespec="seconds")
    server = t.SERVER
    try:
        try:
            chiama(_dav(server, conf, cartella)[0], "MKCOL", cred=conf)
        except urllib.error.HTTPError as e:
            if e.code != 405:  # 405 = c'è già
                raise
        chiama(_dav(server, conf, f"{cartella}/{conf['utente']}-{platform.system()}.json")[0], "PUT",
               json.dumps(dati, ensure_ascii=False, indent=1).encode(), conf, {"Content-Type": "application/json"})
    except (OSError, ValueError):
        return None
    salva_stato(allineamento={**stato().get("allineamento", {}), d: {"impronta": impronta, "t": time.time()}})
    return True


def leggi_allineamento(d, c):
    """{(persona, sistema): dati} dalla cartella `allineamento` del progetto; {} se non c'è o lo studio non risponde."""
    cartella, t = c.get("allineamento"), modulo_talk(d, c)
    conf = cartella and t and stanza_collegata(t, c.get("stanza"))
    out = {}
    if not conf:
        return out
    try:
        for nome, sotto in dav_elenco(t.SERVER, conf, cartella):
            if not sotto and nome.endswith(".json"):
                x = json.loads(dav_leggi(t.SERVER, conf, f"{cartella}/{nome}"))
                out[(x["persona"], x["sistema"])] = x
    except (OSError, ValueError, KeyError, ET.ParseError):
        pass
    return out


def progetti_studio(server, cred):
    """[(cartella, progetto.json)]: le cartelle condivise con te che sono progetti."""
    out = []
    for nome, cartella in dav_elenco(server, cred):
        if not cartella:
            continue
        try:
            out.append((nome, json.loads(dav_leggi(server, cred, f"{nome}/.claude/progetto.json"))))
        except (OSError, ValueError):
            pass
    return out


def dir_studio(cartella):
    return os.path.join(STUDIO_DIR, re.sub(r"[^a-z0-9]+", "-", cartella.lower()).strip("-"))


def scarica_cartella(server, cred, cartella, dest):
    """Copia locale di una cartella dello studio (sostituita tutta solo quando il download è completo)."""
    nuovo, file = dest + ".nuovo", []

    def giro(rel):
        for nome, sotto in dav_elenco(server, cred, f"{cartella}/{rel}"):
            (giro if sotto else file.append)(f"{rel}/{nome}".strip("/"))
    giro("")
    shutil.rmtree(nuovo, ignore_errors=True)
    for i, f in enumerate(file):
        live(i / max(1, len(file)), f"{i + 1}/{len(file)} file · {f.rsplit('/', 1)[-1]}")
        p = os.path.join(nuovo, *f.split("/"))
        if not all(map(nome_sicuro, f.split("/"))) or not os.path.realpath(p).startswith(os.path.realpath(nuovo) + os.sep):
            raise ValueError(f"nome di file non valido nello studio: {f!r}")
        os.makedirs(os.path.dirname(p), exist_ok=True)
        with open(p, "wb") as h:
            h.write(dav_leggi(server, cred, f"{cartella}/{f}"))
    if os.path.isdir(dest):
        shutil.rmtree(dest)  # solo la copia gestita da crew in ~/.crew/studio, mai file della persona
    os.replace(nuovo, dest)
    return len(file)


def salva_credenziali(t, cred):
    """Dove le salva `talk.py collega` (con il suo codice: portachiavi del sistema; prima un file solo tuo)."""
    if t.credenziali() != {"utente": cred["utente"], "password": cred["password"]}:  # anche una scaduta va sostituita
        if hasattr(t, "salva_credenziali"):
            t.salva_credenziali(cred["utente"], cred["password"])
        else:  # talk.py di prima del portachiavi
            t.scrivi_json(t.CONF, {**(t.leggi_json(t.CONF) or {}), "utente": cred["utente"], "password": cred["password"]})


def cartelle_progetti():
    """(etichetta, cartella) di ogni progetto su questo computer: repo clonati e copie dallo studio."""
    out = [(r, cartella_progetto(r)) for r in stato().get("progetti", [])]
    out += [(c, dir_studio(c)) for c in stato().get("studio_progetti", [])]
    return [(e, d) for e, d in out if os.path.isdir(d)]


# L'app di un progetto, in progetto.json. Una sola fonte per sistema: la release da cui l'app poi si aggiorna da sola
# (owner 31/10: con due fonti l'aggiornamento finiva in un'altra cartella e il collegamento apriva la vecchia).
# Mac: `"mac": {"url": "<.app.tar.gz della release>", "app": "<Nome>.app", "team": "<Team ID della firma>"}`.
# Windows: `"windows": {"manifesto": "<latest.json dell'updater>", "chiave": "<updater.pubkey di tauri.conf>" (o una lista),
# "app": "<productName>"}`: installer NSIS per l'utente (niente amministratore), solo con la firma degli aggiornamenti.

# L'app di base: da zero non c'è ancora un progetto (l'accesso allo studio arriva dal codice invito dell'app stessa),
# quindi `pleyades-cli app` e la guida installano questa; un progetto con "app" in progetto.json la sostituisce
APP_REPO = CREW.split("/")[0] + "/pleiadi-app"  # pubblico: da zero si scarica senza accesso
APP_RELEASE = "https://github.com" + f"/{APP_REPO}/releases/latest/download/"
APP_BASE = {"nome": "Pleiadi Studio",
            "windows": {"manifesto": APP_RELEASE + "latest.json",
                        "chiave": ["dW50cnVzdGVkIGNvbW1lbnQ6IG1pbmlzaWduIHB1YmxpYyBrZXk6IDA5RDYyOERGMTU1RTM0OUMKUldTY05GNFYzeWpXQ2FJQU1TT1gwQ2xvV0w3ZVNzUVlYVEZLQnZMMHNIRWtFQ3dGelV4Mm84Mk0K",
                                   "dW50cnVzdGVkIGNvbW1lbnQ6IG1pbmlzaWduIHB1YmxpYyBrZXk6IEU4MjFERURBRDdGQTQ5M0EKUldRNlNmclgydDRoNkFnVmcrRkFUa1AwMDQwSmJFMUtpb2NOR21pWndMYzNjSnZiTlg4SlA3eDYK"],  # vecchia: via dopo il passaggio (A127)
                        "app": "Pleiadi"},
            "mac": {"url": APP_RELEASE + "Pleiadi.app.tar.gz",
                    "app": "Pleiadi.app", "team": "4KLXZKJMRY"}}
# Le chiavi pubbliche della squadra: firmano l'app e gli aggiornamenti di crew.py e disinstalla.ps1 (tools/firma.py).
# Più chiavi = rotazione senza lasciare indietro nessuno (A127): la nuova si aggiunge, la vecchia esce dopo un giro.
CHIAVE_SQUADRA = APP_BASE["windows"]["chiave"]


def app_progetti(base=False):
    """[(cartella, config, app)] dei progetti su questo computer che dichiarano un'app; nessuno e base → APP_BASE."""
    out, visti = [], set()
    for _, d in cartelle_progetti():
        c = config_progetto(d)
        if c.get("app") and app_di(c)["nome"] not in visti:  # una volta per app, anche se più progetti la usano
            visti.add(app_di(c)["nome"])
            out.append((d, c, app_di(c)))
    return out or ([(None, {}, APP_BASE)] if base else [])


def app_di(c):
    """L'app del progetto; un sistema scritto alla vecchia (stringa, prima del 31/10) o mancante prende quello
    dell'app di base: sennò `auto` la saltava e quel computer restava con la copia vecchia (01/11, sanghez)."""
    a = c.get("app")
    if not (isinstance(a, dict) and a.get("nome")):
        return APP_BASE
    return {**APP_BASE, **{k: x for k, x in a.items() if k == "nome" or isinstance(x, dict)}}


def versione_app_qui(app):
    """La versione dell'app installata qui (Windows: dal suo installer; Mac: Info.plist), o None (Linux, non c'è,
    o solo una copia vecchia fuori dall'installer: allora `controlla` la dà da installare)."""
    try:
        if WIN and isinstance(app.get("windows"), dict):
            v = app_windows_installata(app["windows"]["app"], "DisplayVersion")
            return v if v and v != "?" else None
        if MAC and isinstance(app.get("mac"), dict):
            for base in (os.path.join(CASA, "Applications"), "/Applications"):
                pl = os.path.join(base, app["mac"]["app"], "Contents", "Info.plist")
                if os.path.isfile(pl):
                    with open(pl, "rb") as f:
                        return plistlib.load(f).get("CFBundleShortVersionString")
    except (OSError, ValueError, KeyError, plistlib.InvalidFileException):
        pass
    return None


def ultima_app(app):
    """L'ultima versione pubblicata dell'app (latest.json dell'updater, uguale per Mac e Windows), o None."""
    w = app.get("windows")
    try:
        return json.loads(scarica(w["manifesto"])).get("version") if isinstance(w, dict) else None
    except (OSError, ValueError, KeyError):
        return None


def installa_app(d, c, app, auto=False, presente=None):
    """`auto`: un'app già vista qui e poi disinstallata non si rimette da sola (owner 02/11): solo `pleyades-cli app`
    o la guida la reinstallano."""
    nome = app["nome"]
    presente = presente or app_presente
    viste = stato().get("app_viste", [])
    c_e = presente(app)
    if auto and not c_e and nome in viste:
        return Esito(f"app {nome}", True, saltato=True, nota=f"disinstallata da te: `{NOME_CLI} app` per rimetterla")
    if c_e and nome not in viste:
        salva_stato(app_viste=viste + [nome])
    if MAC and isinstance(app.get("mac"), dict):
        return installa_app_mac(app)
    if WIN and isinstance(app.get("windows"), dict):
        return installa_app_windows(app)
    return Esito(f"app {nome}", True, saltato=True, nota="nessuna versione per questo sistema")


def ed25519_ok(pk, firma, msg):
    """Verifica Ed25519 (RFC 8032) in Python puro: crew.py è un file solo, senza librerie da installare."""
    q, l = 2**255 - 19, 2**252 + 27742317777372353535851937790883648493
    d, radice = -121665 * pow(121666, q - 2, q) % q, pow(2, (q - 1) // 4, q)

    def piu(P, Q):
        (x1, y1, z1, t1), (x2, y2, z2, t2) = P, Q
        a, b = (y1 - x1) * (y2 - x2) % q, (y1 + x1) * (y2 + x2) % q
        c, e = 2 * t1 * t2 * d % q, 2 * z1 * z2 % q
        return ((b - a) * (e - c) % q, (e + c) * (b + a) % q, (e - c) * (e + c) % q, (b - a) * (b + a) % q)

    def per(P, n):
        R = (0, 1, 1, 0)
        while n:
            R, P, n = (piu(R, P) if n & 1 else R), piu(P, P), n >> 1
        return R

    def punto(b):
        y = int.from_bytes(b, "little")
        s, y = y >> 255, y & ((1 << 255) - 1)
        x2 = (y * y - 1) * pow(d * y * y + 1, q - 2, q) % q
        x = pow(x2, (q + 3) // 8, q)
        x = x if (x * x - x2) % q == 0 else x * radice % q
        if y >= q or (x * x - x2) % q or (x == 0 and s):
            return None
        return (q - x if x & 1 != s else x, y, 1, (q - x if x & 1 != s else x) * y % q)

    if len(pk) != 32 or len(firma) != 64:
        return False
    A, R, s = punto(pk), punto(firma[:32]), int.from_bytes(firma[32:], "little")
    if A is None or R is None or s >= l:
        return False
    G = punto((4 * pow(5, q - 2, q) % q).to_bytes(32, "little"))
    h = int.from_bytes(hashlib.sha512(firma[:32] + pk + msg).digest(), "little") % l
    P, Q = per(G, s), piu(R, per(A, h))
    return (P[0] * Q[2] - Q[0] * P[2]) % q == 0 and (P[1] * Q[2] - Q[1] * P[2]) % q == 0


def firma_aggiornamenti(chiave, firma, dati):
    """`dati` firmati con la chiave degli aggiornamenti di Tauri (minisign: chiave e firma in base64 del file .pub/.sig).
    La stessa verifica che l'app fa da sola a ogni aggiornamento: chi installa la prima volta non si fida di meno.
    `chiave` può essere una lista (rotazione, A127): basta una."""
    import base64
    if isinstance(chiave, (list, tuple)):
        return any(firma_aggiornamenti(c, firma, dati) for c in chiave)
    try:
        pk = base64.b64decode(base64.b64decode(chiave).decode().splitlines()[1])
        s = base64.b64decode(base64.b64decode(firma).decode().splitlines()[1])
    except (ValueError, IndexError, UnicodeDecodeError):
        return False
    if pk[:2] != b"Ed" or s[:2] not in (b"ED", b"Ed") or s[2:10] != pk[2:10]:
        return False
    return ed25519_ok(pk[10:], s[10:], hashlib.blake2b(dati).digest() if s[:2] == b"ED" else dati)


def app_windows_installata(nome, campo="InstallLocation"):
    """Cartella dell'app installata dal suo installer (chiave «Uninstall» dell'utente con DisplayName = nome), o None.
    campo="DisplayVersion": la sua versione."""
    import winreg
    base = r"Software\Microsoft\Windows\CurrentVersion\Uninstall"
    try:
        with winreg.OpenKey(winreg.HKEY_CURRENT_USER, base) as k:
            for i in range(winreg.QueryInfoKey(k)[0]):
                with winreg.OpenKey(k, winreg.EnumKey(k, i)) as s:
                    try:
                        if winreg.QueryValueEx(s, "DisplayName")[0] == nome:
                            return winreg.QueryValueEx(s, campo)[0].strip('"') or "?"
                    except OSError:
                        continue
    except OSError:
        pass
    return None


def togli_copia_vecchia(app, chiedi=None):
    """Fino al 31/10 l'app arrivava come zip dallo studio (Programs\\<nome>) o da crea-app-windows.sh
    (Programs\\<app>), con collegamenti suoi: fuori, se c'è, sennò Start e Desktop aprono quella e non l'aggiornata.
    L'installer mette l'app in LOCALAPPDATA\\<app>, mai sotto Programs, ma i suoi collegamenti hanno lo stesso nome:
    si tolgono solo quelli che puntano dentro una cartella vecchia.
    Cancella solo col sì di chi è al terminale (owner 02/11): senza terminale (`auto`) lascia tutto e lo dice.
    Torna la frase per la nota dell'esito, "" se non c'è niente. chiedi(domanda) -> bool: per i test."""
    progs = os.path.join(os.environ.get("LOCALAPPDATA", os.path.join(CASA, "AppData", "Local")), "Programs")
    vecchie = [os.path.join(progs, n) for n in dict.fromkeys(
        re.sub(r'[<>:"/\\|?*]', "", x).strip() for x in (app["nome"], app["windows"]["app"])) if n]
    segni = [v.lower().encode(c) for v in vecchie for c in ("utf-16-le", "mbcs" if WIN else "latin-1")]
    via = []
    for dove in (os.path.join(os.environ.get("APPDATA", ""), "Microsoft", "Windows", "Start Menu", "Programs"),
                 os.path.join(CASA, "Desktop"), os.path.join(CASA, "OneDrive", "Desktop")):
        try:
            nomi = [n for n in os.listdir(dove) if n.lower().endswith(".lnk")]
        except OSError:
            continue
        for n in nomi:
            try:
                with open(os.path.join(dove, n), "rb") as f:
                    if any(x in f.read(65536).lower() for x in segni):
                        via.append(os.path.join(dove, n))
            except OSError:
                pass
    vecchie = [v for v in vecchie if os.path.isdir(v)]
    if not (via or vecchie):
        return ""
    cosa = ", ".join([privato_via(v) for v in vecchie] + ([f"{len(via)} collegamenti"] if via else []))
    if not sys.stdin.isatty():
        return f"copia vecchia rimasta ({cosa}): `{NOME_CLI} app` dal terminale per toglierla"
    chiedi = chiedi or (lambda d: input(f"\n  ? {d} [s/N] ").strip().lower() in ("s", "si", "sì", "y", "yes"))
    if not chiedi(f"C'è una copia vecchia dell'app ({cosa}): la cancello?"):
        return f"copia vecchia lasciata ({cosa})"
    for x in via:
        try:
            os.remove(x)
        except OSError:
            pass
    for v in vecchie:
        shutil.rmtree(v, ignore_errors=True)
    return "tolta la copia vecchia"


def versione(v):
    return tuple(int(x) for x in re.findall(r"\d+", v or "")[:3])


def app_presente(app):
    if MAC and isinstance(app.get("mac"), dict):
        return any(os.path.isdir(os.path.join(c, app["mac"]["app"])) for c in (os.path.join(CASA, "Applications"),
                                                                               "/Applications"))
    if WIN and isinstance(app.get("windows"), dict):
        return bool(app_windows_installata(app["windows"]["app"]))
    return False


def installa_app_windows(app, scarica=scarica, installata=None, lancia=None, versione_installata=None):
    """Windows: l'installer della release (la stessa fonte e la stessa firma degli aggiornamenti dell'app), la prima
    volta o sopra una versione più vecchia dell'ultima: una copia di prima dell'aggiornamento automatico non si
    aggiornerebbe mai da sola (01/11, sanghez fermo alla 0.2.0). Scaricato qui e non dal browser: niente SmartScreen."""
    nome, w = app["nome"], app["windows"]
    installata = installata or (lambda: app_windows_installata(w["app"]))
    versione_installata = versione_installata or (lambda: app_windows_installata(w["app"], "DisplayVersion"))
    lancia = lancia or (lambda f: run(f, "/S", timeout=600)[0] == 0)
    gia = installata()
    try:
        m = json.loads(scarica(w["manifesto"]))
        p = m["platforms"]["windows-x86_64"]
        if gia and versione(versione_installata()) >= versione(m.get("version")):
            raise LookupError
        dati = scarica(p["url"], timeout=900)
    except LookupError:
        dati = None
    except (OSError, ValueError, KeyError) as e:
        if not gia:
            return Esito(f"app {nome}", False, f"download non riuscito ({e}): controlla internet e rilancia `pleyades-cli app`")
        dati = None
    if dati is None:
        vecchia = togli_copia_vecchia(app) if WIN else ""
        return Esito(f"app {nome}", True, saltato=True,
                     nota="installata, si aggiorna da sola" + (f"; {vecchia}" if vecchia else ""))
    if not firma_aggiornamenti(w["chiave"], p.get("signature", ""), dati):
        return Esito(f"app {nome}", False, "non ha la firma della squadra: non la installo (avvisa chi la pubblica)")
    tmp = tempfile.mkdtemp(prefix="app-")
    try:
        setup = os.path.join(tmp, "setup.exe")
        with open(setup, "wb") as f:
            f.write(dati)
        if not lancia(setup) or not installata():
            return Esito(f"app {nome}", False, "l'installazione non è andata: rilancia `pleyades-cli app`")
    finally:
        shutil.rmtree(tmp, ignore_errors=True)
    vecchia = togli_copia_vecchia(app) if WIN else ""
    return Esito(f"app {nome}", True, nota="è nel menu Start, si aggiorna da sola" + (f"; {vecchia}" if vecchia else ""))


def firma_del_team(app, team):
    """L'app è intatta e firmata con un certificato Apple della squadra `team` (Apple Development o Developer ID)."""
    req = f'=anchor apple generic and certificate leaf[subject.OU] = "{team}"'
    return run("codesign", "--verify", "--deep", "--strict", "-R" + req, app)[0] == 0


def installa_app_mac(app, scarica=scarica, cartelle=None, verifica=firma_del_team, ultima=None):
    """Mac: dalla release (la stessa fonte da cui l'app poi si aggiorna da sola), la prima volta o sopra una versione
    più vecchia dell'ultima (come Windows: una copia ferma non si aggiornava mai, 03/11 la 0.3.3), e solo se firmata
    dalla squadra. Scaricata qui e non dal browser: niente quarantena, Gatekeeper non la ferma (owner 31/10)."""
    nome, m = app["nome"], app["mac"]
    cartelle = cartelle or [os.path.join(CASA, "Applications"), "/Applications"]
    gia = next((c for c in cartelle if os.path.isdir(os.path.join(c, m["app"]))), None)
    if gia:
        try:
            with open(os.path.join(gia, m["app"], "Contents", "Info.plist"), "rb") as f:
                ora = plistlib.load(f).get("CFBundleShortVersionString")
        except (OSError, ValueError, plistlib.InvalidFileException):
            ora = None
        nuova = (ultima or (lambda: ultima_app(app)))()
        if not nuova or (ora and versione(ora) >= versione(nuova)):
            return Esito(f"app {nome}", True, saltato=True, nota="installata, si aggiorna da sola")
        cartelle = [gia]  # la vecchia si sostituisce dov'è, non se ne aggiunge una seconda
    tmp = tempfile.mkdtemp(prefix="app-")
    try:
        try:
            dati = scarica(m["url"], timeout=900)
        except OSError as e:
            return Esito(f"app {nome}", False, f"download non riuscito ({e}): controlla internet e rilancia `pleyades-cli app`")
        archivio, nuova = os.path.join(tmp, "app.tar.gz"), os.path.join(tmp, m["app"])
        with open(archivio, "wb") as f:
            f.write(dati)
        if run("tar", "-xzf", archivio, "-C", tmp)[0] != 0 or not os.path.isdir(nuova):
            return Esito(f"app {nome}", False, "archivio rovinato: rilancia `pleyades-cli app`")
        if not verifica(nuova, m["team"]):
            return Esito(f"app {nome}", False, "non ha la firma della squadra: non la installo (avvisa chi la pubblica)")
        os.makedirs(cartelle[0], exist_ok=True)
        dest = os.path.join(cartelle[0], m["app"])
        if os.path.isdir(dest):  # ditto sopra una .app la mescola con i file vecchi
            os.rename(dest, os.path.join(tmp, "vecchia.app"))
        if run("ditto", nuova, dest)[0] != 0:
            return Esito(f"app {nome}", False, f"non riesco a copiarla in {privato_via(cartelle[0])}: rilancia `pleyades-cli app`")
    finally:
        shutil.rmtree(tmp, ignore_errors=True)
    return Esito(f"app {nome}", True, nota=f"in {privato_via(cartelle[0])}: aprila da lì, poi si aggiorna da sola")


def app(ui):
    ui.titolo(f"{ui.nome} · app dei progetti")
    for d, c, x in app_progetti(base=True):
        ui.esito(installa_app(d, c, x))
    return 0 if all(e.ok for e in ui.esiti) else 1


def credenziali_note():
    for _, d in cartelle_progetti():
        t = modulo_talk(d, config_progetto(d))
        if t and t.credenziali():
            return t.credenziali()
    return accesso_studio()  # un progetto senza stanza: l'accesso dello studio sta nel portachiavi (A67)


# Portachiavi del sistema, gli stessi comandi di comune.py e pleiadi-cli-builder (qui copiati: crew.py è un file solo)
PORTACHIAVI_STUDIO = "pleyades-studio"  # la stessa voce di talk.py (PORTACHIAVI, account = utente): mai un secondo nome
VECCHIO_STUDIO = "Pleyades tools: studio"  # 998a321, 30/10: spostata sotto PORTACHIAVI_STUDIO alla prima lettura


def segreto(utente, valore=None, servizio=PORTACHIAVI_STUDIO, bersaglio=None):
    """La password per app dello studio di `utente` (utente@host): letta, o salvata se c'è `valore`. None/False se
    questo computer non ha un portachiavi usabile: allora l'accesso si rifà, mai in un file. bersaglio = il nome della
    voce su Windows, se un altro programma la legge con un nome suo (l'app: crate keyring, «utente.servizio»)."""
    try:
        if MAC:
            if valore is None:
                r = subprocess.run(["security", "find-generic-password", "-s", servizio, "-a", utente, "-w"],
                                   capture_output=True, text=True)
                return r.stdout.rstrip("\n") if r.returncode == 0 else None
            if any(x in valore + utente for x in '"\\\n'):
                return False
            cmd = f'add-generic-password -U -s "{servizio}" -a "{utente}" -w "{valore}"\n'
            r = subprocess.run(["security", "-i"], input=cmd, capture_output=True, text=True)  # mai negli argomenti
            return r.returncode == 0 and "error" not in (r.stdout + r.stderr).lower()
        if WIN:
            import ctypes
            from ctypes import wintypes

            class CRED(ctypes.Structure):
                _fields_ = [("Flags", wintypes.DWORD), ("Type", wintypes.DWORD), ("TargetName", wintypes.LPWSTR),
                            ("Comment", wintypes.LPWSTR), ("LastWritten", wintypes.FILETIME),
                            ("CredentialBlobSize", wintypes.DWORD), ("CredentialBlob", ctypes.POINTER(ctypes.c_char)),
                            ("Persist", wintypes.DWORD), ("AttributeCount", wintypes.DWORD),
                            ("Attributes", ctypes.c_void_p), ("TargetAlias", wintypes.LPWSTR),
                            ("UserName", wintypes.LPWSTR)]
            api, nome = ctypes.windll.advapi32, bersaglio or f"{servizio}:{utente}"
            if valore is None:
                pc = ctypes.POINTER(CRED)()
                if not api.CredReadW(nome, 1, 0, ctypes.byref(pc)):
                    return None
                try:
                    return ctypes.string_at(pc.contents.CredentialBlob, pc.contents.CredentialBlobSize).decode("utf-16-le")
                finally:
                    api.CredFree(pc)
            blob = valore.encode("utf-16-le")
            cr = CRED(Type=1, TargetName=nome, UserName=utente, Persist=2, CredentialBlobSize=len(blob),
                      CredentialBlob=ctypes.cast(ctypes.create_string_buffer(blob, len(blob)), ctypes.POINTER(ctypes.c_char)))
            return bool(api.CredWriteW(ctypes.byref(cr), 0))
        if not ha("secret-tool"):
            return None if valore is None else False
        if valore is None:
            r = subprocess.run(["secret-tool", "lookup", "service", servizio, "account", utente],
                               capture_output=True, text=True)
            return r.stdout.rstrip("\n") if r.returncode == 0 and r.stdout else None
        return subprocess.run(["secret-tool", "store", f"--label={servizio} ({utente})", "service",
                               servizio, "account", utente], input=valore, text=True,
                              capture_output=True).returncode == 0
    except (OSError, AttributeError, ValueError):
        return None if valore is None else False


def accesso_studio():
    """L'accesso salvato allo studio scelto (stato: indirizzo e utente; portachiavi: la password per app)."""
    s = stato()
    server, utente = s.get("studio"), s.get("studio_utente")
    if not (server and utente):
        return None
    pw = segreto(utente)
    if not pw:  # la voce col nome vecchio: copiata sotto quello giusto (la vecchia resta, innocua; si toglie a mano)
        pw = segreto(f"{utente}@{server.split('//')[-1]}", servizio=VECCHIO_STUDIO)
        if pw:
            segreto(utente, pw)
    return {"utente": utente, "password": pw} if pw else None


def salva_accesso_studio(server, cred):
    if accesso_studio() != cred and segreto(cred["utente"], cred["password"]):
        salva_stato(studio_utente=cred["utente"])


# Il codice d'invito (A67): la riga del messaggio d'invito lo porta nella variabile INVITO, mai negli argomenti (si
# leggono nell'elenco dei processi); main lo toglie subito dall'ambiente, così i programmi lanciati dopo non lo vedono.
# Mai stampato né salvato: vale una volta e dà l'accesso allo studio.
INVITO_FORMA = re.compile(r"[A-HJ-NP-Z2-9]{5}(?:-[A-HJ-NP-Z2-9]{5}){3}")  # pleiadi-app Inviti.php
INVITO = {}
INVITO_USATO = ("non vale più: ogni codice vale una volta sola, fino alla data scritta nell'invito. Se l'hai già usato su questo computer, "
                "rilancia `pleyades-cli`; altrimenti chiedine uno nuovo a chi ti ha invitato (app Pleiadi → Squadra → "
                "Invita) e incolla la riga nuova")


def prendi_invito():
    x = re.sub(r"\s", "", os.environ.pop("INVITO", "")).upper()
    if x:
        INVITO["codice"] = x if INVITO_FORMA.fullmatch(x) else ""


def nome_computer():
    """Come lo chiama l'app (accesso.rs): compare fra i dispositivi della persona nello studio."""
    if MAC:
        n = run("scutil", "--get", "ComputerName")[1].strip()
        if n:
            return n
    return os.environ.get("COMPUTERNAME") or platform.node() or "computer"


def riscatta_invito(server):
    """({utente, password, nome}, "") o (None, cosa fare). Lo stesso servizio dell'app: chi riscatta riceve una
    password per app a suo nome; lo studio non distingue un codice usato da uno scaduto (lo consuma alla lettura)."""
    codice = INVITO.pop("codice", "")
    if not codice:
        return None, "il codice d'invito non ha la forma giusta (4 gruppi di 5 lettere e numeri): ricopia la riga intera"
    corpo = urllib.parse.urlencode({"codice": codice, "dispositivo": nome_computer()}).encode()
    try:
        d = json.loads(chiama(server + "/ocs/v2.php/apps/pleiadi/api/v1/invito", "POST", corpo, intestazioni={
            "OCS-APIRequest": "true", "Accept": "application/json",
            "Content-Type": "application/x-www-form-urlencoded"}))["ocs"]["data"]
        return {"utente": d["utente"], "password": d["password"], "nome": d.get("nome") or d["utente"]}, ""
    except urllib.error.HTTPError as e:
        if e.code == 404:
            return None, f"il codice {INVITO_USATO}"
        if e.code == 429:
            return None, "troppi tentativi con codici sbagliati: aspetta qualche minuto e rilancia la stessa riga"
        return None, f"lo studio ha risposto {e.code}: rilancia la stessa riga fra poco; se si ripete, dillo a chi ti ha invitato"
    except (OSError, ValueError, KeyError, TypeError):
        return None, "lo studio non risponde: controlla internet e rilancia la stessa riga"


# L'app Pleiadi parla solo col suo studio (chat.rs SERVER) e tiene l'accesso dove lo legge accesso.rs: portachiavi
# «Pleiadi Studio» (Windows: voce «utente.Pleiadi Studio» del crate keyring) + accesso.txt nella sua cartella.
# Lo studio come impronta sha256 del nome: il repo è pubblico, l'indirizzo no.
APP_STUDIO_SHA, APP_PORTACHIAVI = "49c9755bfe5372fe72bbd986ad6347813c472787d7599842ad01a379b53b64ec", "Pleiadi Studio"


def accesso_app(server, cred):
    """Dà all'app l'accesso dell'invito, così si apre già collegata. None = non è lo studio dell'app (la password di
    uno studio non va mai a un altro) o sistema senza app."""
    u = urllib.parse.urlsplit(server)
    if u.scheme != "https" or hashlib.sha256(u.netloc.lower().encode()).hexdigest() != APP_STUDIO_SHA or not (MAC or WIN):
        return None
    u = cred["utente"]
    if not segreto(u, cred["password"], APP_PORTACHIAVI, bersaglio=f"{u}.{APP_PORTACHIAVI}"):
        return False
    d = os.path.join(os.environ.get("APPDATA", CASA), "Pleiadi") if WIN else os.path.join(CASA, ".config", "pleiadi")
    try:
        os.makedirs(d, exist_ok=True)
        with open(os.path.join(d, "accesso.txt"), "w", encoding="utf-8") as f:
            f.write(f"utente={u}\nnome={' '.join(cred['nome'].split())}\n")
    except OSError:
        return False
    return True


# Token (owner 30/10: il costo non deve crescere con membri, plugin e regole): misurato dai transcript di Claude Code
# di questo computer, mai stimato. Legge solo i numeri `usage`, mai il testo delle conversazioni.

def misura_token(giorni=7):
    """{sessioni, risposte, freddo, medio, oltre, lunghe} degli ultimi `giorni`, o None senza transcript.
    freddo = mediana del contesto alla prima risposta (avvio); medio = contesto medio per risposta; oltre = quota dei
    token letti da risposte oltre TETTO_CONTESTO; lunghe = sessioni che lo superano."""
    radice = os.path.join(os.environ.get("CLAUDE_CONFIG_DIR") or os.path.join(CASA, ".claude"), "projects")
    da = time.time() - giorni * 86400
    dal = datetime.datetime.fromtimestamp(da, datetime.timezone.utc).isoformat()[:19]
    viste, freddi, tutti, lunghe = set(), [], [], 0
    for cartella in (os.listdir(radice) if os.path.isdir(radice) else []):
        d = os.path.join(radice, cartella)
        if os.path.islink(d) or not os.path.isdir(d):  # un link a un altro progetto = le stesse sessioni due volte
            continue
        for f in os.listdir(d):
            p = os.path.join(d, f)
            if not f.endswith(".jsonl") or f in viste or os.path.getmtime(p) < da:
                continue
            viste.add(f)
            ctx = []
            with open(p, encoding="utf-8", errors="replace") as righe:
                for r in righe:
                    if '"usage"' not in r or '"assistant"' not in r:
                        continue
                    try:
                        x = json.loads(r)
                    except ValueError:
                        continue
                    if x.get("type") != "assistant" or x.get("isSidechain") or x.get("timestamp", "")[:19] < dal:
                        continue
                    u = (x.get("message") or {}).get("usage") or {}
                    n = sum(u.get(k) or 0 for k in ("input_tokens", "cache_read_input_tokens", "cache_creation_input_tokens"))
                    if n:
                        ctx.append(n)
            if ctx:
                freddi.append(ctx[0])
                tutti += ctx
                lunghe += max(ctx) > TETTO_CONTESTO
    if not tutti:
        return None
    return {"sessioni": len(freddi), "risposte": len(tutti), "freddo": sorted(freddi)[len(freddi) // 2],
            "medio": sum(tutti) // len(tutti), "oltre": round(sum(n for n in tutti if n > TETTO_CONTESTO) / sum(tutti), 2),
            "lunghe": lunghe, "giorni": giorni}


def token_del_giorno():
    """misura_token() tenuta un giorno in stato.json: `controlla` gira ogni ora, la misura legge MB di transcript."""
    t = stato().get("token", {})
    if time.time() - t.get("t", 0) > 86400:
        t = {"t": time.time(), "m": misura_token()}
        salva_stato(token=t)
    return t.get("m")


def compattazione():
    """Il tetto di compattazione scelto in ~/.claude/settings.json (None = quello del modello, fino a 1M)."""
    v = leggi_json(os.path.join(CASA, ".claude", "settings.json"), {}).get("autoCompactWindow")
    return v if isinstance(v, int) else None


def esiti_token(m):
    """Gli Esiti del budget per risposta (passo facoltativo «token»: mai rosso per la squadra, ma scritto nello studio)."""
    k = lambda n: f"{n // 1000}k"
    tetto = compattazione()
    out = [Esito(f"compattazione a {k(tetto or 1_000_000)}", bool(tetto) and tetto <= TETTO_CONTESTO,
                 f"`{NOME_CLI} aggiorna` la mette a {k(TETTO_CONTESTO)} (in ~/.claude/settings.json: autoCompactWindow)")]
    if m:
        dove = f"ultimi {m['giorni']} giorni, {m['sessioni']} sessioni"
        out.append(Esito("token all'avvio", m["freddo"] <= MAX_FREDDO,
                         f"{k(m['freddo'])} > {k(MAX_FREDDO)}: meno skill, plugin, connettori e CLAUDE.md caricati "
                         "(skill `organizza-claude`)", nota=f"{k(m['freddo'])} ({dove})"))
        out.append(Esito("token per risposta", m["medio"] <= MAX_MEDIO,
                         f"contesto medio {k(m['medio'])} > {k(MAX_MEDIO)}, {m['lunghe']} sessioni oltre "
                         f"{k(TETTO_CONTESTO)}: un argomento per sessione, poi /clear",
                         nota=f"{k(m['medio'])} di media ({dove})"))
    return out


# Il comando pleyades-cli stesso

def installa_comando(nome=NOME_CLI, alias=False):
    """~/.crew/crew.py + il comando `nome` in ~/.local/bin (nome.cmd su Windows), nel PATH."""
    os.makedirs(CARTELLA, exist_ok=True)
    qui, dest = os.path.abspath(__file__), os.path.join(CARTELLA, "crew.py")
    if os.path.normcase(qui) != os.path.normcase(dest):
        shutil.copy(qui, dest)
    os.makedirs(BIN, exist_ok=True)
    if WIN:
        with open(os.path.join(BIN, nome + ".cmd"), "w", encoding="utf-8") as f:
            f.write(f'@"{sys.executable}" "{dest}" %*\n')
        run("powershell", "-NoProfile", "-Command",
            "$p=[Environment]::GetEnvironmentVariable('Path','User'); $b=\"$HOME\\.local\\bin\"; "
            "if (($p -split ';') -notcontains $b) { [Environment]::SetEnvironmentVariable('Path', \"$p;$b\", 'User') }")
    else:
        lanc = os.path.join(BIN, nome)
        with open(lanc, "w", encoding="utf-8") as f:
            f.write(f'#!/bin/sh\nexec "{sys.executable}" "{dest}" "$@"\n')
        os.chmod(lanc, 0o755)
        riga = 'export PATH="$HOME/.local/bin:$PATH"'
        for rc in (".zshrc", ".bashrc") if MAC else (".bashrc",):
            p = os.path.join(CASA, rc)
            testo = open(p, encoding="utf-8").read() if os.path.exists(p) else ""
            if ".local/bin" not in testo:
                with open(p, "a", encoding="utf-8") as f:
                    f.write(f"\n# pleyades-cli: i comandi in ~/.local/bin (pleyades-cli, claude, gh)\n{riga}\n")
    if nome == NOME_CLI and not alias:
        installa_comando(ALIAS, alias=True)  # il nome corto, per chi lo usa spesso
    path_aggiornato()
    return ha(nome)


def scarica_firmato(nome):
    """Un file di claude-crew dall'ultimo commit di main, solo se ha la firma della squadra (`nome`.sig, chiave degli
    aggiornamenti dell'app; tools/firma.py). File e firma dallo stesso commit: la cache di raw.githubusercontent
    non li mescola. Chi entrasse nell'account GitHub non manda codice ai PC senza la chiave (A115, 09/11)."""
    testa = (run("git", "ls-remote", "--", "https://github.com" + f"/{CREW}.git", "refs/heads/main", timeout=30)[1].split()
             or [""])[0]
    if not re.fullmatch(r"[0-9a-f]{40}", testa):
        raise ValueError("non trovo l'ultimo commit di claude-crew")
    base = CREW_PY.rsplit("/", 2)[0] + f"/{testa}/"
    dati, firma = scarica(base + nome), scarica(base + nome + ".sig").decode().strip()
    if not firma_aggiornamenti(CHIAVE_SQUADRA, firma, dati):
        raise ValueError(f"{nome} senza la firma della squadra: tengo la versione di prima (avvisa il manutentore)")
    return dati


def versione_firmata(dati):
    """Numero di `# versione-firmata: N` di un file firmato (A128): dentro la firma, cresce a ogni versione nuova.
    Un file firmato più vecchio (anche dalla storia pubblica) non torna indietro sui PC; senza riga = 0."""
    m = re.search(rb"^# versione-firmata: (\d+)\s*$", dati or b"", re.M)
    return int(m.group(1)) if m else 0


def aggiorna_comando():
    """Scarica l'ultima crew.py; la sostituisce solo se è firmata dalla squadra ed è Python valido."""
    try:
        nuovo = scarica_firmato("crew.py")
        compile(nuovo, "crew.py", "exec")
    except (OSError, SyntaxError, ValueError) as e:
        return False, str(e)
    dest = os.path.join(CARTELLA, "crew.py")
    vecchio = open(dest, "rb").read() if os.path.exists(dest) else b""
    if vecchio and versione_firmata(nuovo) < versione_firmata(vecchio):
        return False, "su GitHub c'è una crew.py firmata ma più vecchia: tengo questa (avvisa il manutentore)"
    if nuovo == vecchio:
        os.utime(dest)  # «pleyades-cli aggiornato» guarda questa data: conta l'ultimo controllo, non l'ultimo cambio
        return True, "già all'ultima versione"
    os.makedirs(CARTELLA, exist_ok=True)
    with open(dest + ".tmp", "wb") as f:
        f.write(nuovo)
    os.replace(dest + ".tmp", dest)
    return True, "aggiornato"


VOCE_DIS = r"Software\Microsoft\Windows\CurrentVersion\Uninstall\PleyadesTools"
DIS_WIN = os.path.join(os.environ.get("LOCALAPPDATA", CASA), "Pleyades")  # disinstalla.ps1 della voce


def voce_disinstalla():
    """Windows: «Pleyades tools» in Impostazioni → App, che toglie tutto con disinstalla.ps1 anche se crew.py o Python
    non vanno più (owner 02/11). La scrive installa.ps1 per prima cosa; qui, a ogni `aggiorna`, per i PC di prima e
    per tenere lo script all'ultima versione."""
    if not WIN or casa_di_prova():
        return
    import winreg
    f = os.path.join(DIS_WIN, "disinstalla.ps1")
    try:
        nuovo = scarica_firmato("disinstalla.ps1")
        if os.path.isfile(f) and versione_firmata(nuovo) < versione_firmata(open(f, "rb").read()):
            nuovo = open(f, "rb").read()  # firmato ma più vecchio (A128): resta quello che c'è
        if not os.path.isfile(f) or open(f, "rb").read() != nuovo:
            os.makedirs(DIS_WIN, exist_ok=True)
            with open(f, "wb") as h:
                h.write(nuovo)
        # letto come UTF-8: `-File` o `& file` in Windows PowerShell 5.1 lo leggerebbe ANSI e le «» lo rompono
        cmd = f"powershell.exe -NoProfile -ExecutionPolicy Bypass -Command \"$env:PLEYADES_PAUSA='1'; iex ([IO.File]::ReadAllText({ps_testo(f)}))\""
        with winreg.CreateKey(winreg.HKEY_CURRENT_USER, VOCE_DIS) as k:
            for nome, v in (("DisplayName", "Pleyades tools"),
                            ("Publisher", "Pleyades Studio"), ("UninstallString", cmd), ("DisplayIcon", "powershell.exe"),
                            ("InstallLocation", CARTELLA)):
                winreg.SetValueEx(k, nome, 0, winreg.REG_SZ, v)
            for nome in ("NoModify", "NoRepair"):
                winreg.SetValueEx(k, nome, 0, winreg.REG_DWORD, 1)
    except (OSError, ValueError):
        pass


# Profilo del computer e plugin presi uno per volta (solo locale)

def lavoro():
    return stato().get("profilo") == "lavoro"


def kit_ruolo(d, c, *opz):
    """Lo script `ruolo` del progetto (progetto.json): il kit della persona in base al suo ruolo. (codice, testo)."""
    s = c.get("ruolo") and os.path.join(d, c["ruolo"])
    if not s or not os.path.isfile(s):
        return 1, ""
    return run(sys.executable, s, *opz, cwd=d, timeout=30)


def plugin_del_ruolo(d, c):
    """I plugin della crew che il ruolo chiede e che esistono davvero nel catalogo (mai altro)."""
    codice, out = kit_ruolo(d, c, "--plugin")
    cat = catalogo_crew()
    return [x for x in out.split() if codice == 0 and x.endswith("@claude-crew") and x.split("@")[0] in cat]


def mio_kit(ui):
    ui.intestazione("il mio kit")
    for x in (REGOLE_USO + "\n" + SPIEGA_APP_E_CLI).split("\n"):  # dalla guida al kit (A117: la guida finisce in una riga)
        ui.info(x.strip())
    for etichetta, d in cartelle_progetti():
        codice, out = kit_ruolo(d, config_progetto(d))
        if codice == 0 and out:
            print()
            for r in out.splitlines():
                ui.info(r)
    return 0


def catalogo_crew():
    """I plugin della crew (repo pubblico, controllato da check.sh: niente segreti né servizi privati)."""
    m = leggi_json(os.path.join(CASA, ".claude", "plugins", "marketplaces", "claude-crew", ".claude-plugin",
                                "marketplace.json"), {})
    return {p["name"]: p.get("description", "") for p in m.get("plugins", []) if "source" in p
            and str(p["source"]).startswith("./")}  # esclusi i plugin di terzi (esterni.json)


def prendi(nome, perche=""):
    if nome not in catalogo_crew():
        return False, "non è un plugin di Pleyades tools (elenco: `pleyades-cli prendi` senza nome)"
    codice, out = run("claude", "plugin", "install", f"{nome}@claude-crew")
    if codice != 0 and f"{nome}@claude-crew" not in plugin_installati():
        return False, out[-200:]
    presi = [x for x in stato().get("presi", []) if x["cosa"] != nome]
    presi.append({"cosa": nome, "quando": time.strftime("%Y-%m-%d"), "perche": perche})
    salva_stato(presi=presi)
    return True, ""


def togli(nome):
    presi = stato().get("presi", [])
    if not any(x["cosa"] == nome for x in presi):
        return False, "non l'hai preso con `pleyades-cli prendi` (quelli presi: `pleyades-cli controlla`)"
    codice, out = run("claude", "plugin", "uninstall", f"{nome}@claude-crew")
    salva_stato(presi=[x for x in presi if x["cosa"] != nome])
    return codice == 0 or f"{nome}@claude-crew" not in plugin_installati(), out[-200:]


def cantieri_aperti():
    """Le righe di `talk.py cantieri` del primo progetto collegato (operazioni in corso su risorse condivise)."""
    for _, d in cartelle_progetti():
        c = config_progetto(d)
        if c.get("talk") and os.path.isfile(os.path.join(d, c["talk"])):
            codice, out = run(sys.executable, os.path.join(d, c["talk"]), "cantieri", cwd=d, timeout=20)
            return out if codice == 0 else ""
    return ""


# ───────────────────────────── terminale (la sola parte che stampa) ─────────────────────────────

def tasto():
    """Un tasto senza Invio: "su", "giu", "invio" o il carattere. Ctrl+C esce come sempre."""
    if WIN:
        import msvcrt
        k = msvcrt.getwch()
        if k in ("\x00", "\xe0"):
            return {"H": "su", "P": "giu"}.get(msvcrt.getwch(), "")
    else:
        import termios, tty
        fd = sys.stdin.fileno()
        prima = termios.tcgetattr(fd)
        try:
            tty.setcbreak(fd, termios.TCSADRAIN)
            b = os.read(fd, 1)
            if b == b"\x1b":
                b += os.read(fd, 2)
            elif b and b[0] >= 0xC0:  # una lettera accentata è più byte (UTF-8)
                b += os.read(fd, 1 if b[0] < 0xE0 else 2 if b[0] < 0xF0 else 3)
            k = b.decode(errors="ignore")
        finally:
            termios.tcsetattr(fd, termios.TCSADRAIN, prima)
        k = {"\x1b[A": "su", "\x1bOA": "su", "\x1b[B": "giu", "\x1bOB": "giu"}.get(k, k)
    if k == "\x03":
        raise KeyboardInterrupt
    return "invio" if k in ("\r", "\n") else k


def taglia(t, w):
    return t if len(t) <= w else t[:w - 1] + "…"


class Terminale:
    """Righe normali: testo, esiti ✓ ✗, una scelta con le frecce (o il numero), una riga di avanzamento."""
    nome = NOME_CLI

    def __init__(self):
        self.colori = sys.stdout.isatty() and not os.environ.get("NO_COLOR") and os.environ.get("TERM") != "dumb"
        self.esiti, self.eof = [], False
        for s in (sys.stdout, sys.stderr):
            try:
                s.reconfigure(encoding="utf-8")
            except (AttributeError, ValueError):
                pass
        if not sys.stdin.isatty():  # risposte da pipe (PowerShell): UTF-8 col BOM in testa, non la code page di Windows
            try:
                sys.stdin.reconfigure(encoding="utf-8-sig", errors="replace")
            except (AttributeError, ValueError):
                pass
        if WIN and self.colori:  # colori ANSI nella console di Windows (VT)
            try:
                import ctypes
                k = ctypes.windll.kernel32
                h, m = k.GetStdHandle(-11), ctypes.c_uint32()
                self.colori = bool(k.GetConsoleMode(h, ctypes.byref(m)) and k.SetConsoleMode(h, m.value | 4))
            except (OSError, AttributeError):
                self.colori = False

    def c(self, codice, t):
        return f"\033[{codice}m{t}\033[0m" if self.colori else t

    def largo(self):
        return max(40, min(shutil.get_terminal_size((80, 24)).columns - 1, 100))

    def out(self, prima, t, colore=""):
        """`prima` + testo a capo dentro la finestra, allineato sotto il testo."""
        rientro = " " * len(re.sub(r"\x1b\[[0-9;]*m", "", prima))
        righe = [t] if "\033" in t else textwrap.wrap(t, self.largo() - len(rientro), break_on_hyphens=False,
                                                       break_long_words=False) or [""]
        for i, r in enumerate(righe):
            print((rientro if i else prima) + (self.c(colore, r) if colore else r), flush=True)

    def titolo(self, t):
        print()
        self.out("", t, "1")

    intestazione = titolo

    def passo(self, n, tot, t, spiega=""):
        print()
        self.out(f"{n}/{tot} ", t + (f" · {spiega}" if spiega else ""), "1")

    def info(self, t):
        self.out("  ", t)

    def fai(self, t):
        """Cosa deve fare la persona, con il nome esatto di pulsanti e menu."""
        for r in t.split("\n"):
            self.out("  → ", r)

    def link(self, nome, url):
        print(f"  {nome:<26} {url}")

    def esito(self, e):
        self.esiti.append(e)
        if e.ok or e.saltato:
            self.out("  " + self.c("32", "✓") + " ", e.nome + (f" · {e.nota}" if e.nota else ""))
            return e.ok
        self.out("  " + self.c("31", "✗") + " ", e.nome)
        if e.cosa:
            self.fai(e.cosa)
        for _ in range(3):  # mai all'infinito, e nessuno se non c'è chi risponde (28/10, Windows via Claude)
            if not (e.riprova and sys.stdin.isatty() and not self.eof
                    and self.conferma("Fatto?", "Riprova adesso", "Salta per ora")):
                break
            try:
                e.ok = bool(e.riprova())
            except Exception as x:  # un errore nel riprovare non ferma la guida
                self.fai(f"non ancora: {x}")
            print("  " + (self.c("32", "✓") + f" {e.nome}" if e.ok else self.c("31", "✗") + f" {e.nome} · ancora no"))
            if e.ok:
                break
        return e.ok

    def chiedi(self, domanda, base=""):
        print()
        self.out("? ", domanda + (f" [{base}]" if base else ""))
        try:
            return input("> " if sys.stdin.isatty() else "").strip() or base
        except EOFError:  # nessuno risponde (lanciato da Claude o da uno script): si va avanti con la scelta base
            self.eof = True
            return base

    def scegli(self, domanda, opzioni):
        """opzioni = [testo]; la prima è la consigliata. Torna l'indice. Frecce ↑↓ e Invio, o il numero."""
        if self.colori and sys.stdin.isatty():
            print()
            self.out("? ", domanda)
            try:
                return self._menu(opzioni)
            except (OSError, ImportError):
                pass  # niente tasti singoli (es. console strana): si ripiega sul numero
        else:
            print()
            self.out("? ", domanda)
        for i, o in enumerate(opzioni, 1):
            self.out(f"  {i}. ", o + ("  (consigliata)" if i == 1 else ""))
        while True:
            r = self.chiedi("Scrivi il numero e premi Invio:", "1")
            if r.isdigit() and 1 <= int(r) <= len(opzioni):
                return int(r) - 1

    def _menu(self, opzioni):
        sel, n, w = 0, len(opzioni), self.largo() - 7
        su = ""
        while True:
            print(su + "\n".join("\033[2K" + self.c("7" if i == sel else "0", f"  {i + 1}. {taglia(o, w)}")
                                 for i, o in enumerate(opzioni)), flush=True)
            su = f"\033[{n}F"  # torna su e riscrive le opzioni
            k = tasto()
            if k == "invio":
                return sel
            if k in ("su", "giu"):
                sel = (sel + (1 if k == "giu" else -1)) % n
            elif k.isdigit() and 1 <= int(k) <= n:
                sel = int(k) - 1

    def conferma(self, domanda, si="Sì", no="No"):
        return self.scegli(domanda, [si, no]) == 0

    def attesa(self, testo):
        return Attesa(self, testo)

    def riepilogo(self, minuti):
        ok, tot, manca, proposti = conta_esiti(self.esiti)
        self.titolo(f"{ok}/{tot} a posto · {minuti} min")
        for x in manca:
            self.out("  - ", x)
        if proposti:  # facoltativi: proposti, mai rossi
            self.info("puoi aggiungere: " + ", ".join(proposti))
        if manca:
            self.info(f"rilancia `{NOME_CLI}`: salta ciò che è già fatto")


class Attesa:
    """Una riga mentre un passo lungo lavora: testo, percentuale se si sa, secondi passati.
        with ui.attesa("scarico") as a:  a.avanza(0.4)"""
    def __init__(self, ui, testo):
        self.ui, self.testo, self.fine = ui, testo, threading.Event()
        self.frazione, self.inizio = None, time.time()

    def avanza(self, frazione=None, dettaglio=None):
        if frazione is not None:
            self.frazione = max(0.0, min(1.0, frazione))

    def gira(self):
        while not self.fine.wait(1):
            coda = (f" {self.frazione:.0%}" if self.frazione is not None else "") + f" {time.time() - self.inizio:.0f} s"
            print("\r  " + taglia(self.testo, self.ui.largo() - 14) + coda + "\033[K", end="", flush=True)

    def __enter__(self):
        LIVE.append(self)
        print(f"  {self.testo}…", end="" if self.ui.colori else "\n", flush=True)
        self.t = threading.Thread(target=self.gira, daemon=True)
        if self.ui.colori:
            self.t.start()
        return self

    def __exit__(self, *a):
        self.fine.set()
        LIVE.remove(self)
        if self.ui.colori:
            self.t.join()
            print("\r\033[K", end="", flush=True)


# ───────────────────────────── i passi della guida ─────────────────────────────

SPIEGA_GH = """GitHub ti fa alcune domande; rispondi così:
  · «Authenticate Git with your GitHub credentials?» → premi Invio (Yes)
  · compare un codice di 8 caratteri (es. ABCD-1234): copialo, poi premi Invio
  · si apre il browser: accedi (o premi «Create an account»), premi «Continue», incolla il codice,
    poi premi «Authorize github» e torna qui"""
SPIEGA_APP = """Serve una «password per app» di Nextcloud (non la tua password: una a parte, solo per questo computer):
  1. apri {s} e accedi con il tuo utente
  2. in alto a destra la tua foto → «Impostazioni personali» → a sinistra «Sicurezza»
  3. in fondo, «Nome dell'app»: scrivi Claude → premi «Crea nuova password per app»
  4. copia la password che compare e incollala qui sotto quando la chiede (non si vede mentre scrivi)"""


def passo_profilo(ui):
    if "profilo" not in stato():
        i = ui.scegli("Di chi è questo computer?",
                      ["Mio: preparo tutto ciò che serve ai miei progetti",
                       "Dell'azienda (lavoro): solo le regole comuni; il resto lo prendi tu, uno per volta"])
        salva_stato(profilo="lavoro" if i == 1 else "casa")
    if lavoro():
        ui.fai("Computer di lavoro: prima di installare qualcosa controlla le regole della tua azienda (policy IT)\n"
               "su programmi e servizi esterni. Qui installo solo Claude Code e le regole comuni;\n"
               "niente progetti, Talk o Nextcloud. Un plugin in più: `pleyades-cli prendi NOME`.")
        if ui.conferma("Le regole dell'azienda lo permettono?", "No, mi fermo qui", "Sì, continua"):
            return ui.esito(Esito("profilo lavoro", False, "rilancia `pleyades-cli` quando hai controllato"))
        return ui.esito(Esito("profilo: lavoro", True, nota="solo il minimo"))
    return ui.esito(Esito("profilo: casa", True, saltato=True, nota="cambia con `pleyades-cli profilo lavoro`"))


def passo_sistema(ui):
    if MAC and run("xcode-select", "-p")[0] != 0:
        run("xcode-select", "--install")
        return ui.esito(Esito("strumenti di Apple (git)", False, "si è aperta la finestra «Strumenti da riga di "
                              "comando»: premi «Installa» e aspetta la fine",
                              riprova=lambda: run("xcode-select", "-p")[0] == 0))
    if not ha("git"):
        cosa = ("in un'altra finestra di PowerShell: winget install --id Git.Git -e" if WIN
                else "in un altro terminale: sudo apt install git")
        return ui.esito(Esito("git", False, cosa, riprova=lambda: path_aggiornato() or ha("git")))
    return ui.esito(Esito(f"Python {platform.python_version()} e git", True))


def casa_di_prova():
    """HOME spostata (es. una prova in /tmp): diversa dalla casa vera dell'utente del sistema."""
    try:
        import pwd
        return os.path.realpath(CASA) != os.path.realpath(pwd.getpwuid(os.getuid()).pw_dir)
    except (ImportError, KeyError):
        return False


def claude_collegato():
    """Avvisi o righe in più prima del JSON (versione nuova, Windows lento al primo avvio) non vogliono dire «non
    collegato» (owner 28/10: login riuscito ma il controllo diceva di no): si cerca il JSON nell'output."""
    for _ in range(2):
        out = run("claude", "auth", "status", "--json", timeout=90)[1]
        m = re.search(r'"loggedIn"\s*:\s*(true|false)', out)
        if m:
            return m.group(1) == "true"
        if re.search(r"(?i)logged in|signed in", out) and not re.search(r"(?i)not (logged|signed) in", out):
            return True  # versione senza --json
    return False


SPIEGA_CLAUDE = """Accesso a Claude: serve un account Claude (claude.ai) con un abbonamento Pro o Max.
Si apre il browser: accedi (o crea l'account) e premi «Autorizza», poi torna qui."""


def passo_claude(ui):
    path_aggiornato()
    if ha("claude"):
        ui.esito(Esito("Claude Code", True, saltato=True, nota="già installato"))
    else:
        with ui.attesa("installo Claude Code dal sito ufficiale (claude.ai), 1-3 minuti"):
            ok, out = installa_claude()
        if not ui.esito(Esito("Claude Code", ok, "" if ok else "controlla internet"
                              + (f" (ultime righe: {out[-150:]})" if out else ""), riprova=lambda: installa_claude()[0])):
            return False
    if claude_collegato():
        return ui.esito(Esito("accesso a Claude", True, saltato=True, nota="già fatto"))
    if MAC and casa_di_prova():  # il Portachiavi sta nella casa vera: l'accesso non si salverebbe (login all'infinito)
        return ui.esito(Esito("accesso a Claude", True, saltato=True, nota="cartella di casa di prova: lo salto"))
    if SENZA_SCHERMO:  # niente browser qui: il link lungo non si apre né si copia bene da un terminale remoto
        return ui.esito(Esito("accesso a Claude", True, saltato=True,
                              nota="dopo: apri `claude` e scrivi /login (computer senza schermo)"))
    ui.fai(SPIEGA_CLAUDE)

    tentativi = [0]

    def accedi():
        tentativi[0] += 1
        if tentativi[0] > 2:  # accesso fatto ma non salvato: non farlo rifare all'infinito
            raise RuntimeError("l'accesso non si salva su questo computer: salta, poi apri `claude` e scrivi /login")
        run("claude", "auth", "login", vivo=True)
        return claude_collegato()
    si = ui.conferma("Accediamo a Claude?", "Sì, apri il browser", "Dopo") and not getattr(ui, "eof", False)
    ui.esito(Esito("accesso a Claude", si and accedi(), "accedi con il tuo account Claude", riprova=accedi))
    return True  # senza accesso la guida va avanti: lo chiede Claude la prima volta che si apre


def passo_github(ui):
    if gh_collegato():
        salva_stato(github=True)
        return ui.esito(Esito(f"GitHub come {gh_utente()}", True, saltato=True, nota="già collegato"))
    # chiesto a ogni guida finché non sei collegato: si può cambiare idea
    i = ui.scegli("Hai (o vuoi creare) un account GitHub? Serve per i progetti privati e per mandare modifiche.",
                  ["Sì, ho un account o lo creo adesso (gratis)",
                   "No, per ora senza: solo le cose pubbliche (puoi cambiare idea con `pleyades-cli guida`)"])
    if getattr(ui, "eof", False):  # nessuno risponde (script, Claude senza risposte): mai un accesso che aspetta per sempre
        return ui.esito(Esito("GitHub", True, saltato=True, nota=f"nessuno ha risposto: `{NOME_CLI} guida` per collegarlo"))
    salva_stato(github=(i == 0))
    if i != 0:
        return ui.esito(Esito("GitHub", True, saltato=True, nota="senza account: solo repo pubblici"))
    if not ha("gh"):
        with ui.attesa("installo GitHub CLI (cli.github.com), con checksum"):
            ok, out = installa_gh()
        if not ok:
            return ui.esito(Esito("GitHub CLI", False, f"{out}: scaricalo da cli.github.com e rilancia"))
    ui.fai(SPIEGA_GH)
    if ui.conferma("Colleghiamo GitHub?", "Sì, apri il browser", "Salta per ora"):
        run("gh", "auth", "login", "--hostname", "github.com", "--web", "--git-protocol", "https", vivo=True)
    def accedi():
        run("gh", "auth", "login", "--hostname", "github.com", "--web", "--git-protocol", "https", vivo=True)
        return gh_collegato()
    if not ui.esito(Esito("GitHub", gh_collegato(), "accesso non completato: rifai i passi qui sopra", riprova=accedi)):
        return False
    run("gh", "auth", "setup-git")  # git usa lo stesso accesso: repo privati e marketplace privati
    return ui.esito(Esito(f"GitHub come {gh_utente()}", True))


def passo_crew(ui):
    regole_crew(ui)
    return True if spento("comando") else passo_comando(ui)


def regole_crew(ui):
    impostazioni_utente()
    with ui.attesa("aggiungo le regole comuni a Claude Code"):
        manca, auto = assicura_plugin({"claude-crew": CREW}, ["regole@claude-crew"])
    ui.esito(Esito("regole comuni", not manca, "in Claude Code: /plugin install regole@claude-crew"))
    return ui.esito(Esito("aggiornamento automatico delle regole comuni", auto,
                          "in Claude Code: /plugin → «Marketplaces» → claude-crew → «Enable auto-update»"))


def passo_comando(ui):
    ok = installa_comando()
    return ui.esito(Esito("comando `pleyades-cli` (per la prossima volta)", ok,
                          "chiudi e riapri il terminale: poi `pleyades-cli` funziona da ogni cartella"))


def scegli_progetti(ui, richiesti):
    noti = list(dict.fromkeys(list(richiesti) + stato().get("progetti", [])))
    if not richiesti and gh_collegato():
        with ui.attesa("cerco su GitHub i progetti di cui fai parte"):
            trovati = progetti_github()
        nuovi = [r for r in trovati if r not in noti]
        for r in nuovi:
            if ui.conferma(f"Fai parte di {r}: lo preparo su questo computer?"):
                noti.append(r)
    if not noti and not richiesti:
        r = ui.chiedi("Ti hanno dato il nome di un progetto (es. PROPRIETARIO/NOME)? Scrivilo, o Invio per nessuno:")
        if "/" in r:
            noti.append(r.strip())
    return noti


SPIEGA_ACCESSO = """Accesso allo studio: si apre il browser su Nextcloud.
  1. se chiede un codice: scrivi la tua mail, poi incolla il codice che ti arriva
  2. «Accedi» con il tuo utente e la tua password (e il codice dell'app di verifica, se ce l'hai)
  3. premi «Concedi accesso»: la password per questo computer si salva da sola, non la vedi mai
  Se chiede di «confermare la password»: è la tua password di Nextcloud, non il codice della mail; non la ricordi →
  apri il link in una finestra in incognito e accedi da capo"""


def accedi_studio(ui, server):
    ui.fai(SPIEGA_ACCESSO)
    if not ui.conferma("Entriamo nello studio?", "Sì, apri il browser", "Salta per ora"):
        return None
    try:
        pagina, poll = inizia_accesso(server)
    except (OSError, ValueError, KeyError) as e:
        ui.esito(Esito("accesso allo studio", False, f"lo studio non risponde ({e}): controlla internet e rilancia"))
        return None
    if not casa_di_prova():  # una prova non apre il browser vero (test_guida, 30/10: pagine aperte all'owner)
        webbrowser.open(pagina)
    ui.info("Se il browser non si è aperto, apri tu questo link:")
    ui.link("Accesso allo studio", pagina)
    with ui.attesa("aspetto che premi «Concedi accesso» nel browser (fino a 15 min)"):
        cred = aspetta_accesso(poll)
    return cred


def passo_studio(ui):
    """I progetti condivisi nello studio. Torna [(etichetta, risultato di prepara)]."""
    if lavoro():
        return []
    s = stato()
    if "studio" not in s:
        x = ui.chiedi("Ti hanno dato l'indirizzo di uno studio Nextcloud (es. studio.nome.org)? Scrivilo, o Invio se no:")
        salva_stato(studio=studio_url(x))
    server = stato().get("studio")
    if not server:
        return []
    ui.titolo(f"Studio {server.split('//')[-1]}")
    cred = credenziali_note()
    if cred:  # password cambiata o accesso revocato = 401: si rifà «Concedi accesso», non a mano (28/10, luco)
        try:
            dav_elenco(server, cred)
        except urllib.error.HTTPError as e:
            if e.code == 401:
                ui.info("L'accesso salvato allo studio non vale più (password cambiata?): lo rifacciamo.")
                cred = None
        except (OSError, ValueError):
            pass
    if not cred and INVITO:  # con un accesso che vale già il codice non si consuma
        with ui.attesa("uso il codice d'invito"):
            nuovo, perche = riscatta_invito(server)
        if not ui.esito(Esito("invito per lo studio", bool(nuovo), perche,
                              nota=nuovo and f"entri come {nuovo['nome']}")):
            return []
        cred = {"utente": nuovo["utente"], "password": nuovo["password"]}
        a = accesso_app(server, nuovo)
        if a is not None:
            ui.esito(Esito("accesso per l'app Pleiadi", a, "l'app ti chiederà il codice: chiedine uno nuovo a chi ti "
                           "ha invitato", nota="si apre già collegata"))
    tieni = [cred or accedi_studio(ui, server)]

    def di_nuovo():
        tieni[0] = accedi_studio(ui, server)
        return tieni[0]
    if not ui.esito(Esito("accesso allo studio", bool(tieni[0]), "premi «Concedi accesso» nel browser; senza utente: "
                          "chiedilo a chi ti ha invitato", riprova=di_nuovo)):
        return []
    cred = tieni[0]
    salva_accesso_studio(server, cred)  # al prossimo giro (e ad `auto`) senza rifare «Concedi accesso»
    try:
        with ui.attesa("cerco i progetti condivisi con te"):
            trovati = progetti_studio(server, cred)
    except urllib.error.HTTPError as e:
        ui.esito(Esito("progetti dello studio", False, f"lo studio ha risposto {e.code}: rilancia `pleyades-cli`; se si ripete, "
                       "dillo a chi ti ha invitato"))
        return []
    if not trovati:
        ui.esito(Esito("progetti dello studio", True, saltato=True, nota="nessuno condiviso con te per ora"))
    out, copie = [], []
    for cartella, cfg in trovati:
        repo = cfg.get("repo")
        if repo and (os.path.isdir(os.path.join(cartella_progetto(repo), ".git")) or
                     (gh_collegato() and repo_accessibile(repo) == "si")):
            r = passo_progetto(ui, repo, cred)  # con GitHub: il repo vero, come sempre
            if r:
                out.append((repo, r))
                salva_stato(progetti=list(dict.fromkeys(stato().get("progetti", []) + [repo])))
            continue
        ui.titolo(f"Progetto {cfg.get('nome', cartella)} (dallo studio)")
        d = dir_studio(cartella)
        def scarica(cartella=cartella, d=d):
            with ui.attesa(f"scarico «{cartella}» dallo studio"):
                return scarica_cartella(server, cred, cartella, d)
        try:
            n = scarica()
        except (OSError, ValueError) as e:
            if not ui.esito(Esito(f"copia di «{cartella}»", False, f"download interrotto ({e}): controlla internet",
                                  riprova=scarica)):
                continue
            n = sum(len(f) for _, _, f in os.walk(d))
        ui.esito(Esito(f"copia di «{cartella}» in {d.replace(CASA, '~')}", True, nota=f"{n} file, sola lettura"))
        copie.append(cartella)
        out.append((cartella, prepara(ui, d, config_progetto(d), cartella, cred, studio=True)))
    if copie:
        salva_stato(studio_progetti=list(dict.fromkeys(stato().get("studio_progetti", []) + copie)))
    return out


def passo_progetto(ui, repo, cred=None):
    """Clone, plugin, hook, Talk, cartelle: un progetto dall'inizio a pronto. Torna (cartella, config, talk)."""
    ui.titolo(f"Progetto {repo}")
    acc = repo_accessibile(repo)
    if acc != "si" and not os.path.isdir(os.path.join(cartella_progetto(repo), ".git")):
        if acc == "rete":
            ui.esito(Esito(repo, False, "GitHub non risponde: controlla internet e rilancia `pleyades-cli`"))
        elif not gh_collegato():
            ui.esito(Esito(repo, False, "è privato: serve un account GitHub. Lancia `pleyades-cli completa`, scegli «Sì», poi "
                           "manda il tuo nome GitHub a chi ti ha invitato"))
        else:
            ui.esito(Esito(repo, False, f"non hai accesso: manda il tuo nome GitHub «{gh_utente()}» a chi ti ha "
                           "invitato; quando ti aggiunge, rilancia `pleyades-cli`: l'invito lo accetta da solo"))
        return None
    with ui.attesa("scarico il progetto"):
        ok, d, out = clona(repo)
    if not ui.esito(Esito(f"repo in {d.replace(CASA, '~')}", ok, out, nota=out)):
        return None
    return prepara(ui, d, config_progetto(d), repo, cred)


def vuoi(i):
    """Una parte su richiesta: con `completa` o col suo interruttore acceso (A119)."""
    return COMPLETO or i in (accesi() or [])


def prepara(ui, d, c, etichetta, cred=None, studio=False, passi=True):
    """Plugin, hook, Talk, cartelle e passi di un progetto già su questo computer (repo o copia dallo studio)."""
    mk = marketplace_del_progetto(c)
    locale = (leggi_json(os.path.join(d, ".claude-plugin", "marketplace.json"), {}) or {}).get("name")
    if studio and locale:
        mk[locale] = d  # marketplace locale: la copia dello studio al posto del repo GitHub
    if c["plugin"]:
        with ui.attesa("installo i plugin che il progetto chiede"):
            manca, auto = assicura_plugin(mk, c["plugin"])
        ui.esito(Esito(f"plugin del progetto ({len(c['plugin'])})", not manca,
                       "in Claude Code: /plugin install " + " ".join(manca)))
    ruolo = plugin_del_ruolo(d, c)
    if ruolo and not vuoi("ruolo"):  # proposte, non installate (A108): si accendono quando un lavoro le chiede
        ui.info(ui.c("2", f"skill del tuo ruolo, da prendere se servono: {', '.join(x.split('@')[0] for x in ruolo)} "
                          f"(`{NOME_CLI} completa`)"))
    elif ruolo:
        with ui.attesa("installo le skill del tuo ruolo") as a:
            manca, _ = assicura_plugin({"claude-crew": CREW}, ruolo)
        ui.esito(Esito(f"skill del tuo ruolo ({len(ruolo)})", not manca, "pleyades-cli aggiorna",
                       nota=", ".join(x.split("@")[0] for x in ruolo)))
    hook_git(d)  # automatici (A117): niente riga, ci sono e basta
    moduli_del_progetto(c)
    t = modulo_talk(d, c)
    conf = None
    if t and not spento("talk"):
        if cred:  # dallo studio, appena controllate: sostituiscono una password per app scaduta (Talk 401)
            salva_credenziali(t, cred)
        conf = stanza_collegata(t, c.get("stanza"))
        nome = c.get("stanza") or t.STANZA
        if not vuoi("talk"):  # su richiesta (A117): si collega da sola solo con un accesso già salvato, senza domande
            if not conf and (cred or t.credenziali()):
                collega_stanza(d, c)
                conf = stanza_collegata(t, c.get("stanza"))
            if conf:
                ui.esito(Esito(f"stanza Talk «{nome}»", True))
        else:
            if not conf:
                if not t.credenziali():
                    cred = cred or credenziali_note() or accedi_studio(ui, t.SERVER)
                    if cred:
                        salva_credenziali(t, cred)
                if t.credenziali():
                    collega_stanza(d, c)  # le credenziali ci sono: non chiede niente
                else:
                    ui.fai(SPIEGA_APP.format(s=t.SERVER) + "\nNon hai ancora un utente Nextcloud? Chiedilo a chi ti ha "
                           "invitato e rilancia `pleyades-cli` quando ce l'hai.")
                    if ui.conferma("Ti colleghi a mano?", "Sì, collegami", "Salta per ora"):
                        collega_stanza(d, c)
                conf = stanza_collegata(t, c.get("stanza"))
            ui.esito(Esito(f"stanza Talk «{nome}»", bool(conf), "ti richiede utente e password per app",
                           riprova=lambda: collega_stanza(d, c) or stanza_collegata(t, c.get("stanza"))))
            conf = stanza_collegata(t, c.get("stanza"))
            if conf and c.get("cartelle"):
                manca = cartelle_mancanti(t, conf, c["cartelle"])
                if manca is not None:
                    ui.esito(Esito("cartelle condivise del progetto", not manca,
                                   f"non vedi {', '.join(manca)}: chiedi a chi ti ha invitato di condividerle col tuo utente"))
                spunta = ", ".join(f"«{x}»" for x in c["cartelle"])
                cosa = f"apri Nextcloud, accedi con il tuo utente ({t.SERVER.split('//')[-1]}), poi spunta {spunta}"
                if vuoi("nextcloud") and not app_nextcloud() and ui.conferma("Installo l'app Nextcloud (sincronizza le cartelle del progetto)?",
                                                       "Sì, installala", "Dopo"):
                    with ui.attesa("scarico l'app Nextcloud ufficiale (circa 150 MB)"):
                        ok, perche = installa_nextcloud()
                    if ok and MAC:
                        ui.fai("Si è aperto l'installer di Apple: premi «Continua» e «Installa» (chiede la password del Mac)")
                    cosa = perche or cosa
                if vuoi("nextcloud"):
                    ui.esito(Esito("app Nextcloud sul computer", app_nextcloud(), cosa, riprova=app_nextcloud))
            if conf:
                app_native(ui, t, conf)
    if studio and c.get("proposte"):
        ui.fai(f"Questa è una copia di sola lettura: le tue proposte (skill, processi, modifiche) vanno nella cartella "
               f"«{c['proposte']}» dello studio; Claude le porta con la skill porta-proposte.")
    if passi and not studio and c.get("passi") and os.path.isfile(os.path.join(d, c["passi"])):
        ui.info(ui.c("2", f"passi propri del progetto ({c['passi']}):"))
        args = [sys.executable, os.path.join(d, c["passi"]), "--da-crew"]
        if conf:
            args.append(conf["utente"])
        ui.esito(Esito("passi del progetto", run(*args, cwd=d, vivo=True)[0] == 0, "fai ciò che chiede qui sopra",
                       riprova=lambda: run(*args, cwd=d, vivo=True)[0] == 0))
    return d, c, t, conf


def guida(ui, richiesti, solo_progetti=False):
    inizio = time.time()
    ui.intestazione("la guida da zero a pronto")
    ui.info("Faccio io quello che posso; quando serve te, te lo dico con →.")
    if solo_progetti and lavoro():
        ui.esito(Esito("progetti", False, "computer di lavoro: i progetti non si installano qui "
                       "(se è davvero tuo: `pleyades-cli profilo casa`)"))
        return 1
    if not solo_progetti:
        passi = [("Questo computer", "tuo o dell'azienda: decide cosa installo", passo_profilo),
                 ("Sistema", "controllo che ci siano Python e git", passo_sistema),
                 ("Claude Code", "il programma di Claude nel terminale", passo_claude),
                 ("GitHub", "dove stanno i progetti: con o senza account", passo_github),
                 ("Pleyades tools", "le regole comuni e il comando `pleyades-cli`", passo_crew)]
        if not vuoi("github"):  # su richiesta (A117): `pleyades-cli completa`; un repo privato lo chiede lui
            passi = [x for x in passi if x[2] is not passo_github]
        passi = [x for x in passi if not spento({passo_claude: "claude", passo_crew: "crew"}.get(x[2], ""))]  # A119
        for n, (t, spiega, f) in enumerate(passi, 1):
            ui.passo(n, len(passi) + 1, t, spiega)
            if not f(ui) and f in (passo_profilo, passo_sistema, passo_claude):
                ui.riepilogo(round((time.time() - inizio) / 60, 1))
                return 1
        if not lavoro():
            ui.passo(len(passi) + 1, len(passi) + 1, "Progetti", "i progetti di cui fai parte, con stanza e cartelle")
    pronti = []  # (etichetta, (cartella, config, talk, conf))
    if not solo_progetti:
        pronti += passo_studio(ui)
    fatti = {e for e, _ in pronti} | {r[1].get("repo") for _, r in pronti}  # copia dallo studio = quel repo
    scelti = [] if lavoro() else richiesti if solo_progetti else scegli_progetti(ui, richiesti)  # entra X = solo X
    for repo in ([] if lavoro() else [x for x in scelti if x not in fatti]):
        r = passo_progetto(ui, repo)
        if r:
            pronti.append((repo, r))
            salva_stato(progetti=list(dict.fromkeys(stato().get("progetti", []) + [repo])))
    for _, r in pronti:
        if r[1].get("comando"):
            installa_comando(r[1]["comando"])
    if not lavoro() and not solo_progetti:  # l'app del progetto, o quella di base: l'invito l'ha già collegata (A67)
        for d, c, x in app_progetti(base=True):
            ui.esito(Esito(f"app {x['nome']}", True, saltato=True, nota="casa di prova: niente download")
                     if casa_di_prova() else installa_app(d, c, x))
    for _, r in pronti:
        for x in r[1].get("dopo", []):
            ui.fai(x)
    if not lavoro() and not spento("auto"):  # da subito si allinea da solo, senza aspettare Claude
        ok, cosa = pianifica()
        # A126: detto chiaro cosa gira sul PC e come fermarlo
        ui.esito(Esito("aggiornamento automatico pianificato", ok, f"{cosa} → `{NOME_CLI} pianifica`",
                       nota=f"{cosa}: all'accesso e ogni ora aggiorna plugin e progetti; "
                            f"per fermarla `{NOME_CLI} pianifica --togli`"))
    minuti = round((time.time() - inizio) / 60, 1)
    ui.riepilogo(minuti)
    verdi, tot, manca, _ = conta_esiti(ui.esiti)  # chi aiuta vede subito cosa manca, senza chiederlo
    for etichetta, (d, c, t, conf) in pronti:
        if t and stanza_collegata(t, c.get("stanza")):
            scrivi_in_stanza(d, c, (f"🆕 pleyades-cli guida su {platform.system()}: {verdi}/{tot} a posto in "
                                    f"{minuti} min ({etichetta.split('/')[-1]})"
                                    + (" · manca: " + ", ".join(manca) if manca else ""))[:390])
    if pronti and not lavoro():  # il primo 🔎 con le versioni: `squadra` lo vede subito (28/10: luco «senza controllo»)
        subprocess.Popen([sys.executable, os.path.join(CARTELLA, "crew.py"), "auto", "--subito"], cwd=CASA,
                         stdin=subprocess.DEVNULL, stdout=open(LOG_AUTO, "w", encoding="utf-8"), stderr=subprocess.STDOUT,
                         env={**os.environ, "NO_COLOR": "1"}, **({"creationflags": 0x08000000 | 0x00000200} if WIN
                                                              else {"start_new_session": True}))
    primo = pronti[0][1][0] if pronti else CASA  # fine = una riga (A117); kit, link e il resto: dal menu
    ui.info(f"Adesso: {ui.c('1', 'claude')} nella cartella {primo.replace(CASA, '~')}. Su richiesta (GitHub, Talk, "
            f"Nextcloud, skill del ruolo): `{NOME_CLI} completa`; tutto il resto: `{NOME_CLI}`.")
    prima = not stato().get("guida_fatta")
    salva_stato(guida_fatta=True)
    primo_prompt = pronti[0][1][1].get("primo_prompt") if pronti else None
    if prima and primo_prompt and ha("claude") and ui.conferma(
            "Apro Claude qui? Finisce lui: le tue regole, il CLAUDE.md, la tua scheda", "Sì, apri Claude", "Dopo"):
        run("claude", primo_prompt, cwd=primo, vivo=True)  # la prima conversazione, già nella cartella giusta
    return 0 if verdi == len(ui.esiti) else 1


def completa(ui, richiesti):
    """La guida con anche i passi su richiesta (A117): GitHub, skill del ruolo, stanza Talk, cartelle e app Nextcloud,
    app Talk, Calendario."""
    global COMPLETO
    COMPLETO = True
    return guida(ui, richiesti)


def mostra_link(ui, d, c, t, conf):
    ui.info(ui.c("1", "Link (Cmd+clic su Mac, Ctrl+clic su Windows):"))
    for nome, url in link_progetto(t, conf, c, d):
        ui.link(nome, url)


def controlla(ui):
    path_aggiornato()
    ui.titolo(f"{ui.nome} · controllo (non installo niente)")
    ui.info(f"Profilo di questo computer: {stato().get('profilo', 'non scelto')}")
    ui.esito(Esito("git", ha("git"), "rilancia la riga di installazione"))
    ui.esito(Esito("Claude Code", ha("claude"), "rilancia `pleyades-cli guida`"))
    ui.esito(Esito("GitHub", gh_collegato(), "rilancia `pleyades-cli guida` (o va bene così se lavori senza account)",
                   saltato=not stato().get("github") and not gh_collegato()))
    inst = plugin_installati() if ha("claude") else ""
    if inst:
        ui.esito(Esito("regole comuni", "regole@claude-crew" in inst, "rilancia `pleyades-cli guida`"))
        for x in stato().get("presi", []):
            ui.esito(Esito(f"preso: {x['cosa']}", f"{x['cosa']}@claude-crew" in inst, f"crew prendi {x['cosa']}",
                           nota=f"dal {x['quando']}" + (f", {x['perche']}" if x.get("perche") else "")))
    for repo in stato().get("progetti", []):
        if not os.path.isdir(os.path.join(cartella_progetto(repo), ".git")):
            ui.esito(Esito(repo, False, f"rilancia `pleyades-cli entra {repo}`"))
    in_squadra = False
    for repo, d in cartelle_progetti():
        c = config_progetto(d)
        in_squadra = in_squadra or di_squadra(c)
        manca = [p for p in c["plugin"] if ha("claude") and p not in inst]
        ui.esito(Esito(f"{repo}: plugin", not manca, "pleyades-cli aggiorna"))
        t = modulo_talk(d, c)
        if t:
            ui.esito(Esito(f"{repo}: stanza Talk", bool(stanza_collegata(t, c.get("stanza"))), f"pleyades-cli entra {repo}"))
        ruolo = plugin_del_ruolo(d, c)
        if ruolo:
            manca = [p for p in ruolo if p not in inst]
            ui.esito(Esito(f"{repo}: skill del ruolo", not manca, "pleyades-cli aggiorna", nota=", ".join(manca)))
        codice, kit = kit_ruolo(d, c)
        if codice == 0 and kit:
            ui.esito(Esito(f"{repo}: scheda con Ambiti", "Nessuna scheda" not in kit and "da scegliere" not in kit,
                           "apri Claude nella cartella del progetto e chiedi «prepara la mia scheda»"))
        if c.get("cartelle"):
            ui.esito(Esito("app Nextcloud", app_nextcloud(), "pleyades-cli guida (la installa)"))
        if t and (MAC or WIN):
            ui.esito(Esito("app Nextcloud Talk", app_talk(), "pleyades-cli guida (la installa)"))
        if t and MAC:
            ui.esito(Esito("Calendario e Contatti del Mac", profilo_dav_installato(), "pleyades-cli guida (li collega)"))
    if MAC or WIN:  # obbligatoria (PASSI «app»): installata dal suo installer e non più vecchia dell'ultima
        for _, _, app in app_progetti(base=True):
            mia, ult = versione_app_qui(app), ultima_app(app)
            ui.esito(Esito(f"app {app['nome']}", bool(mia) and not app_indietro(mia, ult),
                           f"chiudi l'app, poi `{NOME_CLI} app`"
                           + (f" (qui {mia}, ultima {ult})" if mia else " (non c'è o è una copia vecchia)"),
                           nota=mia or ""))
    if ha("claude") and not lavoro():
        ui.esito(Esito("accesso a Claude", claude_collegato(), "apri `claude` e scrivi /login; se il login è già "
                       "riuscito: `claude auth status` nello stesso terminale e manda la risposta (senza email)"))
    if ha("claude") and not lavoro() and in_squadra:  # solo l'agenzia unifica i workflow; un progetto singolo no
        cm = os.path.join(CASA, ".claude", "CLAUDE.md")
        eccezione = "@~/claude-rules/" in (open(cm, encoding="utf-8").read() if os.path.isfile(cm) else "")
        ui.esito(Esito("regole personali (claude-personale)", os.path.isdir(os.path.join(CASA, "claude-personale")),
                       "in Claude Code: «configura il mio Claude»", saltato=eccezione,  # lo standard è claude-personale;
                       nota="claude-rules del manutentore" if eccezione else ""))  # claude-rules = il setup del manutentore
    eta = (time.time() - os.path.getmtime(os.path.join(CARTELLA, "crew.py"))) / 86400 \
        if os.path.isfile(os.path.join(CARTELLA, "crew.py")) else 99
    if not lavoro():
        ok, cosa = pianifica()
        ui.esito(Esito("aggiornamento automatico pianificato", ok, f"{cosa} → `{NOME_CLI} pianifica`", nota=cosa))
    ui.esito(Esito("pleyades-cli aggiornato", eta < 2, "pleyades-cli aggiorna", nota=f"{eta:.0f} giorni fa"))
    if ha("claude") and not lavoro():
        for e in esiti_token(token_del_giorno()):
            ui.esito(e)
    ui.riepilogo(0)
    if "--talk" in sys.argv:  # il riassunto in ogni stanza; `pleyades-cli squadra` confronta le versioni di tutti
        verdi, tot, manca, _ = conta_esiti(ui.esiti)  # i facoltativi non contano: chi li salta non è indietro
        testo = f"🔎 pleyades-cli controlla ({platform.system()}): {verdi}/{tot} a posto"
        dove = [d for _, d in cartelle_progetti()]
        qui = run("git", "rev-parse", "--show-toplevel")[1].strip()  # un progetto non ancora «entra»: quello aperto
        if not dove and qui and os.path.isfile(os.path.join(qui, ".claude", "progetto.json")):
            dove = [qui]
        scritti, uguali, inviati = 0, 0, stato().get("talk_inviati", {})
        for d in dove:
            c = config_progetto(d)
            if c.get("talk"):
                scrivi_allineamento(d, c, ui.esiti, versioni(d, c))
                v = " ".join(f"{k}={x}" for k, x in versioni(d, c).items())
                msg = (f"{testo} · versioni: {v}" + (" · manca: " + ", ".join(manca) if manca else ""))[:390]
                prima = inviati.get(d, {})
                if "--se-cambiato" in sys.argv and prima.get("msg") == msg and time.time() - prima.get("t", 0) < 3 * 86400:
                    uguali += 1  # già nella stanza e recente: squadra lo vede ancora
                    continue
                # cambiano solo le versioni (un push qualunque) → si modifica il messaggio di prima, senza notifiche
                esito = msg.split(" · versioni:")[0] + (" · manca: " + ", ".join(manca) if manca else "")
                if scrivi_in_stanza(d, c, msg, stato=prima.get("esito") != esito):
                    scritti += 1
                    inviati[d] = {"msg": msg, "esito": esito, "t": time.time()}
        salva_stato(talk_inviati=inviati)
        nota = (f"riassunto in {scritti} stanze" if scritti else "riassunto invariato, già nella stanza" if uguali else
                "nessuna stanza: `pleyades-cli entra PROPRIETARIO/REPO` o lancialo dalla cartella del progetto")
        ui.info(nota)
    return 0 if all(e.ok or e.saltato for e in ui.esiti) else 1


def solo_presenti(ultimi, persone):
    """Solo chi è ancora nella stanza (o il Claude di uno che c'è): chi è tolto dallo studio lascia messaggi e file
    d'allineamento, e restava «non allineato» per sempre (02/11, sette account eliminati)."""
    return {(n, s): x for (n, s), x in ultimi.items()
            if n in persone or (n.startswith("claude-") and n[len("claude-"):] in persone)}


def squadra(ui):
    """Chi del progetto è allineato: l'ultimo «🔎 controlla --talk» di ognuno nella stanza contro l'ultima versione."""
    filtro = ([x for x in sys.argv[2:] if not x.startswith("-")] or [""])[0]
    indietro, senza = [], []
    try:
        cli = sha7(scarica(CREW_PY))
    except (OSError, ValueError):
        cli = None
    for repo, d in cartelle_progetti():
        if filtro not in repo:
            continue
        c = config_progetto(d)
        t = modulo_talk(d, c)
        conf = t and stanza_collegata(t, c.get("stanza"))
        ui.titolo(f"{ui.nome} · squadra · {c['nome']}")
        if not conf:
            ui.esito(Esito("stanza Talk", False, f"pleyades-cli entra {repo}"))
            continue
        with ui.attesa("leggo la stanza e l'ultima versione"):
            rif = riferimento(d, c, cli)
            try:
                ultimi = {}  # (nome, sistema) → {ok, tot, v, ora, giorni_max}
                for m in t.messaggi(conf, 200):
                    r = RE_CONTROLLO.search(m.get("message", ""))
                    if r:  # il riassunto 🔎 nella stanza (chi non ha ancora la versione che scrive i file)
                        ultimi[(m.get("actorDisplayName") or "?", r.group("sis"))] = {
                            "ok": int(r.group("ok")), "tot": int(r.group("tot")), "giorni_max": 7,
                            "v": dict(x.split("=", 1) for x in (r.group("ver") or "").split() if "=" in x),
                            "ora": m.get("lastEditTimestamp") or m["timestamp"]}  # si aggiorna modificandolo
                gente = [p for p in t.api(conf, "GET", f"/v4/room/{conf['stanza']}/participants")
                         if p.get("actorType") == "users"]
                persone = {p.get("displayName") for p in gente}
                nomi = {p.get("actorId"): p.get("displayName") for p in gente}
                for (chi, sis), x in leggi_allineamento(d, c).items():  # i file dello studio vincono sulla stanza
                    obbl = [e for e in x.get("esiti", []) if e.get("livello") == "obbligatorio"]
                    ultimi[(nomi.get(chi, chi), sis)] = {
                        "ok": sum(e.get("stato") != "manca" for e in obbl), "tot": len(obbl), "giorni_max": 1,
                        "v": {"cli": x.get("cli", "?"), **x.get("versioni", {})}, "avanti": x.get("avanti"),
                        "ora": datetime.datetime.fromisoformat(x["quando"]).timestamp()}
                ultimi = solo_presenti(ultimi, persone)
            except Exception as e:  # rete giù o accesso scaduto: lo dice e passa al progetto dopo
                ultimi, persone = None, str(e)[:120]
        if ultimi is None:
            ui.esito(Esito("stanza Talk", False, f"rete o accesso: {persone}"))
            continue
        ui.info("ultima versione: " + " ".join(f"{k}={x}" for k, x in rif.items()))
        for (nome, sis), x in sorted(ultimi.items()):
            v, ora = x["v"], x["ora"]
            # app: chi non la manda (Linux, pleyades-cli vecchio) non è confrontato; l'app che manca la conta l'esito
            diverso = [f"{k}={v.get(k, '?')}" for k, y in rif.items()
                       if (app_indietro(v.get(k), y) if k == "app" else v.get(k, "").rstrip("*") != y)]
            giorni = (time.time() - ora) / 86400
            conta = f"{x['ok']}/{x['tot']}"
            ui.esito(Esito(f"{nome} ({sis})", not diverso and x["ok"] == x["tot"] and giorni < x["giorni_max"],
                           f"lì: pleyades-cli aggiorna, poi pleyades-cli controlla --talk · "
                           + (f"diverso: {' '.join(diverso)}" if diverso else conta)
                           + (f" · controllo di {giorni:.1f} giorni fa" if giorni >= x["giorni_max"] else ""),
                           nota=f"{conta} · {time.strftime('%d/%m %H:%M', time.localtime(ora))}"
                           + (" · lavoro non pubblicato" if x.get("avanti") or v.get("progetto", "").endswith("*")
                              else "")))
        fatti = {n for n, _ in ultimi}
        mai = sorted(persone - fatti - {n[len("claude-"):] for n in fatti if n.startswith("claude-")})  # il suo Claude
        indietro += [e.nome for e in ui.esiti if not e.ok and e.nome != "stanza Talk"]
        senza += [f"{n} in {c['nome']}" for n in mai]  # sennò l'avviso non dice in quale stanza
        if mai:
            ui.info("nella stanza, senza controllo: " + ", ".join(mai) + " (`pleyades-cli controlla --talk`)")
    if not filtro:  # il menu dice quanti sono indietro
        salva_stato(squadra={"t": time.time(), "indietro": sorted(set(indietro)), "senza": sorted(set(senza))})
    return 0 if all(e.ok or e.saltato for e in ui.esiti) else 1


def aggiorna(ui):
    ui.titolo(f"{ui.nome} · aggiorno ciò che c'è già")
    ok, cosa = aggiorna_comando()
    voce_disinstalla()
    ui.esito(Esito("comando pleyades-cli", ok, cosa, nota=cosa))
    server, cred = stato().get("studio"), credenziali_note()
    for cartella in ([] if lavoro() or not (server and cred) else stato().get("studio_progetti", [])):
        try:
            with ui.attesa(f"riallineo «{cartella}» dallo studio"):
                n = scarica_cartella(server, cred, cartella, dir_studio(cartella))
            ui.esito(Esito(f"copia di «{cartella}»", True, nota=f"{n} file"))
        except (OSError, ValueError) as e:
            ui.esito(Esito(f"copia di «{cartella}»", False, f"{e}: rilancia `pleyades-cli aggiorna`"))
    if ha("claude"):
        with ui.attesa("aggiorno i plugin"):
            codice, _ = run("claude", "plugin", "marketplace", "update")
        ui.esito(Esito("plugin (marketplace)", codice == 0, "in Claude Code: /plugin → «Marketplaces» → «Update»"))
        mk = {"claude-crew"} | {m for _, d in cartelle_progetti() for m in marketplace_del_progetto(config_progetto(d))}
        inst = leggi_json(os.path.join(CASA, ".claude", "plugins", "installed_plugins.json"), {}).get("plugins", {})
        tutti = [p for p in inst if p.split("@")[-1] in mk]
        ko = []
        with ui.attesa("porto i plugin all'ultima versione"):  # il catalogo da solo non li cambia (squadra)
            for i, p in enumerate(tutti):
                live(i / len(tutti), p)
                if run("claude", "plugin", "update", p)[0] != 0:
                    ko.append(p)
        ui.esito(Esito(f"plugin installati ({len(tutti)})", not ko, "/plugin update " + " ".join(ko),
                       nota="valgono dalla prossima sessione di Claude Code"))
    for repo in ([] if lavoro() else stato().get("progetti", [])):
        d = cartella_progetto(repo)
        if os.path.isdir(os.path.join(d, ".git")):
            ok, d, out = clona(repo)
            ui.esito(Esito(f"{repo}", ok and not out, f"{out[:150]} → apri Claude Code lì e scrivi «aggiorna il repo»"))
            c = config_progetto(d)
            if c["plugin"]:
                manca, _ = assicura_plugin(marketplace_del_progetto(c), c["plugin"])
                ui.esito(Esito(f"{repo}: plugin", not manca, "/plugin install " + " ".join(manca)))
    ui.riepilogo(0)
    return 0


def progetti(ui):
    ui.titolo(f"{ui.nome} · i tuoi progetti")
    elenco = cartelle_progetti()
    if not elenco:
        ui.info("Nessuno ancora: `pleyades-cli entra PROPRIETARIO/NOME` o `pleyades-cli guida`.")
    for repo, d in elenco:
        ui.info(f"{ui.c('1', repo)}  {config_progetto(d).get('nome', '')}  ·  {d.replace(CASA, '~')}")
    return 0


def link(ui):
    ui.titolo(f"{ui.nome} · link")
    for repo, d in cartelle_progetti():
        c = config_progetto(d)
        t = modulo_talk(d, c)
        ui.info(ui.c("1", repo))
        mostra_link(ui, d, c, t, stanza_collegata(t, c.get("stanza")) if t else None)
    return 0


def hook():
    """SessionStart: installa i plugin che il progetto aperto chiede e mancano; una riga, mai un errore."""
    d = os.environ.get("CLAUDE_PROJECT_DIR") or os.getcwd()
    if not os.path.isfile(os.path.join(d, ".claude", "progetto.json")) or not ha("claude"):
        return 0
    c = config_progetto(d)
    inst = plugin_installati()
    serve = [p for p in c["plugin"] if p not in inst]
    if serve:
        manca, _ = assicura_plugin(marketplace_del_progetto(c), serve)
        fatti = [p for p in serve if p not in manca]
        if fatti:
            print(f"pleyades-cli: installati i plugin del progetto {', '.join(fatti)} (validi dalla prossima sessione)")
    return 0


def teste_remote():
    """L'ultimo commit di ogni repo da cui arriva qualcosa (crew.py, progetti, marketplace): pochi `git ls-remote`."""
    url, nomi = set(), {CREW}
    for _, d in cartelle_progetti():
        c = config_progetto(d)
        if os.path.isdir(os.path.join(d, ".git")):
            url.add(run("git", "-C", d, "remote", "get-url", "origin")[1].strip())
        nomi |= set(marketplace_del_progetto(c).values())
    url |= {f"https://github.com/{repo}.git" for repo in nomi}
    with ThreadPoolExecutor(8) as ex:
        teste = ex.map(lambda r: (run("git", "ls-remote", "--", r, "HEAD", timeout=30)[1].split() or ["?"])[0][:7],
                       sorted(x for x in url if x))
    return " ".join(teste)


def auto(ui):
    """Hook d'avvio e attività pianificata (in background): tutti gli strumenti all'ultima versione prima di lavorare,
    poi il controllo nella stanza se è cambiato; l'esito resta in stato.json (`diagnosi`). L'attività gira ogni ora: senza commit nuovi da nessuna parte esce dopo pochi `ls-remote`."""
    ultimo = stato().get("auto", {})
    fa = time.time() - ultimo.get("t", 0)
    if "--leggero" in sys.argv and fa < 6 * 3600:
        t = teste_remote()
        if "?" not in t and t == ultimo.get("teste") and (ultimo.get("esito") == "ok" or fa < 1800):
            return 0  # niente di nuovo pubblicato (owner 28/10: allineamento in pochi minuti); un ✗ si riprova al giro dopo
    if "--leggero" not in sys.argv and time.time() - ultimo.get("t", 0) < (60 if "--subito" in sys.argv else 1800):
        return 0  # più sessioni aperte di seguito: una volta ogni mezz'ora basta; --subito = un push nella stanza
    blocco = os.path.join(CARTELLA, "auto.lock")  # attività + avvio di Claude insieme: i due `claude plugin` si pestano
    try:
        os.close(os.open(blocco, os.O_CREAT | os.O_EXCL | os.O_WRONLY))
    except FileExistsError:
        if time.time() - os.path.getmtime(blocco) < 900:
            return 0
        os.utime(blocco)  # rimasto da un giro interrotto
    try:
        return giro_auto(ui)
    finally:
        if os.path.exists(blocco):  # un giro ripreso dopo 15 minuti può averlo già tolto
            os.remove(blocco)


def giro_auto(ui):
    teste = teste_remote()  # prima del giro: un push arrivato durante il giro lo rifà quello dopo
    salva_stato(auto={"t": time.time(), "esito": "in corso"})
    aggiorna(ui)
    ko = conta_esiti(ui.esiti)[2]
    ui.esiti = []
    sys.argv += ["--talk", "--se-cambiato"]
    controlla(ui)
    ko += conta_esiti(ui.esiti)[2]
    ok, cosa = pianifica()
    if not ok:
        ko.append(f"attività pianificata ({cosa})")
    for d, c, x in app_progetti(base=True):  # installa se manca o (Windows) è indietro; poi si aggiorna da sola
        e = installa_app(d, c, x, auto=True)
        if not e.ok:
            ko.append(f"{e.nome} ({e.cosa})")
    salva_stato(auto={"t": time.time(), "esito": "ok" if not ko else "da sistemare: " + ", ".join(dict.fromkeys(ko)),
                      "teste": teste})
    ui.esiti = []
    squadra(ui)
    return 0


PIANO_WIN = 3  # versione dell'attività di Windows: cambiata qui → ogni PC la ricrea al primo `auto`


def xml_attivita(comando, argomenti):
    """L'attività di Windows con le impostazioni giuste: i default di `schtasks /SC MINUTE` (02/11, PC di sanghez
    indietro) la fermano a batteria e non la fanno mai partire lì, non recuperano i giri persi in standby e lasciano
    un giro appeso bloccare tutti i successivi per 72 ore. Qui: anche a batteria, all'accesso, subito dopo un giro
    perso, al massimo 20 minuti a giro."""
    from xml.sax.saxutils import escape
    # il SID: DOMINIO\\nome non sempre si risolve (WORKGROUP via ssh, account Microsoft) e l'attività non nasce
    sid = run("whoami", "/user", "/fo", "csv", "/nh")[1].strip().rsplit(",", 1)[-1].strip('"')
    utente = escape(sid if sid.startswith("S-1-") else os.environ.get("USERNAME", ""))
    return f"""<?xml version="1.0" encoding="UTF-16"?>
<Task version="1.2" xmlns="http://schemas.microsoft.com/windows/2004/02/mit/task">
  <RegistrationInfo><Description>Pleyades tools: pleyades-cli auto ogni ora (v{PIANO_WIN})</Description></RegistrationInfo>
  <Triggers>
    <LogonTrigger><Enabled>true</Enabled><UserId>{utente}</UserId><Delay>PT1M</Delay></LogonTrigger>
    <TimeTrigger><StartBoundary>2026-01-01T00:00:00</StartBoundary><Enabled>true</Enabled>
      <Repetition><Interval>PT1H</Interval><StopAtDurationEnd>false</StopAtDurationEnd></Repetition></TimeTrigger>
  </Triggers>
  <Principals><Principal id="Author"><UserId>{utente}</UserId><LogonType>InteractiveToken</LogonType>
    <RunLevel>LeastPrivilege</RunLevel></Principal></Principals>
  <Settings>
    <MultipleInstancesPolicy>IgnoreNew</MultipleInstancesPolicy>
    <DisallowStartIfOnBatteries>false</DisallowStartIfOnBatteries>
    <StopIfGoingOnBatteries>false</StopIfGoingOnBatteries>
    <StartWhenAvailable>true</StartWhenAvailable>
    <RunOnlyIfNetworkAvailable>false</RunOnlyIfNetworkAvailable>
    <IdleSettings><StopOnIdleEnd>false</StopOnIdleEnd><RestartOnIdle>false</RestartOnIdle></IdleSettings>
    <ExecutionTimeLimit>PT20M</ExecutionTimeLimit>
    <Enabled>true</Enabled>
  </Settings>
  <Actions Context="Author"><Exec><Command>{escape(comando)}</Command><Arguments>{escape(argomenti)}</Arguments></Exec></Actions>
</Task>
"""


def pianifica(togli=False, rimetti=False):
    """L'allineamento anche a Claude chiuso (owner 28/10: imposto, non affidato a chi riapre Claude): un'attività del
    sistema lancia `auto` all'accesso e ogni ora. Si rimette da sola a ogni `auto`, tranne dopo `--togli` (owner
    02/11): solo `pleyades-cli pianifica` (`rimetti`) la riattiva. Torna (ok, cosa)."""
    if togli or rimetti:
        salva_stato(pianifica_tolta=togli)
    elif stato().get("pianifica_tolta"):
        return True, f"tolta da te: `{NOME_CLI} pianifica` per rimetterla"
    if casa_di_prova():  # launchd, cron e schtasks sono dell'utente vero: una prova toglierebbe la sua (test_guida, 30/10)
        return True, "casa di prova: niente attività pianificata"
    if lavoro():
        return True, "computer di lavoro: niente attività pianificate"
    crew = os.path.join(CARTELLA, "crew.py")
    if WIN:
        pyw = os.path.join(os.path.dirname(sys.executable), "pythonw.exe")  # senza finestra
        prog, arg = pyw if os.path.isfile(pyw) else sys.executable, f'"{crew}" auto --leggero'
        if togli:
            return run("schtasks", "/Delete", "/TN", "Pleyades tools", "/F")[0] == 0, "tolta"
        # già giusta: questa versione delle impostazioni (i PC vecchi la rifanno) e lo stesso comando, che
        # schtasks mostra col programma senza virgolette
        if (stato().get("pianifica_win") == PIANO_WIN
                and f"{prog} {arg}" in run("schtasks", "/Query", "/TN", "Pleyades tools", "/V", "/FO", "LIST")[1]):
            return True, "attiva (Utilità di pianificazione, ogni ora)"
        xml = os.path.join(CARTELLA, "pianifica.xml")
        os.makedirs(CARTELLA, exist_ok=True)
        with open(xml, "w", encoding="utf-16") as f:
            f.write(xml_attivita(prog, arg))
        c, out = run("schtasks", "/Create", "/TN", "Pleyades tools", "/XML", xml, "/F")
        os.remove(xml)
        if c == 0:
            salva_stato(pianifica_win=PIANO_WIN)
        return c == 0, "attivata (Utilità di pianificazione, ogni ora)" if c == 0 else out[:200]
    if MAC:
        p = os.path.join(CASA, "Library", "LaunchAgents", PIANO + ".plist")
        dominio = f"gui/{os.getuid()}"
        dati = plistlib.dumps({
            "Label": PIANO, "ProgramArguments": [sys.executable, crew, "auto", "--leggero"], "RunAtLoad": True,
            "StartInterval": 3600, "ProcessType": "Background", "StandardOutPath": LOG_PIANO,
            "StandardErrorPath": LOG_PIANO, "EnvironmentVariables": {
                "PATH": f"{BIN}:/opt/homebrew/bin:/usr/local/bin:/usr/bin:/bin:/usr/sbin:/sbin", "NO_COLOR": "1"}})
        uguale = os.path.isfile(p) and open(p, "rb").read() == dati
        if uguale and not togli and run("launchctl", "print", f"{dominio}/{PIANO}")[0] == 0:
            return True, "attiva (launchd, ogni ora)"
        run("launchctl", "bootout", f"{dominio}/{PIANO}")
        if togli:
            if os.path.isfile(p):
                os.remove(p)
            return True, "tolta"
        os.makedirs(os.path.dirname(p), exist_ok=True)
        with open(p, "wb") as f:
            f.write(dati)
        c, out = run("launchctl", "bootstrap", dominio, p)
        return c == 0, "attivata (launchd, ogni ora)" if c == 0 else \
            (out.strip()[:200] or f"launchd non l'ha accettata (codice {c}): riprova dopo un riavvio del Mac")
    if not ha("crontab"):
        return False, f"manca crontab: fai partire `{NOME_CLI} auto` all'accesso"
    attuale = run("crontab", "-l")[1]
    riga = f'0 * * * * NO_COLOR=1 "{sys.executable}" "{crew}" auto --leggero >"{LOG_PIANO}" 2>&1'
    if not togli and riga in attuale:
        return True, "attiva (cron, ogni ora)"
    resto = [r for r in attuale.splitlines() if r.strip() and f'"{crew}" auto' not in r and not r.startswith("no crontab")]
    r = subprocess.run(["crontab", "-"], input="\n".join(resto + ([] if togli else [riga])) + "\n", text=True,
                       capture_output=True)
    return r.returncode == 0, ("tolta" if togli else "attivata (cron, ogni ora)") if r.returncode == 0 else r.stderr[:200]


def diagnosi(ui):
    """Per il Claude di chi è indietro (skill `ripara-allineamento`): tutto in una volta, senza cambiare niente; ogni ✗
    dice la causa probabile e il comando che la sistema."""
    ui.titolo(f"{ui.nome} · diagnosi dell'allineamento (non cambio niente)")
    ui.info(f"{platform.system()} {platform.release()} · python {platform.python_version()} · "
            f"comando: {shutil.which(NOME_CLI) or 'non nel PATH'} · claude: {shutil.which('claude') or 'non trovato'}")
    try:
        cli = sha7(scarica(CREW_PY))
    except (OSError, ValueError) as e:
        cli = None
        ui.esito(Esito("GitHub raggiungibile", False, f"rete, proxy o antivirus: {str(e)[:120]}"))
    f = os.path.join(CARTELLA, "crew.py")
    mio = sha7(open(f, "rb").read()) if os.path.isfile(f) else "manca"
    ui.esito(Esito("pleyades-cli", cli is None or mio == cli, f"`{NOME_CLI} aggiorna`; se resta uguale e il push è "
                   "di pochi minuti fa, GitHub serve ancora la versione vecchia (cache ~5 min): riprova fra poco",
                   nota=mio + (f", ultima {cli}" if cli and cli != mio else "")))
    a = stato().get("auto", {})
    esito, quando = a.get("esito", "mai partito"), a.get("t", 0)
    if esito == "in corso" and time.time() - quando > 900:
        esito = "interrotto (in corso da più di 15 minuti)"
    ui.esito(Esito("aggiornamento automatico (auto)", esito in ("ok", "in corso"),  # in corso da < 15 min: aspetta
                   f"{esito} → righe di auto.log sotto; si rifà a mano con `{NOME_CLI} auto --subito`; «mai partito» = "
                   "manca il plugin regole o il suo hook (Windows: serve python o python3 nel PATH)",
                   nota=time.strftime("%d/%m %H:%M", time.localtime(quando)) if quando else ""))
    if esito != "ok":
        righe = open(LOG_AUTO, encoding="utf-8", errors="replace").read().strip().splitlines() \
            if os.path.isfile(LOG_AUTO) else []
        for r in righe[-8:]:
            ui.info("auto.log │ " + r[:150])
        if not righe:  # 30/10: diagnosi rimandava a righe che non c'erano
            ui.info(f"auto.log vuoto: il giro non ha scritto errori; il perché è «{esito}» qui sopra")
    noti = leggi_json(os.path.join(CASA, ".claude", "plugins", "known_marketplaces.json"), {})
    for repo, d in cartelle_progetti():
        c = config_progetto(d)
        ui.titolo(repo)
        v, rif = versioni(d, c), riferimento(d, c, cli)
        p, r = v.get("progetto", ""), rif.get("progetto", "")
        if p.endswith("*"):
            n = len(run("git", "-C", d, "status", "--short", "-uno")[1].strip().splitlines())
            avanti = run("git", "-C", d, "rev-list", "--count", "@{u}..HEAD")[1].strip()
            ui.esito(Esito("progetto: modifiche non pubblicate", False,
                           f"{n} file modificati, {avanti or '?'} commit non pushati: commit + push (prima "
                           "`git pull --rebase`); push rifiutato da check.sh → leggi il suo messaggio, non saltarlo"))
        if p.rstrip("*") not in ("studio", r) and r != "?":
            ui.esito(Esito("progetto: dietro", False, f"`git -C {d} pull --ff-only` (o `{NOME_CLI} aggiorna`)",
                           nota=f"{p} → {r}"))
        elif not p.endswith("*"):
            ui.esito(Esito("progetto", True, nota=p))
        for mk in marketplace_del_progetto(c):
            loc = noti.get(mk, {}).get("installLocation", "")
            testa = run("git", "-C", loc, "rev-parse", "--short=7", "HEAD")[1].strip() if loc else ""
            mio_mk, ult = v.get(mk, "manca"), rif.get(mk, "?")
            if mio_mk == "manca":
                cosa = f"plugin di {mk} non installati: `{NOME_CLI} aggiorna` (o /plugin install …@{mk})"
            elif testa and testa != ult:
                cosa = f"catalogo fermo a {testa}: `claude plugin marketplace update {mk}`, poi `{NOME_CLI} aggiorna`"
            else:
                cosa = f"catalogo aggiornato, plugin no: `{NOME_CLI} aggiorna` (fa `claude plugin update` di ognuno)"
            ui.esito(Esito(f"plugin {mk}", ult in (mio_mk, "?"), cosa + "; poi riavvia Claude",
                           nota=mio_mk + ("" if noti.get(mk, {}).get("autoUpdate") else " · autoUpdate spento")))
        t = modulo_talk(d, c)
        if t:
            ui.esito(Esito("stanza Talk", bool(stanza_collegata(t, c.get("stanza"))), f"`{NOME_CLI} entra {repo}`"))
    sq = stato().get("squadra", {})
    if sq.get("t"):
        ui.info(f"squadra al {time.strftime('%d/%m %H:%M', time.localtime(sq['t']))}: indietro "
                f"{', '.join(sq.get('indietro', [])) or 'nessuno'}; senza controllo {', '.join(sq.get('senza', [])) or 'nessuno'}")
    ui.info("Plugin aggiornati = validi dalla prossima sessione: chiudi e riapri Claude. Tutto ✓ ma la squadra ti vede "
            f"indietro → `{NOME_CLI} controlla --talk` (il resoconto nella stanza è vecchio).")
    ui.riepilogo(0)
    return 0 if all(e.ok or e.saltato for e in ui.esiti) else 1


def menu(ui):
    voci = [("Controlla che sia tutto a posto", controlla), ("Aggiorna pleyades-cli, plugin e progetti", aggiorna),
            ("Il mio kit: skill, cosa leggere, a chi chiedere", mio_kit),
            ("I miei progetti", progetti), ("Entra in un nuovo progetto", None), ("I link", link),
            ("Aggiungi le cose su richiesta: GitHub, Talk, Nextcloud, skill del ruolo", lambda u: completa(u, [])),
            ("Rifai la guida da capo", lambda u: guida(u, []))]
    ui.intestazione("cosa c'è e cosa manca")
    if not lavoro():
        aperti = cantieri_aperti()
        if aperti and "nessun" not in aperti.lower():
            ui.titolo("Cantieri aperti (operazioni in corso)")
            for r in aperti.splitlines()[:6]:
                ui.info(r)
    codice = 0
    while True:  # si torna al menu dopo ogni cosa, finché non si sceglie «Esci»
        i = ui.scegli("Cosa vuoi fare?", [v[0] for v in voci] + ["Esci"])
        if i == len(voci):
            return codice
        if voci[i][1] is None:
            r = ui.chiedi("Nome del progetto (PROPRIETARIO/NOME, te lo dà chi ti ha invitato):")
            codice = guida(ui, [r], solo_progetti=True) if "/" in r else 1
        else:
            codice = voci[i][1](ui) or 0
        ui.esiti = []  # il riepilogo di ogni voce conta solo i suoi passi
        if not sys.stdin.isatty():
            return codice
        ui.chiedi(ui.c("2", "Invio per tornare al menu"))
        ui.intestazione("cosa c'è e cosa manca")


# --- Aspetto tolto il 22/12 (niente di non funzionale): resta solo come annullarlo dove c'è già ------------------
PAROLE_ROTELLA = ["Allineo le stelle", "Consulto le Pleiadi", "Accendo la nebulosa", "Traccio la rotta",
                  "Lucido le costellazioni"]


ITERM_GUID = "pleyades-pleiad-fire-red"


def file_windows_terminal():
    loc = os.environ.get("LOCALAPPDATA", "")
    return [os.path.join(loc, "Packages", f"Microsoft.WindowsTerminal{x}_8wekyb3d8bbwe", "LocalState", "settings.json")
            for x in ("", "Preview")] + [os.path.join(loc, "Microsoft", "Windows Terminal", "settings.json")]


def finestre_di_prima():
    """Windows: rimette i colori salvati in stato.json prima di cambiarli, e avvisa le app subito (niente riavvio)."""
    if not WIN:
        return False, "solo su Windows"
    import ctypes, winreg
    for chiave, nome, tipo, val in stato().get("finestre_prima") or []:
        with winreg.CreateKey(winreg.HKEY_CURRENT_USER, chiave) as k:
            if val is None:
                try:
                    winreg.DeleteValue(k, nome)
                except OSError:
                    pass
            else:
                winreg.SetValueEx(k, nome, 0, winreg.REG_BINARY if tipo == "binary" else winreg.REG_DWORD,
                                  bytes.fromhex(val) if tipo == "binary" else val)
    salva_stato(finestre_prima=None)
    for parola in ("ImmersiveColorSet", "WindowsThemeElement"):  # WM_SETTINGCHANGE a tutte le finestre
        ctypes.windll.user32.SendMessageTimeoutW(0xFFFF, 0x1A, 0, parola, 2, 3000, None)
    return True, "colori di Windows rimessi come prima"


# ───────────────────────────── disinstalla ─────────────────────────────
# owner 02/11: `pleyades-cli disinstalla [--prova]` toglie dal PC ciò che il setup ha messo, riconosciuto da come lo
# scrive questo file (stesse righe, stessi segni); mai programmi, repo, git config, plugin o claude-personale (tieni).

RC_PATH = ("# pleyades-cli: i comandi in ~/.local/bin (pleyades-cli, claude, gh)",
           'export PATH="$HOME/.local/bin:$PATH"')  # come le scrive installa_comando
RC_PROMPT = f"# prompt Pleiadi Studio (colori: {NOME_CLI} aspetto)"  # come lo scrivevano le versioni di prima del 22/12
RC_SALVASCHERMO = ("# >>> salvaschermo Pleiadi (pleyades-cli aspetto)", "# <<< salvaschermo Pleiadi")
SEGNO_STARSHIP = "# scritto da pleyades-cli aspetto"


def togli_righe(testo, commento, riga):
    """Le due righe che crew aggiunge in fondo a un file («\\n# commento\\nriga\\n»): tolte, il resto resta com'era."""
    return re.sub(rf"(?:^|\n){re.escape(commento)}\n{re.escape(riga)}(?:\n|$)", "", testo)


def comandi_crew():
    """I lanciatori in ~/.local/bin che aprono ~/.crew/crew.py (pleyades-cli, pley, il `comando` di un progetto)."""
    dest, tutti = f'"{os.path.join(CARTELLA, "crew.py")}"', []
    for n in sorted(os.listdir(BIN)) if os.path.isdir(BIN) else []:
        f = os.path.join(BIN, n)
        try:
            if os.path.isfile(f) and os.path.getsize(f) < 2000 and dest in open(f, encoding="utf-8", errors="replace").read():
                tutti.append(f)
        except OSError:
            pass
    return tutti


def cancella(percorsi):
    """File e cartelle di crew; torna ciò che resta. Windows: il .cmd che sta girando (e ciò che è in uso) lo toglie
    un `cmd` staccato dopo qualche secondo, a programma uscito (mai in una casa di prova: lì subito)."""
    dopo = []
    for p in percorsi:
        if WIN and p.lower().endswith(".cmd") and not casa_di_prova():
            dopo.append(p)
            continue
        if os.path.isdir(p):
            shutil.rmtree(p, ignore_errors=True)
        elif os.path.lexists(p):
            try:
                os.remove(p)
            except OSError:
                pass
        if os.path.lexists(p):
            dopo.append(p)
    if dopo and WIN and not casa_di_prova():
        togli = " & ".join(f'rmdir /s /q "{p}"' if os.path.isdir(p) else f'del /f /q "{p}"' for p in dopo)
        subprocess.Popen(f"cmd /c ping -n 4 localhost >nul & {togli}", creationflags=0x08000000 | 0x00000200, close_fds=True)
        return []
    return dopo


def togli_segreto(utente, servizio=PORTACHIAVI_STUDIO):
    """La voce del portachiavi scritta da `segreto` (stesso servizio e account)."""
    if MAC:
        return run("security", "delete-generic-password", "-s", servizio, "-a", utente)[0] == 0
    if WIN:
        try:
            import ctypes
            return bool(ctypes.windll.advapi32.CredDeleteW(f"{servizio}:{utente}", 1, 0))
        except (OSError, AttributeError):
            return False
    return ha("secret-tool") and run("secret-tool", "clear", "service", servizio, "account", utente)[0] == 0


def senza_scritte(s):
    """Senza le parole della rotella e la barra di stato che crew metteva fino al 22/12; quelle della persona restano."""
    if s.get("spinnerVerbs") == {"mode": "append", "verbs": PAROLE_ROTELLA}:
        del s["spinnerVerbs"]
    if "personale.py" in json.dumps(s.get("statusLine", "")):
        del s["statusLine"]


def senza_aspetto_claude(s):
    """Senza scritte e tema dello studio, solo se sono quelli di crew."""
    senza_scritte(s)
    if str(s.get("theme", "")).startswith("custom:tema-studio:"):
        del s["theme"]
    ep = s.get("enabledPlugins")
    if isinstance(ep, dict) and "tema-studio@claude-crew" in ep:
        del ep["tema-studio@claude-crew"]
        if not ep:
            del s["enabledPlugins"]
    return s


def senza_chiavi_crew(s):
    """~/.claude/settings.json senza le chiavi di impostazioni_utente e tema, solo se hanno ancora il valore di crew."""
    env = s.get("env")
    if isinstance(env, dict) and env.get("CLAUDE_CODE_PLUGIN_PREFER_HTTPS") == "1":
        del env["CLAUDE_CODE_PLUGIN_PREFER_HTTPS"]
        if not env:
            del s["env"]
    if s.get("autoCompactWindow") == TETTO_CONTESTO:
        del s["autoCompactWindow"]
    return senza_aspetto_claude(s)


def dis_pianifica(prova):
    crew = os.path.join(CARTELLA, "crew.py")
    if WIN:
        c = run("schtasks", "/Query", "/TN", "Pleyades tools")[0] == 0
    elif MAC:
        c = os.path.isfile(os.path.join(CASA, "Library", "LaunchAgents", PIANO + ".plist"))
    else:
        c = ha("crontab") and f'"{crew}" auto' in run("crontab", "-l")[1]
    if not c:
        return None
    dove = "Utilità di pianificazione «Pleyades tools»" if WIN else f"LaunchAgent {PIANO}" if MAC else "riga di cron"
    ok, cosa = (True, "") if prova else pianifica(togli=True)
    return Esito("disinstalla: attività pianificata", ok, cosa, nota=dove)


def dis_finestre(prova):
    if not (WIN and stato().get("finestre_prima")):
        return None
    ok, cosa = (True, "") if prova else finestre_di_prima()
    return Esito("disinstalla: colori di Windows", ok, cosa, nota="i colori di Windows di prima")


def dis_terminale(prova):
    fatto, nome = [], "Pleiad Fire Red"
    for f in file_windows_terminal() if WIN else []:
        if os.path.isfile(f + ".prima-di-crew"):
            fatto.append("Windows Terminal com'era (settings.json.prima-di-crew)")
            if not prova:
                os.replace(f + ".prima-di-crew", f)
    if MAC:
        if run("defaults", "read", "com.apple.Terminal", "Default Window Settings")[1].strip() == nome:
            fatto.append(f"Terminale: profilo predefinito «Basic» invece di «{nome}» (il profilo resta nell'elenco)")
            if prova:
                pass
            elif run("pgrep", "-x", "Terminal")[0] == 0:  # aperto: le preferenze le riscrive lui, si chiede a lui
                run("osascript", "-e", 'tell application "Terminal" to set default settings to settings set "Basic"',
                    "-e", 'tell application "Terminal" to set startup settings to settings set "Basic"')
            else:
                for k in ("Default Window Settings", "Startup Window Settings"):
                    run("defaults", "write", "com.apple.Terminal", k, "Basic")
        dyn = os.path.join(CASA, "Library", "Application Support", "iTerm2", "DynamicProfiles", "pleyades.json")
        if os.path.isfile(dyn):
            fatto.append(f"iTerm2: profilo «{nome}» tolto")
            if not prova:
                os.remove(dyn)
                dom = "com.googlecode.iterm2"
                if run("defaults", "read", dom, "Default Bookmark Guid")[1].strip() == ITERM_GUID:
                    run("defaults", "delete", dom, "Default Bookmark Guid")
                if run("defaults", "read", dom, "TabStyleWithAutomaticOption")[1].strip() == "5":  # quello di tema_iterm
                    run("defaults", "delete", dom, "TabStyleWithAutomaticOption")
    return Esito("disinstalla: terminale", True, nota="; ".join(fatto)) if fatto else None


def dis_claude(prova):
    p = os.path.join(CASA, ".claude", "settings.json")
    s = leggi_json(p)
    if not isinstance(s, dict):
        return None
    prima = json.dumps(s, sort_keys=True)
    s = senza_chiavi_crew(s)
    copia = os.path.exists(p + ".prima-di-crew")
    if json.dumps(s, sort_keys=True) == prima and not copia:
        return None
    # la copia .prima-di-crew non torna al suo posto: è di prima del primo giro di crew e perderebbe i plugin e le
    # scelte venute dopo; tolte solo le chiavi di crew, la copia va via
    if not prova:
        if s:
            scrivi_json(p, s)
        else:
            os.remove(p)
        if copia:
            os.remove(p + ".prima-di-crew")
    return Esito("disinstalla: impostazioni di Claude", True,
                 nota="tolte le chiavi di crew da ~/.claude/settings.json (HTTPS, compattazione, tema, rotella)")


def togli_aspetto(ui):
    """`pleyades-cli aspetto --togli`: annulla tutto ciò che le versioni di prima hanno colorato su questo computer."""
    fatto = note(dis_terminale(False), dis_prompt(False), dis_finestre(False))
    p = os.path.join(CASA, ".claude", "settings.json")
    s = leggi_json(p)
    if isinstance(s, dict):
        prima = json.dumps(s, sort_keys=True)
        if json.dumps(senza_aspetto_claude(s), sort_keys=True) != prima:
            scrivi_json(p, s)
            fatto.append("tema e parole di Claude")
    salva_stato(terminale_messo=None, aspetto=None)
    ui.esito(Esito("aspetto tolto", True, nota="; ".join(fatto) or "non c'era niente da togliere"))
    return 0


def dis_comandi(prova):
    com = comandi_crew()
    altri = [n for n in (os.listdir(BIN) if os.path.isdir(BIN) else []) if os.path.join(BIN, n) not in com]
    fatto = [f"comandi {', '.join(os.path.basename(c) for c in com)}"] if com else []
    if WIN and not altri and os.path.isdir(BIN):
        fatto.append("~/.local/bin dalla PATH utente")
        if not prova:
            run("powershell", "-NoProfile", "-Command",
                "$p=[Environment]::GetEnvironmentVariable('Path','User'); $b=\"$HOME\\.local\\bin\"; "
                "$n=(($p -split ';') | Where-Object { $_ -and $_ -ne $b }) -join ';'; "
                "if ($n -ne $p) { [Environment]::SetEnvironmentVariable('Path', $n, 'User') }")
    for rc in () if WIN or altri else (".zshrc", ".bashrc"):  # la PATH resta se ~/.local/bin ha altro (claude, gh)
        f = os.path.join(CASA, rc)
        testo = open(f, encoding="utf-8").read() if os.path.isfile(f) else ""
        nuovo = togli_righe(testo, *RC_PATH)
        if nuovo != testo:
            fatto.append(f"PATH da ~/{rc}")
            if not prova:
                with open(f, "w", encoding="utf-8") as h:
                    h.write(nuovo)
    if not prova:
        cancella(com)
        if not altri and os.path.isdir(BIN) and not os.listdir(BIN):
            os.rmdir(BIN)
    nota = "; ".join(fatto) + (f"; ~/.local/bin resta nella PATH: ci sono {', '.join(altri)}" if altri else "")
    return Esito("disinstalla: comandi e PATH", True, nota=nota) if fatto else None


def dis_prompt(prova):
    fatto = []
    st = os.path.join(CASA, ".config", "starship.toml")
    if os.path.isfile(st) and SEGNO_STARSHIP in open(st, encoding="utf-8").read():
        fatto.append("~/.config/starship.toml")
        if not prova:
            os.remove(st)
    for rc in () if WIN else (".zshrc", ".bashrc"):
        f = os.path.join(CASA, rc)
        if not os.path.isfile(f):
            continue
        testo = nuovo = open(f, encoding="utf-8").read()
        for sh in ("zsh", "bash"):
            nuovo = togli_righe(nuovo, RC_PROMPT, f'eval "$(starship init {sh})"')
        nuovo = re.sub(rf"(?:^|\n){re.escape(RC_SALVASCHERMO[0])}\n.*?{re.escape(RC_SALVASCHERMO[1])}(?:\n|$)", "",
                       nuovo, flags=re.S)
        if nuovo != testo:
            fatto.append(f"prompt e salvaschermo da ~/{rc}")
            if not prova:
                with open(f, "w", encoding="utf-8") as h:
                    h.write(nuovo)
    return Esito("disinstalla: prompt e salvaschermo", True, nota="; ".join(fatto)) if fatto else None


def dis_icona(prova):
    desk = [os.path.join(CASA, "Desktop"), os.path.join(CASA, "OneDrive", "Desktop")]
    if WIN:
        desk.insert(0, run("powershell", "-NoProfile", "-Command", "[Environment]::GetFolderPath('Desktop')")[1].strip())
    nome = "Pleyades tools.lnk" if WIN else "Pleyades tools.command" if MAC else "pleyades-tools.desktop"
    f = list(dict.fromkeys(os.path.join(d, nome) for d in desk if d and os.path.isfile(os.path.join(d, nome))))
    if not f:
        return None
    if not prova:
        cancella(f)
    return Esito("disinstalla: icona sul desktop", True, nota=", ".join(f))


def dis_portachiavi(prova):
    utente = stato().get("studio_utente")
    if not utente:
        return None
    if WIN and casa_di_prova():  # il Gestore credenziali è dell'utente vero
        return Esito("disinstalla: portachiavi", True, nota="casa di prova: portachiavi non toccato")
    ok = prova or togli_segreto(utente)
    return Esito("disinstalla: portachiavi", True, nota=f"voce {PORTACHIAVI_STUDIO} dell'accesso allo studio"
                 + ("" if ok else " (non c'era più)"))


TALK_DIR = os.path.join(CASA, ".config", "agenzia")  # talk.py: talk.json (utente, stanze), code, cantieri


def dis_accesso(prova):
    """Prima della voce del portachiavi (A130): la password per app revocata sullo studio, così una copia rimasta
    altrove non vale più; poi la voce di talk.py se è di un altro utente e ~/.config/agenzia (disinstalla.ps1 la toglie
    su Windows, qui Mac e Linux)."""
    cred, server = accesso_studio(), stato().get("studio")
    talk = (leggi_json(os.path.join(TALK_DIR, "talk.json"), {}) or {}).get("utente")
    if not cred and not os.path.isdir(TALK_DIR):
        return None
    nota = ("password per app revocata sullo studio" if cred and server else "") + \
           (f"{'; ' if cred and server else ''}{TALK_DIR} (Talk)" if os.path.isdir(TALK_DIR) else "")
    if prova:
        return Esito("disinstalla: accesso allo studio", True, nota=nota)
    revocata = True
    if cred and server:
        try:  # revoca la password con cui si chiama, nient'altro dell'account
            chiama(server.rstrip("/") + "/ocs/v2.php/core/apppassword", "DELETE", cred=cred,
                   intestazioni={"OCS-APIRequest": "true"}, timeout=15)
        except (OSError, ValueError):  # urllib.error.* sono OSError
            revocata = False
    if talk and talk != (cred or {}).get("utente") and not (WIN and casa_di_prova()):
        togli_segreto(talk)
    resta = cancella([TALK_DIR]) if os.path.isdir(TALK_DIR) else []
    return Esito("disinstalla: accesso allo studio", revocata and not resta,
                 f"revocala a mano: studio → Impostazioni personali → Sicurezza → Dispositivi e sessioni"
                 if not revocata else f"togli a mano: {', '.join(resta)}", nota=nota)


def dis_cartelle(prova):
    c = [x for x in (CARTELLA, os.path.dirname(STATO)) + ((DIS_WIN,) if WIN else ()) if os.path.isdir(x)]
    if not c:
        return None
    if WIN and not prova and not casa_di_prova():
        run("reg", "delete", "HKCU\\" + VOCE_DIS, "/f")
    resta = [] if prova else cancella(c)
    return Esito("disinstalla: cartelle di pleyades-cli", not resta, f"togli a mano: {', '.join(resta)}",
                 nota="~/.crew (comando, copie dello studio, log) e ~/.config/crew (stato)"
                 + ("; «Pleyades tools» in Impostazioni → App" if WIN else ""))


def tieni(messo=None):
    """Cosa `disinstalla` non tocca, con come toglierlo a mano. Dei programmi solo quelli installati da Pleyades
    (`messo`, letto prima che le cartelle vadano via): Git, Python o Claude che c'erano già non si consigliano (A126)."""
    messo = messi() if messo is None else messo
    claude = (r'Remove-Item "$HOME\.local\bin\claude.exe"; Remove-Item -Recurse "$HOME\.local\share\claude"' if WIN
              else "rm -f ~/.local/bin/claude; rm -rf ~/.local/share/claude")
    winget = [x for x in messo if "." in x]  # id di winget: Git.Git, Python.Python.3.12, Nextcloud.*
    app = [n for x, n in (("Nextcloud", "Nextcloud"), ("Talk", "Nextcloud Talk")) if x in messo]
    r = ["plugin di Claude: `claude plugin list`, poi `claude plugin uninstall NOME`; il catalogo: "
         "`claude plugin marketplace remove claude-crew`"]
    if "Claude Code" in messo:
        r.append(f"Claude Code, se non lo usi più: {claude} (~/.claude sono le tue impostazioni e chat: lasciala)")
    if "GitHub CLI" in messo:
        r.append(f"GitHub CLI, se non lo usi più: cancella {os.path.join(BIN, 'gh.exe' if WIN else 'gh')}")
    if winget:
        r.append("programmi installati da Pleyades, se non ti servono: "
                 + "; ".join(f"winget uninstall --id {x} -e" for x in winget))
    if app:
        r.append(f"app installate da Pleyades, se non ti servono: {', '.join(app)} dalla cartella Applicazioni")
    return r + [
            f"progetti clonati in {CODICE} e claude-personale: cancella le cartelle quando non servono più",
            "git config (nome, email, hooksPath dei progetti): `git config --global --edit`",
            "app Pleiadi e il suo accesso (voce «Pleiadi Studio» del portachiavi): si toglie come ogni app"]


def disinstalla(ui, prova=False, si=False):
    """`pleyades-cli disinstalla [--prova] [--si]`: elenca, chiede conferma, poi toglie (--prova: elenca soltanto;
    --si: senza domanda, lo lancia disinstalla.ps1 che ha già chiesto); per ultime ~/.crew e lo stato."""
    passi = (dis_pianifica, dis_finestre, dis_terminale, dis_claude, dis_comandi, dis_prompt, dis_icona,
             dis_accesso, dis_portachiavi, dis_cartelle)
    messo = messi()  # prima: dis_cartelle toglie ~/.config/crew
    ui.titolo(f"{NOME_CLI} disinstalla" + (" · prova: non cambio niente" if prova else ""))
    voci = [e for e in (f(True) for f in passi) if e]
    for e in voci:
        ui.info(f"• {e.nome.split(': ', 1)[1]}: {e.nota}")
    if not voci:
        ui.info(f"niente di {NOME_CLI} su questo computer")
    if voci and not prova:
        if not si and not ui.conferma("Tolgo tutto questo da questo computer?", "Sì, togli", "No, lascia com'è"):
            return 0
        voci = [e for e in (f(False) for f in passi) if e]
        for e in voci:
            ui.esito(e)
    ui.titolo("Restano (non li tocco)")
    for t in tieni(messo):
        ui.info(f"• {t}")
    return 0 if all(e.ok for e in voci) else 1

# ───────────────────────────── interruttori (A119) ─────────────────────────────
# L'app Pleiadi mostra un interruttore per passo (Tu → «Questo computer») e chiama `accendi|spegni ID --json`: qui la
# sola implementazione. Accendere fa il passo; spegnere toglie solo le parti Pleyades (Claude Code, Python, git e le
# app di terzi restano, e lo dice). Lo stato scelto è `accesi` in stato.json: conta per «allineato» (livello_di).

class JsonUI:
    """Ogni cosa che la guida mostrerebbe = una riga JSON su stdout, per l'avanzamento dal vivo nell'app. Le domande
    hanno già la risposta: accendere è la scelta; un testo da scrivere resta vuoto."""
    eof, colori, nome = False, False, NOME_CLI

    def __init__(self):
        self.esiti = []

    def riga(self, tipo, **k):
        print(json.dumps({"tipo": tipo, **k}, ensure_ascii=False), flush=True)

    def esito(self, e):
        self.esiti.append(e)
        self.riga("esito", passo=passo_di(e.nome)["id"], nome=privato_via(e.nome), nota=privato_via(e.nota),
                  stato="ok" if e.ok else "saltato" if e.saltato else "manca", cosa=privato_via(e.cosa))
        return e.ok

    def info(self, t): self.riga("info", testo=re.sub(r"\x1b\[[0-9;]*m", "", t))
    def fai(self, t): self.riga("fai", testo=t)
    def titolo(self, t): self.riga("titolo", testo=t)
    def link(self, nome, url): self.riga("link", nome=nome, url=url)
    def passo(self, n, tot, t, spiega=""): self.riga("titolo", testo=t)
    def intestazione(self, t): pass
    def riepilogo(self, minuti): pass
    def c(self, codice, t): return t
    def scegli(self, domanda, opzioni): return 0
    def conferma(self, domanda, si="Sì", no="No"): return True

    def chiedi(self, domanda, base=""):
        self.riga("domanda", testo=domanda, risposta=base)
        return base

    def attesa(self, testo):
        ui = self

        class A:
            def __enter__(self):
                LIVE.append(self)
                ui.riga("attesa", testo=testo)
                return self

            def avanza(self, frazione=None, dettaglio=None):
                ui.riga("avanza", frazione=frazione, dettaglio=privato_via(dettaglio or ""))

            def __exit__(self, *a):
                if self in LIVE:
                    LIVE.remove(self)
        return A()


def plugin_presenti():
    return leggi_json(os.path.join(CASA, ".claude", "plugins", "installed_plugins.json"), {}).get("plugins", {})


def per_progetto(ui, i):
    """talk, nextcloud, app-talk, calendario, ruolo: si accendono progetto per progetto (prepara, senza i suoi passi)."""
    elenco = [(r, d) for r, d in cartelle_progetti()]
    for r, d in elenco:
        ui.titolo(f"Progetto {r}")
        prepara(ui, d, config_progetto(d), r, passi=False)
    if not elenco:
        ui.esito(Esito("progetti", True, saltato=True, nota="nessun progetto qui: vale per quelli che accenderai"))
    return True


def stanze():
    for _, d in cartelle_progetti():
        c = config_progetto(d)
        t = modulo_talk(d, c)
        if t:
            yield d, c, t


def togli_stanze(prova=False):
    """La stanza si scollega (il file della stanza di talk.py); l'accesso allo studio resta."""
    fatto = []
    for d, c, t in stanze():
        f = getattr(t, "file_stanza", lambda n: "")(c.get("stanza") or t.STANZA)
        if f and os.path.isfile(f):
            fatto.append(c.get("stanza") or t.STANZA)
            if not prova:
                os.remove(f)
    return fatto


def togli_ruolo():
    via = [p for _, d in cartelle_progetti() for p in plugin_del_ruolo(d, config_progetto(d)) if p in plugin_presenti()]
    for p in via:
        run("claude", "plugin", "uninstall", p)
    return [p.split("@")[0] for p in via]


def togli_studio():
    e = dis_portachiavi(False)
    cancella([dir_studio(x) for x in stato().get("studio_progetti", []) if os.path.isdir(dir_studio(x))])
    salva_stato(studio_progetti=[])
    return [e.nota] if e else []


def togli_crew():
    run("claude", "plugin", "uninstall", "regole@claude-crew")
    return ["regole comuni tolte da Claude Code"] + note(dis_claude(False))


def accendi_auto(ui):
    """`auto` lancia ~/.crew/crew.py: la copia c'è anche senza il comando nel terminale."""
    os.makedirs(CARTELLA, exist_ok=True)
    if os.path.normcase(os.path.abspath(__file__)) != os.path.normcase(os.path.join(CARTELLA, "crew.py")):
        shutil.copy(os.path.abspath(__file__), os.path.join(CARTELLA, "crew.py"))
    ok, cosa = pianifica(rimetti=True)
    return ui.esito(Esito("aggiornamento automatico pianificato", ok, cosa, nota=cosa))


def ruolo_presente():
    r = [p for _, d in cartelle_progetti() for p in plugin_del_ruolo(d, config_progetto(d))]
    return bool(r) and all(p in plugin_presenti() for p in r)


def note(*esiti):
    return [e.nota for e in esiti if e]


RESTA = "{} resta sul computer: si toglie come ogni programma"
# id → (accendi(ui), spegni() → [cosa tolto], presente() → bool, consigliato)
INTERRUTTORI = {
    "claude": (passo_claude, lambda: [RESTA.format("Claude Code")], lambda: ha("claude"), True),
    "crew": (regole_crew, togli_crew, lambda: "regole@claude-crew" in plugin_presenti(), True),
    "comando": (passo_comando, lambda: note(dis_comandi(False), dis_icona(False)),
                lambda: os.path.isfile(os.path.join(BIN, NOME_CLI + (".cmd" if WIN else ""))), False),
    "auto": (accendi_auto, lambda: note(dis_pianifica(False)), lambda: dis_pianifica(True) is not None, True),
    "github": (passo_github, lambda: salva_stato(github=False) or [RESTA.format("GitHub CLI (e l'accesso: `gh auth logout`)")],
               lambda: bool(stato().get("github")), False),
    "studio": (lambda ui: passo_studio(ui) is not None, togli_studio, lambda: bool(stato().get("studio_utente")), False),
    "talk": (lambda ui: per_progetto(ui, "talk"), togli_stanze, lambda: any(stanza_collegata(t, c.get("stanza"))
                                                                          for _, c, t in stanze()), False),
    "nextcloud": (lambda ui: per_progetto(ui, "nextcloud"), lambda: [RESTA.format("L'app Nextcloud")],
                  lambda: app_nextcloud(), False),
    "app-talk": (lambda ui: per_progetto(ui, "app-talk"), lambda: [RESTA.format("L'app Talk")], lambda: app_talk(), False),
    "calendario": (lambda ui: per_progetto(ui, "calendario"), lambda: [
        "il profilo resta: Impostazioni di Sistema → Generali → Gestione dispositivi → «Rimuovi»"],
        lambda: MAC and profilo_dav_installato(), False),
    "ruolo": (lambda ui: per_progetto(ui, "ruolo"), togli_ruolo, ruolo_presente, False),
}


def sistema_qui():
    return "windows" if WIN else "mac" if MAC else "linux"


def scelte():
    """Gli interruttori di questo computer per l'app: uno per passo (più uno per progetto), con spiegazione,
    dipendenze, se è acceso (scelto) e se c'è già (trovato). I passi fatti con Claude: `fa` = skill:<nome>."""
    a, out = accesi(), []
    for p in PASSI:
        if sistema_qui() not in p["sistemi"].split() or not (p["id"] in INTERRUTTORI or p["fa"].startswith("skill:")):
            continue
        x = {k: p[k] for k in ("id", "nome", "spiega", "dipende", "fa")}
        if p["id"] in INTERRUTTORI:
            presente = bool(INTERRUTTORI[p["id"]][2]())
            x.update(presente=presente, acceso=presente if a is None else p["id"] in a,
                     consigliato=INTERRUTTORI[p["id"]][3])
        out.append(x)
    prog = dict.fromkeys(stato().get("progetti", []) + [x[len("progetto:"):] for x in a or [] if
                                                         x.startswith("progetto:")])
    for r in prog:
        presente = os.path.isdir(os.path.join(cartella_progetto(r), ".git"))
        out.append({"id": "progetto:" + r, "nome": r, "spiega": PASSI_ID["progetti"]["spiega"], "fa": "cli",
                    "dipende": PASSI_ID["progetti"]["dipende"], "presente": presente, "consigliato": False,
                    "acceso": presente if a is None else "progetto:" + r in a})
    return out


def interruttore(ui, i, su, json_out):
    """`accendi|spegni ID`: 0 fatto, 1 fatto con errori, 2 ID sconosciuto, 3 dipendenze (accendi: spente da
    accendere prima; spegni: accese che ne hanno bisogno). L'app le propone con conferma e richiama."""
    base = i.split(":")[0] if i.startswith("progetto:") else i
    if (base == "progetto" and "/" not in i) or base != "progetto" and (i not in INTERRUTTORI or sistema_qui() not in PASSI_ID[i]["sistemi"].split()):
        print(f"{NOME_CLI}: interruttore «{i}» sconosciuto qui (`{NOME_CLI} scelte` per l'elenco)", file=sys.stderr)
        return 2
    a = accesi()
    if a is None:  # la prima scelta: parte da ciò che c'è già, così niente di già fatto diventa «spento»
        a = [x["id"] for x in scelte() if x.get("acceso")]
    pid = "progetti" if base == "progetto" else i
    if su:
        manca = [d for d in PASSI_ID[pid]["dipende"] if d not in a]
    else:
        manca = [p["id"] for p in PASSI if pid in p["dipende"] and p["id"] in a] + (
            [x for x in a if x.startswith("progetto:")] if i == "claude" else [])
    if manca:
        if json_out:
            ui.riga("dipende", id=i, accendi=su, mancano=manca)
        else:
            ui.info(("Prima accendi: " if su else "Prima spegni: ") + ", ".join(manca))
        return 3
    salva_stato(accesi=sorted(set(a) | {i}) if su else [x for x in a if x != i])
    ok = True
    if su and base == "progetto":
        r = passo_progetto(ui, i.split(":", 1)[1])
        if r:
            salva_stato(progetti=list(dict.fromkeys(stato().get("progetti", []) + [i.split(":", 1)[1]])))
        ok = bool(r)
    elif su:
        ok = INTERRUTTORI[i][0](ui) is not False
    elif base == "progetto":
        salva_stato(progetti=[x for x in stato().get("progetti", []) if x != i.split(":", 1)[1]])
        ui.info(f"la cartella {cartella_progetto(i.split(':', 1)[1]).replace(CASA, '~')} resta: è il tuo lavoro")
    else:
        for x in INTERRUTTORI[i][1]() or []:
            ui.info(x)
    ok = ok and all(e.ok or e.saltato for e in ui.esiti)
    if json_out:
        ui.riga("fine", id=i, acceso=su, ok=ok)
    return 0 if ok else 1


def log_pianificato():
    """Il log dell'attività in aggiunta, non riscritto: con "w" il giro dopo cancellava l'errore di quello
    fallito (02/11). Oltre 200 kB resta solo la metà più nuova."""
    try:
        if os.path.getsize(LOG_PIANO) > 200_000:
            with open(LOG_PIANO, "rb") as f:
                f.seek(-100_000, 2)
                coda = f.read()
            with open(LOG_PIANO, "wb") as f:
                f.write(coda)
    except OSError:
        pass
    os.makedirs(CARTELLA, exist_ok=True)
    f = open(LOG_PIANO, "a", encoding="utf-8")
    f.write(f"\n── {time.strftime('%Y-%m-%d %H:%M:%S')} {' '.join(sys.argv[1:])}\n")
    return f


def main():
    a = sys.argv[1:]
    if sys.stdout is None:  # pythonw (attività pianificata su Windows): l'output nel log
        sys.stdout = sys.stderr = log_pianificato()
    figli_senza_finestra()
    if a[:1] == ["hook"]:
        try:
            return hook()
        except Exception:
            return 0
    if a[:1] in (["salvaschermo"], ["intro"]):  # tolti il 22/12: i terminali già configurati li chiamano ancora
        return 0
    if a[:1] in (["-h"], ["--help"], ["aiuto"]):
        print(__doc__)
        return 0
    if a[:1] == ["passi"]:  # il registro per l'app e le skill: niente schermo, niente rete
        if "--json" in a:
            print(json.dumps(PASSI, ensure_ascii=False, indent=1))
        else:
            for p in PASSI:
                print(f"{p['livello']:<12} {p['nome']}\n{'':13}{p['sistemi']} · {p['fa']}")
        return 0
    if a[:1] == ["scelte"]:  # gli interruttori per l'app (A119): niente schermo, niente rete
        x = scelte()
        print(json.dumps(x, ensure_ascii=False, indent=1) if "--json" in a else "\n".join(
            f"{'●' if v.get('acceso') else '○'} {v['id']:<14} {v['nome']}" for v in x))
        return 0
    prendi_invito()
    path_aggiornato()
    if a[:1] in (["accendi"], ["spegni"]) and len(a) > 1:
        js = "--json" in a
        return interruttore(JsonUI() if js else Terminale(), a[1], a[0] == "accendi", js)
    for x in a:
        if x.startswith("--studio="):
            salva_stato(studio=studio_url(x.split("=", 1)[1]))
    a = [x for x in a if not x.startswith("--studio=")]
    ui = Terminale()
    try:
        if not a:
            return menu(ui) if stato().get("guida_fatta") else guida(ui, [])
        cmd, resto = a[0], [x for x in a[1:] if "/" in x]
        if "/" in cmd:  # come la vecchia riga: installa.sh PROPRIETARIO/REPO
            return guida(ui, a)
        if cmd == "guida":
            return guida(ui, resto)
        if cmd == "completa":
            return completa(ui, resto)
        if cmd == "entra" and resto:
            return guida(ui, resto, solo_progetti=True)
        if cmd == "profilo" and a[1:2] in (["casa"], ["lavoro"]):
            salva_stato(profilo=a[1])
            print(f"✅ profilo di questo computer: {a[1]}")
            return 0
        if cmd in ("prendi", "togli"):
            if len(a) < 2:
                ui.titolo("Plugin di Pleyades tools che puoi prendere su questo computer")
                for nome, descr in catalogo_crew().items():
                    ui.info(f"{ui.c('1', nome)}  {descr[:90]}")
                return 0
            ok, cosa = prendi(a[1], " ".join(a[2:])) if cmd == "prendi" else togli(a[1])
            ui.esito(Esito(f"{'preso' if cmd == 'prendi' else 'tolto'}: {a[1]}", ok, cosa,
                           nota="valido dalla prossima sessione di Claude Code"))
            return 0 if ok else 1
        if cmd in ("aspetto", "tema", "finestre"):
            if "--togli" not in a:
                print(f"L'aspetto non c'è più: `{NOME_CLI} aspetto --togli` rimette i colori di prima.")
                return 0
            return togli_aspetto(ui)
        if cmd == "disinstalla":
            return disinstalla(ui, prova="--prova" in a, si="--si" in a)
        if cmd == "pianifica":
            ok, cosa = pianifica(togli="--togli" in a, rimetti="--togli" not in a)
            ui.esito(Esito("aggiornamento automatico pianificato", ok, cosa, nota=cosa))
            return 0 if ok else 1
        if cmd == "token":
            g = next((int(x.split("=")[1]) for x in a if x.startswith("--giorni=") and x.split("=")[1].isdigit()), 7)
            ui.titolo(f"{ui.nome} · token per risposta (ultimi {g} giorni, dai transcript di questo computer)")
            m = misura_token(g)
            if m:
                ui.info(f"{m['risposte']} risposte · {m['oltre']:.0%} dei token letti da risposte oltre "
                        f"{TETTO_CONTESTO // 1000}k")
            else:
                ui.info("nessun transcript in questi giorni")
            es = esiti_token(m)
            for e in es:
                ui.esito(e)
            return 0 if all(e.ok for e in es) else 1
        f = {"controlla": controlla, "squadra": squadra, "aggiorna": aggiorna, "auto": auto, "diagnosi": diagnosi, "progetti": progetti, "link": link, "kit": mio_kit, "app": app}.get(cmd)
        if f:
            return f(ui)
        print(f"pleyades-cli: comando «{cmd}» sconosciuto. `pleyades-cli --help` per l'elenco.")
        return 2
    except KeyboardInterrupt:
        print("\n   Interrotto. Rilancia `pleyades-cli` quando vuoi: riparte da dove eri.")
        return 130


if __name__ == "__main__":
    sys.exit(main())
