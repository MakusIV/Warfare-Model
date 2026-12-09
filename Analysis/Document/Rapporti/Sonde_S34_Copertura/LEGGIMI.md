# Sonde per la copertura della quota in S34 (2026-12-04)

Eseguite da `des-planner` sul ProArt (Python 3.12, `.direnv`), checkout principale a `a657e8b9` (branch
`analysis/dce-dcs-persistence`; codice del motore e dei test identico a `6bffebb4`; regola VA accesa di default,
fotografia installata `402da00b` da 1203 esecuzioni). Piano: `../../Proposta_Scenari_S34_Copertura_Quota.md`. Uscite
(fuori da git) in `.ai-run/s34cov/`. Nessuno script modifica il repository.

- `probe_inventory.py`: inventario delle armi dei registri con fascia (`min_altitude`/`max_altitude`) o tetto
  (`max_height`) e dei veicoli, navi e loadout d'aereo che le portano.
  Uso dalla root: `PYTHONPATH=. <python> Analysis/Document/Rapporti/Sonde_S34_Copertura/probe_inventory.py > .ai-run/s34cov/inventory.txt`
- `probe_variants.py`: esegue in memoria le varianti candidate (4 semi ciascuna) e stampa, per seme, le salve dei
  tiratori d'interesse (arma, istante, quota relativa e assoluta del bersaglio, distanza 3D), il primo rilevamento e i
  contatori delle spie (`defer_try`, `defer_later`, `defer_now`, `entry_band`, `entry_none`, `entry_diff`; le spie
  chiamano sempre l'originale e non estraggono numeri). Modo `default` (costante del codice) o `off` (regola spenta in
  memoria, per contrasto); secondo argomento facoltativo: filtro sul nome della variante.
  Uso dalla root: `PYTHONPATH=. <python> Analysis/Document/Rapporti/Sonde_S34_Copertura/probe_variants.py default > .ai-run/s34cov/variants_default.txt`
  I nomi di `probe_variants.py` sono quelli di esplorazione: `ceil/descend_late` e' la variante proposta come
  `descend`; `naval/ffg46_*`, `naval/mid`, `ceil/below`, `ceil/phoenix_below` sono premesse o alternative scartate.

Prova del diff dell'Appendice A della Proposta (non e' uno script: comandi eseguiti a mano):

1. `git archive HEAD Code | tar -x -C <scratchpad>/copy` (copia fuori dal repo);
2. diff dell'Appendice A applicato alla copia; `git apply --check -v <diff>` sul checkout principale: applicabile;
3. dalla cartella della copia, `PYTHONPATH=.`: `<python> -m unittest Code.Dynamic_War_Manager.Source.Test.Test_Session_Scenarios_S34`
   -> `Ran 20 tests`, `OK`;
4. stessi tre `TestCase` nuovi con `VA_ENGAGEMENT_ALTITUDE_BAND = False` assegnato in memoria prima del caricamento:
   4 falliti su 11 (`sink`, `popup`, `dive`, `descend`), gli altri 7 passano;
5. `<python> -m Code.Dynamic_War_Manager.Source.Test.Scenario_Baseline --capture .ai-run/s34cov/copy_s34.json --only '^S34'`
   e `--compare <fotografia> --against .ai-run/s34cov/copy_s34.json --only '^S34'` -> 36 NEW, nessuna CHANGED;
6. confronto completo sequenziale sulla copia (`--compare <fotografia>`), log in `.ai-run/s34cov/copy_full_compare.log`.

Esiti riportati nella Proposta, §2.

## Nota storica (2026-12-09)

Dopo l'eliminazione dell'interruttore (`Proposta_VA_Pulizia.md`, 2026-12-09, merge `82e1d6a2` nel branch di
lavoro) `probe_variants.py` fallisce con `AttributeError` (costante di modulo inesistente) in entrambi i
modi; `probe_inventory.py` continua a girare. Documento storico; codice rieseguibile fino a `1427a60e`.
