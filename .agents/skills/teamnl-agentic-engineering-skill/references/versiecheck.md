# Versiecheck en bijwerken van de skill

Bij de start controleert de skill of er een nieuwere versie is, zie sectie 0 van
de centrale instructies. Dit bestand geeft de bronnen, de commando's en de
stappen om bij te werken.

## Bronnen

Probeer de bronnen in deze volgorde. Stop bij de eerste die lukt.

| Bron | Adres | Toegang |
| --- | --- | --- |
| 1. TeamNL-standaardrepo | `https://github.com/TeamNLSportScienceCentre/teamnl-standard-repository.git` | Privé: lukt alleen als Git op deze computer toegang heeft tot de organisatie |
| 2. Cursusrepo | `https://github.com/TeamNLSportScienceCentre/teamnl-agentic-engineering.git` | Openbaar |

Beide bevatten de skill op dezelfde plek:

- `.agents/skills/teamnl-agentic-engineering-skill/`;
- `.claude/skills/teamnl-agentic-engineering-skill/SKILL.md`.

Het versienummer staat in de regel `Versie` bovenaan
`teamnl-agentic-engineering-skill.md`.

## Versie ophalen

Haal alleen de skillmap op, in een nieuwe tijdelijke map buiten het project. De
omgevingsvariabelen voorkomen dat Git om een wachtwoord of inlog vraagt. Zonder
toegang faalt het commando dan direct, en ga je naar de volgende bron.

**macOS, Linux of Git Bash:**

```sh
tmp="$(mktemp -d)"
GIT_TERMINAL_PROMPT=0 GCM_INTERACTIVE=never git clone --quiet --depth 1 --filter=blob:none --sparse "<adres>" "$tmp/teamnl" &&
git -C "$tmp/teamnl" sparse-checkout set .agents/skills/teamnl-agentic-engineering-skill .claude/skills/teamnl-agentic-engineering-skill &&
grep -m1 '^Versie ' "$tmp/teamnl/.agents/skills/teamnl-agentic-engineering-skill/teamnl-agentic-engineering-skill.md"
```

**Windows PowerShell:**

```powershell
$tmp = Join-Path ([IO.Path]::GetTempPath()) ("teamnl-" + [guid]::NewGuid())
$env:GIT_TERMINAL_PROMPT = "0"; $env:GCM_INTERACTIVE = "never"
git clone --quiet --depth 1 --filter=blob:none --sparse "<adres>" "$tmp"
if ($LASTEXITCODE -eq 0) { git -C "$tmp" sparse-checkout set .agents/skills/teamnl-agentic-engineering-skill .claude/skills/teamnl-agentic-engineering-skill }
if ($LASTEXITCODE -eq 0) { Get-Content "$tmp/.agents/skills/teamnl-agentic-engineering-skill/teamnl-agentic-engineering-skill.md" | Select-String '^Versie ' | Select-Object -First 1 }
```

Onthoud het pad van de tijdelijke map. Je hebt het nodig bij het bijwerken. In
PowerShell is dat `$tmp`, in Bash `$tmp/teamnl`.

- **Vergelijken.** Vergelijk de nummers per deel: eerst het eerste getal, dan
  het tweede, dan het derde. 2.10.0 is dus nieuwer dan 2.9.0.
- **Wat is er nieuw?** Lees in de opgehaalde `CHANGELOG.md` de secties die
  nieuwer zijn dan de eigen versie. Vat ze samen in twee of drie punten.
- **Geen Git of geen netwerk?** Is Git niet geïnstalleerd, of vraagt de agent
  om netwerktoegang en weigert de gebruiker? Zeg dan in één zin dat controleren
  niet lukte, en ga verder. Installeer hiervoor niets.
- **Netwerktoegang vragen.** Sommige agents vragen toestemming voor
  netwerktoegang, bijvoorbeeld Codex in de sandbox. Zeg er dan in één zin bij
  dat dit de versiecheck is, en dat die alleen de skill ophaalt.
- **Opruimen.** Is de opgehaalde versie niet nieuwer, of kiest de gebruiker
  'Doorgaan'? Verwijder dan de tijdelijke map.

## Bijwerken

Voer deze stappen alleen uit als de gebruiker in de versievraag voor bijwerken
heeft gekozen. De vraag noemde al wat er gebeurt. Dat antwoord is het akkoord.

1. **Plek van de skill.** Werk de skill bij op de plek waar je hem nu leest.
   Meestal is dat de projectmap. Staat hij in de gebruikersmap, zoals
   `~/.agents/skills/` en `~/.claude/skills/`? Dan is dat een wijziging buiten
   het project. Zeg dat in de versievraag erbij.
2. **Eigen wijzigingen.** Controleer met `git status` of er wijzigingen in de
   skillmap staan. Zijn die er? Laat ze dan zien en vraag of ze weg mogen,
   voordat je verder gaat.
3. **Vervangen.** Verwijder de oude skillmap en kopieer de nieuwe. Zo verdwijnen
   ook bestanden die in de nieuwe versie niet meer bestaan. Vervang ook de
   ingang voor Claude Code.

   **macOS, Linux of Git Bash** (met `$tmp/teamnl` uit de versiecheck):

   ```sh
   rm -rf .agents/skills/teamnl-agentic-engineering-skill
   cp -R "$tmp/teamnl/.agents/skills/teamnl-agentic-engineering-skill" .agents/skills/
   mkdir -p .claude/skills/teamnl-agentic-engineering-skill
   cp "$tmp/teamnl/.claude/skills/teamnl-agentic-engineering-skill/SKILL.md" .claude/skills/teamnl-agentic-engineering-skill/
   rm -rf "$tmp"
   ```

   **Windows PowerShell** (met `$tmp` uit de versiecheck):

   ```powershell
   Remove-Item -Recurse -Force .agents/skills/teamnl-agentic-engineering-skill
   Copy-Item -Recurse "$tmp/.agents/skills/teamnl-agentic-engineering-skill" .agents/skills/
   New-Item -ItemType Directory -Force .claude/skills/teamnl-agentic-engineering-skill | Out-Null
   Copy-Item "$tmp/.claude/skills/teamnl-agentic-engineering-skill/SKILL.md" .claude/skills/teamnl-agentic-engineering-skill/
   Remove-Item -Recurse -Force $tmp
   ```

   Werkt de shell niet meer vanuit de projectmap, of is `$tmp` niet meer
   bekend? Gebruik dan volledige paden.
4. **Versie vastleggen.** Staat in `AGENTS.md` de regel `TeamNL-basis:`? Werk
   daarin het versienummer van de skill bij. Het nummer van de standaardrepo
   blijft staan, want de andere basisbestanden zijn niet veranderd.
5. **Melden.** Zeg in één of twee zinnen wat er is vervangen. Noemt de CHANGELOG
   ook wijzigingen in basisbestanden buiten de skillmap, zoals `AGENTS.md` of
   sjablonen? Zeg dan dat die met de route Bestaande repo op orde brengen
   kunnen worden bijgewerkt. Commit niets, tenzij de gebruiker daarom vraagt.
6. **Opnieuw beginnen.** Lees `SKILL.md` en de nieuwe centrale instructies, en
   volg die vanaf sectie 1. De versiecheck sla je in deze sessie over.

Mislukt een stap? Stop dan en meld wat er misging. Staat de skillmap in Git?
Dan zet `git checkout -- .agents/skills/teamnl-agentic-engineering-skill .claude/skills/teamnl-agentic-engineering-skill`
de oude versie terug.

## De hele basis bijwerken

De versiecheck werkt alleen de skill bij. Wil de gebruiker ook de andere
basisbestanden bijwerken? Volg dan de route Bestaande repo op orde brengen,
onder [Update naar een nieuwere versie van de basis](route-bestaande-repo.md#update-naar-een-nieuwere-versie-van-de-basis).
Daarvoor kun je de hele basis ophalen met hetzelfde `git clone`-commando, maar
zonder `--filter=blob:none --sparse` en zonder `sparse-checkout`.
