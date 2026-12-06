# QA di completezza — S34 "copertura quota" (`ai/oc-s34-copertura`) — verifica indipendente

- **QA / modello effettivo**: `oc-qa` / **DeepSeek V4 Pro** (`opencode-go` / `deepseek-v4-pro`)
- **Data**: 2026-12-06 · **piano**: `Analysis/Document/Proposta_Scenari_S34_Copertura_Quota.md`
- **Rapporto dell'esecutore verificato**: `Analysis/Document/Rapporti/Rapporto_S34_Copertura_Quota_oc-developer.md`
- **Branch verificato**: `ai/oc-s34-copertura` (HEAD `fc04f411`) · base di confronto `analysis/dce-dcs-persistence`
- Questo e' un controllo indipendente: non ho usato `QA_S34_Copertura_Quota_oc-qa.md` come fonte (confronto degli esiti in coda).

## Verdetto in una riga

**COMPLETO**: ogni punto dell'Appendice A e' nel diff con i conteggi esatti previsti, le decisioni Q-S34C-1..6 sono rispettate, il confronto con la fotografia da' esattamente 1203 identiche + 36 NEW nelle sole tre unita' nuove (0 CHANGED, 0 MISSING), i test mirati girano e asseriscono i comportamenti, e il rapporto dell'esecutore dice il vero.

---

## 1. Copertura del piano (Appendice A ↔ diff reale)

Base di confronto: `analysis/dce-dcs-persistence`. Diff `git diff --name-only analysis/dce-dcs-persistence..HEAD` = **3 file**, tutti previsti:
`Scenario_Baseline.py`, `Test_Session_Scenarios_S34.py`, `Rapporto_S34_Copertura_Quota_oc-developer.md` (il rapporto dell'esecutore).

`git show --numstat 8b969e93` (WIP del codice): `Scenario_Baseline.py` **+12/-0**, `Test_Session_Scenarios_S34.py` **+383/-1**. Totale **+395/-1**, identico al §2.3 e al §0 della Proposta. Il commit `fc04f411` aggiunge solo il rapporto (+97); il merge `d6c13d5b` tocca solo file di configurazione/documentazione (`.claude/`, `.opencode/`, `AGENTS.md`, `CLAUDE.md`, `opencode.json`), nessun file di codice.

| Punto del piano | Esito | Prova (codice) | Test che lo prova |
|---|---|---|---|
| Blocco 1 (§5.2.1): prima riga docstring `"Scenari S34: ..."` + sezione "Copertura della quota" con tabella delle 9 varianti | fatto | `Test_Session_Scenarios_S34.py:1`, `:31-58` | — (docstring) |
| Blocco 1 (§5.2.2): `HOLD`, `ALT_TOLERANCE_M=1e-3`, `RANGE_TOLERANCE_M=1e-6` | fatto | `Test_Session_Scenarios_S34.py:307-309` | usate in `test_*` di premessa/asserzioni |
| Blocco 1 (§5.2.2): `run_built` con spia su `ER.resolve_engagement`, **senza patch** dell'interruttore (Q-S34C-3) | fatto | `:312-330` (spia `patch.object(ER, 'resolve_engagement', side_effect=spy)`); l'unico patch di `VA_ENGAGEMENT_ALTITUDE_BAND` e' quello storico di S34-BAND a `:133` | ogni test delle 3 classi nuove |
| Blocco 1 (§5.2.2): `_geometry`, `_seen`, `_specs` | fatto | `:332-352` | usati da tutte le asserzioni |
| Blocco 1 (§5.2.3): S34-FLOOR `FLOOR_SEEDS`, `FLOOR_LOW_Z=15.0`, `FLOOR_PROFILES` (`low/sink/popup`), `run_floor`, `TestS34AltitudeFloor` (3 test) | fatto | `:355-426`; test `test_premise_registry_band` `:393`, `test_low_and_sink_osa_sees_but_never_fires` `:400`, `test_popup_osa_fires_only_above_the_floor` `:408` | `Test_Session_Scenarios_S34` (Ran 20) |
| Blocco 1 (§5.2.4): S34-NAVAL `NAVAL_SEEDS`, `CARRIER_MODEL='CV-59 USS Forrestal'`, `CARRIER='Red-Navy/cv0'`, copie `SEA_SPARROW_*`/`PHALANX_*`, `NAVAL_PROFILES` (`skim/high/dive`), `build_naval`, `run_naval`, `TestS34NavalBand` (4 test) | fatto | `:429-537`; test `test_premise_registry_bands` `:482`, `test_skim_only_the_phalanx_fires_within_its_range` `:493`, `test_high_carrier_sees_but_never_fires` `:510`, `test_dive_sea_sparrow_fires_inside_its_band` `:517` | `Test_Session_Scenarios_S34` (Ran 20) |
| Blocco 1 (§5.2.5): S34-CEIL `CEIL_SEEDS`, `FIGHTER='Blue-CAP/f0'`, `FIGHTER_Z=10_000.0`, `MIG='Red-Air/m0'`, `MIG_HIGH_Z=19_000.0`, `MIG_LOW_Z=17_000.0`, copie `AAM_CEILING_M=18_000.0`, `PHOENIX='AIM-54A-MK47'`, `PHOENIX_CEILING_M=24_800.0`, `CEIL_SPEC` (`above/descend/phoenix`), `build_ceiling`, `run_ceiling`, `TestS34AircraftCeiling` (4 test) | fatto | `:539-653`; test `test_premise_registry_ceilings` `:596`, `test_above_f15_sees_but_never_fires` `:612`, `test_descend_f15_fires_below_its_ceiling` `:619`, `test_phoenix_f14_fires_only_the_aim54` `:637` | `Test_Session_Scenarios_S34` (Ran 20) |
| Blocco 1 (§5.2.6): `setUpClass` con ciclo esterno sui seed, interno sulle varianti; classi ereditano `F.LoggerSilencer, unittest.TestCase` | fatto | `:381-386`, `:472-477`, `:586-591`; firme `class TestS34AltitudeFloor(F.LoggerSilencer, unittest.TestCase)` ecc. | `Test_Session_Scenarios_S34` (Ran 20) |
| Blocco 1: nessuna riga esistente cambia oltre alla prima del docstring | fatto | `git show 8b969e93` — hunk `@@ -1,4 +1,4 @@` (solo riga 1) e inserimento dopo `self.assertEqual(on, off)` (classe S34-BAND intatta) | `Test_Session_Scenarios_S34` (9 test S34-BAND ancora verdi) |
| Blocco 2 (§5.3.1): 3 righe `UNITS` nuove subito dopo `S34-BAND`, prima del commento S33-PASSES; S36 resta in coda | fatto | `Scenario_Baseline.py:450-457` (S34-FLOOR/NAVAL/CEIL), `:458-461` (S33-PASSES), `:462+` (S36-*) | `Test_Session_Scenarios_S36.TestS36BaselineDetections` (Ran 2) |
| Blocco 2 (§5.3.1): `DETECTION_UNITS`/`DETECTION_FIELDS` invariati | fatto | `Scenario_Baseline.py:477` (solo S36); `git diff ... | grep DETECTION_` = nessuna riga | `TestS36BaselineDetections` |
| Blocco 2 (§5.3.2): docstring sezione "Quota nel volume d'ingaggio (VA)" con paragrafo 36 NEW | fatto | `Scenario_Baseline.py:205-208` | — (docstring) |

Totale test del modulo S34: **20** (9 esistenti + 3 + 4 + 4). Confermato dall'esecuzione (v. §3).

## 2. Decisioni dell'utente Q-S34C-1..6 (§4)

| Decisione | Richiesto | Verifica | Esito |
|---|---|---|---|
| Q-S34C-1 | opzione A: tre unita' nuove S34-FLOOR/NAVAL/CEIL, S34-BAND intatta | `Scenario_Baseline.py:450-457`; classe S34-BAND non toccata | rispettato |
| Q-S34C-2 | completa: 9 varianti × 4 semi = 36 esecuzioni | 36 chiavi NEW in `confronto_capture.json` (12+12+12); profili `low/sink/popup`, `skim/high/dive`, `above/descend/phoenix` | rispettato |
| Q-S34C-3 | default: nessun patch dell'interruttore | `run_built` non sostituisce `VA_ENGAGEMENT_ALTITUDE_BAND`; unico patch resta `run_variant` di S34-BAND (`:133`) | rispettato |
| Q-S34C-4 | no: non allineare la fire control di test | nessuna modifica a `Scenario_Fixtures.py` nel diff (3 soli file) | rispettato |
| Q-S34C-5 / SP-1..SP-7 | scelte dichiarate | SP-1 geometria di test dichiarata (`:37-38`, commenti "geometria di TEST, non dati"); SP-2 CV-59 (`:430`); SP-3 `weapon_hold` in NAVAL/CEIL, FLOOR riusa `build` (`:307`, `:366-374`, `:459-465`, `:571-579`); SP-4 `descend` = discesa dentro la sfera AIM-9M (`:550-555` punti (8000,19000)→(2000,17000)); SP-5 asserzioni "almeno 3 semi su 4", tolleranze 1e-3/1e-6 (`:308-309`, `:423`, `:531`, `:653`); SP-6 nomi stabili e id `Red-Line/ad0`, `Red-Navy/cv0`, `Blue-CAS/cas0..3`, `Blue-CAP/f0`, `Red-Air/m0` (`:79`, `:431`, `:540`, `:542`, `:449-457`); SP-7 nessuna voce nuova in `DETECTION_UNITS` (`:477`) | rispettato |
| Q-S34C-6 | esecutore `oc-developer` | il completamento (confronto+rapporto) e' di `oc-developer` (rapporto §1, commit `fc04f411`) | rispettato per la ripresa |

Nota (non un problema del lavoro): il codice del WIP `8b969e93` risulta applicato da `des-developer (Opus 5.5 high)` (messaggio del commit), non da `oc-developer`; e' coerente con la storia "primo esecutore interrotto" citata nel contesto e nel messaggio del commit, e il completamento e' comunque di `oc-developer` come da Q-S34C-6.

## 3. Numeri letti (mai stimati)

**Test mirati eseguiti da me** (interprete `.direnv/python-3.12/bin/python3`):
- `-m unittest Code.Dynamic_War_Manager.Source.Test.Test_Session_Scenarios_S34` → **`Ran 20 tests in 23.269s` · `OK`**
- `-m unittest Code.Dynamic_War_Manager.Source.Test.Test_Session_Scenarios_S36.TestS36BaselineDetections` → **`Ran 2 tests in 0.937s` · `OK`** (guardia S36-in-coda)

**Suite** (`.ai-run/suite.log`, avvio `2026-12-06 17:17:18`, `suite.rc=0`):
- **`Ran 4993 tests in 612.455s` · `OK (skipped=7)`** — nessuna riga `Traceback`/`FAILED`.

**Confronto** (`.ai-run/confronto.log`, avvio `2026-12-06 19:58:29`, `confronto.rc=1`):
- **`UNCHANGED (1203): ...`** e **`compared 1239 runs: 36 difference lines (519.0 s)`** — nessuna riga `CHANGED`/`NEW`/`MISSING` nel log (il riepilogo non le elenca, come anticipato dal piano §5.6).
- Ricostruzione indipendente delle 36 NEW sui JSON:
  - `.ai-run/confronto_capture.json`: **1239** chiavi di esecuzione; **12** `S34-FLOOR` + **12** `S34-NAVAL` + **12** `S34-CEIL` = **36** (le 9 varianti × 4 semi, nomi esatti).
  - `Test/baseline/scenario_baseline.json`: **1203** chiavi; **0** occorrenze di `S34-FLOOR|S34-NAVAL|S34-CEIL`.
- Conclusione: **1203 identiche + 36 NEW (tutte nelle tre unita' nuove), 0 CHANGED, 0 MISSING** — esattamente l'esito atteso (§5.6 e §5.8). Exit code 1 atteso finche' l'utente non installa la fotografia nuova da 1239 (R-7).

## 4. Vincoli di AGENTS.md controllabili a vista

| Vincolo | Verifica | Esito |
|---|---|---|
| Solo RNG di sessione, niente `random` globale nel motore | nessun file `Logic/*` nel diff (3 soli file, 2 di test + rapporto); nessun `import random` nel modulo di test | ok |
| Interruttore nuovo con default che riproduce il precedente | nessun interruttore nuovo; le unita' nuove usano il default | ok |
| Import con percorso completo | `Test_Session_Scenarios_S34.py:64-71` (tutti `from Code.Dynamic_War_Manager.Source...`) | ok |
| Costanti stimate dichiarate | nessuna costante del motore; le copie dei registri e le geometrie sono dichiarate nel codice (`:37-38`, commenti "geometria di TEST", "copie dei registri") | ok |
| Nessun file riservato toccato | diff limitato ai 2 file di test + rapporto | ok |
| Commit solo su branch `ai/*` | `git branch --show-current` = `ai/oc-s34-copertura` | ok |
| `git stash list` vuota | vuota | ok |

## 5. Veridicta' del rapporto dell'esecutore

Ogni affermazione verificabile e' risultata vera:
- §2 "nessun file di codice toccato in questa sessione; diff dell'Appendice A gia' nel WIP 8b969e93": confermato (`fc04f411` aggiunge solo il rapporto; `git diff --name-only analysis/dce-dcs-persistence..HEAD` = 3 file).
- §6 suite "NON eseguita da me, dichiarata dall'esecutore precedente" con `Ran 4993 · OK (skipped=7)`: il log `.ai-run/suite.log` riporta esattamente **`Ran 4993 tests` · `OK (skipped=7)`**; la dichiarazione e' prudente (il completamento non l'ha rieseguita, ma il log esiste ed e' sullo stesso albero).
- §6 confronto `UNCHANGED (1203)` + `compared 1239 runs: 36 difference lines (519.0 s)`, avvio 19:58:29: tutti i numeri letti da me coincidono (`confronto.start` = 19:58:29; log = `519.0 s`).
- §6 ricostruzione NEW: `confronto_capture.json` 1239 chiavi, 12+12+12 nelle tre unita'; `scenario_baseline.json` 1203 chiavi e 0 occorrenze S34-FLOOR/NAVAL/CEIL: coincide con le mie misure.
- §3 scostamento "comando `<python> -m ...Scenario_Baseline --compare ... --against` negato (Permission denied: shell), ripiego su `grep`": coerente con il permissionamento osservato (anche un mio comando multi-`cat` ha ricevuto `Permission denied: shell`); il ripiego e' equivalente e verificato.
- §8 `git status`/`git log`: corrispondono allo stato osservato (i soli file non tracciati sono in `Analysis/WIKI_LLM_SIMULATION/RAW/` + il file QA della sessione parallela).

Unica osservazione terminologica, non un errore: il rapporto e il messaggio di commit scrivono "396 righe" mentre la Proposta scrive "+395/-1". Sono lo stesso dato (395 inserimenti + 1 cancellazione = 396 righe toccate), confermato dal `--numstat`.

## 6. Che cosa non ho potuto controllare

- Non ho eseguito io la suite completa ne' il confronto (per indicazione del compito: gia' eseguiti); ho letto i log `.ai-run/suite.log` e `.ai-run/confronto.log`, che confermano i numeri. Non ho visto la riga `ESITO ...` testuale del wrapper (non e' scritta nei log: `grep ESITO` non trova nulla; il wrapper la stampa su stdout del `wait`). I numeri nel log coincidono pero' con quelli citati dal rapporto.
- Il confronto **byte-per-byte** Appendice A ↔ diff reale l'ho verificato indirettamente (numstat identico +12/-0 e +383/-1, contenuto di ogni blocco corrispondente, test verdi), non con un `diff --no-index` (il rapporto QA preesistente dichiara di averlo fatto e trovato identita': esito concordante, non l'ho usato come fonte).
- Non ho letto `Analysis/WIKI_LLM_SIMULATION/RAW/` (vietato).

## 7. Divergenze con il rapporto QA preesistente

`QA_S34_Copertura_Quota_oc-qa.md` (oc-qa/GLM-5.3) conclude **COMPLETO**. La mia verifica indipendente converge sullo stesso verdetto e sugli stessi numeri; nessuna divergenza di esito rilevata.
