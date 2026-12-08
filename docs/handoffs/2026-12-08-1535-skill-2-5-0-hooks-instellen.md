# Skill 2.5.0: agent-hooks instellen, afstellen en bijstellen

- De `teamnl-agentic-engineering-skill` is bijgewerkt van 2.4.0 naar 2.5.0,
  gelijk aan de skill in de TeamNL-standaardrepo 1.5.0. Dat geldt voor
  `.agents/skills/` en de verwijzing in `.claude/skills/`. Daarmee vindt de
  versiecheck de nieuwe versie ook zonder toegang tot de standaardrepo.
- **Aanleiding.** In een project met een oudere kopie van de projectmap-hook vroeg
  de agent-hook steeds onterecht om toestemming, bijvoorbeeld bij een string
  `'/lob'` in code of een voorbeeldpad in documentatie. De sjabloon in de skill
  (versie 2) handelde die gevallen al goed af; wat ontbrak, was de kennis om zo'n
  probleem te herkennen en op te lossen.
- **Nieuw in de skill: `references/hooks-instellen.md`.**
  - Wat de skill doet als iemand naar hooks vraagt.
  - Inrichten na akkoord.
  - Een onterechte toestemmingsvraag oplossen.
  - De werkwijze van de agent met de projectmap-hook.
  - Bijstellen of weghalen op verzoek.

  De centrale instructies (sectie 8 en 9), `agent-inrichting.md` en de
  beschrijving van de skill verwijzen ernaar.
- **Uitgangspunt blijft:** de standaardrepo is een leeg canvas zonder actieve
  instellingen, en de gebruiker beslist over elke agent-hook.
- **Zelftest van de projectmap-hook** uitgebreid met de praktijkgevallen: 101
  gevallen, was 93. De werking is niet veranderd.
- **Naslagwerk.** `naslagwerk/agent/hooks.md` noemt in 'Zo begin je' de route via
  de skill. De nieuwe sectie 'Afstellen: als hij te vaak vraagt' verwijst naar
  de skill. `naslagwerk/checklist-standaardrepository.pdf` is vervangen door de
  checklist voor 1.5.0.
- README.md: de boom van de skillmap noemt agent-hooks bij `references/`.
- **Gecontroleerd:**
  - de skillmap is gelijk aan die in de standaardrepo;
  - de zelftest van de projectmap-hook slaagt;
  - de lokale Markdown-links en ankers kloppen;
  - de tests van de oefenapp slagen.
- **Niet bijgewerkt:** de presentaties en `naslagwerk/naslagwerk-overzicht.pdf`.
  De pagina `hooks.md` heeft dezelfde titel en moeilijkheid gekregen.
