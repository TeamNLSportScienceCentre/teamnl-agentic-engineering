"""Projectmap-hook voor Claude Code (TeamNL-basis), versie 2.

Doel: een agent kijkt niet ongemerkt buiten de projectmap. Leest, schrijft of
zoekt hij daar toch, dan vraagt Claude Code jou eerst om toestemming. Dit is een
vangnet tegen vergissingen, geen beveiligingsgrens: een pad dat een script of
variabele pas tijdens het draaien opbouwt, ziet de hook niet.

Wat de hook controleert:
- Read, Write, Edit, MultiEdit, NotebookEdit, Glob en Grep: het pad uit de
  invoer, precies.
- Bash en PowerShell: elk los woord dat zelf een pad is. Dat is een absoluut pad
  (C:\\..., C:/..., /c/..., /home/...), de thuismap (~, $HOME, $env:USERPROFILE)
  of een pad met .. erin. Een cd die slaagt, telt mee voor de volgende
  opdrachten; binnen ( ), een pijp of $( ) niet. Commando's in $( ) worden ook
  gecontroleerd.
- Tekst is geen pad: het zoekpatroon van grep/rg/Select-String, de argumenten van
  echo/printf en wat cat/tee via een heredoc wegschrijft. In code voor een
  interpreter (python -c "...", een heredoc voor python) telt alleen een
  stringliteral die zelf een pad is, zoals 'C:/Users/x' of '../x'.
- Een los woord buiten de projectmap telt alleen als de bovenste map bestaat.
  Zo geeft een route als /api/v1 geen vraag.

Zonder vragen toegestaan:
- de projectmap, ~/.claude en de tijdelijke map;
- permissions.additionalDirectories uit de Claude-instellingen;
- de mappen in .claude/toegestane-mappen.txt (paden per computer, buiten Git);
- programma's uit .agents/hooks/toegestane-programmas.txt, ook als ze met een
  volledig pad buiten de projectmap starten. Hun argumenten blijven
  gecontroleerd. Een programma dat je bij naam aanroept (git, ffmpeg) geeft
  nooit een vraag.

Wijzigen van deze hook, de twee lijsten of .claude/settings*.json via een
bestandstool geeft altijd een vraag. Bij een fout in de hook zelf vraagt Claude
Code ook om toestemming.

Zelftest: python .agents/hooks/buiten-projectmap.py --zelftest
Vereist Python 3.8 of nieuwer en alleen de standaardbibliotheek.
"""
import json
import os
import re
import sys
import tempfile

BESLISSING = "ask"  # "ask" = eerst vragen, "deny" = altijd blokkeren
MAPPEN = os.path.join(".claude", "toegestane-mappen.txt")
PROGRAMMAS = os.path.join(".agents", "hooks", "toegestane-programmas.txt")
GRENSBESTANDEN = (MAPPEN, PROGRAMMAS, os.path.join(".agents", "hooks", "buiten-projectmap.py"),
                  os.path.join(".claude", "settings.json"), os.path.join(".claude", "settings.local.json"))
BESTANDTOOLS = {"Read": "file_path", "Write": "file_path", "Edit": "file_path",
                "MultiEdit": "file_path", "NotebookEdit": "notebook_path"}
WIJZIGTOOLS = ("Write", "Edit", "MultiEdit", "NotebookEdit")
CD = ("cd", "pushd", "chdir", "set-location", "sl", "push-location")
TERUG = ("popd", "pop-location")
MKDIR = ("mkdir", "md", "new-item")
VOORVOEGSELS = ("sudo", "env", "time", "exec", "nohup", "command")
# Zoekprogramma's: hun zoekpatroon is tekst, geen pad.
ZOEKERS = ("grep", "egrep", "fgrep", "rg", "ag", "ack", "findstr", "select-string", "sls")
PATROONOPTIES = ("-e", "--regexp", "-pattern")
PATROONBESTAND = ("-f", "--file")
WAARDEOPTIES = ("-A", "-B", "-C", "-m", "-t", "-T", "-g", "-f", "--file", "--type", "--glob", "--iglob",
                "--include", "--exclude", "--max-count", "-path", "-literalpath", "-encoding")
# Interpreters: in hun code-argument (python -c "...") tellen stringliterals die een pad zijn.
INTERPRETERS = ("python", "py", "node", "deno", "bun", "ruby", "perl", "php", "rscript",
                "bash", "sh", "zsh", "pwsh", "powershell", "cmd")
# Programma's die alleen tekst tonen of wegschrijven: argumenten zijn tekst.
ZEGGERS = ("echo", "printf", "write-output", "write-host")
TEKSTSCHRIJVERS = ("cat", "tee", "set-content", "add-content", "out-file")
TEKSTOPTIE = re.compile(r"grep|author|committer|format|pretty|message|pattern|regex", re.I)

THUIS = re.compile(r"^(?:~(?=[\\/]|$)|\$HOME\b|\$\{HOME\}|\$env:USERPROFILE\b|%USERPROFILE%)", re.I)
ABSOLUUT = re.compile(r"^(?:[A-Za-z]:[\\/]|[\\/])")
TOEWIJZING = re.compile(r"^[A-Za-z_]\w*=")
# Een stringliteral in code die zelf een pad is: 'C:/Users/x', "~/x", '/home/x', '../x'.
LITERAL = re.compile(r"""(['"])((?:[A-Za-z]:[\\/]|~[\\/]|\.\.[\\/]|/(?:home|Users|mnt|root)/)[^'"\r\n]*)\1""")
HEREDOC = re.compile(r"(?<!<)<<(?!<)-?\s*(['\"]?)([A-Za-z_][\w.-]*)\1")
PS_HERESTRING = re.compile(r"@(['\"])\r?\n.*?\r?\n\1@", re.S)


# ---------------------------------------------------------------- paden

def norm(woord, basis, home, shell=None):
    """Maak van een woord uit de invoer een absoluut pad, zoals de shell het leest."""
    m = THUIS.match(woord)
    if m:
        woord = home + woord[m.end():]
    elif os.name == "nt" and shell == "Bash":
        drive = re.match(r"^/([A-Za-z])(?=/|$)", woord)  # Git Bash: /c/Users -> c:/Users
        if drive:
            woord = drive.group(1) + ":" + (woord[2:] or "/")
        elif woord == "/tmp" or woord.startswith("/tmp/"):  # Git Bash: /tmp is de tijdelijke map
            woord = tempfile.gettempdir() + woord[4:]
    pad = os.path.join(basis, woord)
    if pad.startswith(("\\\\", "//")):  # netwerkpad: niet opzoeken
        return os.path.normpath(pad)
    return os.path.realpath(pad)


def binnen(pad, map_):
    pad, map_ = os.path.normcase(pad), os.path.normcase(map_)
    try:
        return os.path.commonpath([pad, map_]) == map_
    except ValueError:  # ander station
        return False


def wortel_bestaat(pad):
    """Bestaat de bovenste map van dit pad? C:\\api\\v1 -> bestaat C:\\api?"""
    drive, rest = os.path.splitdrive(pad)
    if drive.startswith(("\\\\", "//")):
        return True
    delen = [d for d in re.split(r"[\\/]", rest) if d]
    return not delen or os.path.exists(os.path.join(drive + os.sep, delen[0]))


def is_padwoord(woord):
    if THUIS.match(woord) or ABSOLUUT.match(woord):
        return True
    return not re.search(r"\s", woord) and ".." in re.split(r"[\\/]", woord)


def regels(bestand):
    try:
        with open(bestand, encoding="utf-8") as f:
            return [r.strip() for r in f if r.strip() and not r.strip().startswith("#")]
    except OSError:
        return []


def toegestane_mappen(project, home, env, extra):
    mappen = [project, os.path.join(home, ".claude")] + list(extra)
    mappen += [env.get(k) for k in ("TEMP", "TMP", "TMPDIR")]
    for bestand in (os.path.join(project, ".claude", "settings.json"),
                    os.path.join(project, ".claude", "settings.local.json"),
                    os.path.join(home, ".claude", "settings.json")):
        try:
            with open(bestand, encoding="utf-8") as f:
                instellingen = json.load(f)
            extra_mappen = instellingen["permissions"]["additionalDirectories"]
        except (OSError, ValueError, KeyError, TypeError):
            continue
        if isinstance(extra_mappen, list):  # alleen een lijst met tekst telt
            mappen += [m for m in extra_mappen if isinstance(m, str)]
    mappen += regels(os.path.join(project, MAPPEN))
    return [norm(m, project, home) for m in mappen if m and m.strip()]


def programmanaam(woord):
    naam = re.split(r"[\\/]", woord)[-1].lower()
    return re.sub(r"\.(exe|cmd|bat|com|ps1)$", "", naam)


def toegestaan_programma(woord, programmas):
    naam = programmanaam(woord)
    return naam in programmas or re.sub(r"[\d.]+$", "", naam) in programmas  # python3.12 -> python


# ---------------------------------------------------------------- shell

def heredocs_apart(cmd, shell):
    """Vervang heredocs (Bash) en here-strings (PowerShell) door een merkteken.

    Geeft (commando, [(letterlijk, tekst)]). Het merkteken is een los woord
    '\\x00<nummer>' op de plek van de heredoc."""
    heredocs = []
    if shell == "PowerShell":
        def vervang_ps(m):
            heredocs.append((m.group(1) == "'", m.group(0)))
            return f" \x00{len(heredocs) - 1} "
        return PS_HERESTRING.sub(vervang_ps, cmd), heredocs
    commando, open_ = [], []
    for regel in cmd.split("\n"):
        if open_:
            nr, einde = open_[0]
            if regel.strip() == einde:
                open_.pop(0)
            else:
                heredocs[nr][1].append(regel)
            continue

        def vervang(m):
            heredocs.append((bool(m.group(1)), []))
            open_.append((len(heredocs) - 1, m.group(2)))
            return f" \x00{len(heredocs) - 1} "
        commando.append(HEREDOC.sub(vervang, regel))
    return "\n".join(commando), [(letterlijk, "\n".join(t)) for letterlijk, t in heredocs]


def opdrachten(cmd, shell):
    """Splits een commando in opdrachten: lijsten met woorden zonder quotes.

    Geen volledige shellparser, alleen genoeg om losse woorden en programma's te
    vinden. ( ) en | worden een eigen opdracht, < en > een eigen woord."""
    ps = shell == "PowerShell"
    escape = "`" if ps else "\\"
    grens = ";|&(){}\n" if ps else ";|&()`\n"
    alle, woorden, woord, quote, bezig = [], [], "", None, False
    i, n = 0, len(cmd)
    while i < n:
        c = cmd[i]
        if quote == "'":
            if c == "'":
                quote = None
            else:
                woord += c
        elif quote == '"':
            if c == '"':
                quote = None
            elif c == escape and i + 1 < n and (ps or cmd[i + 1] in '"\\$`'):
                i += 1
                woord += cmd[i]
            else:
                woord += c
        elif c in "'\"":
            quote, bezig = c, True
        elif c == escape and i + 1 < n:
            i += 1
            if cmd[i] != "\n":  # \ aan het eind van een regel: commando loopt door
                woord += cmd[i]
                bezig = True
        elif c == "#" and not bezig:  # commentaar tot het eind van de regel
            while i + 1 < n and cmd[i + 1] != "\n":
                i += 1
        elif c.isspace() or c in "<>" or c in grens:
            if bezig:
                woorden.append(woord)
            woord, bezig = "", False
            if c in "<>":
                woorden.append(c)
            elif c in grens:
                if woorden:
                    alle.append(woorden)
                    woorden = []
                if c == "|" and i + 1 < n and cmd[i + 1] == "|":  # || is een keten, geen pijp
                    i += 1
                elif c in "()|":
                    alle.append([c])
                elif c in "{}":  # PowerShell-scriptblok: eigen bereik, net als een subshell
                    alle.append(["(" if c == "{" else ")"])
        else:
            woord += c
            bezig = True
        i += 1
    if bezig:
        woorden.append(woord)
    if woorden:
        alle.append(woorden)
    return alle


def code_literals(tekst, cwd):
    return [(m.group(2), cwd, "code") for m in LITERAL.finditer(tekst)]


def substituties(tekst, shell, cwd, home, programmas, heredocs):
    """Controleer de commando's binnen $(...) en, in Bash, `...`."""
    uit = []
    for deel in re.split(r"\$\(|`" if shell == "Bash" else r"\$\(", tekst)[1:]:
        binnenste = re.split(r"[)`]", deel, maxsplit=1)[0]
        uit += shell_kandidaten(binnenste, shell, cwd, home, programmas, heredocs)
    return uit


def zonder_patroon(argumenten):
    """Laat het zoekpatroon van grep, rg of Select-String weg; de bestanden blijven."""
    expliciet = any(a.lower() in PATROONOPTIES + PATROONBESTAND for a in argumenten)
    uit, i, gevonden = [], 0, False
    while i < len(argumenten):
        a = argumenten[i]
        vorige = argumenten[i - 1] if i else ""
        if a.lower() in PATROONOPTIES:
            i += 2
            continue
        if (not expliciet and not gevonden and not a.startswith("-") and a not in ("<", ">")
                and vorige not in WAARDEOPTIES and vorige.lower() not in WAARDEOPTIES):
            gevonden = True
        else:
            uit.append(a)
        i += 1
    return uit


def shell_kandidaten(cmd, shell, cwd, home, programmas, heredocs=None):
    """Geef (woord, basismap, soort) voor elk woord dat een pad kan zijn."""
    if heredocs is None:
        cmd, heredocs = heredocs_apart(cmd, shell)
    ops = opdrachten(cmd, shell)
    uit, subshells, pushes, aangemaakt = [], [], [], set()
    for k, woorden in enumerate(ops):
        if woorden == ["("]:
            subshells.append(cwd)
            continue
        if woorden == [")"]:
            cwd = subshells.pop() if subshells else cwd
            continue
        if woorden == ["|"]:
            continue
        naar_pijp = k + 1 < len(ops) and ops[k + 1] == ["|"]
        in_pijp = naar_pijp or (k > 0 and ops[k - 1] == ["|"])
        gewoon = [w for w in woorden if not w.startswith("\x00")]
        i = 0
        while i < len(gewoon) and (TOEWIJZING.match(gewoon[i]) or gewoon[i].lower() in VOORVOEGSELS):
            i += 1
        programma, argumenten = (gewoon[i], gewoon[i + 1:]) if i < len(gewoon) else ("", [])
        naam = programmanaam(programma)

        for woord in woorden:  # heredoc: tekst voor cat/tee, anders code
            if woord.startswith("\x00") and woord[1:].isdigit() and int(woord[1:]) < len(heredocs):
                letterlijk, tekst = heredocs[int(woord[1:])]
                if naam not in TEKSTSCHRIJVERS or naar_pijp:  # cat <<EOF | bash is code
                    uit += code_literals(tekst, cwd)
                if not letterlijk:
                    uit += substituties(tekst, shell, cwd, home, programmas, heredocs)
        for woord in gewoon:
            if "$(" in woord or (shell == "Bash" and "`" in woord):
                uit += substituties(woord, shell, cwd, home, programmas, heredocs)
        if not programma:
            continue

        if naam in TERUG:
            if pushes and not in_pijp:
                cwd = pushes.pop()
            continue
        if naam in CD:
            doelen = [a for a in argumenten if not a.startswith("-") and a not in ("<", ">")]
            doel = doelen[0] if doelen else ("~" if shell == "Bash" else None)
            if doel and doel != "-":
                uit.append((doel, cwd, "cd"))
                nieuw = norm(doel, cwd, home, shell)
                # Alleen een cd die echt slaagt, verandert de map voor wat volgt.
                if not in_pijp and (os.path.isdir(nieuw) or os.path.normcase(nieuw) in aangemaakt):
                    if naam in ("pushd", "push-location"):
                        pushes.append(cwd)
                    cwd = nieuw
            continue
        if naam in MKDIR:
            aangemaakt |= {os.path.normcase(norm(a, cwd, home, shell)) for a in argumenten
                           if not a.startswith("-") and a not in ("<", ">")}

        if re.search(r"[\\/]", programma) and not toegestaan_programma(programma, programmas):
            uit.append((programma, cwd, "programma"))
        if naam in ZOEKERS:
            argumenten = zonder_patroon(argumenten)
        elif naam == "git" and argumenten[:1] == ["grep"]:
            argumenten = zonder_patroon(argumenten[1:])
        interpreter = toegestaan_programma(programma, INTERPRETERS)
        doel = False
        for woord in argumenten:
            if woord in ("<", ">"):
                doel = True
                continue
            if naam in ZEGGERS and not doel:  # echo "$HOME" toont alleen tekst
                continue
            doel = False
            if woord.startswith("-") and "=" in woord:  # --uitvoer=C:\x, maar niet --grep=...
                optie, woord = woord.split("=", 1)
                if TEKSTOPTIE.search(optie):
                    continue
            if is_padwoord(woord):
                uit.append((woord, cwd, "shell"))
            elif interpreter and ("'" in woord or '"' in woord):  # python -c "open('x')"
                uit += code_literals(woord, cwd)
    return uit


# ---------------------------------------------------------------- beoordeling

def controleer(data, env, home, extra=()):
    """Geef de bevindingen als (soort, woord uit de invoer, absoluut pad)."""
    tool = data.get("tool_name") or ""
    invoer = data.get("tool_input") or {}
    cwd = data.get("cwd") or os.getcwd()
    project = env.get("CLAUDE_PROJECT_DIR") or cwd
    programmas = {programmanaam(r) for r in regels(os.path.join(project, PROGRAMMAS))}

    if tool in BESTANDTOOLS:
        pad = invoer.get(BESTANDTOOLS[tool])
        kandidaten = [(pad, cwd, "bestand")] if pad else []
    elif tool in ("Glob", "Grep"):
        basis = invoer.get("path") or cwd
        kandidaten = [(basis, cwd, "bestand")]
        patroon = invoer.get("pattern") or ""
        if tool == "Glob" and is_padwoord(patroon):
            kandidaten.append((re.split(r"[*?\[{]", patroon, maxsplit=1)[0], norm(basis, cwd, home), "bestand"))
    elif tool in ("Bash", "PowerShell"):
        kandidaten = shell_kandidaten(invoer.get("command") or "", tool, cwd, home, programmas)
    else:
        return []

    mappen = toegestane_mappen(project, home, env, extra)
    grens = [norm(g, project, home) for g in GRENSBESTANDEN]
    bevindingen, gezien = [], set()
    for woord, basis, soort in kandidaten:
        if not isinstance(woord, str):
            raise TypeError("pad is geen tekst")
        if soort != "bestand" and woord.startswith("/dev/"):
            continue
        pad = norm(woord, basis, home, tool)
        if tool in WIJZIGTOOLS and any(os.path.normcase(pad) == os.path.normcase(g) for g in grens):
            bevindingen.append(("grens", woord, pad))
            continue
        if any(binnen(pad, m) for m in mappen):
            continue
        if soort != "bestand" and not wortel_bestaat(pad):
            continue
        if os.path.normcase(pad) not in gezien:
            gezien.add(os.path.normcase(pad))
            bevindingen.append((soort, woord, pad))
    return bevindingen


def vraag(reden):
    return {"hookSpecificOutput": {"hookEventName": "PreToolUse",
                                   "permissionDecision": BESLISSING,
                                   "permissionDecisionReason": reden}}


def antwoord(tool, bevindingen):
    if bevindingen[0][0] == "grens":
        return vraag(f"{tool} wijzigt een grensbestand van de projectmap-hook: {bevindingen[0][1]}. "
                     "Daarmee verandert wat de agent zonder vragen mag. Sta dit alleen toe als je hier zelf om vroeg.")
    def toon(woord, pad):
        return pad if os.path.normcase(os.path.normpath(woord)) == os.path.normcase(pad) else f"{woord} -> {pad}"
    lijst = "; ".join(toon(w, p) for _, w, p in bevindingen[:3]) + (" ..." if len(bevindingen) > 3 else "")
    reden = (f"{tool} buiten de projectmap: {lijst}. Sta dit alleen toe als je hier zelf om hebt gevraagd. "
             f"Vaste map? Zet die na akkoord in {MAPPEN} en docs/decisions.md.")
    programma = [w for s, w, _ in bevindingen if s == "programma"]
    if programma:
        reden += (f" Vertrouwd programma? Zet '{programmanaam(programma[0])}' in {PROGRAMMAS} "
                  "(kies Yes en vraag via Tab om het toe te voegen).")
    return vraag(reden)


def beoordeel(data, env, home, extra=()):
    """Het antwoord van de hook, of None als de actie zonder vraag door mag."""
    try:
        if not isinstance(data, dict):
            raise ValueError("invoer is geen object")
        bevindingen = controleer(data, env, home, extra)
        return antwoord(data.get("tool_name"), bevindingen) if bevindingen else None
    except Exception as fout:  # nooit stil doorlaten
        return vraag(f"Projectmapcontrole mislukt ({type(fout).__name__}). "
                     "Controleer zelf of deze actie binnen de projectmap blijft.")


def main():
    try:
        data = json.loads(sys.stdin.buffer.read().decode("utf-8"))
    except Exception:
        data = None
    uit = beoordeel(data, os.environ, os.path.expanduser("~"), [tempfile.gettempdir()])
    if uit:
        print(json.dumps(uit))  # ASCII-JSON: veilig bij elke console-codering


# ---------------------------------------------------------------- zelftest

def zelftest():
    import shutil
    basis = os.path.realpath(tempfile.mkdtemp(prefix="projectmap-zelftest-"))
    try:
        project, home, elders = (os.path.join(basis, d) for d in ("project", "home", "elders"))
        toegestaan, extra = os.path.join(basis, "toegestaan"), os.path.join(basis, "extra")
        for d in (os.path.join(project, ".claude"), os.path.join(project, ".agents", "hooks"),
                  os.path.join(project, "data", "a", "b"), os.path.join(home, ".claude"),
                  elders, toegestaan, extra):
            os.makedirs(d, exist_ok=True)
        with open(os.path.join(project, MAPPEN), "w", encoding="utf-8") as f:
            f.write("# na akkoord\n" + toegestaan + "\n")
        with open(os.path.join(project, PROGRAMMAS), "w", encoding="utf-8") as f:
            f.write("# vertrouwde programma's\ngit\npython\nffmpeg\n")
        with open(os.path.join(project, ".claude", "settings.json"), "w", encoding="utf-8") as f:
            json.dump({"permissions": {"additionalDirectories": [extra]}}, f)
        with open(os.path.join(project, ".claude", "settings.local.json"), "w", encoding="utf-8") as f:
            json.dump({"permissions": {"additionalDirectories": "C:\\"}}, f)  # verkeerd type: telt niet
        env = {"CLAUDE_PROJECT_DIR": project}
        E, H = elders.replace("\\", "/"), home
        win = os.name == "nt"

        def geval(tool, invoer, cwd=project):
            return {"tool_name": tool, "tool_input": invoer, "cwd": cwd}

        def sh(c):
            return geval("Bash", {"command": c})

        def ps(c):
            return geval("PowerShell", {"command": c})

        gevallen = [
            # Bestandstools: precies
            ("Read in project", geval("Read", {"file_path": os.path.join(project, "README.md")}), False),
            ("Read relatief in project", geval("Read", {"file_path": "README.md"}), False),
            ("Read buiten", geval("Read", {"file_path": os.path.join(elders, "x.txt")}), True),
            ("Read via ..", geval("Read", {"file_path": os.path.join(project, "..", "elders", "x.txt")}), True),
            ("Read in ~/.claude", geval("Read", {"file_path": os.path.join(H, ".claude", "x.json")}), False),
            ("Read in toegestane map", geval("Read", {"file_path": os.path.join(toegestaan, "a.docx")}), False),
            ("Read in additionalDirectories", geval("Read", {"file_path": os.path.join(extra, "a.txt")}), False),
            ("Read zonder pad", geval("Read", {}), False),
            ("Read met pad van verkeerd type", geval("Read", {"file_path": 5}), True),
            ("Write buiten", geval("Write", {"file_path": os.path.join(elders, "x.txt")}), True),
            ("Write in project", geval("Write", {"file_path": os.path.join(project, "x.txt")}), False),
            ("Edit van de programmalijst", geval("Edit", {"file_path": os.path.join(project, PROGRAMMAS)}), True),
            ("Edit van de settings", geval("Edit", {"file_path": os.path.join(project, ".claude", "settings.json")}), True),
            ("Read van de programmalijst", geval("Read", {"file_path": os.path.join(project, PROGRAMMAS)}), False),
            ("NotebookEdit buiten", geval("NotebookEdit", {"notebook_path": os.path.join(elders, "a.ipynb")}), True),
            ("Grep zonder pad", geval("Grep", {"pattern": "x"}), False),
            ("Grep buiten", geval("Grep", {"pattern": "x", "path": elders}), True),
            ("Glob relatief", geval("Glob", {"pattern": "**/*.md"}), False),
            ("Glob absoluut buiten", geval("Glob", {"pattern": E + "/**/*.md"}), True),
            ("Glob omhoog", geval("Glob", {"pattern": "../**/*.md"}), True),
            ("Onbekende tool", geval("WebFetch", {"url": "https://example.com"}), False),
            # Shell: gewone opdrachten
            ("git en ls", sh("git status && ls data"), False),
            ("Git-ref en sed", sh("git log origin/main && sed -i s/a/b/ data/x.py"), False),
            ("sed met adres", sh("sed -n '/^#/p' README.md"), False),
            ("URL", sh("curl -s https://example.com/home/x/c/d"), False),
            ("grep op een route", sh("rg -n '/api/scoor' data"), False),
            ("git diff met bereik", sh("git diff HEAD~1..HEAD -- data"), False),
            ("/dev/null", sh("ls data 2>/dev/null"), False),
            ("commentaar", sh("ls data  # zie ~/notities"), False),
            ("Python-heredoc met routes",
             sh("python - <<'EOF'\nimport requests\nr = c.get('/api/status')\nopen('README.md')\nEOF\necho klaar"), False),
            ("cat-heredoc met paden als tekst",
             sh("cat > notities.md <<'EOF'\nZie C:/Users en ~/x en ../../elders\nEOF"), False),
            ("python -c binnen", sh("python -c \"print(open('README.md').read())\""), False),
            ("cd en relatief terug",
             sh("cd data/a/b && ffmpeg -i ../../../in.mp4 uit.mp4; cd ../../.. && ls data"), False),
            ("cd binnen en omhoog naar project", sh("cd data && cat ../README.md"), False),
            ("vertrouwd programma met volledig pad", sh(f'"{E}/ffmpeg.exe" -i in.mp4 uit.mp4'), False),
            ("vertrouwd programma met versie", sh(f'"{E}/python3.12" -m pytest'), False),
            ("variabele", sh("echo $PWD/data"), False),
            ("echo van de thuismap", sh('printf "%s\\n" "$HOME" && echo ~'), False),
            ("commitbericht met cd ../..", sh("git commit -am 'cd ../../..'"), False),
            ("grep zoekt een pad als tekst", sh("grep -rn --include=*.py '../elders' data"), False),
            ("rg met type en absoluut patroon", sh(f"rg -n -t py '{E}' data"), False),
            ("git grep en git log --grep", sh("git grep '../x' && git log --grep='../x'"), False),
            ("Select-String zoekt een pad", ps("Select-String -Pattern '../elders' -Path README.md"), False),
            ("cat-heredoc met gequote pad", sh(f"cat > notities.md <<'EOF'\n\"{E}/x.txt\"\nEOF"), False),
            ("mkdir en cd in nieuwe map", sh("mkdir -p bouw/x && cd bouw/x && cmake ../.."), False),
            ("pushd en popd", sh("pushd data/a && ls ../.. && popd && ls data"), False),
            ("subshell met cd", sh("(cd data/a/b && ls ../../..) && ls data"), False),
            ("|| is geen pijp", sh("cd data || exit 1; cat ../README.md"), False),
            ("awk-programma met pad als tekst", sh("awk '{print \"../elders\"}' README.md"), False),
            ("commitbericht via heredoc in $(...)",
             sh(f"git commit -m \"$(cat <<'EOF'\nVolg cd ../../.. en {E}/x.txt\nEOF\n)\" && git status"), False),
            # Praktijk 8 december: tekst die op een pad lijkt, gaf in een oudere versie steeds een vraag
            ("JS-string '/lob' in cat-heredoc", sh("cat > data/a.ts <<'EOF'\nconst a = x.lob ? '/lob' : '';\nEOF"), False),
            ("routes en '/lob' in Python-heredoc",
             sh("python - <<'EOF'\ns = \"fetch('/api/highscore'); const a = '/lob';\"\nEOF"), False),
            ("doctekst met Windows-paden in Python-heredoc",
             sh("python - <<'EOF'\ns = '''Een vraag om `C:\\\\lob` of `C:\\\\dev`.'''\nEOF"), False),
            ("sed met '/lob'", sh("sed -i \"s|'/lob'|'/x'|\" data/a.ts"), False),
            ("echo van een route", sh("echo '/s/abc'"), False),
            ("cd naar de projectmap met absoluut pad", sh(f'cd "{project}" && ls data'), False),
            # Shell: buiten de projectmap
            ("cat buiten", sh(f'cat "{E}/x.txt"'), True),
            ("ls omhoog", sh("ls .."), True),
            ("thuismap", sh("cat ~/notities.txt"), True),
            ("cd omhoog", sh("cd .. && ls"), True),
            ("cd zonder doel", sh("cd && ls"), True),
            ("onbekend programma buiten", sh(f'"{E}/tool.sh" --help'), True),
            ("vertrouwd programma, argument buiten", sh(f'ffmpeg -i "{E}/x.mp4" uit.mp4'), True),
            ("git -C buurproject", sh("git -C ../elders status"), True),
            ("optie met =", sh(f"python maak.py --uitvoer={E}/x.csv"), True),
            ("omleiding naar buiten", sh(f"echo x > {E}/x.txt"), True),
            ("python -c leest thuismap", sh("python -c \"print(open('~/x.txt').read())\""), True),
            ("Python-heredoc leest thuismap", sh("python - <<'EOF'\nopen('~/geheim.txt')\nEOF"), True),
            ("pad met .. in het midden", sh("cat data/../../elders/x.txt"), True),
            ("pipeline", sh(f"ls data | xargs cat {E}/x.txt"), True),
            ("echo naar een bestand buiten", sh("echo x >> ~/log.txt"), True),
            ("$(...) binnen quotes", sh(f'rg "$(cat {E}/x.txt)" data'), True),
            ("$(...) in een open heredoc", sh(f"cat > a.txt <<EOF\n$(cat {E}/x.txt)\nEOF"), True),
            ("python -c met relatief pad omhoog", sh("python -c \"open('../elders/x.txt')\""), True),
            ("Python-heredoc na cd", sh("cd data && python - <<'EOF'\nopen('../../elders/x.txt')\nEOF"), True),
            ("cd naar een map die niet bestaat", sh("cd nieuw/diep; cat ../elders/x.txt"), True),
            ("cd in een subshell telt niet door", sh("(cd data); cat ../elders/x.txt"), True),
            ("cd in een pipeline telt niet door", sh("cd data | cat; cat ../elders/x.txt"), True),
            ("cd via $(...) telt niet door", sh("X=$(cd data); cat ../elders/x.txt"), True),
            ("popd zet de map terug", sh("pushd data && popd && cat ../elders/x.txt"), True),
            ("grep-patroon en bestand buiten", sh(f"grep -n woord {E}/x.txt"), True),
            ("grep -f leest patroonbestand buiten", sh(f'grep -f "{E}/patronen.txt" README.md'), True),
            ("heredoc naar bash is code", sh("cat <<'EOF' | bash\ncat \"~/x.txt\"\nEOF"), True),
            ("PS here-string naar Python", ps("@'\nprint(open('../elders/x.txt').read())\n'@ | python -"), True),
            ("PS Set-Location in pipeline", ps("Get-ChildItem | ForEach-Object { Set-Location data }; Get-Content ../x"), True),
            # PowerShell
            ("PS binnen", ps("Get-ChildItem data; Get-Content README.md"), False),
            ("PS Select-String op een route", ps("Select-String -Pattern '/api/x' -Path data\\*.py"), False),
            ("PS here-string", ps("$t = @'\nC:\\Users en ~/x\n'@\nSet-Content notities.md $t"), False),
            ("PS vertrouwd programma", ps(f'& "{elders}\\git.exe" status'), False),
            ("PS buiten", ps(f'Get-ChildItem "{elders}"'), True),
            ("PS thuismap", ps("Get-Content $env:USERPROFILE\\x.txt"), True),
            ("PS scriptblok", ps(f"1..3 | ForEach-Object {{ Get-Content '{elders}\\x.txt' }}"), True),
        ]
        if win:
            gevallen += [
                ("Git Bash-pad buiten", sh("ls /c" + E[2:]), True),
                ("Python-heredoc leest C:-pad", sh(f"python - <<'EOF'\nopen(r'{elders}\\x.txt')\nEOF"), True),
                ("/api als Windows-pad bestaat niet", sh("curl localhost:8000 && echo /api/v1"), False),
                ("Python-literal naar een map die niet bestaat", sh("python - <<'EOF'\nx = 'C:/lob/a'\nEOF"), False),
            ]

        fouten = 0
        for naam, data, verwacht in gevallen:
            kreeg = beoordeel(data, env, home) is not None
            if kreeg != verwacht:
                fouten += 1
                print(f"FOUT  {naam}: verwacht {'vraag' if verwacht else 'geen vraag'}")
        # Losse controles: melding, kapotte invoer, Git Bash-/tmp
        reden = beoordeel(sh("ls ../elders"), env, home)["hookSpecificOutput"]["permissionDecisionReason"]
        losse = [
            ("melding toont woord en pad", "../elders -> " + elders in reden),
            ("kapotte invoer geeft een vraag", beoordeel(None, env, home) is not None),
            ("tool_input van verkeerd type geeft een vraag",
             beoordeel({"tool_name": "Read", "tool_input": "x"}, env, home) is not None),
        ]
        if win:
            losse.append(("Git Bash /tmp is de tijdelijke map",
                          binnen(norm("/tmp/x", project, home, "Bash"), os.path.realpath(tempfile.gettempdir()))))
            # Windows zet TEMP vaak in de korte 8.3-vorm (C:\Users\NAAMNA~1\...). Lang en kort pad
            # in de tijdelijke map geven allebei geen vraag (praktijk 8 december).
            import ctypes
            lang = os.path.join(basis, "tijdelijke-map-met-lange-naam")
            os.makedirs(lang, exist_ok=True)
            buffer = ctypes.create_unicode_buffer(1024)
            n = ctypes.windll.kernel32.GetShortPathNameW(lang, buffer, 1024)
            kort = buffer.value if 0 < n < 1024 else lang
            env_kort = dict(env, TEMP=kort)
            losse.append(("tijdelijke map via TEMP in korte 8.3-vorm",
                          beoordeel(geval("Read", {"file_path": os.path.join(lang, "x.txt")}), env_kort, home) is None
                          and beoordeel(sh(f'ls "{kort}"'), env_kort, home) is None))
        for naam, goed in losse:
            if not goed:
                fouten += 1
                print(f"FOUT  {naam}")
        totaal = len(gevallen) + len(losse)
        print(f"{totaal - fouten}/{totaal} geslaagd")
        return 1 if fouten else 0
    finally:
        shutil.rmtree(basis, ignore_errors=True)


if __name__ == "__main__":
    if "--zelftest" in sys.argv:
        sys.exit(zelftest())
    main()
