# Rapporto VA_Pulizia — oc-developer

- **Agente / modello**: `oc-developer` / GLM-5.3
- **Branch**: `ai/oc-va-pulizia` · **piano eseguito**: `Analysis/Document/Proposta_VA_Pulizia.md`
- **Data**: 2026-12-08

## 1. Esito in una riga

COMPLETATO (con uno scostamento documentato in §3.1): interruttore VA eliminato, 5 file modificati,
suite `Ran 4987 tests, OK (skipped=7)`, confronto `UNCHANGED (1223)` con 16 `MISSING` (solo
`S34-BAND/*/_off`), 0 CHANGED/NEW/ERROR, exit 1 atteso finché l'utente non installa la fotografia
nuova (Q-VP-5 (ii)).

## 2. File toccati

| File | Cosa e' cambiato |
|---|---|
| `Logic/Engagement_Resolver.py` | A1-A8: sezione VA del docstring del modulo riscritta senza interruttore; tolte le 11 righe di commento + la costante `VA_ENGAGEMENT_ALTITUDE_BAND` (una sola riga vuota resta fra `D5_DWELL_TIME` e `AD_DOMAINS`); docstring `ShotSpec`, commento `range_cache`, assegnazione `self.altitude_band`, docstring `_call_fire_control` e `_range_entry` aggiornati; rami morti `if not self.altitude_band` tolti da `_band_of` e `_altitudes_at` (firme invariate) |
| `Logic/Fire_Control.py` | A9-A12: solo docstring/commenti (modulo "Quota", `shot_spec_for`, `make_registry_fire_control`, commento `altitudes` interno); nessuna riga eseguibile cambia |
| `Test/Test_Engagement_Resolver.py` | B1-B6: docstring di `TestEngagementAltitude`; `_run` senza `switch`/patch; tolti `test_switch_is_on_by_default` e `test_off_band_ignored_three_args_and_no_altitudes`; 10 chiamate `_run` senza `switch=True`; costruttore diretto di `test_on_in_range_at_deferral_is_not_now` senza patch (corpo dedentato); docstring `:2439` aggiornata |
| `Test/Test_Session_Scenarios_S34.py` | C1-C8: docstring del modulo (attacco, tabella 4 varianti, capoverso copertura) senza interruttore; via `import sys` e `ER_MODULE`; `VARIANT_SPEC` variante → profilo (4 voci, forma S35); `run_variant` senza patch dell'interruttore (corpo dedentato); docstring classe e commento `setUpClass` ("4 varianti"); tolti 5 test (`test_climb_off_osa_fires_above_the_band`, `test_level_switch_does_not_change_the_events`, `test_descend_off_osa_never_fires`, `test_late_descend_off_osa_never_fires`, `test_level_engagement_stream_is_unchanged_by_the_switch`); nuovo `test_level_on_osa_fires_in_band` (Q-VP-3 (a)); docstring dei 3 test superstiti senza "Acceso: "; sezione copertura: commento e docstring di `run_built` senza interruttore |
| `Test/Scenario_Baseline.py` | C9-C10: sezione VA del docstring riscritta (storia accensione + eliminazione, 16 esecuzioni mancanti); voce `UNITS` di S34-BAND con le sole 4 varianti `_on` nell'ordine `level_on, climb_on, descend_on, late_descend_on`; commento copertura "regola sempre attiva" |

## 3. Scostamenti dal piano

1. **§4.5.4 e' interno al piano incoerente con i suoi stessi testi.** Il controllo di completezza
   chiede `grep -rn "VA_ENGAGEMENT_ALTITUDE_BAND" Code/` → "0 occorrenze", ma i testi prescritti
   alla lettera da A1 (`Engagement_Resolver.py:154`), C1 (`Test_Session_Scenarios_S34.py:9`) e C9
   (`Scenario_Baseline.py:200`) conservano il nome dell'interruttore come MENZIONE STORICA nei
   docstring ("l'interruttore ... e' stato eliminato con Proposta_VA_Pulizia.md"). Ho applicato i
   testi A1/C1/C9 alla lettera (sono l'istruzione primaria e vincolante); il grep finale dà **3
   occorrenze**, tutte e sole quelle storiche prescritte dal piano, NESSUNA funzionale (nessun
   `patch.object`, nessuna lettura di costante, nessun test che la usa). Diversamente dal
   precedente BI (dove anche il nome spariva dai docstring), qui e' il piano stesso a volerlo
   nominare. Decisione per l'orchestratore: accettare le 3 menzioni storiche (modificando
   §4.5.4 a "0 occorrenze funzionali") oppure far togliere il nome dai tre docstring in un
   follow-up. Io non l'ho fatto perche' sarebbe una mia decisione di design contro il testo
   esplicito del piano.
   Gli altri due grep di §4.5.4 danno 0 occorrenze come atteso: `altitude_band` (0; anche i `.pyc`
   ricompilati non lo contengono) e "VA spento/VA SPENTO" (0).
2. **§4.5.3: il metodo di lettura delle righe `MISSING` non funziona con lo strumento attuale.**
   `grep -E '^(CHANGED|NEW|MISSING|ERROR)' .ai-run/confronto.log` non dà nulla perche'
   `verifica.sh confronto` passa `--summary` a `Scenario_Baseline`, e con `--summary` il main
   stampa `summarize_differences` INVECE delle righe dettagliate (`Scenario_Baseline.py:1065`): le
   righe `MISSING` sono costruite solo nel percorso dettagliato (`:920`). L'esito sostanziale e'
   comunque verificato per altra via (v. §6): `compared 1223 runs: 16 difference lines` con
   `UNCHANGED (1223)` e nessuna riga `CHANGED` implica che le 16 differenze sono tutte chiavi della
   fotografia non più prodotte (1239 − 1223 = 16); il conteggio diretto sui JSON conferma che sono
   esattamente le `S34-BAND/S34-BAND-{0..3}/{level,climb,descend,late_descend}_off` e null'altro.
3. Nota operativa (non scostamento): il comando `python3 -c "import py_compile; ..."` con due
   `compile()` in una riga e' negato dal profilo dell'agente, che ammette una sola `compile()` per
   comando: ho compilato i file con comandi separati, uno per file (esito identico).

## 4. Scelte minori prese

- Due comandi `py_compile` separati invece di uno (limite del profilo, §3.2).
- Il test nuovo C6 e' stato inserito subito dopo `test_climb_on_osa_never_fires` (posizione
  richiesta dal piano §4.3.3); l'ordine finale dei test della classe e': `climb_on`,
  `level_on` (nuovo), `descend_on`, `late_descend_on`, `late_descend_on_is_reproducible`.
- Nel docstring del modulo S34 la sostituzione C1 inizia alla riga 5 (le parole "Nel piano"
  restano in coda alla riga 4, come richiede la grammatica del testo nuovo che inizia con
  "(`Analysis/...").

## 5. Costanti stimate

Nessuna: nessuna costante nuova; tolleranze e geometrie sono quelle gia' dichiarate del piano
(`1e-6` sulla distanza, `BAND_MIN_M`/`BAND_MAX_M`/`RANGE_3D_M` copiati dal registro, geometria di
test [S] gia' dichiarata).

## 6. Verifiche eseguite

Precondizioni §4.0 (tutte verificate prima di toccare il codice):
- `git log -1 --format=%h -- Code/` → `1427a60e` (atteso).
- `python3 -m unittest ...Test_Engagement_Resolver` → `Ran 387 tests in 0.987s` · `OK` (atteso).
- `python3 -m unittest ...Test_Session_Scenarios_S34` → `Ran 20 tests in 24.163s` · `OK` (atteso).
- `grep -rn "VA_ENGAGEMENT_ALTITUDE_BAND" Code/` → sole occorrenze nei 5 file del piano (piu' le
  cache `.pyc` binarie, non sorgente).

Dopo il blocco A+B:
- `py_compile` di `Engagement_Resolver.py`, `Fire_Control.py`, `Test_Engagement_Resolver.py`: OK.
- `python3 -m unittest Code.Dynamic_War_Manager.Source.Test.Test_Engagement_Resolver` →
  **`Ran 385 tests in 0.969s` · `OK`** (atteso: 387 − 2).

Dopo il blocco C:
- `py_compile` di `Test_Session_Scenarios_S34.py`, `Scenario_Baseline.py`: OK.
- `python3 -m unittest Code.Dynamic_War_Manager.Source.Test.Test_Session_Scenarios_S34` →
  **`Ran 16 tests in 16.766s` · `OK`** (atteso: 20 − 5 + 1).

Suite completa e confronto (§4.5, con `tools/ai/verifica.sh`, mai in parallelo, una sola
`wait 3600` ciascuno; interprete `.direnv/python-3.12/bin/python3`):

- Suite: **`Ran 4987 tests in 615.306s` · `OK (skipped=7)`** — atteso dal piano (4993 − 2 − 5 + 1).
- Confronto: **exit code 1 · `UNCHANGED (1223): ORC-base/S-test, ...` ·
  `compared 1223 runs: 16 difference lines (516.8 s)`** — atteso dal piano finché l'utente non
  installa la fotografia nuova da 1223 (Q-VP-5 (ii)); il test di tempo S17 non e' fallito.
- Verifica delle 16 differenze (il grep di §4.5.3 sul log non produce righe con `--summary`,
  v. §3.2; esito sostanziale verificato per altra via):
  - `rg --count-matches '"S34-BAND/S34-BAND-[0-9]/[a-z_]+_off"' baseline/scenario_baseline.json`
    → **16**; sul file uguale su `.ai-run/confronto_capture.json` → **0 occorrenze** (exit 1):
    le 16 chiavi `MISSING` sono esattamente le `S34-BAND/S34-BAND-{0..3}/{level,climb,descend,
    late_descend}_off` della fotografia.
  - `rg --count-matches '"S34-BAND/S34-BAND-[0-9]/[a-z_]+_on"' .ai-run/confronto_capture.json`
    → **16**: le varianti `_on` superstiti sono tutte presenti e risultano nell'elenco
    `UNCHANGED (1223)` (nessuna riga `CHANGED`, quindi 0 cambiate; `compared 1223` = tutte le
    chiavi correnti, quindi 0 `NEW`; nessuna `ERROR`).
- Conteggi di completezza §4.5.4: `altitude_band` → **0 occorrenze**; "VA spento/VA SPENTO" →
  **0 occorrenze**; `VA_ENGAGEMENT_ALTITUDE_BAND` → **3 occorrenze**, tutte menzioni storiche nei
  docstring prescritte dal piano stesso (A1/C1/C9), v. §3.1.
- Numeri letti (§4.5.5): `wc -l` → `Engagement_Resolver.py` 4634 (era 4656, come la stima §4.8 del
  piano), `Fire_Control.py` 1217, `Test_Engagement_Resolver.py` 4997,
  `Test_Session_Scenarios_S34.py` 620, `Scenario_Baseline.py` 1076.
  `git diff --stat 1aeafa05 HEAD` (escluso il rapporto): 5 file, +107/−193
  (Engagement_Resolver.py 44 righe toccate, Fire_Control.py 17, Scenario_Baseline.py 24,
  Test_Engagement_Resolver.py 66, Test_Session_Scenarios_S34.py 149).

## 7. Limiti noti e dubbi per la sessione principale

- Lo scostamento §3.1 (3 menzioni storiche del nome vs "0 occorrenze" di §4.5.4): decisione
  dell'orchestratore, vedi sopra.
- Lo scostamento §3.2 (`--summary` sopprime le righe `MISSING` dal log del confronto): se si
  vogliono le righe esplicite serve un confronto senza `--summary` (o `--only` mirato); l'esito
  sostanziale e' comunque verificato.
- Fotografia NON installata (Q-VP-5: la installa solo l'utente con cattura nuova `--capture` dopo
  il merge): ogni confronto termina con exit code 1 e 16 righe di differenza, atteso fino a quel
  momento; poi atteso `compared 1223 runs: IDENTICAL` (exit 0).
- Sonde storiche NON toccate (Q-VP-4 (a)): le note nei LEGGIMI spettano all'orchestratore
  (testi pronti in §4.9.4 del piano); `probe_va_par.py` (modi on/off), `probe_variants.py` e
  `probe_s34.py` non sono piu' rieseguibili sul codice nuovo, come previsto da §1.4.
- Il test di tempo S17 non e' fallito in questa esecuzione (unico fallimento ammesso dal piano).

## 8. Stato git

`git status --short`: nessun file non committato (albero pulito dopo il commit finale).

```
(commit di questo rapporto) VA_Pulizia: rapporto finale (suite 4987 OK, confronto UNCHANGED 1223 con 16 MISSING attese)
ba0fefd5 WIP: VA_Pulizia rapporto aggiornato dopo il blocco C
68187acc WIP: VA_Pulizia blocco C: varianti _off di S34-BAND tolte, run_variant senza patch, test level_on nuovo (16 OK)
47d2aa92 WIP: VA_Pulizia rapporto parziale dopo il blocco A+B
10fce653 WIP: VA_Pulizia blocco A+B: eliminato l'interruttore VA_ENGAGEMENT_ALTITUDE_BAND dal risolutore e aggiornati i test unitari (385 OK)
1aeafa05 Proposta_VA_Pulizia: piano di pulizia dell'interruttore VA (oc-planner Qwen4 Max) ...
```
