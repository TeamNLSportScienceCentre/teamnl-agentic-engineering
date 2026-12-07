# Data-afspraken

Er is geen universele datatoegang. De intake legt per project vast welke gegevens
er zijn, wie over het gebruik beslist, waar ze staan en wat de agent mag lezen of
laten verwerken. Ook de toegestane uitvoer, logs en foutmeldingen horen bij die
afspraak. Bij een feature hergebruik je de bestaande afspraken en bespreek je
alleen wat verandert.

## Lezen of laten verwerken

Wat de agent leest, gaat naar de modelaanbieder. Laat de agent een script
schrijven dat de data lokaal verwerkt? Dan ziet het model alleen wat het script
teruggeeft. Houd die uitvoer daarom klein en niet herleidbaar. Geef aantallen,
kolomnamen en samenvattende statistieken. Geef geen rijen of losse waarden.
Noem in foutmeldingen het rijnummer en de kolom, niet de waarde. Hoe je dat in
de code afdwingt, staat in [veilig-verwerken.md](veilig-verwerken.md).

## Wat je vastlegt

| Onderwerp | De vraag die beantwoord moet zijn |
| --- | --- |
| Bron en bevoegdheid | Welke bron is het, wie is de eigenaar en welke toestemming geldt voor dit gebruik? |
| Veiligheidsprofiel | Is het risico laag, gevoelig of hoog, en waarom? Zie [Veiligheidsprofiel](#veiligheidsprofiel). |
| Leesrechten | Welke locaties mag de agent lezen en welke zijn uitgesloten? |
| Verwerking en uitvoer | Wie draait de code, en welke resultaten mogen terug naar de agent? |
| Veiligheidsinstellingen | Welke instellingen heeft de gebruiker gekozen na het [veiligheidsvoorstel](#het-veiligheidsvoorstel), of geen? |
| Controle en beperkingen | Welke gekozen instellingen zijn getest met fictieve bestanden, en wat blijft onbekend? |

Vraag wie namens de data-eigenaar mag beslissen, bijvoorbeeld de sporter, de
bond, de data-aanbieder of de privacy officer. Vraag nooit naar namen van
individuele sporters of naar ruwe records.

Een bestand op een laptop is niet automatisch deelbaar met een AI-aanbieder.
Daarnaast gelden drie wettelijke en contractuele punten:

- Gezondheidsgegevens van sporters zijn bijzondere persoonsgegevens onder de AVG.
- Gelicentieerde data mag vaak niet aan derden worden verstrekt.
- Een AI-aanbieder is een derde.

Is de toestemming onbekend? Dan blijft het gebruik van echte data geblokkeerd.
Plannen en bouwen met fictieve voorbeelden kan wel.

## Veiligheidsprofiel

Het veiligheidsprofiel is het ingeschatte risiconiveau van de data: laag,
gevoelig of hoog, met de reden. Je leidt het af uit het antwoord op de
datavraag, dus het kost geen extra vraag. Bepaal het per project en opnieuw bij
elke nieuwe bron.

- **Stelt niets in.** Het profiel bepaalt alleen welke maatregelen je in het
  [veiligheidsvoorstel](#het-veiligheidsvoorstel) aanbiedt. Er verandert pas
  iets als de gebruiker een maatregel kiest.
- **In het plan.** Zet het profiel in het plan als inschatting, met de reden.
  Vermeld dat het voorstel voor veiligheidsinstellingen apart volgt. De
  gebruiker kan het profiel bijstellen.
- **Twijfel.** Twijfel je tussen twee niveaus? Kies dan het hogere.
- **Verlagen.** Een lager niveau kan alleen met akkoord van de gebruiker. Leg de
  reden vast in `docs/decisions.md`.
- **Nog onbekend.** Is nog niet bekend welke data er komt? Werk dan met
  fictieve data. Bepaal het profiel voordat er echte data in het project komt.

| Niveau | Voorbeelden |
| --- | --- |
| Laag | Openbare data, fictieve data, cijfers waarin geen personen te herkennen zijn |
| Gevoelig | Persoonsgegevens zoals namen en contactgegevens; prestatie- en trainingsgegevens van sporters; gelicentieerde data |
| Hoog | Identiteitsbewijzen zoals paspoort, ID-kaart en rijbewijs; BSN; gezondheids- en medische gegevens, zoals hartslag, slaap en blessures; biometrie; financiële gegevens; persoonsgegevens van minderjarigen |

Wat je per profiel voorstelt. Elke maatregel is een voorstel. De gebruiker
kiest per maatregel, en mag ook niets kiezen.

| Maatregel | Laag | Gevoelig | Hoog |
| --- | --- | --- | --- |
| Plek van echte data | `data/private/` | `data/private/` of buiten de repo | Buiten de repo, en buiten mappen die naar de cloud synchroniseren, zoals OneDrive, iCloud of Dropbox, tenzij de data-eigenaar die opslag goedkeurt. Dat geldt ook voor uitvoer en logs van echte runs: `DATA_DIR`, `OUTPUT_DIR` en `LOG_DIR` in `.env`. |
| Leesblokkades en agent-hooks | Leesblokkades en de projectmap-hook voor Claude Code, zie [agent-inrichting.md](agent-inrichting.md#projectmap-hook-claude-code) | Zoals bij laag | De sjablonen voor hoog: uitgebreide leesblokkades en de beschermhook voor Claude Code, Codex, GitHub Copilot en Mistral Vibe. Zie [agent-inrichting.md](agent-inrichting.md#bescherming-bij-risiconiveau-hoog). |
| Code | Geen | Foutmeldingen zonder waarden; alleen samenvattingen terug naar de agent | Daarnaast de echte-data-sleutel, paden via configuratie, een logfilter en een lektest. Zie [veilig-verwerken.md](veilig-verwerken.md). |
| Toegangstests ([agent-inrichting.md](agent-inrichting.md#toegangsgrenzen-testen)), voor wat is gekozen | 1 tot en met 3 | 1 tot en met 4 | 1 tot en met 5 |
| Git | Gitleaks vóór een commit, met de standaardregels | Zoals bij laag | Daarnaast `.gitleaks.toml` met regels voor persoonsnummers |
| Alleen bij de route Bestaand | Controle van de Git-geschiedenis op secrets met Gitleaks | Zoals bij laag | Zoals bij laag |

Bij hoog stel je de beschermhook voor voor elke agent die in het project kan
worden gebruikt. Kiest de gebruiker die, en werkt de agent-hook bij een agent
niet, of slagen de toegangstests niet? Meld dat dan expliciet. Adviseer om die
agent niet met echte data te gebruiken, en noteer het in `AGENTS.md` en
`docs/agent-startcontrole.md`.

## Het veiligheidsvoorstel

Het voorstel is een apart bericht, los van het plan. Wanneer je het doet, staat
in sectie 8 van de centrale instructies. Gebruik deze opbouw:

```markdown
**Voorstel veiligheidsinstellingen. Er is nog niets ingesteld.**

Veiligheidsprofiel: [laag/gevoelig/hoog] (inschatting), omdat [reden].
Al actief in dit project: [instellingen, of geen]. [Die blijven staan, tenzij je kiest ze weg te halen.]

| Maatregel | Wat het doet | Wat verandert | Wat je merkt | Wat het niet tegenhoudt |
| --- | --- | --- | --- | --- |
| [Leesblokkades voor Claude Code] | [De agent kan `.env` en `data/private/` niet openen] | [`.claude/settings.json`] | [Niets, tot de agent zo'n bestand wil lezen] | [Een script dat zelf bestanden opent] |
| [Projectmap-hook] | [Vraagt toestemming als de agent buiten de projectmap leest, schrijft of zoekt] | [`.claude/settings.json`, `.agents/hooks/`] | [Een toestemmingsvraag bij elk pad buiten de projectmap] | [Paden die een script zelf opbouwt] |

Welke wil je instellen: alle voorgestelde, een selectie of geen?
```

- **Alleen wat past.** Neem alleen maatregelen op die passen bij het profiel en
  bij de agents die de gebruiker gebruikt. Leg geen technische details uit die
  niet nodig zijn om te kiezen.
- **Eerlijk over de grenzen.** Een leesblokkade of agent-hook is een vangnet,
  geen kluis. Zeg dat in de kolom 'Wat het niet tegenhoudt'.
- **Bestaande instellingen.** Staan er al instellingen in het project? Noem ze,
  en bied aan om ze te houden of weg te halen.
- **Keuze.** Stel de keuze met de keuzetool. 'Meer uitleg' kan, zoals in de
  suggestiemodus.

## Opzetten om uit te kiezen

De opzet bepaalt hoe de agent met de data werkt. Die spreek je af in de intake,
en hij staat in het plan. Bij gevoelig of hoog adviseer je een beschermende
opzet, met het label '(voorstel)'. De gebruiker beslist.

| Opzet | Wat gaat naar het model? | Geschikt voor |
| --- | --- | --- |
| Blind bouwen: de agent krijgt alleen het schema, de gebruiker draait de code en geeft fouten door | Schema en wat de gebruiker doorgeeft | Zeer gevoelige data |
| Bouwen op nepdata: de agent maakt synthetische data en ontwikkelt daarop | Nepdata en uitvoer daarop | **Aanbevolen startpunt** |
| Sample met toestemming | Een paar echte, liefst gepseudonimiseerde rijen | Rommelige data waarbij een schema niet genoeg zegt |
| Lokaal verwerken: de agent schrijft en draait scripts op echte data, maar opent die niet zelf | Alleen de begrensde uitkomst | Gevoelige data, als de uitvoer klein blijft |
| Volledige data delen | Alles | Openbare data, of met expliciete toestemming van de eigenaar |

Bij een externe API met persoonsgegevens geldt vaak: 'de gebruiker draait het
live'. De agent leest dan geen `.env` en doet zelf geen API-calls. Hij
ontwikkelt met gemockte antwoorden. Moet de gebruiker een call uitvoeren? Dan
beschrijft de agent per call wat die doet, wat je kunt verwachten en wat de
risico's zijn. De gebruiker geeft alleen een geschoonde samenvatting terug.

## Blok voor AGENTS.md

Vul dit blok in het plan in. Bij de inrichting neem je het over in `AGENTS.md`.
Wordt het te groot, bijvoorbeeld bij meerdere bronnen? Laat de kernregels dan in
`AGENTS.md` staan en zet de details per bron in `docs/data-afspraken.md`.

Het blok bevat alleen wat in de intake is afgesproken. Veiligheidsregels komen
er pas bij na akkoord op het veiligheidsvoorstel.

```markdown
## Data access
- Data-eigenaar/bevoegde rol: [rol]. Toestemming: [omvang of nog te regelen].
- Veiligheidsprofiel: [laag / gevoelig / hoog] (inschatting), omdat [reden].
- Opzet: [blind bouwen / nepdata / sample met toestemming / lokaal verwerken / volledige data].
- Uitvoering: [gebruiker / agent lokaal / afgeschermde omgeving].
- Echte data: [plek, zoals afgesproken].
- Agent mag lezen: [afgesproken paden en soorten informatie]. Niet: [afgesproken uitsluitingen].
- Ontwikkel en test met fictieve data in data/example/; elk bestand < 1 MB.
- Veiligheidsinstellingen: [geen | gekozen maatregelen, met datum]. Zie docs/agent-startcontrole.md.
```

Na akkoord op het veiligheidsvoorstel komt er per gekozen maatregel een regel
bij. Bijvoorbeeld:

```markdown
- Leesblokkades (Claude Code): .env en varianten (behalve .env.example),
  data/private/, media/private/[, bij hoog ook output/, logs/runtime/, tmp/ en
  de externe datamap]. Instellingen in .claude/settings.json.
- Projectmap-hook: lezen, schrijven of zoeken buiten de projectmap geeft een
  toestemmingsvraag. Vaste uitzonderingen alleen na akkoord, in
  .claude/toegestane-mappen.txt (buiten Git) en in docs/decisions.md.
- Uitvoer naar de agent: alleen niet-herleidbare samenvattingen; geen echte
  rijen, secrets of waarden in foutmeldingen, logs, notebooks of exports.
- Controle op secrets vóór een commit: Gitleaks via .pre-commit-config.yaml. Sla
  die nooit over.
- Wijzigingen aan deze grenzen: alleen zichtbaar voorgesteld en na akkoord.
```

## Na akkoord: inrichten en testen

`AGENTS.md` beschrijft de afspraken en verwijst naar de concrete instellingen en
agent-hooks. Een bestand met instructies bewijst niet dat de toegang technisch is
geblokkeerd. Heeft de gebruiker in het voorstel maatregelen gekozen? Doorloop
dan deze stappen, alleen voor wat is gekozen:

1. **Instellingen en agent-hooks inrichten** voor de agents die de gebruiker gebruikt,
   volgens [agent-inrichting.md](agent-inrichting.md). Gebruik bij risiconiveau
   hoog de sjablonen uit `assets/templates/hoog-risico/`.
2. **Testen met fictieve bestanden.** Voer de toegangstests uit
   [agent-inrichting.md](agent-inrichting.md#toegangsgrenzen-testen) uit, voor
   wat is ingesteld. Test nooit met echte gevoelige data.
3. **Uitkomst vastleggen** in `docs/agent-startcontrole.md`: wat werkt, wat niet
   is geblokkeerd en wat onbekend blijft. Noem de agent, de versie en de datum.
4. **Harde isolatie**, als de gebruiker daarvoor kiest. Bij hoog stel je dit
   altijd voor, bij de andere niveaus als de agent echt niet bij de data mag
   kunnen.
   - Zet de echte data, en de uitvoer en logs van echte runs, buiten de omgeving
     waartoe de agent toegang heeft.
   - Gebruik daarvoor `DATA_DIR`, `OUTPUT_DIR` en `LOG_DIR` in `.env`, met een
     map buiten de repo, of een sandbox zonder die data.
   - Kies geen map die naar de cloud synchroniseert, zoals OneDrive, tenzij de
     data-eigenaar die opslag goedkeurt.

   Een leesblokkade is geen kluis: een script dat de agent draait, kan het
   bestand vaak nog openen.

De standaard geeft geen algemene veiligheidsgarantie. De dekking van agent-hooks,
permissies en isolatie verschilt per agent, versie en omgeving.

## Git, secrets en opschonen

- **`.gitignore`** bepaalt welke niet-gevolgde bestanden Git negeert. Het is geen
  toegangsregeling voor de agent. Het verwijdert ook niets uit bestaande commits.
- **Gitleaks vóór een commit**, als de gebruiker die kiest in het voorstel. Het
  sjabloon `pre-commit-config.yaml` wordt `.pre-commit-config.yaml` en laat
  Gitleaks gestaagde wijzigingen controleren. Activeer dat eenmalig per computer
  met `pre-commit install`. De standaardregels van Gitleaks herkennen patronen
  van secrets, maar geen persoonsgegevens. Bij risiconiveau hoog stel je daarom
  ook `.gitleaks.toml` voor, met regels voor paspoort-, ID- en BSN-nummers. Het
  sjabloon staat in `assets/templates/hoog-risico/`.
- **Secrets.** Echte sleutels blijven buiten Git. Deel alleen een
  `.env.example` zonder geheime waarden.
- **Opschonen.** Schoon logs, notebook-output en handoffs op voordat inhoud via
  een agent of via Git wordt gedeeld.

**Agent-hooks en Git-hooks** hebben elk een eigen doel. Een agent-hook grijpt in
vóór of na een handeling van de agent, bijvoorbeeld een poging om `.env` te
lezen. Een Git-hook, zoals de Gitleaks-controle, grijpt in vóór een commit,
ongeacht wie die commit maakt. Beschrijf ze in de projectdocumentatie
afzonderlijk.
