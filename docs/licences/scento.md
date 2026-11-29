# Licence checklist — Scento Perfume Database

Checked 2026-11-29 by Claude for the owner (pamolowo). Engineering checks, not legal advice.

| # | Question | Answer | Evidence |
|---|---|---|---|
| 1 | Commercial use? | Yes — CC BY 4.0 has no non-commercial clause | [LICENSE at pinned commit](https://github.com/Scento-com/perfume-dataset/blob/086769ecf1add770ea6646bd4d88d39f0e7cddeb/LICENSE) |
| 2 | Store permanently in our database? | Yes — CC BY allows copying and adapting | same |
| 3 | Show publicly and serve through our API? | Yes, with attribution | same |
| 4 | Chain of title | Dataset README: facts from houses' own pages and authorised retailers, checked before entry; descriptions written by Scento; no third-party text | [README](https://github.com/Scento-com/perfume-dataset/blob/086769ecf1add770ea6646bd4d88d39f0e7cddeb/README.md) |
| 5 | Machine-predicted values? | None stated; year/perfumers/pyramid "filled only where verified". We import no scores or ratings | same |
| 6 | Attribution | "Scento — https://www.scento.com/perfume-database" + licence link; shown in the site footer and on every imported perfume | `data_sources.attribution_text` |
| 7 | Share-alike? | No (CC BY, not BY-SA / ODbL) | — |
| 8 | Termination / changes | CC BY is irrevocable for the copy obtained; we pin commit `086769e` | `sources.lock.json` |
| 9 | Images / separate text licences | No images in the dataset; descriptions are part of the CC BY dataset and shown with credit | — |
| 10 | Record kept | `data_sources` row `scento`: licence, licence URL, terms URL, checked date | migration 0002 |

**API and MCP server (not used for import).** Their terms (repository `Scento-com/perfume-api`, `docs/limits-and-terms.md`)
allow lookups but say: do not "copy it wholesale to rebuild a competing catalogue". The import reads only the CC BY dataset.
