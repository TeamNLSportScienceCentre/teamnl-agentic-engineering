"""Maakt de checklist standaardrepository als pdf.

Gebruik, vanuit de hoofdmap van de standaardrepo:

    python .agents/skills/teamnl-agentic-engineering-skill/assets/checklist/maak-checklist.py

Zonder argument schrijft het script naar docs/checklist-standaardrepository.pdf.
Met een argument schrijft het naar dat pad. Het versienummer komt uit de
centrale instructies van de skill, de datum uit de bovenste kop van de
CHANGELOG. Nodig: Python 3 met reportlab, en de lettertypen Arial en Consolas.
"""
import re
import sys
from pathlib import Path

from PIL import Image
from reportlab.lib.pagesizes import A4
from reportlab.lib.utils import simpleSplit
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.pdfgen import canvas

MAP = Path(__file__).resolve().parent
SKILL = MAP.parents[1]
ROOT = SKILL.parents[2]
UITVOER = ROOT / "docs" / "checklist-standaardrepository.pdf"
LOGO_OLYMPISCH = MAP / "teamnl-olympisch.png"
LOGO_PARALYMPISCH = MAP / "teamnl-paralympisch.png"

LETTERMAPPEN = [
    Path("C:/Windows/Fonts"),
    Path("/Library/Fonts"),
    Path("/System/Library/Fonts/Supplemental"),
    Path.home() / "Library" / "Fonts",
    Path("/usr/share/fonts/truetype/msttcorefonts"),
]
LETTERTYPEN = {
    "Arial": ["arial.ttf", "Arial.ttf"],
    "Arial-Bold": ["arialbd.ttf", "Arial Bold.ttf"],
    "Consolas": ["consola.ttf"],
    "Consolas-Bold": ["consolab.ttf"],
}


def laad_lettertypen():
    for naam, bestanden in LETTERTYPEN.items():
        gevonden = [m / b for m in LETTERMAPPEN for b in bestanden if (m / b).exists()]
        if not gevonden:
            sys.exit(f"Lettertype {naam} niet gevonden. Gezocht naar {bestanden} in {LETTERMAPPEN}.")
        pdfmetrics.registerFont(TTFont(naam, str(gevonden[0])))


def versie_en_datum():
    instructies = (SKILL / "teamnl-agentic-engineering-skill.md").read_text(encoding="utf-8")
    versie = re.search(r"^Versie \S+, onderdeel van de TeamNL-standaardrepo (\S+)\.", instructies, re.M).group(1)
    changelog = (SKILL / "CHANGELOG.md").read_text(encoding="utf-8")
    kop = re.search(r"^## Standaardrepo (\S+) · skill \S+ · (.+)$", changelog, re.M)
    if kop.group(1) != versie:
        sys.exit(f"De bovenste kop van de CHANGELOG ({kop.group(1)}) wijkt af van de skill ({versie}).")
    return versie, kop.group(2).strip()


ORANJE = (1, 0.4, 0)
BLAUW = (0, 0.215686, 0.541176)
GRIJS = (0.321569, 0.384314, 0.466667)
LIJN = (0.85098, 0.882353, 0.921569)
TEKST = (0.141176, 0.211765, 0.305882)
NOTITIE = (0.945098, 0.960784, 0.980392)
KERN = (1, 0.94, 0.88)

W, H = A4
L, R = 36, W - 36
KOL, PX, DX = 300, 56, 314
DESC_W = R - DX

# Een rij: (pad, beschrijving, ster, kern). Een pad is een lijst regels; een
# regel is tekst of een lijst (tekst, oranje) voor de kernrijen.
PAGINAS = [
    {
        "notitie": "Let op: .gitignore houdt je agent niet tegen. Afschermen kies je zelf, "
        "in het veiligheidsvoorstel (thema 05).",
        "secties": [
            ("01", "Opbouw & uitleg", None, None, [
                (["README.md"], "Doel, installatie en gebruik van je project.", False, False),
                (["AGENTS.md"], "Werkafspraken en grenzen, voor elke agent.", False, False),
                (["src/ | docs/ | specs/"], "Code, documentatie en featureplannen logisch gescheiden.", False, False),
                (["docs/architecture.md"], "Onderdelen van het project en hun samenhang.", False, False),
                (["docs/bronnen/"], "Bronverwijzingen en toegestane documentatie.", False, False),
            ]),
            ("02", "Git & configuratie", None, None, [
                ([".gitignore"], "Sluit lokale geheimen, privédata, logs en output uit van Git.", False, False),
                ([".env.example | .env"], "Deel alleen het voorbeeld. Echte waarden blijven lokaal in .env.", True, False),
                ([".gitattributes"], "Afspraken over regeleindes en binaire bestanden.", False, False),
                ([".pre-commit-config.yaml"], "Alleen na jouw akkoord: Gitleaks-controle op secrets.", True, False),
            ]),
            ("03", "Plannen & overdracht", "Kern: je agent bouwt pas na jouw akkoord op het plan.", None, [
                ([[("docs/project/", False), ("plan-van-aanpak.md", True)]],
                 "Eigen startplan: doel, afbakening en kleine bouwstappen.", False, True),
                ([[("specs/<feature>/", False), ("plan-van-aanpak.md", True)]],
                 "Een afzonderlijk plan voor iedere nieuwe feature.", True, True),
                ([[("docs/repo-updates/<update>/", False)], [("plan-van-aanpak.md", True)]],
                 "Een plan voor aanpassingen aan de repo-inrichting.", True, True),
                (["docs/decisions.md"], "Goedgekeurde keuzes met een korte reden.", False, False),
                (["docs/handoffs/"], "Per werksessie: voortgang, open punten en volgende stap.", False, False),
            ]),
            ("04", "Data & bestanden", None, None, [
                (["docs/data-afspraken.md"], "Per databron: locatie, gebruik, toegang en delen.", True, False),
                (["data/example/ | media/example/"], "Fictieve data en deelbare media voor voorbeelden en tests.", True, False),
                (["data/private/ | media/private/"], "Vertrouwelijke inhoud buiten Git; agenttoegang regel je "
                 "via het veiligheidsvoorstel.", True, False),
                (["output/ | tmp/"], "Resultaten en tijdelijke bestanden buiten Git.", True, False),
                (["logs/runtime/ | logs/test/"], "Ruwe applicatie- en testlogs buiten Git.", True, False),
            ]),
        ],
    },
    {
        "notitie": "Praktijkcheck: laat een ander de repo installeren en je feature uitproberen.",
        "secties": [
            ("05", "Agent- en veiligheidsinstellingen", None,
             "Leesblokkades en agent-hooks komen er alleen na jouw akkoord op het veiligheidsvoorstel van de skill.", [
                (["docs/agent-startcontrole.md"], "Per agent: hoe je start, en welke instellingen je "
                 "koos en testte.", False, False),
                (["CLAUDE.md"], "Alleen Claude Code: importeert AGENTS.md. Andere agents lezen dat zelf.", True, False),
                ([".claude/ | .codex/ | .github/hooks/ |", ".vibe/"], "Instellingen van jouw agent: alleen de "
                 "leesblokkades of agent-hooks die je koos, getest.", True, False),
            ]),
            ("06", "Intake-skill", None,
             "Basismap: .agents/skills/teamnl-agentic-engineering-skill/  (Codex, Copilot, Mistral Vibe)", [
                (["SKILL.md", "teamnl-agentic-engineering-skill.md"], "Startbestand en centrale instructies. Bij de "
                 "start kijkt de skill of er een nieuwere versie is.", False, False),
                (["references/ | assets/templates/"], "Uitleg, routes en sjablonen voor projectbestanden.", False, False),
                (["CHANGELOG.md | acceptatietests.md"], "Versiehistorie en beheertests van de basis en skill.", False, False),
                ([".claude/skills/", "teamnl-agentic-engineering-skill/", "SKILL.md"], "Verwijzing naar de centrale "
                 "skill voor Claude Code, dat .agents/skills/ niet leest. Pad vanaf de repohoofdmap.", True, False),
            ]),
            ("07", "Installeren & testen", None, None, [
                (["install.cmd / install.ps1"], "Windows: toont de stappen en vraagt toestemming vóór installatie.", True, False),
                (["install.sh"], "macOS/Linux: dezelfde inzichtelijke installatieroute.", True, False),
                (["tests/"], "Automatische tests voor het verwachte gedrag.", False, False),
                (["tests/fixtures/"], "Vaste, fictieve testinvoer waarmee tests herhaalbaar zijn.", True, False),
            ]),
            ("08", "Huisstijl & projectonderdelen", None, None, [
                (["design.md | assets/brand/"], "Bij een interface: stijlafspraken en officiële TeamNL-logo's, "
                 "olympisch of paralympisch.", True, False),
                (["scripts/ | archive/"], "Hulpscripts en eerder werk op een herkenbare plek.", True, False),
                (["server/"], "Alleen bij een aparte backend.", True, False),
                (["database/migrations/"], "Alleen bij een database: wijzigingen aan de databasestructuur.", True, False),
                ([".github/workflows/"], "Alleen bij automatische controles of deployment.", True, False),
            ]),
        ],
    },
]


def kleur(c, rgb, stroke=False):
    (c.setStrokeColorRGB if stroke else c.setFillColorRGB)(*rgb)


def logo(c, pad, rechts, top, breedte):
    """Zet een logo zo neer dat de zichtbare inhoud rechts en bovenaan aansluit."""
    beeld = Image.open(pad).convert("RGBA")
    links, boven, rechts_px, _ = beeld.getchannel("A").getbbox()
    schaal = breedte / (rechts_px - links)
    w, h = beeld.size
    c.drawImage(str(pad), rechts - breedte - links * schaal, top - (h - boven) * schaal,
                w * schaal, h * schaal, mask="auto")


def logos(c):
    """Het olympische en het paralympische logo rechtsboven, even breed."""
    breedte, top, tussenruimte = 40.7, 808.2, 14
    logo(c, LOGO_PARALYMPISCH, R, top, breedte)
    logo(c, LOGO_OLYMPISCH, R - breedte - tussenruimte, top, breedte)


def kop_pagina(c):
    kleur(c, ORANJE)
    c.rect(0, H - 8, W, 8, stroke=0, fill=1)
    kleur(c, BLAUW)
    c.setFont("Arial-Bold", 9.4)
    c.drawString(L, 807.8898, "TEAMNL  /  AGENTIC ENGINEERING")
    c.setFont("Arial-Bold", 25)
    c.drawString(L, 777.8898, "Checklist standaardrepository")
    logos(c)
    kleur(c, GRIJS)
    c.setFont("Arial", 9.2)
    c.drawString(L, 751.69, "Vink af als het onderdeel aanwezig, ingevuld en bruikbaar is.")
    c.drawString(L, 740.29, "* Alleen als dit bij jouw project, besturingssysteem of agent past.")
    c.drawString(L, 715.89, "Project:")
    c.drawString(408, 715.89, "Datum:")
    kleur(c, LIJN, True)
    c.setLineWidth(0.7)
    c.line(73, 712.89, 389, 712.89)
    c.line(443, 712.89, R, 712.89)
    kleur(c, BLAUW)
    c.setFont("Arial-Bold", 9)
    c.drawString(PX, 691.89, "AFVINKEN: BESTAND OF MAP")
    c.drawString(DX, 691.89, "WAT CHECK JE?")
    kleur(c, BLAUW, True)
    c.setLineWidth(0.8)
    c.line(L, 684.89, R, 684.89)


def voet_pagina(c, notitie, nr, totaal, versie, datum):
    kleur(c, NOTITIE)
    c.roundRect(L, 58, R - L, 24, 3, stroke=0, fill=1)
    kleur(c, ORANJE)
    c.rect(L, 58, 3, 24, stroke=0, fill=1)
    kleur(c, BLAUW)
    c.setFont("Arial", 9)
    c.drawString(47, 66, notitie)
    assert c.stringWidth(notitie, "Arial", 9) < R - 47 - 8, notitie
    kleur(c, GRIJS)
    c.setFont("Arial", 7.7)
    c.drawString(L, 33, f"Gebaseerd op de TeamNL-standaardrepo {versie}  |  {datum}")
    kleur(c, BLAUW)
    c.setFont("Arial-Bold", 8)
    c.drawRightString(R, 33, f"{nr} / {totaal}")


def rij(c, top, pad, tekst, ster, kern):
    regels = simpleSplit(tekst, "Arial", 10.2, DESC_W)
    h = 7 + max(12.1 * len(regels), 11.5 * len(pad) + 0.5)
    onder = top - h
    if kern:
        kleur(c, KERN)
        c.rect(L, onder, R - L, h, stroke=0, fill=1)
        kleur(c, ORANJE)
        c.rect(33, onder, 3, h, stroke=0, fill=1)
    kleur(c, LIJN, True)
    c.setLineWidth(0.45)
    c.line(L, onder, R, onder)
    c.line(KOL, top, KOL, onder)
    c.setLineWidth(1.1 if kern else 0.75)
    kleur(c, ORANJE if kern else BLAUW, True)
    kleur(c, (1, 1, 1))
    c.rect(38.375, top - 13.625, 8.75, 8.75, stroke=1, fill=1)
    font = "Consolas-Bold" if kern else "Consolas"
    y = top - 12.8
    x = PX
    for i, regel in enumerate(pad):
        if i:
            y -= 11.5
        x = PX
        for deel, oranje in (regel if isinstance(regel, list) else [(regel, False)]):
            kleur(c, ORANJE if oranje else TEKST)
            c.setFont(font, 9.3)
            c.drawString(x, y, deel)
            x += c.stringWidth(deel, font, 9.3)
        assert x < KOL - 4, regel
    if ster:
        kleur(c, TEKST)
        c.setFont("Consolas", 7.44)
        c.drawString(x + c.stringWidth(" ", "Consolas", 9.3), y + 4.65, "*")
    kleur(c, TEKST)
    c.setFont("Arial", 10.2)
    for i, regel in enumerate(regels):
        c.drawString(DX, top - 13.7 - 12.1 * i, regel)
    return onder


def sectie(c, y, nr, titel, kern_tekst, intro, rijen):
    kleur(c, ORANJE)
    c.setFont("Arial-Bold", 10.2)
    c.drawString(L, y, nr)
    kleur(c, BLAUW)
    c.setFont("Arial-Bold", 13)
    c.drawString(60, y, titel)
    if kern_tekst:
        kleur(c, ORANJE)
        c.setFont("Arial-Bold", 9.2)
        c.drawRightString(R, y, kern_tekst)
    if intro:
        kleur(c, GRIJS)
        c.setFont("Arial", 9.2)
        c.drawString(PX, y - 18.5, intro)
        assert c.stringWidth(intro, "Arial", 9.2) < R - PX, intro
        top = y - 26
    else:
        top = y - 10
    for pad, tekst, ster, kern in rijen:
        top = rij(c, top, pad, tekst, ster, kern)
    return top


def main(uit):
    laad_lettertypen()
    versie, datum = versie_en_datum()
    c = canvas.Canvas(str(uit), pagesize=A4)
    c.setTitle("Checklist standaardrepository")
    c.setAuthor("TeamNL Sport Science Centre")
    c.setSubject(f"Gebaseerd op de TeamNL-standaardrepo {versie}")
    for nr, pagina in enumerate(PAGINAS, 1):
        kop_pagina(c)
        y = 662.89
        onder = None
        for s in pagina["secties"]:
            onder = sectie(c, y, *s)
            y = onder - 21
        voet_pagina(c, pagina["notitie"], nr, len(PAGINAS), versie, datum)
        if onder < 90:
            sys.exit(f"Pagina {nr} is te vol: maak een tekst korter.")
        c.showPage()
    c.save()
    print(f"Checklist voor standaardrepo {versie} ({datum}) geschreven naar {uit}")


if __name__ == "__main__":
    main(Path(sys.argv[1]) if len(sys.argv) > 1 else UITVOER)
