# Logs

| Map | Inhoud | In Git? |
| --- | --- | --- |
| `runtime/` | Logs van de applicatie zelf: fouten en resultaten van belangrijke verwerkingen, met tijdstip, onderdeel en status | Nee |
| `test/` | Ruwe testuitvoer, als die bewaard moet worden | Nee |

- In logs staan nooit secrets, persoonsgegevens of volledige brondata, ook niet
  in foutmeldingen.
- Is afgesproken dat logs van echte runs buiten de repo staan, bijvoorbeeld bij
  risiconiveau hoog? Dan staan ze in `LOG_DIR`, niet hier. Een logfilter kan
  herkenbare persoonsnummers maskeren. Zie
  `.agents/skills/teamnl-agentic-engineering-skill/references/veilig-verwerken.md`.
- Bewaartermijn en beheer: [nog vast te leggen; verwijder lokale logs na controle].
- Geschoonde sessieverslagen staan niet hier, maar in `docs/handoffs/`.
- Deel logs pas met een agent of collega nadat je ze hebt opgeschoond.
