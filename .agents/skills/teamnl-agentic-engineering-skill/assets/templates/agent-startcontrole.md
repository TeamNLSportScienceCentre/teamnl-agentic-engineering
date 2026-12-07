# Agents starten en controleren

Start de agent altijd vanuit de root van deze repository. De map die je opent,
is de wereld van de agent. Commando's met `$` of `/` typ je in het gesprek met
de agent, niet in een terminal.

| Agent | Starten | Skill aanroepen | Let op |
| --- | --- | --- | --- |
| Codex (CLI of VS Code) | `codex` | `$teamnl-agentic-engineering-skill` | Projectconfiguratie en agent-hooks laden alleen in een vertrouwd project. Herstart Codex als een nieuwe skill niet verschijnt. |
| Claude Code (CLI of VS Code) | `claude` | `/teamnl-agentic-engineering-skill` | Skill via `.claude/skills/`. Op Windows werkt `claude.cmd` als PowerShell de `.ps1`-starter blokkeert. Wijzig daarvoor geen systeembeleid. |
| GitHub Copilot (VS Code of CLI) | Chat in agentmodus, of `copilot` | `/teamnl-agentic-engineering-skill` | Skill via `.agents/skills/`. |
| Mistral Vibe | `vibe` | `/teamnl-agentic-engineering-skill` | Laadt projectskills, `AGENTS.md` en projectconfiguratie alleen in een vertrouwde map. Controleer de inhoud voordat je de map vertrouwt. |

Hoe de skill per agent wordt gevonden en welke instellingen er zijn, staat in
`.agents/skills/teamnl-agentic-engineering-skill/references/agent-inrichting.md`.

## Geteste status in dit project

Vul dit in na een echte controle in deze omgeving. 'Niet getest' betekent dat de
werking alleen uit de documentatie volgt.

| Agent en versie | Besturingssysteem | Skill zichtbaar | AGENTS.md gelezen | Keuzeknoppen | Datum | Opmerkingen |
| --- | --- | --- | --- | --- | --- | --- |
| Codex | | niet getest | niet getest | niet getest | | |
| Claude Code | | niet getest | niet getest | niet getest | | |
| GitHub Copilot | | niet getest | niet getest | niet getest | | |
| Mistral Vibe | | niet getest | niet getest | niet getest | | |

## Veiligheidsinstellingen

Nog geen. De skill stelt veiligheidsinstellingen alleen in na een apart voorstel
en jouw expliciete akkoord. Kies je er een, zoals leesblokkades, de
projectmap-hook of de controle op secrets vóór een commit? Dan komt hier per
agent wat is ingesteld en hoe het is getest. De tests staan in `agent-inrichting.md`,
onder Toegangsgrenzen testen.

| Maatregel | Agent en versie | Bestand | Getest | Uitkomst en beperkingen | Datum |
| --- | --- | --- | --- | --- | --- |
| Nog geen | | | | | |

Een route die niet wordt geblokkeerd, is een beperking. Noteer die hier en in
`AGENTS.md`. Maak echte data dan niet toch toegankelijk.
