# Data

The `fixed_*` files are the input of our knowledge graph: cleaned versions of the datasets
below, made by the scripts in [`../scripts/`](../scripts/).

| Original | Dataset | Published by | Licence |
|---|---|---|---|
| [`OSPEDALI001.csv`](https://servizi.apss.tn.it/opendata/OSPEDALI001.csv) | [Strutture di ricovero e cura](https://dati.trentino.it/dataset/strutture-di-ricovero-e-cura) | Azienda Provinciale per i Servizi Sanitari (APSS) | [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/) |
| [`SANSTRUT001.csv`](https://servizi.apss.tn.it/opendata/SANSTRUT001.csv) | [Strutture sanitarie dell'Azienda sanitaria e convenzionate](https://dati.trentino.it/dataset/strutture-sanitarie-dell-azienda-sanitaria-e-convenzionate) | APSS | CC BY 4.0 |
| [`FARM001.csv`](https://servizi.apss.tn.it/opendata/FARM001.csv) | [Farmacie PAT](https://dati.trentino.it/dataset/farmacie-pat) | APSS, from Ministry of Health data ([IODL 2.0](https://www.dati.gov.it/iodl/2.0/)) | CC BY 4.0 |
| [`PARAFARM001.csv`](https://servizi.apss.tn.it/opendata/PARAFARM001.csv) | [Parafarmacie PAT](https://dati.trentino.it/dataset/parafarmacie-pat) | APSS, from Ministry of Health data ([IODL 2.0](https://www.dati.gov.it/iodl/2.0/)) | CC BY 4.0 |
| [`PUNTIPREL001.csv`](https://servizi.apss.tn.it/opendata/PUNTIPREL001.csv) | [Punti prelievo](https://dati.trentino.it/dataset/punti-prelievo) | APSS | CC BY 4.0 |
| [`google_transit_urbano_tte.zip`](https://www.trentinotrasporti.it/opendata/google_transit_urbano_tte.zip), [`google_transit_extraurbano_tte.zip`](https://www.trentinotrasporti.it/opendata/google_transit_extraurbano_tte.zip) | [Trasporti pubblici del Trentino, formato GTFS](https://dati.trentino.it/dataset/trasporti-pubblici-del-trentino-formato-gtfs) | Provincia autonoma di Trento (data by MITT) | CC BY 4.0 |
| `municipality_centres_wikidata.csv` | the query [`municipality_centres_wikidata.rq`](municipality_centres_wikidata.rq), run at [query.wikidata.org](https://query.wikidata.org/) (*Download → CSV file*) | Wikidata contributors | [CC0](https://creativecommons.org/publicdomain/zero/1.0/) |

The fixed files are modified versions of these datasets and keep their licences, not the
licence of the code.

To make them again: save the originals in this folder with the names above, then run
`python scripts/fix_all.py` from the `Phase 2 - Language Definition` folder.
