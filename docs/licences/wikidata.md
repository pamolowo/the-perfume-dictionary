# Licence checklist — Wikidata

Checked 2026-12-11 by Claude for the owner (pamolowo). Engineering checks, not legal advice.

| # | Question | Answer | Evidence |
|---|---|---|---|
| 1 | Commercial use, storing, republishing? | Yes — structured data is CC0 (public domain dedication) | [Wikidata:Licensing](https://www.wikidata.org/wiki/Wikidata:Licensing) |
| 2 | Attribution required? | No (CC0); we cite each fact anyway | `fact_sources` rows, source "Wikidata" |
| 3 | Access rules | Descriptive User-Agent with contact; robot policy (no parallel bursts; back off on 429) | [Data access](https://www.wikidata.org/wiki/Wikidata:Data_access), [User-Agent policy](https://foundation.wikimedia.org/wiki/Policy:Wikimedia_Foundation_User-Agent_Policy) |
| 4 | What we take | Launch year (P577 publication date, else P571 inception), human creators (P170 with P31=Q5), the item ID | `app/catalogue_sync/sources.py` |
| 5 | Text, images | None taken (descriptions on Wikipedia are CC BY-SA; images on Commons have their own licences) | — |
| 6 | Change notice | The query service is moving to a new backend in 2026–27; the endpoint URL is in `sources.toml` | [WDQS manual](https://www.mediawiki.org/wiki/Wikidata_Query_Service/Manual) |
