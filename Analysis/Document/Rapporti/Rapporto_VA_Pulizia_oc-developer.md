# Rapporto VA_Pulizia — oc-developer

- **Agente / modello**: `oc-developer` / GLM-5.3
- **Branch**: `ai/oc-va-pulizia` · **piano eseguito**: `Analysis/Document/Proposta_VA_Pulizia.md`
- **Data**: 2026-12-08

## 1. Esito in una riga

IN CORSO: blocchi A+B e C completati e committati (385 e 16 test mirati OK); resta da eseguire suite
e confronto con `tools/ai/verifica.sh`.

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
2. Nota operativa (non scostamento): il comando `python3 -c "import py_compile; ..."` con due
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

Suite completa e confronto: da eseguire (attesi `Ran 4987 tests, OK (skipped=7)` e
`UNCHANGED (1223)`, 16 `MISSING`, exit 1).

## 7. Limiti noti e dubbi per la sessione principale

- Lo scostamento §3.1 (3 menzioni storiche del nome vs "0 occorrenze" di §4.5.4): decisione
  dell'orchestratore, vedi sopra.
- Fotografia NON installata (Q-VP-5: la installa solo l'utente con cattura nuova `--capture` dopo
  il merge): ogni confronto termina con exit code 1 e 16 righe `MISSING`, atteso fino a quel
  momento.
- Sonde storiche NON toccate (Q-VP-4 (a)): le note nei LEGGIMI spettano all'orchestratore.

## 8. Stato git

```
68187acc WIP: VA_Pulizia blocco C: varianti _off di S34-BAND tolte, run_variant senza patch, test level_on nuovo (16 OK)
47d2aa92 WIP: VA_Pulizia rapporto parziale dopo il blocco A+B
10fce653 WIP: VA_Pulizia blocco A+B: eliminato l'interruttore VA_ENGAGEMENT_ALTITUDE_BAND dal risolutore e aggiornati i test unitari (385 OK)
```

Da aggiornare a fine lavoro con `git status --short` e `git log --oneline -5`.
