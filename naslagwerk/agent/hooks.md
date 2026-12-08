---
titel: "Agent-hooks: de agent technisch tegenhouden"
categorie: wat-mag-hij
moeilijkheid: 2
---

# Agent-hooks: de agent technisch tegenhouden

## In één zin
Een agent-hook is een kleine, automatische controle die meekijkt vóórdat je agent iets doet, en de actie tegenhoudt als die niet mag.

## Waarom
Een afspraak in [`AGENTS.md`](../repo/agents-md.md) ("open `data/private/` niet") is een bordje: de agent leest het en houdt zich er meestal aan, maar het blijft een verzoek. Een agent-hook is een slagboom: hij controleert elke actie waarvoor je hem instelt. Zo blijft je brondata dicht, ook als de agent zich vergist of jij even niet oplet bij het goedkeuren.

## Wanneer wel, wanneer (nog) niet
- **Wel:** je project heeft data die de agent niet mag zien (atleetdata, data van een externe partij), en je wilt dat niet alleen afspreken maar ook afdwingen.
- **Nog niet:** je werkt alleen met nepdata. Begin dan met een goede scheiding van [data folders](../repo/data-folders.md).
- Een agent-hook vervangt geen toestemming van de data-eigenaar. Mag de data helemaal niet in de buurt van een AI-aanbieder, zet hem dan ook buiten je projectmap.

## Zo begin je
Werk je met de TeamNL-skill? Vraag dan: *"Stel de hooks in."* De skill doet een voorstel met de kop 'Er is nog niets ingesteld', legt per agent-hook uit wat die doet en wat je ervan merkt, en richt alleen in wat jij kiest. De standaardrepo zelf heeft geen agent-hooks aan staan: jij beslist.

Zonder skill hoef je het script ook niet zelf te schrijven. Vraag je agent:
> *"Stel voor dit project een agent-hook in die voorkomt dat je bestanden in `data/private/` opent. Laat eerst zien wat je gaat aanpassen."*

Bij Claude Code ziet dat er ongeveer zo uit. `.claude/settings.json` zet de agent-hook aan:
```json
{
  "hooks": {
    "PreToolUse": [
      { "matcher": "Read|Edit|Write|Bash",
        "hooks": [ { "type": "command", "command": "python scripts/hooks/check_toegang.py" } ] }
    ]
  }
}
```
`scripts/hooks/check_toegang.py` doet de controle. De agent geeft de geplande actie als JSON door; exitcode 2 houdt de actie tegen en de tekst op stderr hoort de agent als uitleg:
```python
import json, sys
actie = json.dumps(json.load(sys.stdin).get("tool_input", {}))
if "data/private" in actie.replace("\\\\", "/"):
    print("Geblokkeerd: data/private/ is afgeschermd voor de agent.", file=sys.stderr)
    sys.exit(2)
```
**Test hem altijd:** vraag de agent een nepbestand in `data/private/` te openen en kijk naar de melding van de agent-hook zelf, niet alleen naar wat de agent zegt.

Codex en GitHub Copilot in VS Code hebben vergelijkbare agent-hooks met een eigen plek en eigen namen. Het idee is hetzelfde; controleer de actuele documentatie van jouw agent.

## Afstellen: als hij te vaak vraagt
Een agent-hook die steeds onterecht om toestemming vraagt, werkt averechts: je gaat op de automatische piloot 'Yes' kiezen. Los het op, maar zet de slagboom niet stilletjes open.
- **Lees de melding.** Die noemt het woord uit het commando en het pad waar dat op uitkomt, bijvoorbeeld `'/lob' -> C:\lob`.
- **Is het tekst, geen pad?** Een route als `/api/v1`, een string in code of een voorbeeldpad in documentatie hoort geen vraag te geven. Gebeurt dat toch, dan heeft je project vaak een oudere kopie van de agent-hook. Laat de skill de nieuwste versie voorstellen.
- **Een echte map die je vaak nodig hebt?** Laat de agent voorstellen die als uitzondering vast te leggen (bij de projectmap-hook: `.claude/toegestane-mappen.txt`). Jij keurt goed.
- **'Yes, and don't ask again' helpt niet.** De agent-hook draait vóór elke vraag opnieuw.
- **Help de agent.** Laat hem relatieve paden gebruiken, bestanden schrijven met zijn eigen bestandstools in plaats van via scripts in de shell, en vooraf zeggen waarom hij buiten de projectmap gaat. Hij mag de agent-hook nooit omzeilen, bijvoorbeeld met een pad uit een variabele.
- **Test na elke wijziging:** draai de zelftest van de agent-hook en controleer dat een bestand naast je project nog steeds een vraag geeft.

De details staan in de skill: [`hooks-instellen.md`](../../.agents/skills/teamnl-agentic-engineering-skill/references/hooks-instellen.md).

## Valkuilen
- **Een agent-hook controleert alleen wat je hem laat controleren.** Een agent die een Python-script schrijft dat het bestand alsnog opent, of een pad anders schrijft, kan langs een simpele tekstcontrole. Combineer agent-hooks met [deny-regels](permissies-en-guardrails.md) en, voor echt gevoelige data, een [sandbox](sandbox.md) of data buiten de projectmap.
- Een agent-hook is iets anders dan een Git-hook ([pre-commit](../repo/gitleaks-pre-commit.md)): die kijkt pas mee bij een commit.
- Agent-hooks staan in de repo en draaien op je eigen computer. Lees een agent-hook van een ander voordat je hem aanzet.
- Kun je deze drie zinnen invullen? *Dit mag mijn agent gebruiken. Hier staat mijn agent-hook. Zo heb ik getest dat hij werkt.*

## Zie ook
[`permissies-en-guardrails.md`](permissies-en-guardrails.md) · [`minder-toestemmingsvragen.md`](minder-toestemmingsvragen.md) · [`data-access.md`](data-access.md) · [`sandbox.md`](sandbox.md) · [`../repo/data-folders.md`](../repo/data-folders.md)
