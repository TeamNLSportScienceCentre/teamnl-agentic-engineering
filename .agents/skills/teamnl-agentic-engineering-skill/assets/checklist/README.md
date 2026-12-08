# Checklist standaardrepository maken

Voor beheerders van de basis. De skill gebruikt deze map niet tijdens een intake
of bij het inrichten van een project.

`maak-checklist.py` maakt `docs/checklist-standaardrepository.pdf`, de printbare
checklist uit de README van de standaardrepo. Maak de pdf opnieuw bij elke
nieuwe versie van de standaardrepo, en als de indeling of de afspraken
veranderen.

## Opnieuw maken

Vanuit de hoofdmap van de standaardrepo:

```bash
python .agents/skills/teamnl-agentic-engineering-skill/assets/checklist/maak-checklist.py
```

- **Versie en datum** komen vanzelf mee. Het script leest het versienummer uit
  `teamnl-agentic-engineering-skill.md` en de datum uit de bovenste kop van
  `CHANGELOG.md`. Werk die dus eerst bij.
- **Teksten aanpassen** doe je in de lijst `PAGINAS` bovenaan het script. Elke
  rij heeft een pad, een beschrijving, een ster (alleen als het past) en een
  markering voor de oranje kernrijen.
- **Te vol?** Dan stopt het script met een melding. Maak dan een tekst korter:
  beide pagina's zijn vol.
- **Nodig:** Python 3 met `reportlab`, en de lettertypen Arial en Consolas. Die
  staan standaard op Windows. Op macOS zit Consolas bij Microsoft Office.
- Zet de nieuwe pdf ook in de cursusrepo, in `naslagwerk/`.

## Logo's

| Bestand | Herkomst |
| --- | --- |
| `teamnl-olympisch.png` | Officieel TeamNL-logo, olympische variant, uit de eerste versie van de checklist |
| `teamnl-paralympisch.svg` | Officieel TeamNL-logo, paralympische variant, van [teamnl.org](https://www.teamnl.org/media/k5thnwgf/teamnl_ps_agitos-small.svg) |
| `teamnl-paralympisch.png` | Gemaakt uit de SVG hierboven, op 420 bij 780 pixels met een transparante achtergrond |

Deze logo's zijn alleen voor de checklist. Een project zet zijn eigen officiële
logobestanden in `assets/brand/`, met de herkomst en het gebruiksrecht erbij.

Het PNG-bestand is gemaakt met headless Chrome, omdat reportlab geen SVG leest.
Maak een HTML-bestand dat de SVG toont met `width:420px;height:780px` en een
transparante achtergrond, en maak er een schermafbeelding van:

```bash
chrome --headless --hide-scrollbars --default-background-color=00000000 \
  --window-size=420,780 --screenshot=teamnl-paralympisch.png logo.html
```
