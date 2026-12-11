"""Catalogue sync: sources that keep the dictionary current (ADR 0010).

Every source is listed in ``data/catalogue/sources.toml`` with its terms, licence and an on/off switch, and runs only
when that entry allows it. Two kinds of result:

* **facts** — only from sources whose licence allows reuse (Wikidata, CC0): launch years and perfumers for perfumes we
  already have, each cited, never overwriting a value we hold (disagreements become leads);
* **leads** — everything else (new dataset snapshots, press-release feeds, new products on a house's page): a short
  note with a link for a person to look at. Leads never change the catalogue.

Run with ``python -m app.catalogue_sync run`` (``make catalogue-sync``). Nothing here is called by the API.
"""
