# QA di completezza — VA_Pulizia (`ai/oc-va-pulizia`)

- **QA**: `oc-qa` / DeepSeek V4 Pro · **data**: 2026-12-09 · **piano**: `Proposta_VA_Pulizia.md`
- **Branch verificato**: `ai/oc-va-pulizia` (HEAD `f10d70ea`); base `analysis/dce-dcs-persistence`.
- **Storia dell'albero** [V, `git log analysis/dce-dcs-persistence..ai/oc-va-pulizia`]:
  `10fce653` (WIP A+B) → `47d2aa92` (rapporto parziale) → `68187acc` (WIP C) → `ba0fefd5` (rapporto aggiornato) → `f10d70ea` (rapporto finale). Trailer `AI-Agent: opencode` su ogni commit (hook). Nessun commit su altri branch, nessuno stash (`git stash list` vuota), albero pulito (`git status --short` vuoto).

## Verdetto in una riga

**COMPLETO**: tutti i punti A1-A12/B1-B6/C1-C10 del piano sono nel diff e corrispondono parola per parola ai testi prescritti; i numeri sono veri (suite `Ran 4987 OK (skipped=7)`, confronto `UNCHANGED (1223)` con 16 `MISSING`, exit 1, rieseguiti da me); il rapporto dell'esecutore dice il vero e segnala con onestà i due punti internamente incoerenti del piano.

## Copertura del piano

`git diff --stat analysis/dce-dcs-persistence..ai/oc-va-pulizia`: **6 file** (+249/−193) = 5 file di codice/test + il rapporto dell'esecutore. Nulla di non previsto.

| Punto del piano | Esito | Prova |
|---|---|---|
| **A1** sezione VA del docstring modulo `Engagement_Resolver.py` senza interruttore | fatto | diff `:150-174`; testo finale `Engagement_Resolver.py:151-174` |
| **A2** via costante + 11 righe commento, una riga vuota fra `D5_DWELL_TIME` e `AD_DOMAINS` | fatto | diff `:625-628`; `D5_DWELL_TIME = True` poi una riga vuota poi `# Domini di difesa aerea...` |
| **A3** docstring `ShotSpec` (4 righe, via "solo con ... acceso") | fatto | `Engagement_Resolver.py:715-719` |
| **A4** `_EngagementRun.__init__` senza `self.altitude_band`, `fire_control_knows_altitudes` resta | fatto | `Engagement_Resolver.py:2076-2082` |
| **A5** docstring `_call_fire_control` ("Le quote sono quelle... decisione, VA") | fatto | `Engagement_Resolver.py:3239` |
| **A6** docstring `_range_entry` ("con la fascia di quota (VA)") | fatto | `Engagement_Resolver.py:3417-3418` |
| **A7** `_band_of` nuovo corpo, ramo `if not self.altitude_band` tolto | fatto | `Engagement_Resolver.py:3453-3458` |
| **A8** `_altitudes_at` ramo tolto + docstring "a VA spento, " rimosso | fatto | `Engagement_Resolver.py:3462-3469` |
| **A9** docstring modulo `Fire_Control.py` "Quota" | fatto | `Fire_Control.py:94-98` |
| **A10** commento `shot_spec_for` | fatto | `Fire_Control.py:865-866` |
| **A11** docstring `make_registry_fire_control` | fatto | `Fire_Control.py:905-908` |
| **A12** commento interno `altitudes` ("Con `altitudes` (VA)") | fatto | `Fire_Control.py:954` |
| **B1** docstring `TestEngagementAltitude` | fatto | `Test_Engagement_Resolver.py:2316` |
| **B2** `_run` senza `switch`/patch | fatto | `Test_Engagement_Resolver.py:2332-2338` |
| **B3** tolti `test_switch_is_on_by_default` e `test_off_band_ignored_three_args_and_no_altitudes` | fatto | assenti dal file (diff `-`) |
| **B4** 10 chiamate senza `switch=True` | fatto | diff; `grep "switch=True"` = **0** |
| **B5** costruttore diretto di `test_on_in_range_at_deferral_is_not_now` senza patch, corpo dedentato | fatto | `Test_Engagement_Resolver.py:2475-2482` |
| **B6** docstring `:2439` ("nessuna quota") | fatto | `Test_Engagement_Resolver.py:2412-2413` |
| **C1** docstring modulo S34 + tabella 4 varianti + capoverso copertura | fatto | `Test_Session_Scenarios_S34.py:5-9, 20-32, 33-35` |
| **C2** via `import sys` e `ER_MODULE` | fatto | `grep "ER_MODULE\|import sys\|sys\."` = **0**; `from unittest.mock import patch` resta |
| **C3** `VARIANT_SPEC` variante→profilo (4 voci, forma S35) | fatto | `Test_Session_Scenarios_S34.py:90-95` |
| **C4** `run_variant` senza patch, spia invariata, corpo dedentato | fatto | `Test_Session_Scenarios_S34.py:112-139` |
| **C5** docstring classe + "4 varianti" + tolti 5 test | fatto | `Test_Session_Scenarios_S34.py:184, 194`; 5 nomi assenti dal file |
| **C6** nuovo `test_level_on_osa_fires_in_band` (Q-VP-3 (a)) | fatto | `Test_Session_Scenarios_S34.py:206-218`; asserzioni reali (non solo "non solleva") |
| **C7** docstring 3 test superstiti senza "Acceso: " | fatto | `Test_Session_Scenarios_S34.py:200, 221, 240` |
| **C8** commento copertura + docstring `run_built` | fatto | `Test_Session_Scenarios_S34.py:268-277` |
| **C9** docstring sezione VA di `Scenario_Baseline.py` (storia accensione + eliminazione) | fatto | `Scenario_Baseline.py:197-211` |
| **C10** `UNITS` S34-BAND con sole 4 varianti `_on` nell'ordine `level_on, climb_on, descend_on, late_descend_on` | fatto | `Scenario_Baseline.py:446-451` |
| §4.9 (sonde, documenti di stato, manuale, fotografia nuova) | non pertinente all'esecutore | spetta a orchestratore/utente; le sonde **non** sono nel diff |

### Decisioni dell'utente [V]

| Decisione | Rispettata? | Prova |
|---|---|---|
| Q-VP-1 = A (eliminare) | sì | costante e rami morti tolti, nessun interruttore nuovo |
| Q-VP-2 = (a) (togliere `_off`, 16 MISSING) | sì | `Scenario_Baseline.py:449` con sole 4 varianti; 16 `_off` assenti dalla cattura |
| Q-VP-3 = (a) (`test_level_on_osa_fires_in_band`, suite 4987) | sì | `Test_Session_Scenarios_S34.py:206`; suite 4987 |
| Q-VP-4 = (a) (sonde storiche, note all'orchestratore) | sì | nessuna sonda nel diff; rapporto §7 lo dichiara |
| Q-VP-5 = (ii) (cattura nuova dopo il merge, solo utente) | sì | `Test/baseline/scenario_baseline.json` **non** nel diff |
| Q-VP-6 = blocco separato (manuale) | sì | nessun file del manuale nel diff |

## Test: esistenza e sostanza

**Eseguiti da me** (interprete `.direnv/python-3.12/bin/python3`, come stampato da `verifica.sh`):

- `Test_Engagement_Resolver`: **`Ran 385 tests in 0.976s`**, **`OK`** (atteso 387−2). `TestEngagementAltitude` = **13** test (15−2).
- `Test_Session_Scenarios_S34`: **`Ran 16 tests in 15.948s`**, **`OK`** (atteso 20−5+1). `TestS34AltitudeBand` = **5** test (9−5+1).

Il test nuovo C6 asserisce comportamento reale: `assertTrue(osa_salvos)` per i 4 semi, poi per ogni salva `assertGreaterEqual(altitude, BAND_MIN_M)`, `assertLessEqual(altitude, BAND_MAX_M)`, `assertLessEqual(distance, RANGE_3D_M + 1e-6)` — non una mera assenza di eccezioni. I test tolti (2 unitari + 5 di scenario) sono assenti dal file; le asserzioni dei test superstiti restano quelle del piano.

## Suite e confronto (rieseguiti da me, uno per volta)

| Grandezza | Letto da me (riesecuzione) | Atteso dal piano |
|---|---|---|
| Suite `suite.log` | **`Ran 4987 tests`**, **`OK (skipped=7)`**, exit code **0** | `Ran 4987`, `OK (skipped=7)` — **corrisponde** |
| Confronto `confronto.log` | **`UNCHANGED (1223)`**, **`compared 1223 runs: 16 difference lines`**, exit code **1** | `UNCHANGED (1223)`, `compared 1223 runs: 16 difference lines`, exit 1 — **corrisponde** |
| Righe `CHANGED|NEW|MISSING|ERROR` nel log | **0** (`--summary` sopprime le righe dettagliate, come previsto dal rapporto §3.2) | 16 `MISSING` e nessun'altra |
| Chiavi `_off` nella fotografia installata `Test/baseline/scenario_baseline.json` | **16** (`grep -c`) | 16 |
| Chiavi `_on` nella cattura `.ai-run/confronto_capture.json` | **16** (`grep -c`) | 16 (superstiti, identiche) |
| Chiavi `_off` nella cattura | **0** (`grep -c`) | 0 (tolte) |

Le 16 differenze sono quindi **esattamente** le `S34-BAND/S34-BAND-{0..3}/{level,climb,descend,late_descend}_off`, e null'altro (0 CHANGED, 0 NEW, 0 ERROR). Confermo con conteggio diretto sui JSON, essendo il `--summary` a nascondere le righe `MISSING` dal log.

## Vincoli di AGENTS.md controllabili a vista

- **RNG**: nessun `import random` globale nei due file di produzione toccati (grep vuoto); il diff non aggiunge/toglie estrazioni; i rami rimossi (`_band_of`, `_altitudes_at`) non estraevano nulla e `self.altitude_band` era una lettura booleana una-volta-per-run.
- **Interruttore con default che riproduce il comportamento precedente**: non applicabile (rimozione, non regola nuova); il comportamento conservato è esattamente quello col default `True` di ieri (i rami tolti erano morti sotto `True`).
- **Import completi**: nel diff nessun import relativo nuovo; in S34 rimossi `import sys`/`ER_MODULE`, `from unittest.mock import patch` resta e usato.
- **Nessun file riservato toccato**: diff = solo 5 file di codice/test + il rapporto. Non toccati `.claude/`, `AGENTS.md`, `.opencode/`, `opencode.json`, `.githooks/`, `tools/ai/`, `Test/baseline/` (la fotografia **non** è nel diff).
- **Commit solo su `ai/*`**: sì, 5 commit tutti su `ai/oc-va-pulizia`.
- **`git stash list` vuota** e **`git status --short` vuoto**.

## Rapporto dell'esecutore (`Rapporto_VA_Pulizia_oc-developer.md`)

| Affermazione | Verifica |
|---|---|
| 5 file modificati, +107/−193 escluso il rapporto | **VERO**: diff base..branch = +249/−193, meno +142 del rapporto = +107/−193 |
| `wc -l`: 4634 / 1217 / 4997 / 620 / 1076 | **VERO**: ricontato da me, identico |
| `Ran 385` (A+B) e `Ran 16` (C) | **VERO**: rieseguito da me, identico |
| Suite `Ran 4987 OK (skipped=7)`, confronto `UNCHANGED (1223)`/16 diff/exit 1 | **VERO** nei conteggi (rieseguito da me). Vedi nota sui tempi sotto |
| 3 occorrenze residue di `VA_ENGAGEMENT_ALTITUDE_BAND`, tutte menzioni storiche nei docstring A1/C1/C9 | **VERO**: grep conferma esattamente 3 righe (`Engagement_Resolver.py:154`, `Test_Session_Scenarios_S34.py:9`, `Scenario_Baseline.py:200`), nessuna funzionale |
| `altitude_band` → 0, "VA spento/VA SPENTO" → 0 | **VERO**: grep vuoto |
| Fotografia non installata; sonde non toccate | **VERO**: assenti dal diff |
| Scostamento §3.1 (piano incoerente: §4.5.4 chiede "0 occorrenze" ma A1/C1/C9 prescrivono il nome) | **FONDATO**: è un'incoerenza reale del piano, non un errore dell'esecutore. Testi A1/C1/C9 applicati alla lettera come giusto |
| Scostamento §3.2 (`--summary` nasconde le righe `MISSING` dal log) | **FONDATO**: `Scenario_Baseline.py:1065` passa da `--summary` a `summarize_differences`; esito sostanziale verificato per altra via (confermato da me) |

Non ho trovato affermazioni **false**. Unica imprecisione minore: i **tempi** dichiarati nel rapporto (suite "615.306s", confronto "516.8 s") non coincidono con i log dell'esecutore che ho letto prima della mia riesecuzione (suite `612.330s`, confronto `513.4 s`). Sono numeri di tempo, non di conteggio, e variano col carico della macchina (la mia riesecuzione ha dato 591.655s / 506.0s): nessun impatto sull'esito.

## Problemi (per gravità)

1. **[nessuno bloccante]** — Il piano è internamente incoerente in §4.5.4 ("0 occorrenze" di `VA_ENGAGEMENT_ALTITUDE_BAND`) rispetto ai testi letterali A1/C1/C9 che conservano il nome come menzione storica. L'esecutore ha giustamente applicato i testi letterali e ha segnalato l'incoerenza (rapporto §3.1). **Correzione suggerita**: all'orchestratore decidere — accettare le 3 menzioni (modificando §4.5.4 a "0 occorrenze funzionali") oppure togliere il nome dai tre docstring in un follow-up. Non richiede modifica al codice sul branch.
2. **[nessuno bloccante]** — §4.5.3 prescrive `grep '^MISSING' .ai-run/confronto.log`, che con `--summary` non produce righe. L'esecutore l'ha sostituito con un conteggio sui JSON, equivalente e corretto (verificato da me). Documentare il metodo nel rapporto è sufficiente.
3. **[minore]** — Tempi di suite/confronto nel rapporto non identici ai log dell'esecutore (v. sopra). Irrilevante per l'esito; consiglio di riportare in futuro i tempi direttamente dall'ESITO e non a memoria.

## Cosa NON ho potuto controllare

- Comportamento delle sonde storiche dopo la pulizia (dedotto dalle firme, non eseguito; peraltro **non** toccate dal diff, come previsto da Q-VP-4 (a)).
- Il comportamento su VM osboxes (Python 3.10) — non verificabile da questa macchina.
- Il test di tempo S17 non è fallito nella mia riesecuzione, ma resta il fallimento per rumore ammesso dal piano (§4.7/R-7), dipendente dal carico.
- `Analysis/WIKI_LLM_SIMULATION/RAW/`: non letto, come da regole.
