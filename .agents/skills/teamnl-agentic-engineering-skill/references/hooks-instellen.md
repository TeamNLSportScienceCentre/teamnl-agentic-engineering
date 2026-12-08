# Agent-hooks instellen, afstellen en bijstellen

Lees dit als de gebruiker naar agent-hooks vraagt, als je er een wilt inrichten
na akkoord, of als een agent-hook onterecht om toestemming vraagt. De technische
details per agent staan in [agent-inrichting.md](agent-inrichting.md). Dit
document gaat over de praktijk: hoe je de gebruiker laat kiezen, hoe je een
onterechte vraag oplost en hoe je als agent werkt met de projectmap-hook.

## Uitgangspunt: de gebruiker beslist

- **De basis is een leeg canvas.** In de root van de standaardrepo staat geen
  enkele veiligheidsinstelling: geen `.claude/settings.json`, geen
  `.agents/hooks/` en geen agent-hookconfiguratie. De sjablonen staan alleen in
  `assets/templates/`. Zo blijft het.
- **Niets vanzelf.** Een agent-hook komt er pas na een keuze van de gebruiker in
  het [veiligheidsvoorstel](../teamnl-agentic-engineering-skill.md#8-veiligheidsvoorstel).
  Een vraag over hooks is geen opdracht. Een goedgekeurd plan, 'ga door' of
  stilte is ook geen akkoord.
- **Ook bijstellen is een keuze.** Een uitzondering toevoegen, de agent-hook
  versoepelen of weghalen gebeurt alleen op verzoek of na akkoord, en altijd
  zichtbaar.

## Als iemand naar hooks vraagt

| De gebruiker zegt | Wat je doet |
| --- | --- |
| 'Wat is een hook?', 'Wat doet de projectmap-hook?' | Leg het doel uit, wat de gebruiker ervan merkt (toestemmingsvragen) en wat de agent-hook niet tegenhoudt. Stel niets in. |
| 'Stel de hooks in', 'Ik wil een hook' | Doe het veiligheidsvoorstel op verzoek, met de kop 'Er is nog niets ingesteld'. Richt alleen de gekozen onderdelen in. Zie [Inrichten](#inrichten-na-akkoord). |
| 'De hook vraagt steeds om toestemming bij …' | Zoek uit waarom, zie [Afstellen](#afstellen-een-onterechte-vraag-oplossen). Stel daarna een oplossing voor. |
| 'Sta map X toe', 'Haal de hook weg', 'Zet de leesblokkades uit' | Laat zien wat er verandert en wat de gebruiker daarna merkt, en wacht op akkoord. Zie [Bijstellen](#bijstellen-of-weghalen-op-verzoek). |
| 'Waarom vroeg hij niets bij …?' | Leg uit wat de agent-hook niet ziet: een pad dat een script of variabele zelf opbouwt. Het is een vangnet, geen beveiligingsgrens. |

## Inrichten na akkoord

De stappen staan in [agent-inrichting.md](agent-inrichting.md#projectmap-hook-claude-code).
Let daarbij op:

1. **Gebruik de sjabloon uit deze skill**, niet een kopie uit een ander
   project. De eerste regel van het script noemt de versie, bijvoorbeeld
   'versie 2'. Oudere kopieën zonder versie geven onterechte vragen, zie de
   tabel hieronder.
2. **Zelftest:** `python .agents/hooks/buiten-projectmap.py --zelftest`. Alle
   gevallen moeten slagen.
3. **Controle in de sessie**, na een herstart als dat nodig is:
   - een bestand naast de repo lezen geeft een vraag;
   - `README.md` lezen geeft geen vraag;
   - een kladbestand in de tijdelijke map geeft geen vraag.
4. **Vastleggen** in de data-afspraken van `AGENTS.md`, in `docs/decisions.md`
   en in `docs/agent-startcontrole.md`, met de versie van de agent-hook, de
   datum en de uitkomst van de zelftest.

## Afstellen: een onterechte vraag oplossen

Een agent-hook die te vaak vraagt, werkt averechts: de gebruiker gaat op de
automatische piloot 'Yes' kiezen. Los een onterechte vraag daarom op, maar
nooit door de grens stilzwijgend te verruimen.

1. **Lees de melding.** Die noemt het woord uit het commando en het pad waar dat
   op uitkomt, bijvoorbeeld `'/lob' -> C:\lob`.
2. **Is het tekst, geen pad?** Denk aan een route (`/api/v1`), een string in
   code (`'/lob'`) of documentatie met een voorbeeldpad. Controleer dan de
   versie van de agent-hook in het project. Is die ouder dan de sjabloon? Stel
   dan voor die te vervangen door de sjabloon uit deze skill. Laat het verschil
   zien en wacht op akkoord.
3. **Is het een echte map die vaker nodig is?** Stel voor die in
   `.claude/toegestane-mappen.txt` te zetten. Leg de keuze vast in
   `docs/decisions.md`, zonder het volledige persoonlijke pad.
4. **Start een vertrouwd programma met een volledig pad?** Stel voor de naam in
   `.agents/hooks/toegestane-programmas.txt` te zetten.
5. **Blijft de vraag onterecht met de nieuwste sjabloon?** Maak het geval na in
   de zelftest en meld het aan de beheerders van de basis, zodat het in de
   sjabloon wordt opgelost. Pas het script in een project alleen aan als de
   gebruiker daarom vraagt. Voeg dan een geval aan de zelftest toe en leg de
   afwijking vast in `docs/decisions.md`.

'Yes, and don't ask again' helpt niet: de agent-hook draait vóór elke vraag
opnieuw.

### Praktijkgevallen

Deze gevallen kwamen voor in een project met een oudere kopie van de agent-hook.
De sjabloon vanaf versie 2 handelt ze goed af; ze staan in de zelftest.

| Geval | Oudere kopie | Sjabloon |
| --- | --- | --- |
| Een string `'/lob'` of `'/api/highscore'` in code die via een heredoc naar een bestand gaat | Vraag om `C:\lob` | Geen vraag: tekst |
| Documentatie met `C:\lob` of `C:\dev` als voorbeeld, via een Python-heredoc | Vraag | Geen vraag: geen bestaande map |
| `echo '/s/abc'`, `sed` met een route, `grep` op een route | Soms een vraag | Geen vraag |
| `cd` naar de projectmap met een absoluut pad | Geen vraag | Geen vraag |
| De tijdelijke map via een korte 8.3-naam (`C:\Users\NAAMNA~1\AppData\Local\Temp`) | Geen vraag | Geen vraag |
| `ls` of `python -c "open(...)"` op een map in Documenten | Vraag | Vraag |

## Werkwijze van de agent met de projectmap-hook

- **Relatieve paden.** De shell start in de root van de repo. Gebruik paden
  vanaf daar, zonder `cd` naar een absoluut pad.
- **Bestanden schrijven met de bestandstools.** Schrijf code en documentatie met
  Write en Edit, niet met een script of heredoc in de shell. Dat geeft minder
  onterechte vragen en een duidelijker verschil voor de gebruiker.
- **Kladbestanden in de tijdelijke map**, in een eigen submap voor het project.
  Zeg in één zin waarom je daar iets zet, als de gebruiker dat ziet.
- **Eerst zeggen, dan doen.** Moet je echt buiten de repo zijn, bijvoorbeeld in
  een andere repo op verzoek van de gebruiker? Zeg vooraf waar je heen gaat en
  waarom. De vraag van de agent-hook is dan verwacht.
- **Nooit omzeilen.** Bouw een pad niet via een variabele of een script op om
  een vraag te vermijden. Daarmee verruim je de afgesproken grens stilzwijgend.

## Bijstellen of weghalen op verzoek

Vraagt de gebruiker een uitzondering, een versoepeling of het weghalen van een
instelling?

1. **Laat zien wat er verandert:** de bestanden en wat de gebruiker daarna merkt.
   Een voorbeeld: haal je de uitzondering voor `~/.claude` weg, dan geeft ook
   elke schrijfactie naar het geheugen van de agent een vraag.
2. **Wacht op een expliciete keuze.** Een wijziging van de agent-hook, de lijsten
   of `.claude/settings*.json` via een bestandstool geeft zelf een vraag. Dat is
   bedoeld: zo keurt de gebruiker de wijziging bewust goed.
3. **Draai de zelftest** en doe de controle in de sessie.
4. **Leg vast** in de data-afspraken van `AGENTS.md`, in `docs/decisions.md` en
   in `docs/agent-startcontrole.md`. Noem wat er is gewijzigd, waarom, en wat er
   nog wel wordt tegengehouden.

Weghalen kan ook helemaal. Zonder agent-hook en zonder leesblokkades meldt
`AGENTS.md` 'Veiligheidsinstellingen: geen'.
