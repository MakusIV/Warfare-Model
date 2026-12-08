# Proposta: pulizia dell'interruttore VA (`Engagement_Resolver.VA_ENGAGEMENT_ALTITUDE_BAND`)

Tema: **VA_Pulizia**. Richiesta: eliminare l'interruttore `VA_ENGAGEMENT_ALTITUDE_BAND` del risolutore
d'ingaggio (oggi acceso di default), secondo il criterio di `Istruzioni_Orchestratore_LLM.md` §11 punto 3 e gli
spunti di `Proposta_VA_Accensione.md` §7. Una rimozione sola: gli altri interruttori (`D5_DWELL_TIME`,
`PD_EDGE_RECALIBRATION`, `F7_*`, `F8_IN_PROGRESS`) NON si toccano.

- Redatto da `oc-planner` (Qwen4 Max high) il 2026-12-08 sul checkout principale, branch
  `analysis/dce-dcs-persistence`, HEAD **`cfb15988`**. Tutti i `file:riga` di questo documento sono verificati
  su quell'HEAD [V], non sui numeri di `9dde900d` citati nella richiesta (riverificati: slittamenti dovuti
  all'accensione `5140d5e8` e alla pulizia BI `a9b0d30a`).
- Fotografia installata: **1239 esecuzioni** (`Test/baseline/scenario_baseline.json`, installata dall'utente
  il 2026-12-07, commit `1427a60e`) [V: conteggio delle chiavi di `runs` nel file, 1239; 32 chiavi `S34-BAND`,
  di cui 16 `_off`].
- Marcature: **[V]** verificato leggendo il codice/file o eseguendo un test; **[M]** motivato da dati letti
  (fotografia, rapporti) ma non rieseguito; **[S]** stima dichiarata, non un dato tarato.

## Glossario

- **DES**: Discrete Event Simulation, il motore di sessioni virtuali del progetto.
- **VA**: "quota nel volume d'ingaggio", la regola del 2026-11-10 (`Proposta_Allineamento_Volumi_DES_Pianificatore.md`):
  un'arma ingaggia solo dentro sfera di portata ∩ fascia di quota, valutata nel tempo.
- **Interruttore**: costante booleana di modulo che accende/spegne una regola; il default alla nascita
  riproduce il comportamento precedente (AGENTS.md).
- **Fascia**: intervallo di quota relativa al tiratore (`min_altitude`/`max_altitude` della `ShotSpec`);
  **tetto**: quota assoluta massima del bersaglio (`max_target_z`, armi d'aereo).
- **Sfera**: volume di portata 3D (`max_range` della `ShotSpec`).
- **RNG**: generatore di numeri casuali; nel motore solo quello di sessione (`Utility/Session_Rng.py`).
- **Fotografia**: `Test/baseline/scenario_baseline.json`, cattura di non regressione delle esecuzioni di
  scenario; il confronto classifica ogni esecuzione come identica, `CHANGED` (cambiata), `NEW` (nuova),
  `MISSING` (nella fotografia ma non più prodotta dal codice).
- **S34-BAND**: unità di scenario della VA (un 9A33-Osa contro 4 A-10C con quattro profili di quota);
  **S34-FLOOR/NAVAL/CEIL**: le tre unità di copertura del 2026-12-06 (`Proposta_Scenari_S34_Copertura_Quota.md`).
- **Osa**: 9A33-Osa, veicolo contraereo del registro; **A-10C**: aereo da attacco al suolo del simulatore.
- **Sonda**: script di sola lettura in `Analysis/Document/Rapporti/Sonde_*/` che misura il comportamento del
  motore senza modificarne i file.

---

## 1. Problema e comportamento attuale

### 1.1 Perché la pulizia

La regola VA è nata SPENTA il 2026-11-10 dietro `VA_ENGAGEMENT_ALTITUDE_BAND` ed è stata ACCESA di default
il 2026-12-03 (`Proposta_VA_Accensione.md`, commit `5140d5e8`, merge `08c87ff1`): 0 esecuzioni cambiate sulla
fotografia di allora (1203) [M, `F4_Differenze_Scenari.md` §VA e `Rapporti/VA_Esecuzioni_Cambiate.md`].
Il criterio dell'utente (`Istruzioni_Orchestratore_LLM.md` §11 punto 3) dice: l'interruttore si **tiene** solo
se lo stato precedente è un'**alternativa valida** (due modelli entrambi legittimi); si **elimina** se la
regola nuova sostituisce una soluzione sbagliata o superata.

Lo stato spento della VA è il **filtro di quota statico** sulla posizione di partenza degli asset: la fire
control sceglie l'arma alla quota di partenza e il volume d'ingaggio è la sola sfera. Esempio concreto
(geometria di test di S34-BAND, variante `climb`): un A-10C parte da 3000 m e sale a 6000 m prima di entrare
nella sfera dell'Osa; a regola spenta l'Osa sceglie il 9M33 (fascia 25-5000 m) perché alla partenza il
bersaglio è a 3000 m, e poi spara con il bersaglio a 6000 m, **sopra la fascia** — il comportamento che la VA
corregge (test `test_climb_off_osa_fires_above_the_band`, `Test/Test_Session_Scenarios_S34.py:207-221`) [V].
Non è un modello alternativo legittimo: è lo stesso modello con un dato sbagliato (la quota di partenza al
posto di quella dell'istante). `Proposta_VA_Accensione.md` §7 punto 1 lo dice esplicitamente ("probabilmente
no, e' il comportamento che VA corregge"). **Raccomandazione: eliminare** (decisione Q-VP-1).

La pulizia toglie: la costante e il suo commento, la lettura una volta per run (`self.altitude_band`), i due
rami morti `if not self.altitude_band`, i docstring "a VA spento/acceso", le 4 varianti `_off` di S34-BAND
(16 esecuzioni della fotografia) e i test che le leggono, i test unitari a regola spenta; gli script di sonda
storici diventano documenti storici (Q-VP-4). Nessuna regola nuova: nessun interruttore nuovo (la rimozione
non è una regola nuova; il comportamento col default `True` di oggi è conservato esattamente, §4.4).

### 1.2 L'interruttore nel codice [V, `grep -rn "VA_ENGAGEMENT_ALTITUDE_BAND\|altitude_band" Code/` a `cfb15988`]

`Code/Dynamic_War_Manager/Source/Logic/Engagement_Resolver.py` (4656 righe [V, `wc -l`]):

| Riga | Contenuto |
|---|---|
| `:151-174` | sezione "Quota nel volume d'ingaggio (VA, 2026-11-10)" del docstring del modulo; `:153-154` nomina l'interruttore "(ACCESO di default dal 2026-12-03, prima spento...)"; `:174` "Nessuna estrazione nuova ne' spostata in nessuno dei due stati." |
| `:627-637` | commento della costante (11 righe, forma "ACCESO dalla decisione dell'utente del 2026-12-03; prima spento") |
| `:638` | `VA_ENGAGEMENT_ALTITUDE_BAND = True` |
| `:728-732` | docstring di `ShotSpec`, campi `min_altitude`/`max_altitude`/`max_target_z`; `:731` "Usati dal controllo di portata solo con `VA_ENGAGEMENT_ALTITUDE_BAND` acceso" |
| `:2091-2093` | commento di `range_cache`: "Con VA acceso la chiave si allarga con la `band`" |
| `:2096-2098` | commento VA + `self.altitude_band = bool(VA_ENGAGEMENT_ALTITUDE_BAND)` in `_EngagementRun.__init__` (unica lettura del modulo, una volta per run) |
| `:3255-3258` | docstring di `_call_fire_control`: "Con VA acceso le quote sono quelle dei tratti all'istante `time`..." |
| `:3433-3434` | docstring di `_range_entry`: "memoizzato per (tiratore, bersaglio, portata) — con VA acceso anche per la `band` della ShotSpec" |
| `:3469-3477` | `_band_of`: docstring `:3470` "a VA spento, o se i tre campi sono tutti None"; ramo morto `:3471-3472` `if not self.altitude_band: return None` |
| `:3479-3508` | `_altitudes_at`: docstring `:3483` "None a VA spento, se la fire control non dichiara `altitudes`..."; ramo morto `:3487-3488` `if not self.altitude_band: return None` |

`self.altitude_band` è letto **solo** nei due rami morti `:3471` e `:3487` [V, grep: 3 occorrenze in tutto
`Source/`, tutte in `Engagement_Resolver.py`]. Nessun altro modulo di produzione legge l'interruttore o il
campo: `Session_Simulator.py`, `Fire_Control.py` (codice), `Contact_Scheduler.py`, i registri e gli adapter
non lo nominano [V, grep]. Il core resta indifferente al simulatore: la pulizia non tocca alcun adapter.

`Code/Dynamic_War_Manager/Source/Logic/Fire_Control.py` (1218 righe [V]) — solo testo, nessun codice legge
l'interruttore:

| Riga | Contenuto |
|---|---|
| `:94-98` | docstring del modulo, sezione "Quota": "Il 'la quota letta e' quindi quella di partenza' resta vero a VA SPENTO. Con `VA_ENGAGEMENT_ALTITUDE_BAND` acceso (default dal 2026-12-03...)..." |
| `:865-867` | commento in `shot_spec_for`: "VA: quota nel volume d'ingaggio, letta dal risolutore solo con Engagement_Resolver.VA_ENGAGEMENT_ALTITUDE_BAND acceso..." |
| `:906-909` | docstring di `make_registry_fire_control`: "passate dal risolutore con `VA_ENGAGEMENT_ALTITUDE_BAND` acceso; None = posizione degli asset, come prima..." |
| `:955` | commento nella `fire_control` interna: "Con `altitudes` (VA acceso) sono le quote..." |

### 1.3 I test che leggono l'interruttore [V]

`Test/Test_Engagement_Resolver.py` (5025 righe; **387 test, OK** eseguiti oggi [V]):

- classe `TestEngagementAltitude` (`:2309-2560`, **15 test** [V, conteggio dei `def test_`]):
  - docstring `:2316-2317`: "L'interruttore e' sostituito con `patch.object(ER, 'VA_ENGAGEMENT_ALTITUDE_BAND', ...)` attorno alla chiamata, come S34.";
  - `_run` (`:2333-2341`): parametro `switch=True`, `with patch.object(ER, 'VA_ENGAGEMENT_ALTITUDE_BAND', switch):` a `:2339`;
  - `test_switch_is_on_by_default` (`:2343-2345`): `assertIs(ER.VA_ENGAGEMENT_ALTITUDE_BAND, True)` — sparisce con la costante;
  - `test_off_band_ignored_three_args_and_no_altitudes` (`:2417-2436`): l'unico test a regola spenta (`switch=False`);
  - `test_on_in_range_at_deferral_is_not_now` (`:2492-2514`): `with patch.object(ER, 'VA_ENGAGEMENT_ALTITUDE_BAND', True):` a `:2505` attorno al costruttore di `_EngagementRun`;
  - 10 chiamate con `switch=True` esplicito: `:2403`, `:2413`, `:2446`, `:2460`, `:2472`, `:2473`, `:2487`, `:2527`, `:2544`, `:2559`;
  - docstring `:2439`: "esito = VA spento" (test da tenere, testo da aggiornare).
- nessun'altra classe del file nomina l'interruttore [V, grep].

`Test/Test_Session_Scenarios_S34.py` (657 righe; **20 test, OK** eseguiti oggi in 23,985 s [V]):

- docstring del modulo `:1-58`: `:5-11` descrive l'interruttore e il default; tabella `:21-29` con le 8 varianti `_off/_on`; `:33-38` copertura "con l'interruttore al DEFAULT del codice";
- `import sys` (`:60`) e `ER_MODULE = sys.modules[ER.__name__]` (`:73-75`, commento incluso): usati **solo** per il patch a `:133` [V, grep `sys\.|ER_MODULE`];
- `VARIANT_SPEC` (`:96-102`): variante → (profilo, interruttore), 8 voci; `VARIANTS = tuple(VARIANT_SPEC)` (`:103`);
- `run_variant` (`:117-145`): `profile, switch = VARIANT_SPEC[variant]` (`:123`), `with patch.object(ER_MODULE, 'VA_ENGAGEMENT_ALTITUDE_BAND', switch):` (`:133`) attorno a costruzione forze/target/missioni e `F.run`;
- `TestS34AltitudeBand` (`:190-299`, **9 test** [V]): 3 leggono le varianti `_off` (`test_climb_off_osa_fires_above_the_band` `:207-221`, `test_descend_off_osa_never_fires` `:236-240`, `test_late_descend_off_osa_never_fires` `:261-265`); 2 confrontano `level_off` con `level_on` (`test_level_switch_does_not_change_the_events` `:229-234`, `test_level_engagement_stream_is_unchanged_by_the_switch` `:291-299`); 4 restano validi (`test_climb_on_osa_never_fires`, `test_descend_on_osa_fires_in_band`, `test_late_descend_on_osa_fires_after_the_deferral`, `test_late_descend_on_is_reproducible`);
- commento di `setUpClass` `:201-202`: "stesso `session_id` per le 8 varianti di un seed";
- sezione copertura `:302-330`: commento `:304` "Interruttore al DEFAULT del codice (nessun patch)", docstring di `run_built` `:313-315` "con l'interruttore al default... senza sostituire l'interruttore". Le tre classi `TestS34AltitudeFloor` (3 test), `TestS34NavalBand` (4), `TestS34AircraftCeiling` (4) **non patchano l'interruttore** e non cambiano [V].

`Test/Scenario_Baseline.py` (1074 righe [V]):

- docstring, sezione "Quota nel volume d'ingaggio (VA)" `:197-208` ("8 varianti... ogni variante fissa da se' l'interruttore", "con l'interruttore al default");
- `UNITS` `:446-449`: `('S34-BAND', ..., _by_occurrence('level_off', 'level_on', 'climb_off', 'climb_on', 'descend_off', 'descend_on', 'late_descend_off', 'late_descend_on'))`; commento `:450` "interruttore al default" per le unità di copertura.
- Le chiavi della fotografia sono `S34-BAND/S34-BAND-{0..3}/<variante>`: l'etichetta è l'occorrenza del `session_id` nell'unità (`_by_occurrence`, `:271-276`), nell'ordine del ciclo di `setUpClass` (semi esterni, varianti interni) [V].

`Test/Test_Fire_Control.py` `TestAltitudeBand` (`:1025-1027`): prova la copia dei campi e le quote all'istante
**senza** nominare l'interruttore [V]: nessun intervento.

### 1.4 Gli script di sonda storici [V, lettura degli script]

| Script | Uso dell'interruttore | Effetto della pulizia |
|---|---|---|
| `Rapporti/Sonde_VA_Accensione/probe_va_par.py` | assegna `ER_MODULE.VA_ENGAGEMENT_ALTITUDE_BAND = True` (`:42`); le spie leggono `self.altitude_band` (`:68`) e lo assegnano (`:76`, `:80`) | l'assegnazione a `:42` non solleva errori ma non ha più effetto; i modi `on`/`off` **si rompono** con `AttributeError: '_EngagementRun' object has no attribute 'altitude_band'` alla prima `_call_fire_control`; `onplain` gira ma non misura più nulla |
| `Rapporti/Sonde_VA_Accensione/suite_va_on_par.py` | assegna la costante in memoria (`:23`) | gira, ma l'assegnazione non ha effetto: il modo `on` non distingue più nulla |
| `Rapporti/Sonde_S34_Copertura/probe_variants.py` | legge `ER_MODULE.VA_ENGAGEMENT_ALTITUDE_BAND` (`:175`, `:203`) e lo sostituisce con `patch.object` (`:177`) | **si rompe** con `AttributeError` a `:175` (attributo di modulo inesistente), in entrambi i modi |
| `Rapporti/Sonde_Allineamento_Volumi/probe_s34.py` | chiama `S34.run_variant(seed, 'climb_off')` (`:21`) | **si rompe** con `KeyError: 'climb_off'`; i report `descend_on`/`late_descend_on` resterebbero validi |
| `Rapporti/Sonde_Allineamento_Volumi/probe_altitude.py` | non assegna la costante (la nomina solo nel docstring `:16`); avvolge `_range_entry` e `_call_fire_control` con le firme PRE-VA (`:250`, `:316`, senza `band`/`altitudes`) | **già rotto sull'HEAD attuale**, indipendentemente da questa pulizia: i chiamanti interni passano `band=`/`altitudes` (`Engagement_Resolver.py:2962`, `:3236`) → `TypeError` [V, ispezione delle firme; non eseguito] |
| `Rapporti/Sonde_S34_Copertura/probe_inventory.py` | nessun riferimento all'interruttore [V, grep] | continua a girare |

I LEGGIMI delle sonde VA (`Sonde_VA_Accensione/LEGGIMI.md:40-42`) prevedono già questo esito ("gli script
diventano storici... eliminato (`_EngagementRun.altitude_band` sparira' e la spia di `_call_fire_control`
fallira')") [V]. Precedente: la pulizia BI ha tenuto le sonde come documenti storici con una nota nei LEGGIMI
(`Proposta_BI_Pulizia_Interruttore.md` §4.9 punto 3) [V].

### 1.5 Stato di partenza verificato

- `Test_Engagement_Resolver`: **`Ran 387 tests`, `OK`** (0,996 s) [V, eseguito oggi].
- `Test_Session_Scenarios_S34`: **`Ran 20 tests`, `OK`** (23,985 s) [V, eseguito oggi].
- Suite completa: **`Ran 4993`, `OK (skipped=7)`** — numero **dichiarato** in `F4_Differenze_Scenari.md`
  §"S34 copertura quota" (verifica del 2026-12-06, rieseguita dalla sessione principale prima del merge);
  il codice dei test non è cambiato da allora (`git log -- Code/`: ultimo commit `1427a60e`, sola fotografia)
  [V per la storia git; M per il numero, **non rieseguito** dal pianificatore].
- Fotografia: 1239 chiavi in `runs` [V, conteggio]; `S34-BAND` 32 chiavi, 16 `_off` [V]; nelle 4 esecuzioni
  `level_on` l'Osa consuma 6 colpi di 9M33-SAM in **tutti e 4 i semi** [V, `ammunition_consumed` nel JSON].

---

## 2. Alternative e raccomandazione

### 2.1 Tenere o eliminare l'interruttore (Q-VP-1)

| Opzione | Pro | Contro |
|---|---|---|
| **A — eliminare** (raccomandata) | il criterio §11.3 lo impone: lo stato spento è il comportamento che la VA corregge (quota di partenza al posto di quella dell'istante), non un modello alternativo; toglie ~22 righe morte dal motore, 7 test e 16 esecuzioni ridondanti; stesso percorso già fatto per FP, L1, BI | lo stato spento non è più riproducibile se non dalla storia git; le sonde storiche si rompono (documenti storici, §4.9); serve una fotografia nuova da 1223 (decisione dell'utente) |
| B — tenere | nessuna fotografia nuova; le sonde restano eseguibili | viola il criterio dell'utente (§11.3: si tiene solo se lo stato precedente è un'alternativa valida); mantiene rami morti, varianti `_off` e test che provano un comportamento dichiarato sbagliato; il precedente "D-5 spenta = alternativa valida" non si applica (lì i due modelli sono entrambi legittimi, qui no) |

**Raccomandazione: A**, per il criterio §11.3 e perché `Proposta_VA_Accensione.md` §7.1 già esclude che il
filtro statico sia un'alternativa valida. La richiesta dell'utente presume A.

### 2.2 Varianti `_off` di S34-BAND (Q-VP-2)

| Opzione | Effetto sul confronto | Pro | Contro |
|---|---|---|---|
| **(a) toglierle** (raccomandata) | 16 `MISSING`, 0 `CHANGED`, 0 `NEW`; cattura da 1223 | lo stato "VA spenta" non esiste più: lo scenario prova solo la configurazione reale; i nomi `_on` restano quelli della fotografia (precedente S35/BI: `Test_Session_Scenarios_S35.py:12-13`) | 16 chiavi storiche escono dalla fotografia (fotografia nuova decisa dall'utente) |
| (b) tenerle come copie delle `_on` | 16 `CHANGED` (le `_off` diventerebbero identiche alle `_on`) | nessuna `MISSING` | nomi fuorvianti (`off` con la regola sempre attiva); 16 esecuzioni ridondanti; il confronto segnala falsi "cambiamenti" |
| (c) rinominare le `_on` senza suffisso | 16 `MISSING` + 16 `NEW` | nomi più puliti | cambia 16 chiavi stabili della fotografia senza necessità; il precedente BI/FP ha conservato i suffissi |

**Raccomandazione: (a)**, come da richiesta ("MISSING attese, nessuna CHANGED") e come i precedenti BI
(`Proposta_BI_Pulizia_Interruttore.md` Q-BP-2 (a)) e FP (U-1 (a)).

### 2.3 I due test di confronto `level_off`/`level_on` (Q-VP-3)

| Opzione | Pro | Contro |
|---|---|---|
| **(a) sostituirli con un test positivo su `level_on`** (raccomandata): `test_level_on_osa_fires_in_band` | la variante `level_on` (4 esecuzioni della fotografia) resta letta da un test; l'asserzione è verificata sulla fotografia installata (4/4 semi con salve dell'Osa, §1.5) | un test in più da scrivere (testo fissato in §4.3) |
| (b) toglierli e basta | meno lavoro | le 4 esecuzioni `level_on` restano nella fotografia senza alcun test che le legga (solo cattura) |

**Raccomandazione: (a)**. Il test di confronto dello stream RNG (`test_level_engagement_stream_is_unchanged_by_the_switch`)
non ha più oggetto (non esiste uno stato alternativo da confrontare) e non si riscrive: il determinismo è già
coperto da `test_late_descend_on_is_reproducible` [V].

### 2.4 Script di sonda storici (Q-VP-4)

| Opzione | Pro | Contro |
|---|---|---|
| **(a) tenerli come documenti storici + nota nei LEGGIMI** (raccomandata) | precedente BI (§4.9.3): le sonde sono la prova di ciò che è stato deciso; nessuna riscrittura di codice di misura ormai senza oggetto | chi li riesegue senza leggere la nota ottiene un errore (la nota lo spiega) |
| (b) cancellare gli script rotti | albero più pulito | si perde la prova riproducibile delle decisioni di accensione (fino al commit precedente sono rieseguibili) |
| (c) riscriverli senza interruttore | continuerebbero a girare | misurano il contrasto acceso/spento che non esiste più: lavoro senza oggetto; `probe_altitude.py` è già rotto per firme pre-VA (§1.4) e andrebbe riscritto comunque |

**Raccomandazione: (a)**. Le note nei LEGGIMI le applica **l'orchestratore dopo la verifica** (precedente BI
§4.9.3; i file in `Rapporti/Sonde_*/` non sono il "proprio file" dell'esecutore, tabella proprietà di
AGENTS.md): l'esecutore non tocca le sonde. Testi esatti in §4.9.

---

## 3. Decisioni aperte per l'utente

1. **Q-VP-1 — Eliminare l'interruttore VA?** Raccomandazione: **A (eliminare)**, §2.1. Con B questo piano
   non si esegue. (La richiesta presume A; resta la conferma formale del criterio §11.3.)
2. **Q-VP-2 — Varianti `_off` di S34-BAND:** (a) toglierle → 16 `MISSING` [raccomandata]; (b) tenerle come
   copie → 16 `CHANGED`; (c) rinominare le `_on` → 16 `MISSING` + 16 `NEW`. Con (b) o (c) §4.3, §4.5 e §5
   vanno riscritti prima dell'esecuzione.
3. **Q-VP-3 — Test di confronto `level`:** (a) sostituire con `test_level_on_osa_fires_in_band`
   [raccomandata, §4.3.3]; (b) toglierli senza sostituzione (conteggio suite 4986 invece di 4987, §4.5).
4. **Q-VP-4 — Sonde storiche:** (a) tenere + note nei LEGGIMI applicate dall'orchestratore [raccomandata];
   (b) cancellare gli script rotti; (c) riscriverli. Se si vuole che sia l'esecutore ad applicare le note,
   dirlo esplicitamente (deroga alla tabella proprietà, precedente BI alla mano).
5. **Q-VP-5 — Fotografia nuova da 1223 esecuzioni:** la installa **solo l'utente**, dopo aver visto il
   confronto (16 `MISSING`, 0 `CHANGED`). Opzioni: (i) copia di `.ai-run/confronto_capture.json` (la cattura
   del confronto finale, salvata da `verifica.sh`, nessuna esecuzione in più) [raccomandata, precedente
   FP U-3 (i) e BI]; (ii) cattura nuova con `--capture`. Finché non è installata, ogni confronto termina con
   exit code 1 e 16 righe di differenza: è atteso, non è un fallimento.
6. **Q-VP-6 — Manuale DES:** aggiornamento in un blocco separato dopo la fotografia nuova (chi lo aggiorna
   si decide con l'utente, AGENTS.md; niente agenti Claude) [raccomandata, precedente BI §4.9.4], oppure
   nello stesso lavoro. I punti da toccare sono catalogati in §4.9.3.

**Scelte dell'utente (2026-12-08)**: Q-VP-1 = **A** (eliminare); Q-VP-2 = **(a)** (togliere le `_off`, 16
`MISSING`); Q-VP-3 = **(a)** (`test_level_on_osa_fires_in_band`, suite 4987); Q-VP-4 = **(a)** (sonde come
documenti storici, note nei LEGGIMI applicate dall'orchestratore); Q-VP-5 = **(ii)** (cattura nuova con
`--capture` dopo il merge, lanciata dall'utente; NON la copia di `.ai-run/confronto_capture.json`); Q-VP-6 =
**blocco separato** (manuale dopo la fotografia nuova; chi lo aggiorna si decide con l'utente). Il piano si
esegue come scritto; per Q-VP-5 vale §4.9 punto 2 corretto.

Scelte minori lasciate all'esecutore (da elencare nel rapporto): spaziatura/a-capo nei docstring riscritti
(senza cambiare parole), posizione esatta del test nuovo dentro la classe (purché dopo
`test_climb_on_osa_never_fires`, §4.3.3), messaggi dei commit WIP.

---

## 4. Piano di intervento (opzione raccomandata: Q-VP-1=A, Q-VP-2=(a), Q-VP-3=(a), Q-VP-4=(a))

Lavoro sul branch `ai/oc-va-pulizia` già creato dall'orchestratore; `git branch --show-current` prima di
toccare nulla. Tre blocchi di file, ciascuno con test mirati verdi e commit WIP; poi suite e confronto con
`tools/ai/verifica.sh`. L'esecutore scrive solo codice, test e il proprio rapporto
(`Rapporti/Rapporto_VA_Pulizia_oc-developer.md`, TEMPLATE.md); **non installa mai la fotografia** e non
tocca le sonde, i documenti di stato, il manuale.

### 4.0 Precondizioni (fermarsi se non valgono)

- HEAD del codice identico a `cfb15988` per i 5 file di §4.1-§4.3 (il branch di lavoro può avere commit di
  soli documenti): `git log -1 --format=%h -- Code/` deve dare `1427a60e` [V sul checkout principale].
- `python3 -m unittest Code.Dynamic_War_Manager.Source.Test.Test_Engagement_Resolver` → `Ran 387`, `OK` [V oggi].
- `python3 -m unittest Code.Dynamic_War_Manager.Source.Test.Test_Session_Scenarios_S34` → `Ran 20`, `OK` [V oggi].
- `grep -rn "VA_ENGAGEMENT_ALTITUDE_BAND" Code/` → sole occorrenze di §1.2-§1.3 (5 file).

### 4.1 Blocco A — motore: `Logic/Engagement_Resolver.py` e `Logic/Fire_Control.py`

Nessuna firma cambia. Nessun codice eseguibile cambia comportamento: si tolgono una costante, la sua
lettura e due rami che col default `True` di oggi non sono mai presi. Applicare le modifiche per testo
esatto (le righe slittano: usare le ancore, non i numeri).

**A1. `Engagement_Resolver.py`, sezione VA del docstring del modulo (`:151-174`).** Sostituire l'intera
sezione con (la numerazione 1-3 e i capoversi finali restano parola per parola quelli di oggi, cambia solo
l'attacco e l'ultima frase):

```
## Quota nel volume d'ingaggio (VA, 2026-11-10)

`Proposta_Allineamento_Volumi_DES_Pianificatore.md`; regola senza interruttore dalla pulizia
(`Proposta_VA_Pulizia.md`: l'interruttore `VA_ENGAGEMENT_ALTITUDE_BAND`, acceso di default dal 2026-12-03
con `Proposta_VA_Accensione.md`, e' stato eliminato con il ramo del filtro di quota statico). La regola:

1. la fire control che dichiara la keyword `altitudes` (introspezione, come `target_grounded`)
   riceve le quote di tiratore e bersaglio ALL'ISTANTE della decisione, ricavate dai tratti
   (`position_on_legs`), invece di leggere la posizione di partenza degli asset (VA-2 (d));
2. il controllo di portata vale nel tempo su SFERA (`max_range`) ∩ FASCIA della ShotSpec:
   `min_altitude`/`max_altitude` RELATIVE al tiratore, `max_target_z` ASSOLUTA (VA-1, VA-3 (b));
3. un bersaglio aereo fuori fascia all'istante della decisione non esaurisce il candidato se
   un'arma adatta entrera' in sfera ∩ fascia piu' tardi nella finestra d'ingaggio: la decisione
   e' rinviata a quell'istante (`_altitude_deferral`, VA-2.1 (i)).

La regola e' UNA SOLA disuguaglianza (quella di `Fire_Control.in_altitude_envelope`) valutata
in DUE istanti: la fire control la applica all'istante della decisione (sceglie l'arma), il
risolutore la stessa sui tratti dall'istante della decisione in poi (sceglie l'istante di
lancio), con gli STESSI dati di registro copiati nella `ShotSpec` (campi
`min_altitude`/`max_altitude`/`max_target_z`). Ripiego senza tratti (chiamate dirette a
`resolve_engagement` senza `legs`): nessuna quota all'istante, chiamata e controllo di prima
(la fascia e' ignorata, come la portata). Allineamento per involucro col cilindro del
pianificatore (VA-4 (a)): sfera ∩ fascia ⊆ cilindro, quindi "sicuro" per il pianificatore e'
sicuro anche per il DES. Limite dichiarato: vale la prima arma con scorta (§5.2), senza
ripiego per la portata. Nessuna estrazione nuova ne' spostata.
```

**A2. Costante e commento (`:627-638`).** Togliere le 11 righe di commento `:627-637`, la riga
`VA_ENGAGEMENT_ALTITUDE_BAND = True` (`:638`) **e una delle due righe vuote adiacenti** (`:626` o `:639`),
così fra `D5_DWELL_TIME = True` (`:625`) e il commento `# Domini di difesa aerea ammessi...` (`:640`) resta
**una sola riga vuota** (precedente BI, `Proposta_BI_Pulizia_Interruttore.md` §4.4). Nessun commento-tomba:
la storia resta nel docstring del modulo (A1) e nei documenti.

**A3. Docstring di `ShotSpec` (`:728-732`).** Sostituire le 5 righe con 4 righe:

```
        min_altitude/max_altitude: fascia di quota del bersaglio RELATIVA al tiratore [m]
            (armi di superficie: registro 'm AGL' = sopra il sito, senza terreno); max_target_z:
            quota ASSOLUTA massima del bersaglio [m] (armi d'aereo: `max_height` del registro).
            Usati dal controllo di portata (v. "Quota nel volume d'ingaggio"); None = nessun limite.
```

**A4. `_EngagementRun.__init__` (`:2091-2099`).** Sostituire il blocco con:

```
        # Geometria "bersaglio entro la portata" (sostituibile, v. engagement_intervals) e
        # intervalli gia' calcolati per (tiratore, bersaglio, max_range): v. _range_entry. Con la
        # fascia di quota (VA) la chiave si allarga con la `band` (min_altitude, max_altitude, max_target_z).
        self.engagement_intervals = engagement_intervals
        self.range_cache: Dict[tuple, List[Tuple[float, float]]] = {}
        self.fire_control_knows_altitudes: Optional[bool] = None
```

(tolti il commento VA di 2 righe `:2096-2097` e l'assegnazione `:2098`; `fire_control_knows_altitudes` resta).

**A5. Docstring di `_call_fire_control` (`:3255-3258`).** Sostituire il capoverso con:

```
        Le quote sono quelle dei tratti all'istante `time` (della decisione, VA):
        `altitudes=(z_tiratore, z_bersaglio)` se la fire control dichiara `altitudes` e i tratti
        ci sono, altrimenti la chiamata di sempre. `altitudes=(None, None)` = quote ignote: la
        fire control non filtra per quota (politica gia' dichiarata in `Fire_Control`, "Quota").
```

**A6. Docstring di `_range_entry` (`:3433-3434`).** "— con VA acceso anche per la `band` della ShotSpec" →
"— con la fascia di quota (VA) anche per la `band` della ShotSpec" (resto invariato).

**A7. `_band_of` (`:3469-3477`).** Nuovo corpo completo (firma invariata):

```
    def _band_of(self, spec: ShotSpec) -> Optional[Tuple[Optional[float], Optional[float], Optional[float]]]:
        """La fascia/tetto della ShotSpec, o None se i tre campi sono tutti None."""
        if spec.min_altitude is None and spec.max_altitude is None and spec.max_target_z is None:
            return None

        return (spec.min_altitude, spec.max_altitude, spec.max_target_z)
```

**A8. `_altitudes_at` (`:3479-3508`).** Togliere il ramo `:3487-3488` e la riga vuota che lo segue; nel
docstring togliere "a VA spento, " da `:3483`. Risultato (firma invariata):

```
    def _altitudes_at(self, shooter_id: str, target_id: str,
                      time: float) -> Optional[Tuple[float, float]]:
        """(z_tiratore, z_bersaglio) all'istante `time`, dai tratti; None se non disponibili.

        None se la fire control non dichiara `altitudes` (letto una volta,
        `accepts_altitudes`), se manca uno dei due tratti o se `position_on_legs` non da' una
        posizione; altrimenti le quote [m] interpolate sui tratti.
        """
        if self.fire_control_knows_altitudes is None:
            self.fire_control_knows_altitudes = accepts_altitudes(self.fire_control)
        ... (resto invariato da `:3493` in poi)
```

**A9. `Fire_Control.py`, docstring del modulo (`:94-98`).** Sostituire le 5 righe con:

```
Il "la quota letta e' quindi quella di partenza" vale per la fire control chiamata senza `altitudes`.
Con la regola VA (senza interruttore dalla pulizia, Proposta_VA_Pulizia.md; accesa di default dal
2026-12-03, Proposta_VA_Accensione.md) il risolutore passa le quote all'istante della decisione
(`altitudes`), e copia nella `ShotSpec` la fascia (armi di superficie) o il tetto (armi d'aereo)
che verifica poi nel tempo (`Engagement_Resolver.engagement_intervals`).
```

**A10. `Fire_Control.py`, commento di `shot_spec_for` (`:865-867`).** Prima riga →
`# VA: quota nel volume d'ingaggio, letta dal risolutore (Engagement_Resolver, "Quota nel volume d'ingaggio").`;
seconda e terza riga invariate.

**A11. `Fire_Control.py`, docstring di `make_registry_fire_control` (`:906-909`).** Sostituire con:

```
    l'estensione `altitudes` (VA, default None): quote [m] di tiratore e bersaglio all'istante
    della decisione, passate dal risolutore; None = posizione degli asset, come prima; un
    elemento None = quota ignota, nessun filtro per quel confronto.
```

**A12. `Fire_Control.py`, commento `:955`.** "Con `altitudes` (VA acceso) sono le" → "Con `altitudes` (VA) sono le".

**Verifica del blocco A:** solo `py_compile` dei due file. Il blocco A da solo **rompe**
`TestEngagementAltitude` e `TestS34AltitudeBand`: i loro `patch.object` su una costante ormai inesistente
sollevano `AttributeError`. È atteso: per questo **A e B si applicano e si committano insieme** come primo
blocco WIP, e la verifica col modulo completo (`Ran 385`) si fa solo dopo B (§4.2). Non lanciare il modulo
di test fra A e B.

### 4.2 Blocco B — test unitari: `Test/Test_Engagement_Resolver.py`

**B1. Docstring di `TestEngagementAltitude` (`:2316-2317`).** Le due righe "L'interruttore e' sostituito con
`patch.object(ER, 'VA_ENGAGEMENT_ALTITUDE_BAND', ...)` attorno alla chiamata, come S34." → una riga:
"La regola VA e' sempre attiva (interruttore eliminato: Proposta_VA_Pulizia.md)."

**B2. `_run` (`:2333-2341`).** Nuova forma completa (via il parametro `switch` e il patch; il mock del
logger resta, AGENTS.md):

```
    def _run(self, fire_control, legs=LEGS, window=None):
        blue = _Force('blue', 'Blue', [_Asset('b1')])
        red = _Force('red', 'Red', [Aircraft('r1')])
        windows = window or [ContactWindow('b1', 'r1', t_start=0.0, t_end=100.0, t_cpa=100.0,
                                           distance_cpa=0.0, range_a=20_000.0, range_b=None)]
        with patch(_ER_LOGGER):
            return ER.resolve_engagement(blue, red, windows, fire_control, _ScriptedRng([0.0] * 10),
                                         legs=legs, reaction_profile_for=_profiles({}, default=(2.0, 1.0)))
```

**B3. Tolti 2 test** (con le righe vuote che li separano):
- `test_switch_is_on_by_default` (`:2343-2345`): la costante non esiste più;
- `test_off_band_ignored_three_args_and_no_altitudes` (`:2417-2436`): prova lo stato spento, che non esiste più.

**B4. Tutte le chiamate `self._run(..., switch=True, ...)` perdono l'argomento `switch=True`** (10 punti:
`:2403`, `:2413`, `:2446`, `:2460`, `:2472`, `:2473`, `:2487`, `:2527`, `:2544`, `:2559`; il resto della
chiamata invariato).

**B5. `test_on_in_range_at_deferral_is_not_now` (`:2504-2509`).** Via il `with patch.object(ER,
'VA_ENGAGEMENT_ALTITUDE_BAND', True):`, corpo dedentato di un livello; resta `with patch(_ER_LOGGER):`:

```
        with patch(_ER_LOGGER):
            run = ER._EngagementRun((_Force('blue', 'Blue', [_Asset('b1')]),
                                     _Force('red', 'Red', [Aircraft('r1')])),
                                    [], fc, random.Random(0), legs, None, None, None, None,
                                    0.0, DM.DERIVED)
```

**B6. Docstring `:2439`** (`test_on_fire_control_without_altitudes_uses_old_call`, test che RESTA):
"Una fire control che NON dichiara `altitudes` riceve la chiamata di sempre; esito = VA spento." →
"Una fire control che NON dichiara `altitudes` riceve la chiamata di sempre (nessuna quota)."

**Verifica del blocco A+B:** `py_compile`; `python3 -m unittest
Code.Dynamic_War_Manager.Source.Test.Test_Engagement_Resolver` → **`Ran 385 tests`, `OK`** (387 − 2).
`TestEngagementAltitude` passa da 15 a **13 test**. Commit WIP (A+B).

### 4.3 Blocco C — scenari: `Test/Test_Session_Scenarios_S34.py` e `Test/Scenario_Baseline.py`

#### 4.3.1 `Test_Session_Scenarios_S34.py`

**C1. Docstring del modulo.** `:5-11` (da "Nel piano" a "quindi il default non cambia S34.") →

```
(`Analysis/Document/Proposta_Allineamento_Volumi_DES_Pianificatore.md`, blocco 2): il volume d'ingaggio
dell'arma contraerea e' la SFERA di portata 3D ∩ FASCIA di quota relativa al tiratore, valutata nel tempo,
e la fire control sceglie l'arma con le quote dell'istante della decisione (VA-2 (d)); un bersaglio fuori
fascia all'istante ma che vi entrera' piu' tardi non esaurisce il candidato: la decisione si rinvia
(VA-2.1 (i)). La regola e' sempre attiva: l'interruttore `Engagement_Resolver.VA_ENGAGEMENT_ALTITUDE_BAND`
(acceso di default dal 2026-12-03, Proposta_VA_Accensione.md) e' stato eliminato con Proposta_VA_Pulizia.md.
```

Tabella `:21-29` →

```
| Variante          | Profilo dell'A-10C                     | Atteso (Osa)                  |
|-------------------|----------------------------------------|-------------------------------|
| `level_on`        | quota costante 3000 m                  | salve in fascia               |
| `climb_on`        | 3000 -> 6000 m (prima della sfera)     | nessuna salva                 |
| `descend_on`      | 6000 -> 3000 m (prima del rilevamento) | salve in fascia               |
| `late_descend_on` | 6000 m fino a 12 km, poi 3000 m        | salve dopo il rinvio          |

4 varianti, 4 seed ciascuna (nomi stabili nella fotografia, nell'ordine; stesso `session_id` per le 4
varianti di un seed). Il suffisso `_on` e' storico: le varianti `_off` (interruttore spento) sono state
tolte con l'interruttore (Proposta_VA_Pulizia.md); i nomi rimasti sono quelli della fotografia.
```

Capoverso copertura `:33-38`: "Tre unita' in piu', con l'interruttore al DEFAULT del codice (nessuna
variante lo fissa): ..." → "Tre unita' in piu', con la regola VA sempre attiva (nessun interruttore, nessun
patch): ..."; togliere la frase "Con la regola spenta cambierebbero `sink`, `popup`, `dive` e `descend`: le
unita' sono anche la guardia del default nella fotografia." (il contrasto spento/acceso non esiste più);
resto invariato.

**C2. Import e modulo.** Togliere `import sys` (`:60`) e il blocco `:73-75` (commento di 2 righe +
`ER_MODULE = sys.modules[ER.__name__]`): uniche occorrenze [V]. `from unittest.mock import patch` resta
(lo usa la spia).

**C3. `VARIANT_SPEC`/`VARIANTS` (`:96-103`).** Forma del precedente S35 (`Test_Session_Scenarios_S35.py:59-65`):

```
# variante -> profilo. Nomi stabili nella fotografia: il suffisso `_on` e' storico, le varianti `_off`
# sono state tolte con l'interruttore (Proposta_VA_Pulizia.md).
VARIANT_SPEC = {
    'level_on': 'level',
    'climb_on': 'climb',
    'descend_on': 'descend',
    'late_descend_on': 'late_descend',
}
VARIANTS = tuple(VARIANT_SPEC)
```

**C4. `run_variant` (`:117-145`).** Nuova forma completa (via il patch dell'interruttore; la spia che
chiama l'originale resta identica; corpo dedentato):

```
def run_variant(session_id: str, variant: str):
    """Una sessione della variante: `(outcome, [EngagementResult, ...], {asset_id: Route})`.

    I risultati d'ingaggio (salve e rilevamenti) sono catturati con una spia che chiama l'originale
    (come S32); le rotte servono a ricavare la quota del bersaglio all'istante di lancio/rilevamento."""
    profile = VARIANT_SPEC[variant]
    z0, points = PROFILES[profile]
    original = ER.resolve_engagement
    captured = []

    def spy(*args, **kwargs):
        result = original(*args, **kwargs)
        captured.append(result)
        return result

    red, cas = build(z0)
    target = Target(kind=TargetKind.GROUP, target_id='Red-Line', asset_ids=IFV_IDS,
                    provenance=TargetProvenance.OBSERVED, observed_at=0.0)
    missions = F.missions_for(cas, points, mission_type='CAS', target=target, weapons=(MAVERICK,),
                              rules=MissionRules(roe='only_designated'))
    routes = F.mission_routes(missions)

    with patch.object(ER, 'resolve_engagement', side_effect=spy):
        outcome = F.run(session_id, [cas], [red], make_registry_fire_control(), duration=DURATION,
                        missions=missions, thresholds=BOTH_HOLD)

    return outcome, [result for result in captured if result is not None], routes
```

**C5. `TestS34AltitudeBand`.** Docstring `:191` → "S34-BAND: l'Osa ingaggia solo dentro la fascia di quota
(25-5000 m), regola VA sempre attiva." Commento `setUpClass` `:201-202`: "per le 8 varianti" → "per le 4
varianti". **Tolti 5 test** (con le righe vuote che li separano):
- `test_climb_off_osa_fires_above_the_band` (`:207-221`);
- `test_level_switch_does_not_change_the_events` (`:229-234`);
- `test_descend_off_osa_never_fires` (`:236-240`);
- `test_late_descend_off_osa_never_fires` (`:261-265`);
- `test_level_engagement_stream_is_unchanged_by_the_switch` (`:291-299`).

**C6. Test nuovo (Q-VP-3 (a))**, subito dopo `test_climb_on_osa_never_fires`:

```
    def test_level_on_osa_fires_in_band(self):
        """Sempre in fascia (3000 m costanti): l'Osa ingaggia; ogni salva ha il bersaglio in fascia ed
        entro la portata. Sostituisce i confronti level_off/level_on, tolti con l'interruttore."""
        for seed, (outcome, results, routes) in zip(self.SEEDS, self.runs['level_on']):
            with self.subTest(session=seed):
                osa_salvos = _salvos(results, OSA)
                self.assertTrue(osa_salvos)

                for salvo in osa_salvos:
                    altitude = _relative_altitude(routes, salvo.target_id, salvo.t_launch)
                    distance = _distance_3d(routes, salvo.target_id, salvo.t_launch)
                    self.assertGreaterEqual(altitude, BAND_MIN_M)
                    self.assertLessEqual(altitude, BAND_MAX_M)
                    self.assertLessEqual(distance, RANGE_3D_M + 1e-6)
```

Asserzioni attese: per **tutti e 4 i semi** `osa_salvos` non vuoto (fotografia installata: 6 colpi di
9M33-SAM consumati dall'Osa in ciascuna delle 4 esecuzioni `level_on` [V, §1.5]); ogni salva con quota
relativa in [25, 5000] m e distanza 3D ≤ 10000 m + 1e-6 (le stesse tolleranze dei test superstiti).
Geometria di test già dichiarata [S], nessuna costante nuova.

**C7. Docstring dei test superstiti:** togliere l'attacco "Acceso: " (non c'è più uno stato alternativo):
`:224` "Acceso: all'istante della decisione..." → "All'istante della decisione..."; `:243` "Acceso: alla
decisione..." → "Alla decisione..."; `:268` "Acceso: alla decisione..." → "Alla decisione...". Resto invariato.

**C8. Sezione copertura.** Commento `:304` "Interruttore al DEFAULT del codice (nessun patch)." → "Regola
VA sempre attiva (nessun interruttore, nessun patch)." Docstring di `run_built` `:313-315` →

```
    """Una sessione con la regola VA al default del codice: `(outcome, [EngagementResult, ...], {asset_id: Route})`.

    Come `run_variant` (spia che chiama l'originale)."""
```

Le tre classi di copertura e i loro 11 test non cambiano [V: non leggono l'interruttore].

#### 4.3.2 `Test/Scenario_Baseline.py`

**C9. Docstring, sezione VA (`:197-208`).** Sostituire con (forma del precedente BI, `:186-195`):

```
## Quota nel volume d'ingaggio (VA)

La quota nel volume d'ingaggio (`Proposta_Allineamento_Volumi_DES_Pianificatore.md`) aggiunge in coda l'unita'
S34-BAND (allora 8 varianti, 4 seed; ogni variante fissava da se' l'interruttore `VA_ENGAGEMENT_ALTITUDE_BAND`):
32 esecuzioni nuove; nessuna voce nuova nel riassunto. A interruttore spento non cambiava le esecuzioni
esistenti; l'accensione del 2026-12-03 (`Proposta_VA_Accensione.md`, sonda in `Rapporti/VA_Esecuzioni_Cambiate.md`)
non ne cambia nessuna: nelle altre unita' con la fire control dei registri gli aerei restano alla quota di
partenza, e nessuna scelta d'arma, nessun istante di tiro e nessun rinvio cambia. L'eliminazione
dell'interruttore (`Proposta_VA_Pulizia.md`) toglie le 4 varianti `_off` di S34-BAND (16 esecuzioni mancanti
rispetto alla fotografia di 1239); le altre restano identiche.
La copertura della quota (`Proposta_Scenari_S34_Copertura_Quota.md`) non cambia le esecuzioni esistenti; aggiunge le
unita' S34-FLOOR (limite inferiore del 9M33), S34-NAVAL (fasce di RIM-7M e Mk-15 della CV-59) e S34-CEIL (tetto
`max_target_z` degli AAM), 3 varianti e 4 seed ciascuna, con la regola sempre attiva: 36 esecuzioni nuove; nessuna
voce nuova nel riassunto. Stanno prima del blocco S36, che resta in coda.
```

**C10. `UNITS` (`:446-449`).** Sostituire commento e voce con:

```
    # ── S34 (VA: quota nel volume d'ingaggio; dalla pulizia dell'interruttore solo le varianti `_on`) — in coda,
    # nomi stabili ──
    ('S34-BAND', 'Test_Session_Scenarios_S34', 'TestS34AltitudeBand', None,
     _by_occurrence('level_on', 'climb_on', 'descend_on', 'late_descend_on')),
```

**Ordine vincolante**: `level_on, climb_on, descend_on, late_descend_on` è l'ordine di `VARIANTS` (C3) e
quindi delle occorrenze 0..3 per seed: le 16 chiavi `_on` della fotografia restano identiche. Commento
`:450`: "interruttore al default" → "regola sempre attiva".

**Verifica del blocco C:** `py_compile` dei due file; `python3 -m unittest
Code.Dynamic_War_Manager.Source.Test.Test_Session_Scenarios_S34` → **`Ran 16 tests`, `OK`** (20 − 5 + 1;
`TestS34AltitudeBand` 9 → 5, copertura 11 invariata). Commit WIP. Poi suite e confronto (§4.5).

### 4.4 Vincoli (verificati sul codice, da rispettare alla lettera)

- **RNG**: nessuna estrazione nuova, tolta o spostata. I rami tolti (`_band_of`, `_altitudes_at`) non
  estraggono nulla [V]; `self.altitude_band` era letto una volta per run senza effetti sull'RNG [V].
  L'ordine delle estrazioni di rilevamento, tempra, danno e passaggi è invariato.
- **Nessun interruttore nuovo**: questa è una rimozione, non una regola nuova; il vincolo "default =
  comportamento precedente" è soddisfatto perché il comportamento conservato è esattamente quello col
  default `True` di oggi (i rami tolti erano morti sotto `True`) [V per ispezione: con `altitude_band=True`
  i due `if not` non scattano mai].
- **Comportamento invariato dove la regola non agisce**: fire control che non dichiara `altitudes` →
  chiamata di sempre (`_call_fire_control`, `accepts_altitudes` invariati); senza tratti → ripiego
  invariato; `ShotSpec` con i tre campi None → `_band_of` None → chiave di cache e chiamata a
  `engagement_intervals` con 3 argomenti come oggi [V].
- **Nomi stabili**: unità `S34-BAND`, `S34-FLOOR`, `S34-NAVAL`, `S34-CEIL`; varianti superstiti `level_on`,
  `climb_on`, `descend_on`, `late_descend_on`; seed `S34-BAND-{0..3}`, `S34-FLOOR-{0..3}`, ecc.: tutti
  invariati. Nessuna unità o chiave nuova.
- **API pubbliche invariate**: firme di `engagement_intervals(..., band=None)`, `_range_entry(..., band=None)`,
  `_band_of`, `_altitudes_at`, `_altitude_deferral`, `accepts_altitudes`, `make_registry_fire_control`,
  `restrict_by_policy`: nessuna cambia. `ALTITUDES_KEYWORD`, `fire_control_knows_altitudes` restano.
- **Core indifferente al simulatore**: nessun adapter toccato; la campagna gira con sole sessioni
  sintetiche come prima.
- **Costanti**: nessuna costante nuova, nessuna stima nuova. Le tolleranze del test nuovo sono quelle già
  dichiarate dei test S34 (`1e-6` sulla distanza; geometria di test [S]).
- **Una rimozione sola**: `D5_DWELL_TIME`, `PD_EDGE_RECALIBRATION` e gli interruttori F7/F8 restano come
  sono; nessun altro file di produzione è toccato.
- **Fotografia**: l'esecutore non installa mai `Test/baseline/scenario_baseline.json` (edit negato nel suo
  profilo, AGENTS.md).

### 4.5 Verifiche complete e conteggi attesi

Dopo i blocchi A+B+C (tutti i file compilano, test mirati verdi):

1. `bash tools/ai/verifica.sh suite start`, poi **una sola** chiamata `wait 3600` con `timeout` 3900000
   (AGENTS.md; su VM osboxes `wait 540`/`timeout` 600000 ripetuto).
   **Esito atteso: `Ran 4987 tests`, `OK (skipped=7)`** [M: 4993 dichiarato (§1.5) − 2 (B3) − 5 (C5) + 1 (C6)].
   Il test di tempo S17 può fallire per rumore su macchina carica: unico fallimento noto ammesso, indipendente
   da questo lavoro (precedente FP §4.8); se fallisce, riferirlo e non ritoccarlo.
2. `bash tools/ai/verifica.sh confronto start`, poi una sola chiamata `wait 3600` con `timeout` 3900000.
   **Esito atteso: `UNCHANGED (1223)`, `compared 1223 runs: 16 difference lines`**, exit code 1 (finché
   l'utente non installa la fotografia nuova da 1223, Q-VP-5).
3. Elenco completo nel log: `grep -E '^(CHANGED|NEW|MISSING|ERROR)' .ai-run/confronto.log` → attese
   **esattamente 16 righe `MISSING`**, nessuna `CHANGED`/`NEW`/`ERROR`:

   ```
   MISSING S34-BAND/S34-BAND-0/level_off
   MISSING S34-BAND/S34-BAND-0/climb_off
   MISSING S34-BAND/S34-BAND-0/descend_off
   MISSING S34-BAND/S34-BAND-0/late_descend_off
   ... (le stesse 4 varianti per S34-BAND-1, S34-BAND-2, S34-BAND-3: 16 in tutto)
   ```

   (L'ESITO a video mostra solo il riepilogo con `--summary`: le righe `MISSING` si leggono nel log,
   AGENTS.md e precedente FP §2.)
4. Controllo di completezza: `grep -rn "VA_ENGAGEMENT_ALTITUDE_BAND" Code/` → **0 occorrenze**;
   `grep -rn "altitude_band" Code/` → **0 occorrenze** (`fire_control_knows_altitudes` non contiene la
   sottostringa `altitude_band`). `grep -rn "VA spento\|VA SPENTO" Code/` → 0 occorrenze.
5. `wc -l` dei file toccati e `git diff --stat` nel rapporto (numeri letti, non stimati).

**Regole di fermata** (l'esecutore si ferma e riferisce, senza correggere il design da solo):
- una precondizione di §4.0 non vale;
- un conteggio diverso da quelli attesi (`Ran 385`, `Ran 16`, suite `4987` con `skipped=7`, confronto
  `1223`/`16 difference lines`);
- una riga `CHANGED`, `NEW`, `ERROR` nel confronto, o una `MISSING` diversa dalle 16 di §4.5.3;
- il grep finale di §4.5.4 trova ancora occorrenze nel codice;
- un test fallisce per una ragione non spiegata dal piano (incluso il test nuovo C6: se `osa_salvos` è
  vuoto in qualche seme, fermarsi — la fotografia dice il contrario, §1.5).

### 4.6 Effetti sugli altri moduli e sui chiamanti (tutti gli usi cercati)

- `_band_of`: chiamanti `_schedule_next` (`:2962`), `_in_range_at` (`:3324`), `_altitude_deferral`
  (`:3544`) [V]. Con `True` il ramo tolto non scattava: chiamate e risultati identici.
- `_altitudes_at`: chiamanti `_call_fire_control` (`:3266`), `_altitude_deferral` (`:3517`) [V]; le spie
  delle sonde storiche (`probe_va_par.py:71,121`, `probe_variants.py:55`) la chiamano ancora: la funzione
  resta, con lo stesso comportamento a regola attiva.
- `self.altitude_band`: nessun altro lettore nel codice [V, grep]; gli unici lettori esterni sono le sonde
  storiche (§1.4), che diventano documenti storici.
- `Fire_Control`: nessuna riga eseguibile cambia (solo docstring/commenti A9-A12); `rank_weapons`,
  `in_altitude_envelope`, `shot_spec_for`, `restrict_by_policy` invariati [V].
- `Session_Simulator`, `Contact_Scheduler`, `Air_Route_Manager`, registri, adapter DCS: non nominano
  l'interruttore, nessun intervento [V, grep].
- `Test_Fire_Control.TestAltitudeBand`, `Test_Contact_Scheduler` (`altitude_intervals`,
  `intersect_intervals`): non leggono l'interruttore, nessun intervento [V].
- Fotografia: escono 16 chiavi `_off`; le altre 1223 restano identiche (§5).

### 4.7 Test: riepilogo di ciò che si scrive/aggiorna

| File | Tolti | Nuovi | Modificati | Conteggio finale |
|---|---|---|---|---|
| `Test_Engagement_Resolver.py` | `test_switch_is_on_by_default`, `test_off_band_ignored_three_args_and_no_altitudes` | — | `_run` (via `switch`), 10 chiamate, patch di `test_on_in_range_at_deferral_is_not_now`, 2 docstring | **385** (classe `TestEngagementAltitude`: 13) |
| `Test_Session_Scenarios_S34.py` | 5 test di §4.3.1 C5 | `test_level_on_osa_fires_in_band` (C6) | `run_variant`, `VARIANT_SPEC`, docstring modulo/classe/test, `run_built`, via `sys`/`ER_MODULE` | **16** (`TestS34AltitudeBand`: 5; FLOOR 3, NAVAL 4, CEIL 4 invariati) |
| `Scenario_Baseline.py` | — | — | docstring VA, `UNITS` S34-BAND (4 nomi), commento copertura | invariato (non è un file di test) |
| Suite | | | | **4987**, `OK (skipped=7)` |

### 4.8 Dimensione dell'intervento [S]

5 file di codice/test + il rapporto dell'esecutore. Diff stimato ~+130/−200 righe: `Engagement_Resolver.py`
~−22 righe (4656 → ~4634), `Fire_Control.py` ~0 (soli testi), `Test_Engagement_Resolver.py` ~−27,
`Test_Session_Scenarios_S34.py` ~−45, `Scenario_Baseline.py` ~+2. Nel motore: 1 costante tolta, 1 lettura
tolta, 2 rami morti tolti; nessun'altra riga eseguibile cambia. Tempi di verifica [S]: suite ~10 min e
confronto ~9 min sul ProArt (~21/~17 sulla VM osboxes); il confronto cattura 16 esecuzioni in meno (~8 s
in meno [S]). Lavoro dell'esecutore: 3 blocchi + verifiche, nell'ordine di grandezza del precedente BI.

### 4.9 Dopo l'esecutore (orchestratore e utente; l'esecutore NON fa questi passi)

1. **Verifica** del rapporto (diff, numeri degli ESITI, `grep '^MISSING' .ai-run/confronto.log`), merge
   nel branch di lavoro dopo conferma dell'utente.
2. **Fotografia nuova da 1223** (Q-VP-5 = (ii), scelta dell'utente): la installa solo l'utente, con una
   cattura nuova `--capture` sul branch di lavoro dopo il merge (non la copia di
   `.ai-run/confronto_capture.json`); poi confronto di conferma
   atteso `compared 1223 runs: IDENTICAL` (exit 0).
3. **Documenti di stato** (orchestratore; righe da riverificare al momento, i file possono essere cambiati):
   - `Stato_Progetto_DES.md`: §1 riga di aggiornamento (suite 4987, confronto 1223 + 16 MISSING, fotografia
     nuova se installata); tabella interruttori §2 riga `VA_ENGAGEMENT_ALTITUDE_BAND` (`:54`) → "ELIMINATO
     il <data> (`Proposta_VA_Pulizia.md`)" e capoverso come quello della BI (`:57-60`); decisione 7 (`:76`)
     aggiornata (VA chiusa; restano D-5 e PB);
   - `Istruzioni_Orchestratore_LLM.md`: elenco interruttori §11 (`:463`) e riga VA (`:596`); §14 prossime
     attività (pulizia VA fatta; restano D-5/PB e l'allineamento delle armi di test Q-VA-2);
   - `F4_Differenze_Scenari.md`: sezione VA, "Stato" (`:2944-2945`) → "VA ACCESA e SENZA INTERRUTTORE dal
     <data>"; nuovo punto "Pulizia" con commit, suite 4987, confronto 1223 + 16 MISSING, fotografia nuova;
   - `Piano_Implementazione_Missione.md`: riga VA (`:312`) → "SENZA INTERRUTTORE dal <data>", commit e numeri;
   - `Proposta_VA_Accensione.md` §7: nota "eseguito con `Proposta_VA_Pulizia.md`" (file del pianificatore:
     su richiesta dell'utente, da `oc-planner`);
   - `Rapporti/VA_Esecuzioni_Cambiate.md`: una riga di nota storica ("dal <data> l'interruttore è eliminato,
     `Proposta_VA_Pulizia.md`; la sonda è rieseguibile solo sul codice fino a `1427a60e`").
4. **Note nei LEGGIMI delle sonde** (Q-VP-4 (a); orchestratore, testi proposti):
   - `Rapporti/Sonde_VA_Accensione/LEGGIMI.md`, in coda: "Dopo l'eliminazione dell'interruttore
     (`Proposta_VA_Pulizia.md`, <data>, <commit>) `suite_va_on_par.py` gira ma l'assegnazione in memoria non
     ha effetto; `probe_va_par.py` nei modi `on`/`off` fallisce con `AttributeError` (`self.altitude_band`)
     alla prima `_call_fire_control`, `onplain` gira senza misurare. Documenti storici; per rieseguirli
     serve il codice di un commit fino a `1427a60e` nel checkout principale (mai in un git worktree)."
   - `Rapporti/Sonde_S34_Copertura/LEGGIMI.md`, in coda: "Dopo l'eliminazione dell'interruttore
     (`Proposta_VA_Pulizia.md`, <data>, <commit>) `probe_variants.py` fallisce con `AttributeError`
     (costante di modulo inesistente) in entrambi i modi; `probe_inventory.py` continua a girare.
     Documento storico; codice rieseguibile fino a `1427a60e`."
   - `Rapporti/Sonde_Allineamento_Volumi/LEGGIMI.md` (file nuovo): "Sonde storiche del piano VA
     (2026-11-07, `Proposta_Allineamento_Volumi_DES_Pianificatore.md`). `probe_altitude.py` è già rotto sul
     codice successivo al blocco 1 VA (firme pre-VA di `_range_entry`/`_call_fire_control`, senza
     `band`/`altitudes`); `probe_s34.py` dopo la pulizia dell'interruttore (`Proposta_VA_Pulizia.md`,
     <data>) fallisce con `KeyError: 'climb_off'` (variante tolta). Documenti storici; per rieseguirli
     serve il codice del commit corrispondente nel checkout principale (mai in un git worktree)."
5. **Manuale DES** (Q-VP-6, blocco separato, chi aggiorna si decide con l'utente). Punti trovati con
   `grep -n "VA_ENGAGEMENT_ALTITUDE_BAND" Analysis/Document/Manuale_Motore_DES/` a `cfb15988` [V; righe
   indicative, da riverificare dopo la pulizia]:
   - `02_Scopo_e_Motivazioni.md:5` (riquadro);
   - `05_Strato2_Risolutore_Ingaggio.md`: riquadro `:7`, tabella regole `:36`, campi `ShotSpec` `:262-263`,
     estensione `altitudes` `:280`, `:988`, `:1192`, titolo e corpo di §4.37 (`:3248` in poi);
   - `07_Orchestratore_Session_Simulator.md`: riquadro `:3`, §6.21 (`:1491-1498`: riga VA della tabella
     tolta, capoverso "non esiste più" come FP/L1/BI; gli interruttori del risolutore scendono a due: D-5, PB);
   - `08_Supporto_Trasversale.md`: riquadro `:3`, §7.7 `:462`;
   - `09_Validazione.md`: riquadro `:43`, tabella unità `:289` (S34-BAND: 4 varianti × 4 semi = 16), storia
     `:457`, `:476`, §8.14 `:1050`, conteggio suite;
   - `10_Limiti_Estensioni_Divergenze.md`: riquadro `:3`, §9.1 "Quota nel volume d'ingaggio" (`:560-564`),
     `:1100-1110`;
   - `11a_Atlante_Risolutore.md`: riquadro `:630`, costanti `:649-650`, riga R1 `:1454` (via la lettura
     della costante), `:1592`; campo `altitude_band` di D76 e messaggi "con VA acceso" di D73/D83/D132
     (capitolo 4 §4.37) da rileggere;
   - `Guida_Concettuale_DES.md`: `:23`, `:39-47`, `:2508`, `:2627`, `:3033` ("l'interruttore esiste ancora").
   Scrivere lo **stato finale**: regola VA senza interruttore; lo stato spento solo come storia.

---

## 5. Esito atteso del confronto con la fotografia (installata: 1239 esecuzioni, `1427a60e`)

| Gruppo | Esecuzioni | Esito | Perché |
|---|---|---|---|
| S34-BAND `_on` (4 varianti × 4 seed) | 16 | identiche | stessa configurazione (le varianti fissavano già `True`), stesse chiavi (`_by_occurrence` con i 4 nomi nell'ordine di `VARIANTS`, occorrenze 0..3 per seed); il patch tolto non cambiava il comportamento [V per ispezione; M: la fotografia è catturata con `True`] |
| S34-BAND `_off` | 16 | **`MISSING`** (ammesse) | varianti tolte (Q-VP-2 (a)) |
| S34-FLOOR / S34-NAVAL / S34-CEIL | 36 | identiche | non patchavano l'interruttore: giravano già col default `True` [V] |
| Tutte le altre unità | 1171 | identiche | la fotografia è catturata col default `True`; i rami tolti erano morti sotto `True`, nessuna estrazione cambia (§4.4) [V per ispezione; M] |
| Nuove | 0 | — | nessuna unità, variante o chiave nuova; il test nuovo C6 legge esecuzioni già esistenti |
| **Totale** | 1239 nella fotografia, **1223 nella cattura** | **`UNCHANGED (1223)`, 16 `MISSING`, 0 `CHANGED`, 0 `NEW`**; `compared 1223 runs: 16 difference lines`, exit 1 | finché l'utente non installa la fotografia nuova da 1223 (Q-VP-5); poi `IDENTICAL` (1223) |

Con Q-VP-2 (b): 16 `CHANGED`; con Q-VP-2 (c): 32 `MISSING` + 16 `NEW`; con Q-VP-3 (b): suite 4986 invece di
4987. In quei casi §4.3, §4.5 e questa tabella vanno riscritti prima dell'esecuzione.

---

## 6. Rischi e limiti

- **R-1 — Equivalenza dei rami tolti.** È il solo cambiamento di codice eseguito: con `altitude_band=True`
  i due `if not` non scattano mai, quindi la rimozione è un'identità [V per ispezione]. Un errore di
  riscrittura (es. togliere anche il controllo "tre campi tutti None" di `_band_of`) cambierebbe le chiavi
  di cache e le chiamate a `engagement_intervals`: i test unitari superstiti (`test_engagement_intervals_band`,
  `test_on_*`) e il confronto (0 `CHANGED` attese) lo coprono. Il rischio residuo è un refuso, non un cambio
  di modello.
- **R-2 — Stato spento non più riproducibile** se non dalla storia git (conseguenza accettata con Q-VP-1=A);
  le sonde dell'accensione e del piano VA diventano documenti storici (§4.9.4). `probe_altitude.py` era già
  rotto prima di questa pulizia (firme pre-VA): la nota lo dichiara.
- **R-3 — `_on` senza `_off`**: i nomi delle varianti S34 conservano un suffisso che non distingue più nulla
  (scelta per non cambiare 16 chiavi della fotografia, come S35/BI; dichiarato nei docstring C1/C3).
- **R-4 — Copertura della VA fuori da S34.** La regola agisce in campagna con la fire control dei registri,
  ma nella fotografia gli aerei restano alla quota di partenza (motivo delle 0 esecuzioni cambiate
  all'accensione): fuori da S34 la VA resta esercitata solo indirettamente. Limite noto e dichiarato
  (`Proposta_VA_Accensione.md` R-1/R-5, `F4_Differenze_Scenari.md` §VA "Limiti noti"), invariato da questa
  pulizia; l'allineamento delle armi di test (Q-VA-2) resta un lavoro indipendente.
- **R-5 — Limiti di modello invariati** (`Proposta_VA_Accensione.md` R-4): sfera ∩ fascia come
  approssimazione dell'inviluppo, riferimento verticale senza terreno, prima arma con scorta senza ripiego
  per la portata, rilevamento sferico nel DES e cilindrico nel pianificatore (VA-5). La pulizia non li
  tocca; i dati di fascia/tetto dei registri restano quelli dei registri (stime dove dichiarate).
- **R-6 — Memoizzazione della fire control** (R-3 dell'accensione): chiavi con le quote, costo con rotte a
  quota variabile non misurato; invariato.
- **R-7 — Test di tempo S17** su macchine cariche: può fallire per rumore, indipendente da questo lavoro
  (precedente FP §4.8).
- **R-8 — Numeri dichiarati, non rieseguiti dal pianificatore**: la suite di base 4993 è quella dichiarata
  in F4 (2026-12-06); il pianificatore ha rieseguito solo i due moduli toccati (387 e 20, OK). Se la suite
  di base fosse diversa, il conteggio atteso 4987 va ricalcolato prima dell'esecuzione (regola di fermata).
- **R-9 — `test_level_on_osa_fires_in_band`**: l'asserzione "salve in tutti e 4 i semi" è verificata sulla
  fotografia installata [V], non rieseguita come test (il test non esiste ancora). Una futura ricalibrazione
  non legata alla VA (Pd, dottrina, registri) potrebbe renderla falsa: in quel caso va riletta, non adattata
  a mano (come i test qualitativi di S34).

---

## Riepilogo per l'approvazione

- **Documento**: `Analysis/Document/Proposta_VA_Pulizia.md` ( questo file).
- **Raccomandazione in due righe**: eliminare `VA_ENGAGEMENT_ALTITUDE_BAND` con i suoi rami morti, le 4
  varianti `_off` di S34-BAND e i 7 test a regola spenta/confronto, sostituendo i confronti `level` con un
  test positivo su `level_on`; sonde storiche conservate con nota nei LEGGIMI. Attesi: suite `Ran 4987 OK
  (skipped=7)`, confronto `UNCHANGED (1223)` con 16 `MISSING`, 0 `CHANGED`, 0 `NEW`; fotografia nuova da
  1223 installata solo dall'utente.
- **Decisioni aperte**: Q-VP-1 eliminare/tenere (A raccomandata); Q-VP-2 varianti `_off` ((a) raccomandata);
  Q-VP-3 test `level` ((a) raccomandata); Q-VP-4 sonde ((a) raccomandata, note all'orchestratore); Q-VP-5
  fotografia nuova ((i) copia della cattura, solo utente); Q-VP-6 manuale (blocco separato raccomandato).
  Scelte dell'utente del 2026-12-08 in §3: A, (a), (a), (a), **(ii)**, blocco separato.
- **Dimensione [S]**: 5 file di codice/test, ~+130/−200 righe; nel motore 1 costante, 1 lettura e 2 rami
  morti; ~20 minuti di verifiche sul ProArt (~38 sulla VM) più il lavoro dell'esecutore.
- **Non ho potuto verificare**: la suite completa (4993) e il confronto non sono stati rieseguiti dal
  pianificatore (numeri dichiarati da F4/Stato, moduli toccati rieseguiti: 387 e 20 OK); il comportamento
  delle sonde storiche dopo la pulizia è dedotto dalle firme e dagli attributi letti, non eseguito;
  l'esito del test nuovo C6 è verificato sulla fotografia (6 colpi di 9M33 per seme) ma non eseguito come
  test; i conteggi di riga finali dei file sono stime. Non ho letto i file `Proposta_VA_Pulizia_*.md`
  esistenti, come richiesto.
