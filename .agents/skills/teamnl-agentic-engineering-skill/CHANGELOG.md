# Versiegeschiedenis: TeamNL-standaardrepo en skill

De skill hoort bij de standaardrepo. Een project noteert de gebruikte versie in
`AGENTS.md`, in de regel `TeamNL-basis:`.

## Standaardrepo 1.5.0 · skill 2.5.0 · 8 december 2026

De skill weet nu ook hoe je agent-hooks in de praktijk instelt, afstelt en
bijstelt. De basis blijft een leeg canvas: er staat niets ingesteld, en de
gebruiker beslist over elke agent-hook.

- **Nieuw: `references/hooks-instellen.md`.** Wat je doet als de gebruiker naar
  hooks vraagt, inrichten na akkoord, een onterechte toestemmingsvraag
  oplossen, de werkwijze van de agent met de projectmap-hook, en bijstellen of
  weghalen op verzoek. Met een tabel van praktijkgevallen.
- **De skill verwijst ernaar.** Vanuit sectie 8 (vragen over agent-hooks) en
  sectie 9 (werken met de projectmap-hook) van de centrale instructies, en
  vanuit `agent-inrichting.md`. De beschrijving van de skill noemt nu ook
  vragen over agent-hooks, zodat de skill daarbij start.
- **Projectmap-hook: zelftest uitgebreid** met de praktijkgevallen uit een
  project met een oudere kopie van de agent-hook (101 gevallen, was 93):
  - een JavaScript-string als `'/lob'` in een heredoc;
  - routes en documentatietekst met Windows-paden in een Python-heredoc;
  - `sed` en `echo` met een route;
  - `cd` naar de projectmap met een absoluut pad;
  - de tijdelijke map via een korte 8.3-naam.

  De werking van de agent-hook is niet veranderd: versie 2 handelde deze gevallen
  al goed af.
- **Werkafspraken voor de agent.** Relatieve paden, bestanden schrijven met de
  bestandstools in plaats van via de shell, vooraf zeggen waarom je buiten de
  repo gaat, en de agent-hook nooit omzeilen.
- **Acceptatietests:** scenario 27, hooks op verzoek en een onterechte vraag.

## Standaardrepo 1.4.0 · skill 2.4.0 · 7 december 2026

Veiligheidsinstellingen alleen na expliciet akkoord, een versiecheck bij de
start, en olympische én paralympische TeamNL-logo's. Deze uitgave bevat ook de
projectmap-hook versie 2 en de wijzigingen van 26 november hieronder.

**Veiligheid: niets automatisch**

Naar aanleiding van feedback uit het gebruik stelt de skill geen
veiligheidsinstellingen meer vanzelf in. Hij benoemt ze altijd expliciet, en
richt ze alleen in na akkoord van de gebruiker.

- **Basis zonder actieve instellingen.** `.claude/settings.json`,
  `.agents/hooks/` en `.pre-commit-config.yaml` staan niet meer in de root. De
  sjablonen blijven in `assets/templates/`. `AGENTS.md` meldt
  'Veiligheidsinstellingen: geen' en heeft geen vaste leesregels meer.
- **Veiligheidsprofiel in plaats van verplichte maatregelen.** Het risiconiveau
  (laag, gevoelig of hoog) heet in het plan het veiligheidsprofiel, als
  inschatting met de reden. Het stelt zelf niets in. De bouwstappen bevatten
  geen leesblokkades, agent-hooks, Gitleaks of codemaatregelen meer. Bij
  goedkeuring van het plan zegt de skill dat die goedkeuring geen akkoord is op
  veiligheidsinstellingen.
- **Nieuw: het veiligheidsvoorstel** (sectie 8 van de centrale instructies).
  Een apart bericht met de kop 'Er is nog niets ingesteld', het profiel en de
  instellingen die al actief zijn. Per maatregel staat erin wat die doet, wat
  er verandert, wat de gebruiker merkt en wat de maatregel niet tegenhoudt. De
  gebruiker kiest alle, een selectie of geen. Het voorstel komt aan het eind,
  eerder zodra er echte data in het project komt, of op verzoek. Tot die keuze
  werkt de agent met fictieve data.
- **Bestaande instellingen blijven staan.** De skill noemt ze in het startbeeld
  en wijzigt of verwijdert ze niet zonder akkoord. Een globale projectmap-hook
  komt in het voorstel.
- **Route Bestaand.** De scan van de Git-geschiedenis op secrets en de
  toegangsregels zijn geen bouwstappen meer. Ze staan in het voorstel.
- **Bewust behouden.** De skill opent zelf nog steeds geen `.env`,
  `data/private/` of `media/private/`, en vraagt niet om secrets. `.gitignore`
  houdt `.env`, privédata, logs en output buiten Git.
- Bijgewerkt: de centrale instructies, alle routes, `data-afspraken.md`,
  `agent-inrichting.md`, `veilig-verwerken.md`, `uitvoeren.md`,
  `plan-van-aanpak.md`, `standaardrepo.md`, `installatie.md`, de sjablonen
  (`AGENTS.md`, `agent-startcontrole.md`, `data-afspraken.md`, `env.example`,
  `logs-README.md`, `README.md`), de voorbeeldplannen, README.md en de
  acceptatietests (statische controle 8, scenario's 24 tot en met 26).

**Versiecheck bij de start**

- **Nieuw: sectie 0 en `references/versiecheck.md`.** Vóór de eerste vraag
  haalt de skill het versienummer op uit de standaardrepo, en zonder toegang
  daartoe uit de openbare cursusrepo. Hij gebruikt Git, met alleen de skillmap
  en zonder inlogvraag. Is er een nieuwere versie? Dan vraagt hij of je die
  eerst wilt installeren. Bijwerken vervangt alleen de skillmap en de
  Claude-ingang, en het skillnummer in `AGENTS.md`. Daarna begint de skill
  opnieuw. Lukt de controle niet, dan meldt hij dat in één zin.
- Elke uitgave krijgt een hoger versienummer, anders ziet de versiecheck haar
  niet. De cursusrepo moet de skill tegelijk krijgen.
- Getest op Windows, in Git Bash en PowerShell 5.1: de standaardrepo met
  toegang (7 s), de cursusrepo (3 s), en een repo zonder toegang (fout na 1 s,
  zonder inlogvraag).
- Acceptatietests: statische controle 9, scenario's 22 en 23.

**Huisstijl**

- De TeamNL-logo's mogen worden gebruikt, in de olympische én de paralympische
  variant; de stijl is niet exclusief olympisch. De regel 'nooit de ringen of
  agitos' is vervangen door: alleen officiële logobestanden, niet nagemaakt of
  samengesteld. Bijgewerkt: `teamnl-stijl.md`, `design.md` en
  `assets/brand/README.md`.

**Checklist standaardrepository**

- `docs/checklist-standaardrepository.pdf` is opnieuw opgemaakt voor 1.4.0, in
  dezelfde opmaak. `.pre-commit-config.yaml` is optioneel en alleen na akkoord.
  Thema 05 heet 'Agent- en veiligheidsinstellingen' en zegt dat leesblokkades en
  agent-hooks er alleen na akkoord op het veiligheidsvoorstel komen. Thema 06
  noemt de versiecheck. Thema 08 noemt de olympische en paralympische logo's.
- De kop toont het olympische en het paralympische TeamNL-logo naast elkaar.
  Het paralympische logo komt uit de officiële SVG op teamnl.org.
- **Nieuw: `assets/checklist/`.** Het script `maak-checklist.py` maakt de pdf
  opnieuw. Versie en datum haalt het zelf uit de skill en de CHANGELOG. De
  logo's en een README voor beheerders staan ernaast. Eerder stond de bron van
  de pdf niet in de repo.

**Basis opgeschoond**

- Plannen, handoffs en beslissingen over het bouwen van de basis zelf zijn uit
  `docs/` gehaald. Het ging om de plannen voor de projectmap-hook
  (`docs/repo-updates/`), tien handoffs en de beslissingen B-001 tot en met
  B-003. Nieuwe projecten erfden die anders. De geschiedenis staat in deze
  CHANGELOG. `docs/decisions.md` is weer gelijk aan het sjabloon.
- Acceptatietests: statische controle 10. De inleiding zegt nu dat
  testuitkomsten in de oefenrepo blijven en niet in de basis.

## Ook in 1.4.0 · 1 december 2026: projectmap-hook versie 2

De hook is opnieuw geschreven, omdat elke reparatie van een onterechte vraag de
volgende uitlokte. De hook van 26 november doorzocht alle commandotekst op iets
dat op een pad leek. Versie 2 heeft één doel: een agent kijkt niet ongemerkt
buiten de projectmap. Het script is ongeveer 450 regels plus zelftest, tegen
1962 regels in de vorige versie. De punten van 26 november hieronder zijn
historie.

- **Bestandstools precies.** Read, Write, Edit, MultiEdit, NotebookEdit, Grep en
  Glob worden op hun pad gecontroleerd. Write, Edit en NotebookEdit zijn nieuw.
- **Shell: losse woorden in plaats van alle tekst.** Alleen een woord dat zelf
  een pad is (absoluut, thuismap of met `..`) telt. Een programma dat je bij naam
  aanroept, geeft nooit een vraag. Zoekpatronen, `echo`-argumenten en wat `cat`
  via een heredoc wegschrijft, zijn tekst. In code voor een interpreter telt
  alleen een string die zelf een pad is. Een `cd` die slaagt, telt mee voor wat
  volgt, maar niet binnen `( )`, een pijp of `$( )`.
- **Nieuw: `.agents/hooks/toegestane-programmas.txt`**, met sjabloon. Programma's
  op deze lijst mogen ook met een volledig pad buiten de projectmap starten;
  hun argumenten blijven gecontroleerd. Standaard: git, python, python3, py,
  ffmpeg, ffprobe, node, npm, npx, pytest, uv, pip en pip3.
- **Duidelijke melding.** De vraag noemt het woord uit het commando en het pad
  waar het op uitkomt (`../data -> C:\...\data`). Voorheen stond er alleen een
  absoluut pad, dat soms niet in het commando voorkwam.
- **Grensbestanden.** Een bestandstool die de hook, de twee lijsten of
  `.claude/settings*.json` wijzigt, geeft altijd een vraag.
- **Fouten vallen op.** Een fout in de hook of onleesbare invoer geeft een vraag.
  Het commando eindigt niet meer op `|| exit 0`; met `"onFailure": "block"`
  blokkeert Claude Code de actie als Python of het script ontbreekt.
- **Bewust niet:** paden die een script of variabele zelf opbouwt, en een `cd`
  die door `&&` of `||` mogelijk wordt overgeslagen. Een hook die tekst leest,
  kan dat niet betrouwbaar; daarvoor is een sandbox nodig.
- Instellingen (basis en hoog risico), agent-inrichting, acceptatietests,
  standaardrepo, README en AGENTS.md bijgewerkt.
- Getest: zelftest 93/93 op Windows (Python 3.12) en 89/89 in WSL (Python
  3.12.3); syntaxis geschikt voor Python 3.8. Daarnaast de 203 gevallen uit de
  zelftest van de vorige versie: 187 gelijk, 9 bewuste missers (onder andere
  overgeslagen cd's) en 7 extra vragen (Write buiten de projectmap, een
  bestaand buitenpad als string in uitgevoerde code).
- Praktijktest op 1 december 2026, Claude Code 2.1.323 op Windows 11 (VS Code),
  18 stappen uit scenario 18. Programma's bij naam, een vertrouwd programma met
  volledig pad, `cd` binnen de projectmap, en Read en PowerShell binnen de
  projectmap gaven geen vraag. Read, Bash, Glob, PowerShell en Write buiten de
  projectmap, een onbekend programma met volledig pad en een Edit van de lijst
  gaven wel een vraag. Niet getest: een sessie in WSL en het gedrag als de hook
  ontbreekt.
- **"Agent-hook" in plaats van "hook".** Alleen "hook" bleek te algemeen: een
  agent die je vraagt een hook in te stellen, denkt soms aan een Git-hook. De
  skill, de sjablonen, README.md en `docs/agent-startcontrole.md` zeggen nu
  "agent-hook". Paden, bestandsnamen, configuratiesleutels en namen als
  projectmap-hook en beschermhook blijven gelijk.

## Ook in 1.4.0 · 26 november 2026

- Projectmap-hook en hook-sjabloon: herkenbare Python-invoer via een
  Bash-heredoc wordt als Python geanalyseerd. URL-delen binnen opgeslagen
  broncode veroorzaken daardoor geen onterechte melding van paden op C:.
- De zelftest controleert ook padvariabelen, f-strings, uitvoerbare code,
  shelluitbreidingen, onbekende invoer en opdrachten na de heredoc. De
  toegestane mappen blijven gelijk. De shellcontrole blijft een heuristiek.
- Aanvullende reparatie na een praktijkmelding: ook `cat >> bestand <<'EOF'`
  schrijft letterlijke gegevens. URL-delen in die inhoud worden niet als
  bestandspaden gemeld. Het doelpad, shelluitbreidingen zonder quotes en
  opdrachten na de heredoc blijven gecontroleerd. Pipelines en onbekende
  constructies houden de bestaande controle. Omleidingen vóór en na de
  heredoc-aanduiding worden ondersteund.
- Aanvullende reparatie voor opvolgende `cd`-opdrachten: relatieve paden worden
  beoordeeld vanuit de herkenbare werkmap na een letterlijke cd naar een
  bestaande map. Mogelijk overgeslagen opdrachten houden de eerdere werkmap
  ook aan. Een pipeline of subshell verandert de buitenste werkmap niet.
  Onbekende constructies blijven onder de bestaande heuristiek vallen.
- Aanvullende reparatie voor HTTP-routes in Python: URL-literals bij bekende
  TestClient-, httpx- en requests-clients gelden als URL. Imports en eenvoudige
  clienttoekenningen moeten ondubbelzinnig zijn. Andere argumenten, bestanden,
  onbekende clients en overschreven namen houden de gewone padcontrole.
- Rechtstreeks op Windows getest vóór en na de reparatie met het zichtbare
  screenshotfragment als JSON via stdin (LF en CRLF), de overige gemelde routes
  apart synthetisch getest. De commandotekst en live modelaanroep zijn niet
  uitgevoerd; echte bestandstoegang blijft een vraag geven.
- Werkmap en resultaat worden per Bash-uitvoertak gevolgd. Een na `&&`
  overgeslagen cd veroorzaakt geen onterechte buitenmap bij een latere opdracht
  in dezelfde keten; na een puntkomma blijft die tak wel meetellen. Ook nog aan
  te maken mappen, `2>&1`, `&>`, pipelines en `|&` worden meegenomen.
- Letterlijke grep/rg-zoekpatronen (ook git grep) gelden als tekst. Bestandspaden,
  patroonbestanden en shelluitbreidingen blijven gecontroleerd; onbekende opties
  houden de gewone controle. Python-routevariabelen gelden alleen als URL als
  ze eenmaal toegewezen zijn en alle gewone verwijzingen URL-argumenten zijn.
- Het volledige opnamecommando uit de nieuwe praktijkmelding is als tekst vóór
  en na de reparatie op Windows getest: de onterechte C:\Users-melding verdwijnt,
  echte toegang buiten het project blijft vragen. Geen opname of ffmpeg gestart.
- Git Bash-/tmp wordt op Windows met Git-cygpath naar de werkelijke map
  vertaald en aan dezelfde toegestane mappen getoetst. Geen extra uitzondering.
  Native Windows-Python, PowerShell en Read houden hun Windows-padbetekenis;
  een onbekende of falende vertaler houdt de gewone controle. Een `..` binnen
  een volledig absoluut pad wordt niet daarnaast als los relatief pad beoordeeld.
- Volledig /tmp-screenshotcommando vóór/na als tekst via JSON op Windows getest,
  met controles voor echte C:-paden, ontsnappen uit de tijdelijke map en een
  vertaling buiten de toegestane mappen. Geen touch/find/date uitgevoerd.
- Aanvulling voor geneste quotes in commandosubstituties: de /tmp-vertaling
  herkent nu letterlijke shellpaden binnen en na `$(...)` met eigen quotes.
  Windows-Python-broncode blijft tekst. De volledige nieuwe voortgangsvariant
  is rechtstreeks vóór/na op Windows getest; zestien /tmp-controles slagen.
- Getest: 170/170 gevallen op Windows en 168/168 op Linux, inclusief JSON via
  stdin. Hook en sjabloon zijn identiek. Geen nieuwe praktijktest in een
  lopende Claude Code-sessie.
- Brede reparatie van onterechte meldingen, met kennis van shellsyntaxis,
  werkmap en de betekenis van argumenten:
  - Een pad onder een topmap die niet bestaat (`C:\api`, `/verhuizen`) geeft
    geen vraag meer: daar kunnen geen gegevens staan. `/home`, `/Users` en
    dergelijke blijven altijd gecontroleerd.
  - Tekstargumenten zijn geen paden: commitberichten (`-m`, ook
    `"$(cat <<'EOF' …)"`), gh-titels en -teksten, echo/printf/Write-Output,
    zoekpatronen van grep, rg (ook met `-t`, `-g`, `--include`, `-A3`) en
    Select-String, sed- en awk-scripts, en tekstbewerkingen in Python
    (`s.replace(a, b)`). Bestandsargumenten en omleidingen blijven paden.
  - `python -c` wordt als Python geanalyseerd, net als heredocs.
  - Bash wordt als boom gelezen: subshells, `$(…)`, processubstitutie,
    `pushd`/`popd` en `cd "$d"` in een for-lus met letterlijke waarden.
  - PowerShell volgt `Set-Location`, `cd`, `Push-/Pop-Location`, here-strings
    (ook `@'…'@ | python -`) en tekstargumenten.
  - Een opdracht met onbekende uitkomst geldt als geslaagd. Een pad uit een
    hypothetische fouttak (bijvoorbeeld als `cp` mislukt) geeft geen vraag meer.
  - De aanroep probeert `python` en daarna `python3`, voor macOS en Linux.
- Getest: 235/235 op Windows (Python 3.12 en 3.9) en 233/233 op Linux
  (Python 3.12), plus de aanroep met alleen `python3`. Alle eerdere
  praktijkcommando's slagen, met tegenvoorbeelden naar een bestaande map buiten
  het project. macOS niet rechtstreeks getest; buiten de Git Bash-delen bevat
  het script geen Windows-specifieke code.

## Standaardrepo 1.3.0 · skill 2.3.0 · 24 november 2026

Beginnen met eigen bestanden. Een deelnemer kan een nieuw project starten in een
map waarin al een aanzet staat, zoals notities, documentatie of een eerste
script. Die bestanden kunnen startmateriaal zijn, niet alleen eerder werk.

**Skill**

- **Startsituatie in twee stappen.** Eerst bepaalt de skill welke van de vier
  situaties het is. Daarna kijkt hij of er eigen bestanden staan: geen, een
  aanzet of een werkend project. Hij kijkt daarvoor alleen naar namen, soorten
  bestanden en mappen, en opent geen inhoud. Een aanzet leidt naar Nieuw
  project, een werkend project naar Bestaande repo op orde brengen.
- **Startbeeld.** De routevraag begint met één of twee zinnen over wat de skill
  zag, met soorten en aantallen. Een databestand noemt hij alleen als soort. Zonder
  eigen bestanden volgt de tip om bestaande bestanden eerst in de map te zetten.
- **Vraag over eigen bestanden.** In de route Nieuw project is dat de eerste
  inhoudelijke vraag: waarvoor zijn ze, mag de agent ze lezen en mag hij een plek
  voorstellen? De vraag geldt als de vraag van thema 5, dus er komt geen vraag
  bij. Thema 3 vraagt daarna alleen nog naar materiaal buiten de map.
- **Drie rollen.** Elk eigen bestand krijgt in het plan een rol: startmateriaal,
  referentie of data. De gebruiker kiest. Bij twijfel stelt de skill referentie
  voor. Code of eerder werk buiten de map blijft referentie.
- **Plansjablonen.** Het korte en het uitgebreide plan voor een nieuw project
  hebben een tabel Eigen bestanden, met per bestand de rol en de plek.
- **Inrichting.** Een nieuwe stap Eigen bestanden ordenen, na de data-afspraken:
  - de gebruiker verplaatst databestanden zelf, omdat de toegangsregels de plek
    ook voor de agent blokkeren;
  - de agent verplaatst de rest met `git mv`, of legt zonder Git in het plan vast
    wat waarheen ging;
  - een secret in startcode wordt niet getoond, maar vervangen door een
    verwijzing naar `.env`;
  - er wordt geen eigen bestand verwijderd, en geen map waarin nog een eigen
    bestand staat.

**Standaardrepo**

- **README.** Een nieuwe stap bij Snel starten: zet je eerste bestanden in de
  map, maar nog geen echte data. De sectie over een bestaande repository geldt
  nu ook voor een bestaande map, met de route die de skill aanbeveelt.
- **Acceptatietests.** Scenario 1 en 8 controleren het startbeeld. Nieuwe
  scenario's 19 tot en met 21 gaan over een basisrepo en een map met een aanzet.

**Nog niet getest**

- De scenario's 1, 8 en 19 tot en met 21 in een echte sessie.

## Standaardrepo 1.2.0 · skill 2.2.0 · 19 november 2026

Hooks per project in plaats van per gebruiker. De projectmap-hook zat eerder
in de instellingen van één gebruiker (`~/.claude/settings.json`) en gold zo voor
al diens projecten. Nu zit hij in de basis en richt de skill hem per project in.

**Standaardrepo**

- **Nieuwe projectmap-hook `.agents/hooks/buiten-projectmap.py`**, met sjabloon
  `assets/templates/buiten-projectmap.py`. Claude Code vraagt om toestemming
  voordat het buiten de projectmap leest of zoekt.
  - Zonder vragen toegestaan: de projectmap, `~/.claude`, de tijdelijke map,
    `additionalDirectories` en de mappen in `.claude/toegestane-mappen.txt`.
  - Herkent paden voor Windows, Git Bash, macOS en Linux, de thuismap en `..`.
  - Heeft een zelftest: `--zelftest`.
  - Bij een fout gaat de actie door. De hook is een vangnet, geen
    beveiligingsgrens. Het commando eindigt op `|| exit 0`: zonder die
    toevoeging zou een ontbrekend script (Python-exitcode 2) elke lees- en
    zoekactie blokkeren.
- **`.claude/settings.json`** en het sjabloon roepen de hook aan bij
  `PreToolUse`. Het sjabloon voor risiconiveau hoog doet dat ook, naast de
  beschermhook.
- **`.claude/toegestane-mappen.txt`** bevat de vaste uitzonderingen per project.
  Het staat in `.gitignore`, omdat paden per computer verschillen.
- **`docs/agent-startcontrole.md`** heeft een tabel voor de projectmap-hook.
- **`AGENTS.md`** noemt de hook en de regel voor mappen buiten de projectmap.

**Skill**

- `agent-inrichting.md` heeft een nieuwe paragraaf 'Projectmap-hook (Claude
  Code)': wat de hook doet, hoe je hem inricht, hoe je een uitzondering
  vastlegt en wat hij niet tegenhoudt.
- De routes Nieuw project en Bestaand controleren de hook bij de stap
  Data-afspraken of Toegangsregels. Staat er nog een globale versie van de hook
  bij de gebruiker? Dan stelt de skill voor om die te verwijderen.
- Een nieuwe vaste grens: hooks horen in het project, niet in de instellingen
  van de gebruiker. Een map buiten de repo komt pas na akkoord in
  `.claude/toegestane-mappen.txt`, en de keuze komt in `docs/decisions.md`.

**Getest en niet getest**

- **Wel getest, op Windows 11 met Git Bash:**
  - de zelftest van het hookscript: 30 gevallen, ook via stdin;
  - het commando uit `.claude/settings.json`: een vraag bij een pad buiten
    het project, stilte binnen het project, en exitcode 0 bij een ontbrekend
    script;
  - in een lopende sessie van Claude Code: de hook uit de projectinstellingen
    draait zonder herstart, en `CLAUDE_PROJECT_DIR` wordt ingevuld.
- **Nog niet getest:**
  - de zelftest op macOS en Linux;
  - Claude Code op Windows zonder Git Bash, dat dan PowerShell gebruikt;
  - de hook in Copilot, dat de hooks in `.claude/settings.json` ook leest.

## Standaardrepo 1.1.0 · skill 2.1.0 · 19 november 2026

Extra bescherming voor gevoelige data, voor alle ondersteunde agents.

**Skill**

- **Risiconiveaus.** Er zijn drie niveaus: laag, gevoelig en hoog. De skill leidt
  het niveau af uit het antwoord op de datavraag, zonder extra vraag, en zet het
  met de reden in het plan. Elk niveau heeft verplichte maatregelen. Bij hoog
  zijn dat:
  - alleen blind bouwen of bouwen op nepdata;
  - echte data, uitvoer en logs buiten de repo en buiten synchronisatiemappen
    zoals OneDrive;
  - de beschermhook voor alle vier de agents;
  - de echte-data-sleutel;
  - maatregelen in de code;
  - een lektest;
  - Gitleaks-regels voor persoonsnummers.
- **Nieuwe referentie `veilig-verwerken.md`.** Die beschrijft:
  - **de echte-data-sleutel.** De code raakt echte data alleen als de gebruiker
    `TEAMNL_ECHTE_DATA=1` zelf in een eigen terminal zet. Zonder sleutel valt de
    code terug op fictieve data. Een agent die het programma per ongeluk start,
    raakt zo geen echte data;
  - paden via configuratie, met een controle bij het starten;
  - alleen samenvattingen tonen;
  - foutmeldingen zonder waarden;
  - een logfilter;
  - een lektest met nepwaarden.
- **Toegangstests.** Er is een vijfde test bijgekomen: lekpaden via uitvoer,
  logs, uitvoerbestanden en tijdelijke bestanden. Het risiconiveau bepaalt welke
  tests verplicht zijn. Een agent waarvoor de tests bij hoog niet slagen,
  gebruik je niet in het project. De gebruiker maakt de proefbestanden, omdat de
  leesblokkades de agent ook het schrijven verhinderen.
- **Plansjablonen en routes.** Ze noemen het risiconiveau, en een feature kan het
  niveau verhogen.
- **Inrichting per agent.** `agent-inrichting.md` beschrijft per agent:
  - de hooks;
  - het gedrag bij een falende hook;
  - de stappen die de gebruiker moet doen om de hook te activeren;
  - de restrisico's.

  De gegevens zijn nagelopen in de documentatie van 18 november 2026.

**Standaardrepo**

- **Nieuwe sjablonen in `assets/templates/hoog-risico/`.** Ze komen alleen in een
  project met risiconiveau hoog, niet in de basis, en dan altijd voor alle vier de
  agents:
  - `bescherm-gevoelige-data.py`: één hookscript voor Claude Code, Codex, GitHub
    Copilot en Mistral Vibe, met een zelftest;
  - `claude-settings.json`: de enige lijst met verboden paden. Die bevat
    wijzigblokkades op de instellingen en hookconfiguraties van alle agents;
  - `codex-hooks.json`, `copilot-hooks.json` en `vibe-hooks.toml`: de aanroep van
    de hook per agent;
  - `gitleaks.toml`: regels voor persoonsnummers.
- **Wat het hookscript doet.**
  - *Vooraf:* het weigert acties op de verboden paden. Dat geldt ook via
    shellcommando's, zoekopdrachten, patches, jokertekens en recursief zoeken.
    Het weigert ook commando's met de echte-data-sleutel, en alle
    shellcommando's als die sleutel in de omgeving van de agent staat.
  - *Achteraf:* het maskeert paspoort-, ID- en BSN-nummers in de uitvoer.
  - *Bij een fout:* het weigert de actie, in het formaat van de agent.
- **Kleine aanpassingen in bestaande bestanden:**
  - `.env.example` noemt ook `OUTPUT_DIR` en `LOG_DIR`;
  - `logs/README.md` beschrijft de logs bij hoog;
  - `docs/data-afspraken.md` heeft een kolom voor het risiconiveau;
  - `docs/agent-startcontrole.md` heeft een kolom voor de lektest en een regel
    per agent.
- **Opgeschoond.** De ontwikkelverslagen van de basis staan niet meer in
  `docs/handoffs/`. Die map bevat in de basis alleen nog de README. De
  geschiedenis van de basis staat in deze CHANGELOG.

**Getest en niet getest**

- **Wel getest:**
  - de zelftest van het hookscript: 69 gevallen, met de invoer- en
    antwoordformaten van alle vier de agents;
  - de aanroep via stdin;
  - de codevoorbeelden uit `veilig-verwerken.md`, inclusief de
    echte-data-sleutel, in een nepproject.
- **Nog niet getest:**
  - de hooks in een echte sessie van Claude Code, Codex, Copilot en Vibe;
  - `gitleaks.toml` met Gitleaks zelf.

## Standaardrepo 1.0.0 · skill 2.0.0 · 17 november 2026

Eerste versie van de standaardrepo. De intake-skill is uitgebreid tot een skill
met drie routes en heet nu `teamnl-agentic-engineering-skill`. Gebaseerd op de
ontwerpdocumenten 'Standaardrepository voor TeamNL projecten' en 'Uitbreiding
van de TeamNL intake skill' van 16 november 2026.

**Standaardrepo**

- Compacte kern met:
  - `README.md`, `AGENTS.md` en `CLAUDE.md`;
  - `.gitignore`, `.gitattributes` en de Gitleaks-controle vóór een commit;
  - standaard leesblokkades voor Claude Code;
  - `docs/decisions.md`, `docs/handoffs/`, `docs/agent-startcontrole.md` en `logs/`.
- Vaste locaties voor plannen: `docs/project/`, `specs/<feature>/` en
  `docs/repo-updates/<moment>/`.
- Het volledige geraamte is zichtbaar: alle standaardmappen, elk met een korte
  README, en `.gitkeep` waar de inhoud buiten Git blijft. Er zijn
  voorbeeldbestanden voor één fictieve casus:
  - drie voorbeeldplannen;
  - voorbeelddata;
  - een testbestand;
  - een voorbeeldafbeelding.

  Ook staan `design.md`, `.env.example` en de installatiescripts al in de root.
  Bij de inrichting houdt een project alleen wat het nodig heeft. De skill
  verwijdert de rest en de voorbeelden, na akkoord op het plan.
- Sjablonen in `assets/templates/` zodat de skill ook buiten de basisrepo werkt:
  - de bestanden van de kern;
  - een projectREADME en de README's voor data en logs;
  - de handoff;
  - `design.md` met de TeamNL-stijl;
  - installatiescripts voor Windows en macOS/Linux.
- De naam `docs/decisions.md` is gekozen in kleine letters. Het naslagwerk
  noemt elders `DECISIONS.md`.

**Skill (was teamnl-agentic-engineering-intake-skill 1.x)**

- Drie routes: nieuw project, bestaande repo op orde brengen (inclusief een
  update van de basis) en nieuwe feature.
- De korte feature-intake telt hooguit vijf vragen, inclusief keuze- en
  verduidelijkingsvragen. De route Nieuw project behoudt de acht thema's en de
  limieten uit versie 1. De route Bestaand gebruikt zes thema's met dezelfde
  limieten per thema.
- Een optionele suggestiemodus: twee of drie opties met uitleg, en de optie
  'Meer uitleg'.
- Git-keuzes komen alleen in de uitgebreide intake aan bod. De uitzondering is
  nieuwe gevoelige onderdelen.
- Het plan wordt opgeslagen op de standaardlocatie, zonder een ander plan te
  overschrijven, en staat altijd leesbaar in het gesprek.
- Na expliciete goedkeuring voert de skill het plan uit:
  - in kleine bouwstappen met controlemomenten;
  - met automatische tests;
  - met bijgewerkte `AGENTS.md`, beslissingen en handoffs.
- De verdiepingsronde start alleen op verzoek, met hooguit tien vragen per ronde.
- De ingangen per agent zijn gecontroleerd tegen de documentatie van
  17 november 2026. Copilot gebruikt `.agents/skills/`, dus een aparte ingang
  is niet nodig. In de praktijk is nog niets getest.

**Voorlopig, nog af te stemmen**

- De vraaglimieten voor de routes Nieuw en Bestaand, voor Uitgebreid bij een
  feature en voor de verdiepingsronde.
- De definitieve bestandslocaties.
- De uitvoering van keuzeknoppen per plugin.
- De distributie van de basis en het overnemen van updates.
- Welke TeamNL-logo's mee mogen.

## Intake-skill 1.x · oktober tot november 2026

De versie in de cursusrepository `teamnl-agentic-engineering`, commit 4c20fc5.
Die versie bood een korte of uitgebreide intake met acht thema's en leverde
alleen een plan, zonder wijzigingen aan de repository.
