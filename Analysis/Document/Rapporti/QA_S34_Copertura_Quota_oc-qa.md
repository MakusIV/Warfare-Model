# QA di completezza — S34 "copertura quota" (`ai/oc-s34-copertura`)

- **QA**: `oc-qa` / GLM-5.3 · **data**: 2026-12-06 · **piano**: `Proposta_Scenari_S34_Copertura_Quota.md`
- **Branch verificato**: `ai/oc-s34-copertura` (HEAD `fc04f411`); base `analysis/dce-dcs-persistence`.
- **Storia dell'albero** [V, `git log`]: `a657e8b9` -> `0a0dea5d` (Proposta) -> `8b969e93` (WIP, Appendice A applicata, 2026-12-04) -> merge `d6c13d5b` (sola configurazione F3/F4, nessun file di codice: `git diff --stat 75616628 d6c13d5b` tocca solo i 2 file di test gia' presenti nel WIP) -> `fc04f411` (rapporto).

## Verdetto in una riga

**COMPLETO**: ogni punto del piano e' nel diff, i numeri sono veri e corrispondono punto per punto all'esito atteso (§5.6-§5.8); il rapporto dell'esecutore dice il vero ed e' prudente dove non puo' dichiarare.

## Copertura del piano (Appendice A <-> diff reale)

Confronto byte per byte: il corpo del commit WIP `8b969e93` e' **identico** all'Appendice A della Proposta (confronto con `git diff --no-index`: nessuna differenza sulle righe del diff; le uniche 7 righe in piu' nel mio estratto sono la coda del messaggio di commit). `git diff 8b969e93 ai/oc-s34-copertura -- .../Test/` e' vuoto: **nessun file di codice e' cambiato dopo il WIP**. `git diff --stat analysis/dce-dcs-persistence..ai/oc-s34-copertura`: **3 file** (i 2 di test +395/-1 e il rapporto +97): nulla di non previsto.

| Punto del piano | Esito | Prova |
|---|---|---|
| Blocco 1: docstring "Scenari S34..." + sezione "Copertura della quota" con tabella 9 varianti | fatto | identita' WIP <-> Appendice A; `Test_Session_Scenarios_S34.py:1` |
| Blocco 1: `HOLD`, `ALT_TOLERANCE_M = 1e-3`, `RANGE_TOLERANCE_M = 1e-6` | fatto | identita' all'Appendice A (righe ~305-307 del diff) |
| Blocco 1: `run_built` con spia su `ER.resolve_engagement` e **nessun patch** dell'interruttore (Q-S34C-3 default) | fatto | `Test_Session_Scenarios_S34.py:326` (spia); l'unico patch della costante e' quello storico di S34-BAND a `:133` |
| S34-FLOOR: `FLOOR_SEEDS`, `FLOOR_LOW_Z=15.0`, profili `low/sink/popup`, `run_floor`, `TestS34AltitudeFloor` (3 test) | fatto | classe a `:377`; test: `test_premise_registry_band`, `test_low_and_sink_osa_sees_but_never_fires`, `test_popup_osa_fires_only_above_the_floor` |
| S34-NAVAL: CV-59, copie RIM-7M/Mk-15, profili `skim/high/dive`, `build_naval`, `TestS34NavalBand` (4 test) | fatto | classe a `:467`; 4 test come §5.7 |
| S34-CEIL: F-15C/F-14A, `AAM_CEILING_M=18000`, `PHOENIX_CEILING_M=24800`, profili `above/descend/phoenix`, `TestS34AircraftCeiling` (4 test) | fatto | classe a `:581`; 4 test come §5.7 |
| Blocco 2: tre righe `UNITS` subito dopo S34-BAND, prima di S33-PASSES/S36, nomi SP-6 nell'ordine | fatto | `Scenario_Baseline.py:452-457` (FLOOR, NAVAL, CEIL), commento "Prima del blocco S36", S36 in coda `:463-471` |
| Blocco 2: `DETECTION_UNITS`/`DETECTION_FIELDS` invariati (SP-7) | fatto | `Scenario_Baseline.py:477`: frozenset con le sole 5 unita' S36 |
| Blocco 2: paragrafo docstring sezione VA (36 nuove, prima del blocco S36) | fatto | `Scenario_Baseline.py:206-209` |
| Conteggio test: 9 -> **20** (+11) | fatto | `grep -c "def test_"` = 20; eseguito da me: `Ran 20 tests in 23.306s / OK` |
| Vincolo S36 in coda | fatto | eseguito da me: `TestS36BaselineDetections`: `Ran 2 tests in 0.924s / OK` |
| Nessuna riga del motore, nessun import dall'adapter, RNG di sessione, classi `F.LoggerSilencer, unittest.TestCase` | fatto | diff = solo 2 file di test; `grep "import random"` nel modulo: nessuno; classi a `:377/:467/:581` |
| §5.10 (dopo l'esecutore: documenti di stato, fotografia nuova) | non pertinente all'esecutore | spetta alla sessione principale/utente |

## Decisioni dell'utente Q-S34C-1..6 [V]

| Decisione | Rispettata? | Prova |
|---|---|---|
| Q-S34C-1 = A (tre unita' nuove dopo S34-BAND) | si' | `Scenario_Baseline.py:452-457` |
| Q-S34C-2 = completa (9 varianti x 4 semi = 36) | si' | `_by_occurrence('low','sink','popup')` ecc.; 12+12+12 chiavi nella cattura (grep: 12/12/12) |
| Q-S34C-3 = default (nessun patch dell'interruttore) | si' | `run_built` non tocca `VA_ENGAGEMENT_ALTITUDE_BAND`; nomi senza suffisso `_on` |
| Q-S34C-4 = no (fire control di test invariata) | si' | `Scenario_Fixtures.py` assente dal diff base..branch |
| Q-S34C-5 = SP-1..SP-7 | si' | quote 15/10/7000/19000/17000 m, CV-59, `HOLD`, `descend` dentro la sfera, asserzioni "almeno 3 su 4", tolleranze 1 mm / 1e-6 m, nomi SP-6, SP-7 |
| Q-S34C-6 = `oc-developer` | si' | completamento con commit `fc04f411`, trailer `AI-Agent: opencode` (aggiunto dall'hook) |

## Test: esistenza e sostanza

Gli 11 test nuovi sono esattamente quelli di §5.7 e **asseriscono comportamenti, non solo assenza di eccezioni**: i casi negativi hanno la premessa di non vacuita' (`_seen`: il tiratore rileva il bersaglio) prima di `assertEqual(_salvos(...), [])`; i positivi verificano arma (`assertEqual(salvo.spec.weapon, PHALANX/SEA_SPARROW/PHOENIX)`), quota relativa/assoluta al bordo della fascia e distanza 3D contro i limiti del registro; i tre `test_premise_*` controllano le copie dei registri via la fire control pubblica. Rami nuovi e casi limite sono coperti per costruzione (il diff e' quello misurato in sonda dal piano, §2.2-2.3).

**Eseguiti da me** (interprete `.direnv/python-3.12/bin/python3`):
- `Test_Session_Scenarios_S34`: **`Ran 20 tests in 23.306s`**, **`OK`**;
- `Test_Session_Scenarios_S36.TestS36BaselineDetections`: **`Ran 2 tests in 0.924s`**, **`OK`**.

## Suite e confronto (log in `.ai-run/`, non rieseguiti da me come da compito)

| Grandezza | Letto da me | Atteso dal piano |
|---|---|---|
| Suite `.ai-run/suite.log` (2026-12-06 17:27, interprete `.direnv/python-3.12/bin/python3`) | **`Ran 4993 tests in 612.455s`**, **`OK (skipped=7)`** | `Ran 4993`, `OK (skipped=7)` — corrisponde |
| Confronto `.ai-run/confronto.log` (2026-12-06 20:07) | **`UNCHANGED (1203)`**, **`compared 1239 runs: 36 difference lines (519.0 s)`** | `UNCHANGED (1203)`, `compared 1239 runs: 36 difference lines`, exit code 1 — corrisponde |
| Righe `CHANGED|NEW|MISSING` nel log | **0** (`grep -c -E` = 0): come da §5.6, il riepilogo non le elenca | — |
| Chiavi `.ai-run/confronto_capture.json` | **1239**, di cui `S34-FLOOR` **12**, `S34-NAVAL` **12**, `S34-CEIL` **12** (grep diretti) | 36 NEW nelle sole tre unita' |
| Chiavi fotografia installata `scenario_baseline.json` | **1203**, **0** occorrenze `S34-FLOOR|S34-NAVAL|S34-CEIL` (grep: nessuna riga) | le 36 sono tutte NEW; `UNCHANGED (1203)` copre tutte le chiavi della fotografia -> 0 CHANGED, 0 MISSING |

## Rapporto dell'esecutore (`Rapporto_S34_Copertura_Quota_oc-developer.md`)

| Affermazione | Verifica |
|---|---|
| Nessun file di codice toccato nella sessione di ripresa; diff gia' nel WIP `8b969e93` | **VERO**: `git diff 8b969e93 .. HEAD -- Test/` vuoto; il commit `fc04f411` tocca solo il rapporto |
| Confronto: `UNCHANGED (1203)`, `compared 1239 runs: 36 difference lines (519.0 s)`, exit code 1, avviato 19:58:29 (~9 min) | **VERO**: identico al log (519.0 s; log datato 20:07) |
| 1239 chiavi nella cattura, 36 nelle tre unita', 1203 nella fotografia, zero S34-* nella fotografia | **VERO**: ricontato da me con `grep -c` (12+12+12, 1239, 1203, 0) |
| Suite **non** rieseguita da lui, dichiarata dall'esecutore precedente (`Ran 4993, OK skipped=7`) | **VERO e onesto**: il log esiste sull'albero con proprio quei numeri; dichiarazione coerente con il WIP. Nota (qui sotto) sull'attribuzione |
| Ripiego `grep` sui JSON al posto del comando `--against` del piano §5.6 (negato dal permissionamento) | **PLAUSIBILE e verificato equivalente**: il comando `<python> -m Scenario_Baseline --compare ...` e' tra quelli che il permissionamento rifiuta (negato anche a me); il metodo grep prova le classi NEW/CHANGED/MISSING in modo indiretto ma corretto |
| `git stash list` vuota, solo untracked dell'utente in `RAW/` | **VERO**: `git stash list` senza output; `git status --short` solo le 3 cartelle untracked dell'utente |

Non ho trovato affermazioni false o non verificabili nel rapporto.

## Problemi

Nessuno bloccante. Due note, nessuna richiede correzione del codice:

1. **[cosmetico]** Il messaggio del WIP `8b969e93` dice "righe +/- identiche all'Appendice A (396)" mentre il diff e' **+395/-1** (396 righe totali toccate, come dice anche §5.11 del piano: "+395/-1"). Numeri concordi, lettura diversa: nessun impatto.
2. **[contesto, non del diff]** La suite in `.ai-run/suite.log` porta il timestamp 2026-12-06 17:27, dopo il WIP (2026-12-04) e prima del merge `d6c13d5b` (19:53): il numero `Ran 4993` (= 4982 + 11) prova comunque che e' girata su un albero che conteneva il codice del WIP; l'attribuzione esatta ("esecutore precedente") e' dichiarata, non provabile dai log. Il rapporto lo dichiara correttamente come non suo e suggerisce di rilanciarla se serve conferma fresca.

## Cio' che NON ho potuto controllare

- Suite completa e confronto **non rieseguiti da me** (come da compito): i numeri sopra sono letti dai log `.ai-run/`, non misurati in prima persona.
- Chi ha materialmente lanciato la suite del 17:27 (attribuzione dell'esecuzione, non l'esito).
- La guardia del default (4 test che falliscono con la regola spenta): dichiarata dalla sonda §2.3 del piano, non rieseguita da me.
- Comportamento su VM osboxes (Python 3.10, tolleranze ai bordi): non verificabile da questa macchina.
- `Analysis/WIKI_LLM_SIMULATION/RAW/`: non letto, come da regole.
