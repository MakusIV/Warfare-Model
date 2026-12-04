# Proposta: copertura in scenario della regola VA — limite inferiore, fasce navali, tetto delle armi d'aereo (estensione della serie S34)

**Stato: PIANO ESEGUIBILE dopo le risposte a Q-S34C-1..Q-S34C-6 (§4).** Scritta il 2026-12-04 da `des-planner` sul
checkout principale (ProArt, Python 3.12), branch `analysis/dce-dcs-persistence`, HEAD `a657e8b9` (codice del motore e
dei test identico a `6bffebb4` e al merge `08c87ff1` dell'accensione VA). Fotografia installata `402da00b` da **1203**
esecuzioni; suite di riferimento `Ran 4982`, `OK (skipped=7)`. Decisione dell'utente a monte (2026-12-03): Proposta
**separata** dall'accensione, estensione di S34 con esecuzioni **NEW** e fotografia nuova installata **solo dall'utente**.

**Nome del file.** Le Proposte di scenari seguono la forma `Proposta_Scenari_<serie>_<tema>.md`
(`Proposta_Scenari_S34_Permanenza_Breve.md`, che pero' ha generato la serie S36): questo file si chiama quindi
`Proposta_Scenari_S34_Copertura_Quota.md` invece del `Proposta_S34_Copertura_Quota.md` indicato nel compito. Il nome
compare nel diff dell'Appendice A (docstring e commento di `UNITS`).

**Convenzioni**: **[V]** = verificato leggendo il codice a `a657e8b9` (`file:riga`) o con `grep`; **[M]** = misurato
con una sonda di sola lettura (in memoria nel checkout principale, oppure su una **copia** di `Code/` estratta con
`git archive HEAD` nello scratchpad della sessione, fuori dal repo, con il diff dell'Appendice A applicato); **[I]** =
deduzione non eseguita; **[S]** = scelta o stima di chi pianifica (geometria di test, non un dato). Percorsi di codice
relativi a `Code/Dynamic_War_Manager/Source/`. **Nessuna costante del motore nuova, nessuna riga del motore toccata**:
il piano aggiunge solo test e voci della fotografia.

**Sigle**: VA = "volumi allineati": volume d'ingaggio = sfera di portata ∩ fascia di quota, nel tempo
(`Proposta_Allineamento_Volumi_DES_Pianificatore.md`, accesa con `Proposta_VA_Accensione.md`); "fascia" = quota minima e
massima del bersaglio **relative al tiratore** (armi di superficie: `min_altitude`/`max_altitude` del registro, metri);
"limite inferiore" = la quota minima della fascia; "tetto" = quota **assoluta** massima del bersaglio delle armi d'aereo
(`max_height` del registro, km -> m, campo `ShotSpec.max_target_z`); "rinvio" = VA-2.1 (i): un bersaglio aereo fuori
fascia alla decisione che vi entrera' piu' tardi non viene abbandonato, la decisione si sposta a quell'istante;
"fire control dei registri" = `Logic/Fire_Control.make_registry_fire_control`; "fire control di test" =
`Test/Scenario_Fixtures.make_fire_control` (tabella per ruolo con le `ShotSpec` `test:*`); "fotografia" =
`Test/baseline/scenario_baseline.json`; S34-BAND = unita' esistente (8 varianti x 4 semi); S34-FLOOR, S34-NAVAL,
S34-CEIL = unita' nuove proposte; SP-n = scelte di chi pianifica (§3.5); Q-S34C-n = decisioni aperte (§4).

---

## 0. Sintesi

| Cosa | Esito |
|---|---|
| Buchi | (1) limite inferiore della fascia mai provato in scenario; (2) nessuno scenario con armi navali a fascia; (3) nessuno scenario con il tetto `max_target_z` delle armi d'aereo [V] |
| Proposta raccomandata | **tre unita' nuove** nel modulo di S34 (`Test_Session_Scenarios_S34.py`), 3 varianti x 4 semi ciascuna, **interruttore al default** (nessun patch): S34-FLOOR (Osa, 9M33 25-5000 m), S34-NAVAL (CV-59 USS Forrestal: RIM-7M Sea Sparrow 15-6000 m e Mk-15 Phalanx 0-1500 m), S34-CEIL (F-15C e F-14A contro un MiG-25PD sopra e sotto i 18000 m) |
| Esecuzioni | **36 NEW**, 0 cambiate, 0 mancanti: confronto atteso `UNCHANGED (1203)` + 36 righe NEW (`compared 1239 runs: 36 difference lines`, exit code 1 finche' l'utente non installa la fotografia nuova da 1239) |
| Sonde [M] | esito di tutte le varianti misurato in memoria e sulla copia con il diff applicato (§2): S34 `Ran 20 tests OK`; cattura S34* contro la fotografia: 32 S34-BAND identiche + 36 NEW; confronto completo sequenziale sulla copia: `compared 1239 runs: 36 difference lines`, 36 NEW, 0 CHANGED, 0 MISSING (§2.4) |
| Guardia del default | con la regola spenta in memoria 4 dei test nuovi falliscono (`sink`, `popup`, `dive`, `descend`) [M]: le unita' nuove coprono anche il default acceso nella fotografia (R-1 della Proposta VA) |
| Test | +11 test (S34: 9 -> 20); suite `Ran 4982` -> **`Ran 4993`**, `OK (skipped=7)` [M sulla copia] |
| Codice del motore | nessuna riga; nessuna estrazione RNG nuova; nessun interruttore nuovo; core indifferente al simulatore invariato |
| Opzione (c) di Q-VA-2 (fire control di test) | **non qui** (§3.4): la sola keyword `altitudes` non cambia nulla [V]; fasce/portate per ruolo o migrazione degli scenari cambiano da 263 a 358 esecuzioni [M sulla fotografia]; se la si vuole, Proposta separata scenario per scenario |
| Dimensione | piccola: 2 file di test, +395/-1 righe (diff completo in Appendice A, `git apply --check` OK sul checkout) |

---

## 1. Problema e comportamento attuale

### 1.1 Dove la regola legge le quote [V]

- Interruttore `VA_ENGAGEMENT_ALTITUDE_BAND = True` (`Logic/Engagement_Resolver.py:638`), letto una volta per run in
  `_EngagementRun.__init__` (`:2098`).
- **Fire control con le quote dell'istante**: `_altitudes_at` (`:3479-3508`) da' `(z_tiratore, z_bersaglio)` dai tratti
  delle rotte se la fire control dichiara `altitudes` (`accepts_altitudes`, `:1916-1918`); `_call_fire_control`
  (`:3247-3297`) la passa. La fire control dei registri filtra le armi con `in_altitude_envelope`
  (`Logic/Fire_Control.py:650-678`): armi d'aereo con `max_height` -> `target_z <= max_height_m` (tetto **assoluto**);
  armi di superficie con fascia -> `min_alt <= target_z - shooter_z <= max_alt` (fascia **relativa**, limite
  inferiore compreso); armi senza dati di quota -> limite geometrico della portata.
- **Fascia nella ShotSpec**: `shot_spec_for` (`Logic/Fire_Control.py:865-882`) copia `min_altitude`/`max_altitude` per
  le armi `ground`/`ship` contro aerei (`:870-871`) e `max_target_z = max_height_m` per le armi `air` contro aerei
  (`:872-873`); `_Weapon` normalizza i campi (`:393-396`, km -> m per `max_height`).
- **Sfera ∩ fascia nel tempo**: `_band_of` (`Logic/Engagement_Resolver.py:3469-3477`) -> `_range_entry` (`:3425-3467`,
  cache per `band`) -> `engagement_intervals` (`:1935-1965`): fascia relativa con
  `Contact_Scheduler.altitude_intervals(..., z_min, z_max)` e tetto assoluto con `altitude_intervals(..., None,
  max_target_z, relative=False)` (`Logic/Contact_Scheduler.py:955-1010`). Chiamanti: `_schedule_next` (controllo di
  portata, `Engagement_Resolver.py:2955-2967`), `_in_range_at` (`:3303-3325`), `_altitude_deferral` (`:3510-3561`).
- **Rinvio**: `_altitude_deferral` (`:3510-3561`), chiamato quando la fire control con le quote dell'istante non ha armi
  (`_schedule_next` `:2939-2945`, `_in_range_at` `:3311-3316`): richiama la fire control con `altitudes=(None, None)`,
  cerca il primo ingresso in sfera ∩ fascia/tetto delle opzioni con scorta e rinvia la decisione li'.
- In produzione la fire control dei registri e' avvolta da `restrict_by_policy` (`Logic/Session_Simulator.py:2304`), che
  dichiara `altitudes` se la base lo fa (Proposta VA §1.1).

Le **tre letture** (limite inferiore, fascia di un'arma navale, tetto assoluto) passano per lo stesso codice di quella
gia' provata in scenario (tetto della fascia del 9M33 in S34-BAND), ma con rami diversi: limite `z_min` di
`altitude_intervals`, dominio `ship` di `shot_spec_for` (`:870`), ramo `air` di `shot_spec_for` (`:872-873`) e
`relative=False` di `altitude_intervals`.

### 1.2 Armi dei registri coinvolte (nomi dei moduli DCS) [M, sonda `probe_inventory.py`]

Uscita completa in `.ai-run/s34cov/inventory.txt`. Estratto:

**Limite inferiore positivo** (armi di superficie): 16 armi terrestri e 15 navali hanno una fascia; il minimo e' > 0 per
tutti i missili e per il cannone S-68 della ZSU-57-2 (50 m), = 0 per gli altri cannoni e i CIWS. Esempi: 9M33-SAM
(9A33-Osa) 25 m, 9M38-SAM (9K37-Buk) 15 m, 3M9-SAM (2K12-Kub) 100 m, 5V55R-SAM (S-300PS) 25 m, 9M37-SAM
(9K35-Strela-10) 10 m, FIM-92-Stinger (M6-Linebacker) 30 m, Roland-SAM 20 m; navali RIM-66-SM-1 (FFG-46) 60 m,
RIM-7M-Sea-Sparrow e RIM-162-ESSM 15 m, SA-N-4-Gecko e SA-N-9-Gauntlet 10 m, HHQ-7 8 m.

**Fasce navali** (`Asset/Ship_Weapon_Data.py`): 12 missili SAM e 3 CIWS (Mk-15-Phalanx 0-1500 m, AK-630 0-3000 m,
Type-730 0-3000 m). Le navi dei registri hanno quasi tutte **anche un cannone senza fascia** contro aerei (OTO-Melara
76 mm, AK-100, AK-176, AK-130, Mk-45): sono le armi che la fire control sceglie quando il SAM e' fuori fascia. **Unica
eccezione: la CV-59 USS Forrestal**, che contro aerei ha solo RIM-7M-Sea-Sparrow (15-6000 m, 19 km;
`Asset/Ship_Weapon_Data.py:1059-1075`) e Mk-15-Phalanx (0-1500 m, 1,5 km; `:1555`): ogni salva della nave e' quindi
determinata dalle due fasce. Ordine della fire control contro un A-10C [M]: RIM-7M (Pk 0,347) prima del Mk-15 (0,065).

**Tetto assoluto** (`Asset/Aircraft_Weapon_Data.py`, `max_height`): 43 armi d'aereo, quasi tutte AAM (piu' l'RB-05A).
AIM-7M, AIM-9M, AIM-9L, AIM-9P e simili 18000 m; R-60M, R-73 20000 m; R-27*, R-40*, R-33, AIM-9X 25000 m; AIM-54A/C
24800 m; R-37 30000 m. I cannoni di bordo (M61A1, GAU-8/A) non hanno `max_height`: per loro vale il limite geometrico
`|dz| <= portata` (nessun `max_target_z` nella ShotSpec). Ordine della fire control contro un MiG-25PD a 17000 m [M]:
F-15C 'Eagle Sweep' AIM-9M poi AIM-7M (punteggio Pk/costo); F-14A 'Phoenix Fleet Defense' AIM-9L, AIM-7M, AIM-54A; a
19000 m l'F-15C non ha armi, l'F-14A solo l'AIM-54A.

### 1.3 Come e' costruita oggi S34-BAND [V]

`Test/Test_Session_Scenarios_S34.py`: geometria di S19/S32 (`build`, `:78-86`: 3 BMP-2 e un 9A33-Osa in (1000, -300),
4 A-10C `Maverick/Gun CAS` da (-40 km, 0, z0) con passo (0, 500)); profili di quota `PROFILES` (`:62-67`: `level`
3000 m, `climb` 3000 -> 6000, `descend` 6000 -> 3000, `late_descend`); `VARIANT_SPEC` (`:69-74`) associa a ogni
variante profilo e stato dell'interruttore; `run_variant` (`:89-117`) **fissa l'interruttore** con
`patch.object(ER_MODULE, 'VA_ENGAGEMENT_ALTITUDE_BAND', switch)` e cattura gli `EngagementResult` con una spia;
`TestS34AltitudeBand` (`:162-271`, 9 test) gira 4 semi x 8 varianti in `setUpClass`. Nella fotografia
(`Test/Scenario_Baseline.py:443-445`) l'unita' ha i nomi `level_off ... late_descend_on` per occorrenza del
`session_id` `S34-BAND-k`.

Tutte le quote di S34-BAND sono fra 3000 e 6000 m: il limite inferiore (25 m) non e' mai raggiunto; l'unica arma e' il
9M33 (terrestre); nessun tiratore aereo. Da qui i tre buchi.

### 1.4 Copertura unitaria esistente [V]

Ogni meccanismo ha test unitari con `ShotSpec` sintetiche: `Test_Engagement_Resolver.TestEngagementAltitude`
(`:2309-2556`, 15 test, fra cui `test_on_absolute_ceiling` `:2465`, `test_on_deferral` `:2531`,
`test_on_preferred_out_of_band_uses_second` `:2516`), `Test_Fire_Control` (`test_envelope_limits` `:261`,
`test_shotspec_altitude_fields` `:1040`, `test_registry_fire_control_altitudes` `:1065`), `Test_Contact_Scheduler`
(`altitude_intervals`, `:512-560`). Manca la prova **in sessione con i dati veri dei registri**: fascia navale e tetto
d'aereo che arrivano davvero nella ShotSpec, limite inferiore nel controllo nel tempo e nel rinvio, scelta fra due armi
a fascia della stessa nave, scelta fra AAM con tetti diversi.

### 1.5 La fire control di test e l'opzione (c) di Q-VA-2 [V, M]

`Test/Scenario_Fixtures.py`: `SHOTS` (`:804-829`, `test:sam`, `test:aaa`, `test:aam`, ...) senza `max_range` ne' fascia;
tabella per ruolo `REFERENCE_FIRE_TABLE` (`:834-852`: un solo `('sam', 'air')` per S-300PS, Buk, Strela, Tor...);
`make_fire_control` (`:905-938`) con la funzione interna `fire_control(shooter, target, target_grounded=False)`
(`:924`) **senza** la keyword `altitudes`. Con la regola accesa: `_altitudes_at` -> None, `_band_of` -> None, nessun
rinvio (Proposta VA §1.5): ogni esecuzione con la fire control di test e' indifferente alla regola.

Misura sulla fotografia installata (lettura del JSON, `ammunition_events` e `damage_events`) [M]:

| Grandezza | Valore |
|---|---|
| Esecuzioni con almeno un colpo di un'arma di test (`test:*`) | 737 su 1203 |
| Esecuzioni con almeno un colpo antiaereo di test (`test:sam`, `test:aaa`, `test:aam`) | **263**, in 18 unita' (S2, S3, S4, S5, S6, S7, S9, S9R, S11, S12, S13, S14, S16, S18, S21, S23-CAP, S24-ORBIT, S25-POST) |
| Esecuzioni totali di quelle 18 unita' | **358** |
| Eventi di danno antiaerei di test in quelle esecuzioni | 1735 |
| Esecuzioni con armi dei registri | 208 (S19, S19AD, S21R, S25-WIN, S28-*, S29-AREA, S31-S35) |

Riferimenti nel codice di test alla fire control di test o alle `SHOTS`: 40 chiamate di `make_fire_control(` in 13 file
[M grep]; i moduli piu' coinvolti sono `Test_Session_Scenarios.py` (S1-S9) e `Test_Session_Scenarios_S10_S18.py`.

---

## 2. Sonde (2026-12-04, ProArt, Python 3.12, `.direnv`) [M]

Script in `Analysis/Document/Rapporti/Sonde_S34_Copertura/` (LEGGIMI nello stesso posto); uscite in `.ai-run/s34cov/`
(fuori da git). Nessun file del repository modificato dalle sonde.

### 2.1 Inventario dei registri (`probe_inventory.py`)

Elenca le armi con fascia o tetto e i tiratori che le portano (veicoli, navi, loadout d'aereo): §1.2.

### 2.2 Varianti candidate in memoria (`probe_variants.py default|off`)

Esegue in memoria (sul checkout principale, regola al default `True` o spenta in memoria) le varianti candidate, 4 semi
ciascuna, con spie che chiamano sempre l'originale (nessuna estrazione) e contano tentativi di rinvio (`defer_try`),
rinvii (`defer_later`), ingressi in sfera ∩ fascia (`entry_band`), di cui nulli (`entry_none`, candidato esaurito) o
diversi dalla sola sfera (`entry_diff`). Uscite `.ai-run/s34cov/variants_default.txt` e `variants_off.txt`.

| Variante (sonda) | Semi con salve del tiratore, regola accesa | ... regola spenta | Che cosa si e' misurato (accesa) |
|---|---|---|---|
| floor/low (A-10C 15 m) | 0/4 | 0/4 | rinvio tentato, sfera ∩ fascia mai: `entry_none` 4 per seme |
| floor/sink (3000 -> 15 m prima della sfera) | 0/4 | **4/4** (9M33 contro un bersaglio a 15 m) | `entry_none` 4 per seme |
| floor/popup (15 m, cabrata a 1500 m dentro la sfera) | 4/4 | **0/4** | rinvii 4-7 per seme; prima salva a 25,0 m relativi, 6,8-7,2 km dall'Osa (ingresso legato al limite inferiore) |
| naval/ffg46_low (FFG-46, 40 m) | 4/4 | 4/4 | solo OTO-Melara 76 mm (senza fascia): il Phalanx non spara mai |
| naval/ffg46_high (FFG-46, 3000 m) | 4/4 | 4/4 | solo RIM-66-SM-1 |
| naval/skim (CV-59, 10 m) | 4/4 | 4/4 | solo Mk-15-Phalanx, 10 m relativi, distanza <= 1500 m |
| naval/high (CV-59, 7000 m) | 0/4 | 0/4 | rinvio tentato, `entry_none` 8 per seme |
| naval/dive (CV-59, 7000 -> 3000 m dentro la sfera del RIM-7M) | 4/4 | **0/4** | solo RIM-7M; prima salva a 6000,0 m, 13,9 km (ingresso legato al tetto della fascia) |
| naval/mid (CV-59, 3000 m) | 4/4 | 4/4 | solo RIM-7M, a 19 km (ingresso legato alla sfera) |
| ceil/above (F-15C, MiG-25PD a 19000 m) | 0/4 | 0/4 | rinvio tentato, `entry_none` 2 per seme |
| ceil/descend (19000 -> 17000 m prima della sfera AIM-9M) | 4/4 | **0/4** | AIM-9M a 18,5 km (ingresso legato alla sfera) |
| ceil/descend_late (19000 -> 17000 m dentro la sfera AIM-9M) | 4/4 | **0/4** | AIM-9M a 11,1 km con il MiG a 18000 m (ingresso legato al tetto) |
| ceil/below (F-15C, MiG a 17000 m) | 4/4 | 4/4 | AIM-9M a 18,5 km |
| ceil/phoenix (F-14A, MiG a 19000 m) | 4/4 | 4/4 | solo AIM-54A-MK47, 86-120 km |
| ceil/phoenix_below (F-14A, MiG a 17000 m) | 4/4 | 4/4 | solo AIM-9L (prima nell'ordine) |

Conseguenze per la scelta (§3.5): la FFG-46 **non** prova la fascia del CIWS (il cannone senza fascia la maschera); la
CV-59 si'. `descend_late` lega l'ingresso al tetto, `descend` alla sfera: si propone la prima (col nome `descend`).
`mid`, `below`, `phoenix_below` sono premesse gia' coperte dalle altre varianti (salve quando il bersaglio e' dentro).

### 2.3 Diff dell'Appendice A sulla copia (`git archive HEAD Code` nello scratchpad)

Verificato che il codice eseguito e' quello della copia (`ER.__file__` nella copia; `VA_ENGAGEMENT_ALTITUDE_BAND` =
`True`). `git apply --check -v` del diff sul checkout principale: **applicabile** ai 2 file, senza conflitti;
`git apply --numstat`: `Scenario_Baseline.py` +12/-0, `Test_Session_Scenarios_S34.py` +383/-1.

| Prova sulla copia | Esito |
|---|---|
| `python -m unittest ...Test_Session_Scenarios_S34` | **`Ran 20 tests`** (9 + 11), **`OK`** (23 s) |
| I tre `TestCase` nuovi con la regola **spenta in memoria** (controllo di non vacuita') | 11 test, **4 falliti**: `test_low_and_sink_osa_sees_but_never_fires` (solo i 4 semi di `sink`), `test_popup_osa_fires_only_above_the_floor`, `test_dive_sea_sparrow_fires_inside_its_band`, `test_descend_f15_fires_below_its_ceiling`; gli altri 7 passano anche spenti (filtro statico sulla quota di partenza) |
| `Scenario_Baseline --capture --only '^S34'` e confronto con la fotografia | 68 esecuzioni (S34-BAND 32 in 16 s, S34-FLOOR 12 in 4,5 s, S34-NAVAL 12 in 4,0 s, S34-CEIL 12 in 0,8 s); **`compared 68 runs: 36 difference lines`**, tutte `NEW`; nessuna `CHANGED` (le 32 S34-BAND identiche) |

Contenuto delle 36 esecuzioni NEW [M, cattura `.ai-run/s34cov/copy_s34.json`]:

| Unita'/variante | Salve del tiratore per seme (0..3) | Colpi consumati dal tiratore | Note |
|---|---|---|---|
| S34-FLOOR `low` | Osa 0, 0, 0, 0 | — | gli A-10C distruggono i BMP-2 con gli AGM-65D (3-4 salve) |
| S34-FLOOR `sink` | Osa 0, 0, 0, 0 | — | come `low` |
| S34-FLOOR `popup` | Osa 3, 3, 3, 3 (6 colpi 9M33) | 9M33-SAM 6 | 2-3 A-10C abbattuti per seme |
| S34-NAVAL `skim` | CV-59 27, 15, 19, 9 | Mk-15-Phalanx 450-1350 | solo Phalanx |
| S34-NAVAL `high` | CV-59 0, 0, 0, 0 | — | nessun evento |
| S34-NAVAL `dive` | CV-59 4, 4, 4, 4 | RIM-7M-Sea-Sparrow 8 | 1-4 A-10C abbattuti per seme |
| S34-CEIL `above` | F-15C 0, 0, 0, 0 | — | nessun evento |
| S34-CEIL `descend` | F-15C 1, 1, 1, 1 | AIM-9M 2 | MiG abbattuto |
| S34-CEIL `phoenix` | F-14A 1, 1, 1, 1 | AIM-54A-MK47 2 | MiG abbattuto |

### 2.4 Confronto completo sulla copia

Cattura **sequenziale** completa sulla copia con il diff applicato (`Scenario_Baseline --compare <fotografia>`, dalla
cartella della copia; `engine:` = `Session_Simulator.py` della copia), log in `.ai-run/s34cov/copy_full_compare.log`:

| Grandezza | Misurato |
|---|---|
| Unita' eseguite | 67 (64 + 3), nessun errore, nessun "test failed" |
| Esito | **`compared 1239 runs: 36 difference lines`** (513,5 s), exit code 1 |
| Righe `NEW` | **36**, tutte `S34-FLOOR/...`, `S34-NAVAL/...`, `S34-CEIL/...` |
| Righe `CHANGED` / `MISSING` | **0 / 0**: le 1203 esecuzioni esistenti identiche, comprese S33-PASSES e S36-* eseguite dopo le unita' nuove |

Suite completa sulla copia con il diff applicato, un modulo di test per processo (8 processi,
`Rapporti/Sonde_VA_Accensione/suite_va_on_par.py 8 off`, cioe' la costante del codice): **`Ran 4993 tests`,
skipped=7, 0 falliti** (224 s); uscita in `.ai-run/s34cov/copy_suite.txt`.

### 2.5 Che cosa NON e' misurato

- La suite e il confronto **con `tools/ai/verifica.sh`** sul codice modificato nel repo (li esegue l'esecutore,
  §5.6): sulla copia la suite e' stata eseguita in parallelo per modulo e il confronto in sequenza dallo script della
  fotografia, non dal wrapper.
- Le esecuzioni sulla VM osboxes (Python 3.10): le asserzioni ai bordi della fascia hanno una tolleranza di 1 mm (R-2);
  i numeri della fotografia sono arrotondati a 6 cifre come sempre.
- Il costo di tempo in suite in sequenza: stimato [I] dai tempi di cattura (~10 s in piu' per `setUpClass` e premesse;
  il modulo S34 con le classi nuove gira in 23 s [M], la cattura di S34-BAND da sola in 16 s [M]).

---

## 3. Alternative e raccomandazione

### 3.1 Dove mettere le varianti (Q-S34C-1)

| Opzione | Cosa si fa | Pro | Contro |
|---|---|---|---|
| **A** (raccomandata) | tre **unita' nuove** S34-FLOOR, S34-NAVAL, S34-CEIL, con tre `TestCase` nuovi nello stesso modulo `Test_Session_Scenarios_S34.py`; S34-BAND non si tocca | le 32 esecuzioni di S34-BAND restano identiche **per costruzione** (codice, semi e ordine invariati); ogni unita' ha la sua geometria (Osa, nave, caccia) senza appesantire `TestS34AltitudeBand`; la futura pulizia dell'interruttore VA (togliere le `_off` di S34-BAND) non tocca le unita' nuove | tre nomi di unita' in piu' nella fotografia |
| B | **accodare** le 9 varianti a S34-BAND (`VARIANT_SPEC` e `_by_occurrence`), stessi semi `S34-BAND-k` | una sola unita' "VA" | geometrie eterogenee in una classe nata per l'Osa; l'ordine di esecuzione dentro l'unita' cambia (seme 0: 8 vecchie + 9 nuove, poi seme 1...): le 32 vecchie dovrebbero restare identiche [I], ma va misurato; la pulizia VA riscrivera' comunque la lista dei nomi |
| C | serie nuova (S37) in un modulo nuovo | separazione netta | contro la decisione dell'utente ("estensione di S34"); la serie S34 e' quella della VA |

**Raccomandazione: A.** Le unita' nuove vanno in `UNITS` **subito dopo S34-BAND** e prima di S33-PASSES/S36: il test
`TestS36BaselineDetections.test_detection_units_are_the_s36_tail` (`Test/Test_Session_Scenarios_S36.py:853-857`)
richiede che le cinque unita' S36 siano le ultime di `UNITS` [V]; accodarle in fondo lo farebbe fallire. L'ordine delle
unita' cambia solo l'ordine di esecuzione (le chiavi non dipendono da esso): §2.4 lo misura sull'intera fotografia.

### 3.2 Quali varianti (Q-S34C-2)

| Opzione | Varianti | NEW | Pro | Contro |
|---|---|---|---|---|
| **Completa** (raccomandata) | FLOOR `low`, `sink`, `popup`; NAVAL `skim`, `high`, `dive`; CEIL `above`, `descend`, `phoenix` | **36** | per ogni buco: un caso statico (sempre fuori), un caso nel tempo o nel rinvio, un caso positivo; `phoenix` prova la scelta dell'arma per tetto (unica arma d'aereo con tetto sopra il bersaglio); `skim` la scelta fra due armi navali a fascia | 12 esecuzioni in piu' della ridotta |
| Ridotta | FLOOR `sink`, `popup`; NAVAL `skim`, `dive`; CEIL `above`, `descend` | 24 | meno esecuzioni | perde il caso "sempre sotto il minimo" chiesto esplicitamente (`low`), il caso "sopra le due fasce" (`high`) e la scelta per tetto (`phoenix`) |

**Raccomandazione: completa.** Il costo di tempo e' trascurabile (cattura delle 36 in ~9 s [M]).

### 3.3 Stato dell'interruttore nelle varianti nuove (Q-S34C-3)

| Opzione | Cosa si fa | Pro | Contro |
|---|---|---|---|
| **Default** (raccomandata) | nessun patch: le sessioni girano con la costante del codice (oggi `True`); nomi senza suffisso (`low`, `skim`, ...) | la fotografia **guarda il default** (4 varianti cambiano se la regola torna spenta: §2.3): mitiga R-1 della Proposta VA senza la variante "a default" ridondante di Q-VA-3 (c); alla pulizia dell'interruttore non cambia nulla (ne' codice ne' nomi) | se un giorno la regola venisse spenta di proposito, le 4 varianti cambierebbero (e' lo scopo) |
| Forzato `True` | patch come `run_variant`, nomi `*_on` | uniforme con S34-BAND | la pulizia dovra' togliere i patch; il default non e' guardato dalla fotografia (solo dal test della costante) |

**Raccomandazione: default.**

### 3.4 L'opzione (c) di Q-VA-2: allineare la fire control di test ai registri (Q-S34C-4)

Il compito chiede di valutarla come alternativa. Tre modi di "allineare", con costo ed effetto sul confronto:

| Modo | Cosa si fa | Effetto sulla fotografia | Costo | Valutazione |
|---|---|---|---|---|
| (c1) solo la keyword | `fire_control(shooter, target, target_grounded=False, altitudes=None)` in `make_fire_control`, ignorata | **nessuna** esecuzione cambia [V]: con le quote la tabella da' la stessa `ShotSpec`; il rinvio richiama la fire control con `(None, None)` (stesso risultato) e salta le opzioni senza `max_range` (`Engagement_Resolver.py:3540-3541`); `_band_of` resta None | 1 riga | inutile: nessuna esecuzione vede la regola |
| (c2) fasce e portate "per ruolo" | `max_range` e fascia nelle `SHOTS` `test:sam`/`test:aaa`/`test:aam` | cambia anche a regola spenta (il controllo di portata della sfera esiste dal 2026-09-24): **fino a 263 esecuzioni** con colpi antiaerei di test (§1.5) [M sulla fotografia], probabilmente meno [I]; la sonda V-0 del piano VA (2026-11-07, 1029 esecuzioni, non rimisurata) contava 162 esecuzioni con almeno una salva fuori dal cilindro del pianificatore | piccolo nel codice, **grande nelle decisioni**: valori inventati [S] (un solo `test:sam` per S-300PS e Strela-10) e revisione di decine di asserzioni | sconsigliata: costanti senza fonte, contro la regola "mai spacciare valori inventati per dati" |
| (c3) migrare scenari antiaerei scelti alla fire control dei registri (come S19AD nella F7a) | scenario per scenario, `make_registry_fire_control()` al posto della tabella | ogni esecuzione dell'unita' migrata cambia (armi, Pk, colpi): **almeno le 263** con colpi antiaerei di test, fino alle **358** delle 18 unita' [M sulla fotografia + I] | grande: le asserzioni di quei moduli (S1-S9, S10-S18, S21, S23-S25) sono scritte sulle `ShotSpec` di test; geometrie da riverificare con le portate vere (S3, S5 da sole fanno 136 esecuzioni) | e' la strada giusta se serve, ma e' un lavoro di scenari, non di copertura VA |

**Raccomandazione: non farla qui.** Questa Proposta gia' esercita la regola con la fire control dei registri nei tre
casi mancanti; (c1) non serve, (c2) introdurrebbe dati inventati, (c3) e' una revisione di scenari grande e
indipendente. Se l'utente la vuole, **Proposta separata (c3)**, un gruppo di unita' per volta (prima quelle con piu'
salve antiaeree di test: S3, S5, S21), con la sua fotografia nuova.

### 3.5 Scelte di chi pianifica (dichiarate, confermabili) [S]

- **SP-1 Geometrie di test**, non dati: A-10C a 15 m (FLOOR, 10 m sotto il minimo del 9M33) e a 10 m (NAVAL, 5 m sotto
  il minimo del RIM-7M); 7000 m sopra la CV-59 (sopra le due fasce); MiG-25PD a 19000 m (1 km sopra il tetto degli
  AIM-7M/AIM-9M/AIM-9L, sotto quello dell'AIM-54A e nella quota operativa del MiG-25) e a 17000 m; F-15C/F-14A a
  10000 m. Dichiarate nel codice come "geometria di test" (Appendice A).
- **SP-2 Nave**: la CV-59 USS Forrestal, l'unica nave dei registri con le sole armi a fascia contro aerei (§1.2, §2.2:
  con la FFG-46 il cannone OTO-Melara senza fascia maschera il Phalanx).
- **SP-3 Bersagli in `weapon_hold`** in NAVAL e CEIL (come S36): si isola la difesa; FLOOR riusa la geometria di
  S34-BAND (gli A-10C attaccano i BMP-2).
- **SP-4 `descend` = la variante misurata come `descend_late`** (§2.2): la discesa sotto i 18000 m avviene dentro la
  sfera dell'AIM-9M, cosi' il tetto (non la portata) decide l'istante.
- **SP-5 Asserzioni** nella disciplina di S34-BAND: relazioni qualitative, "almeno 3 semi su 4" per i casi positivi
  (misurati 4/4), premesse di non vacuita' (il tiratore **rileva** il bersaglio nei casi senza salve) e **test di
  premessa sui registri** (le copie di fasce, tetti e portate valgono ancora, via la fire control dei registri pubblica).
  Tolleranze numeriche dichiarate: 1 mm sulle quote ai bordi (`ALT_TOLERANCE_M`, le prime salve di `popup`, `dive` e
  `descend` cadono esattamente sul bordo), 1e-6 m sulle distanze (come S34-BAND).
- **SP-6 Nomi stabili** delle unita' e delle varianti: `S34-FLOOR` (`low`, `sink`, `popup`), `S34-NAVAL` (`skim`,
  `high`, `dive`), `S34-CEIL` (`above`, `descend`, `phoenix`); semi `S34-FLOOR-k`, `S34-NAVAL-k`, `S34-CEIL-k`
  (k = 0..3); id `Red-Line/ad0` (Osa), `Red-Navy/cv0` (nave), `Blue-CAS/cas0..3`, `Blue-CAP/f0`, `Red-Air/m0`.
- **SP-7 Nessuna voce nuova nel riassunto** (le unita' nuove non sono in `DETECTION_UNITS`).

---

## 4. Decisioni aperte per l'utente

Da presentare una per volta, nell'ordine.

**Q-S34C-1 — Dove mettere le varianti nuove?** Oggi la regola VA e' provata in scenario solo da S34-BAND (l'Osa e il
tetto della sua fascia). Le varianti nuove possono stare in unita' proprie o in coda a S34-BAND.
- **A (raccomandata)**: tre unita' nuove nello stesso file di S34 (S34-FLOOR, S34-NAVAL, S34-CEIL). Esempio: la chiave
  `S34-NAVAL/S34-NAVAL-0/skim` e' la sessione con gli A-10C a 10 m sopra la CV-59. S34-BAND resta identica per
  costruzione.
- B: accodarle a S34-BAND (chiavi come `S34-BAND/S34-BAND-0/skim`): una sola unita', ma geometrie diverse nella stessa
  classe e un ordine di esecuzione diverso da misurare.
- C: una serie nuova (S37): sconsigliata, la serie della VA e' S34.

**Q-S34C-2 — Quante varianti?**
- **Completa (raccomandata)**: 9 varianti, 36 esecuzioni nuove. Esempio: `phoenix` mostra che contro un MiG-25 a
  19000 m l'F-14A spara solo il Phoenix, perche' Sparrow e Sidewinder hanno il tetto a 18000 m.
- Ridotta: 6 varianti, 24 esecuzioni nuove (senza `low`, `high`, `phoenix`).

**Q-S34C-3 — Le varianti nuove girano con la regola "come nel codice" o accesa a forza?**
- **Default (raccomandata)**: nessuna forzatura. Esempio: se un giorno la regola tornasse spenta per errore, `popup`
  (l'A-10C che cabra dentro la sfera dell'Osa) passerebbe da "abbattuto" a "nessuna salva" e il confronto lo
  segnalerebbe. Alla pulizia dell'interruttore non serve toccarle.
- Forzata accesa (nomi `*_on`, come S34-BAND): la pulizia dovra' riscriverle.

**Q-S34C-4 — Allineare ora la fire control di test ai registri (opzione (c) di Q-VA-2)?** La fire control di test e' una
tabella per ruolo (un solo "SAM" per S-300 e Strela) senza portate ne' fasce: la regola VA non la tocca.
- **No, non in questa Proposta (raccomandata)**; se serve, una Proposta separata che migri gli scenari antiaerei alla
  fire control dei registri un gruppo alla volta. Esempio: migrare solo S3 e S5 cambierebbe 136 esecuzioni.
- Si', aggiungendo solo la keyword `altitudes`: nessun effetto (0 esecuzioni cambiate), quindi inutile.
- Si', con fasce e portate "per ruolo": valori inventati e fino a 263 esecuzioni cambiate anche a regola spenta.

**Q-S34C-5 — Confermare le scelte di §3.5 (SP-1..SP-7)?** In particolare la nave (CV-59, perche' le altre hanno un
cannone senza fascia che nasconde il CIWS) e le quote di test (15 m, 10 m, 7000 m, 19000 m). Raccomandazione: confermare.

**Q-S34C-6 — Esecutore.** `oc-developer` (DeepSeek V4 Pro high, OpenCode) oppure `des-developer` (Claude). Il piano e'
meccanico (diff completo, verificato applicabile e provato sulla copia), con blocchi piccoli e regole di fermata.
Raccomandazione: **`oc-developer`**; `des-developer` se si preferisce non spendere crediti OpenRouter (memoria del
2026-12-03: i subagenti Sonnet possono essere bloccati, in quel caso Opus).

---

## 5. Piano di intervento (Q-S34C-1 = A, Q-S34C-2 = completa, Q-S34C-3 = default, Q-S34C-4 = no)

Con scelte diverse il piano va integrato da chi pianifica (l'esecutore non decide): con la "ridotta" si tolgono dal
diff le voci `low`, `high`, `phoenix` (profili, nomi in `UNITS`, i test che le leggono) e i numeri diventano 24 NEW e
`Ran` 4992 [I]; con "forzata accesa" si aggiunge il patch in `run_built`.

### 5.1 Precondizioni (le verifica la sessione principale; l'esecutore si ferma se mancano)

1. Branch creato dalla sessione principale: `ai/oc-s34-copertura` (se `oc-developer`) o `ai/des-s34-copertura` (se
   `des-developer`), da `a657e8b9` o da un discendente che non tocchi i 2 file dell'Appendice A. Mai un git worktree.
2. Fotografia installata = quella da 1203 esecuzioni `402da00b`; suite di partenza `Ran 4982`, `OK (skipped=7)`;
   `VA_ENGAGEMENT_ALTITUDE_BAND = True` (`Logic/Engagement_Resolver.py:638`).
3. Righe da riverificare prima di modificare (o `git apply --check` dell'Appendice A, se consentito all'agente):
   `Test/Test_Session_Scenarios_S34.py:1` (prima riga del docstring), `:28-30` (fine del docstring), `:263-275` (ultimo
   test di `TestS34AltitudeBand` e `if __name__`); `Test/Scenario_Baseline.py:202-205` (fine della sezione "Quota nel
   volume d'ingaggio (VA)"), `:443-449` (riga S34-BAND e commento S33).

### 5.2 Blocco 1 — test e scenari nuovi (`Test/Test_Session_Scenarios_S34.py`)

Applicare la parte del diff dell'Appendice A relativa a questo file **cosi' com'e'**. Contenuto:

1. Docstring del modulo: prima riga "Scenari S34: ..."; sezione nuova "Copertura della quota" con la tabella delle 9
   varianti (geometria di test dichiarata).
2. Costanti e funzioni nuove (in coda, dopo `TestS34AltitudeBand`; **nessuna riga esistente cambia** oltre alla prima
   del docstring):
   - `HOLD = MissionRules(roe='weapon_hold')`; `ALT_TOLERANCE_M = 1e-3`, `RANGE_TOLERANCE_M = 1e-6` (tolleranze
     numeriche, non dati).
   - `run_built(session_id, blue, red, missions) -> (outcome, [EngagementResult, ...], {asset_id: Route})`: come
     `run_variant` (spia su `ER.resolve_engagement` che chiama l'originale), **senza** patch dell'interruttore; fire
     control dei registri, `duration=DURATION` (1800 s), `thresholds=BOTH_HOLD`.
   - `_geometry(routes, salvo, shooter_position=None) -> (quota relativa, quota assoluta del bersaglio, distanza 3D)`
     al lancio, dai tratti (tiratore fermo: posizione data).
   - `_seen(results, observer_id)`: le `Detection` riuscite dell'osservatore.
   - `_specs(shooter, target) -> {arma: ShotSpec}`: la fire control dei registri pubblica sulla coppia (premesse).
3. S34-FLOOR: `FLOOR_SEEDS`, `FLOOR_LOW_Z = 15.0`, `FLOOR_PROFILES` (`low`, `sink`, `popup`), `run_floor(session_id,
   variant)` (riusa `build` di S34-BAND), `TestS34AltitudeFloor` (3 test).
4. S34-NAVAL: `NAVAL_SEEDS`, `CARRIER_MODEL = 'CV-59 USS Forrestal'`, `CARRIER = 'Red-Navy/cv0'`, copie del registro
   `SEA_SPARROW_*`, `PHALANX_*`, `NAVAL_PROFILES` (`skim`, `high`, `dive`), `build_naval(z0)`, `run_naval`,
   `TestS34NavalBand` (4 test).
5. S34-CEIL: `CEIL_SEEDS`, `FIGHTER = 'Blue-CAP/f0'`, `FIGHTER_Z = 10_000.0`, `MIG = 'Red-Air/m0'`, `MIG_HIGH_Z`,
   `MIG_LOW_Z`, copie `AAM_CEILING_M = 18_000.0`, `PHOENIX = 'AIM-54A-MK47'`, `PHOENIX_CEILING_M = 24_800.0`,
   `CEIL_SPEC` (`above`, `descend`, `phoenix`), `build_ceiling`, `run_ceiling`, `TestS34AircraftCeiling` (4 test).
6. Ogni `setUpClass`: ciclo esterno sui semi, interno sulle varianti (stesso `session_id` per le varianti di un seme),
   come S34-BAND; le classi ereditano `F.LoggerSilencer` e `unittest.TestCase` (classi di test, non classi base
   condivise).

**Verifica parziale del blocco 1** (dalla root): `<python> -m unittest Code.Dynamic_War_Manager.Source.Test.Test_Session_Scenarios_S34`
-> **`Ran 20 tests`**, **`OK`** [M sulla copia].

### 5.3 Blocco 2 — fotografia (`Test/Scenario_Baseline.py`)

Applicare la parte del diff relativa a questo file:
1. `UNITS`: tre righe nuove **subito dopo la riga `S34-BAND`** (prima del commento di S33-PASSES), con il commento che
   spiega perche' non stanno in coda:
   `('S34-FLOOR', 'Test_Session_Scenarios_S34', 'TestS34AltitudeFloor', None, _by_occurrence('low', 'sink', 'popup'))`,
   `('S34-NAVAL', ..., 'TestS34NavalBand', None, _by_occurrence('skim', 'high', 'dive'))`,
   `('S34-CEIL', ..., 'TestS34AircraftCeiling', None, _by_occurrence('above', 'descend', 'phoenix'))`.
   `DETECTION_UNITS` e `DETECTION_FIELDS` **invariati**.
2. Docstring, sezione "Quota nel volume d'ingaggio (VA)": un paragrafo (36 esecuzioni nuove, nessuna voce nuova,
   prima del blocco S36).

**Verifica parziale del blocco 2** (dalla root):
- `<python> -m unittest Code.Dynamic_War_Manager.Source.Test.Test_Session_Scenarios_S36.TestS36BaselineDetections`
  -> `Ran 2 tests`, `OK` (le unita' S36 restano in coda);
- `<python> -m Code.Dynamic_War_Manager.Source.Test.Scenario_Baseline --compare Code/Dynamic_War_Manager/Source/Test/baseline/scenario_baseline.json --only '^S34'`
  -> **36 righe `NEW`** (`S34-FLOOR/...`, `S34-NAVAL/...`, `S34-CEIL/...`), **nessuna `CHANGED`**,
  `compared 68 runs: 36 difference lines` (exit code 1 per le NEW: atteso) [M sulla copia].

### 5.4 Effetti sugli altri moduli e sui chiamanti [V grep]

- Motore (`Logic/*`), adapter DCS, pianificatori: **nessuna modifica**; nessun import nuovo nel core. Il modulo di test
  importa solo cio' che importava (`MissionRules`, `Target*`, `Contact_Scheduler`, `ER`, `make_registry_fire_control`,
  `F`, `BOTH_HOLD`, `DURATION`, `IFV_IDS`, `MAVERICK`).
- `Scenario_Baseline.UNITS`: l'unico vincolo sull'ordine e' `TestS36BaselineDetections` (S36 in coda): rispettato.
  Nessun altro test conta le unita' o le esecuzioni (`grep "UNITS\[" Test/`: solo `Test_Session_Scenarios_S36.py:857`).
- `TestS34AltitudeBand` e S34-BAND: codice invariato (salvo la prima riga del docstring del modulo).
- Script di sonda storici (`Rapporti/Sonde_VA_Accensione/probe_va_par.py`, `Sonde_Allineamento_Volumi/probe_s34.py`):
  `probe_va_par.py` cattura per unita' da `UNITS`, quindi vedrebbe anche le 3 unita' nuove; non si modificano.

### 5.5 Vincoli per l'esecutore

- **RNG**: nessuna estrazione nuova o spostata nel motore; le sessioni nuove usano l'RNG di sessione dei semi nuovi
  (`S34-FLOOR-k`, `S34-NAVAL-k`, `S34-CEIL-k`) e non toccano quelle esistenti.
- **Interruttore**: nessuno nuovo; le varianti nuove **non** sostituiscono `VA_ENGAGEMENT_ALTITUDE_BAND` (Q-S34C-3).
- **Nomi stabili** in `Test/Scenario_Baseline.py`: esattamente quelli di SP-6, nell'ordine; nessuna unita', variante o
  chiave esistente toccata.
- **Costanti**: nessuna costante del motore; le quote e posizioni del test sono geometria di test [S], dichiarata nel
  codice; i limiti delle armi sono copie dei registri controllate dai test di premessa; le due tolleranze sono numeriche.
- **Core indifferente al simulatore**: nessun import dall'adapter DCS.
- **Test**: import con il percorso completo; le classi nuove ereditano `F.LoggerSilencer, unittest.TestCase` come
  `TestS34AltitudeBand` (nessuna classe base condivisa nuova).
- **Fotografia**: mai installata dall'esecutore. Mai lavorare in un git worktree.

### 5.6 Verifiche finali, esito atteso e regole di fermata

Ordine (mai in parallelo; ripetere `wait` finche' compare `ESITO`):
1. `bash tools/ai/verifica.sh suite start` / `wait` -> atteso **`Ran 4993`** (4982 + 11), **`OK (skipped=7)`**.
2. `bash tools/ai/verifica.sh confronto start` / `wait` -> atteso exit code **1**, **`UNCHANGED (1203)`**, nessuna riga
   `CHANGED`, **`compared 1239 runs: 36 difference lines`**. L'elenco delle NEW non e' nel log del riepilogo: si
   ottiene senza rieseguire nulla con
   `<python> -m Code.Dynamic_War_Manager.Source.Test.Scenario_Baseline --compare Code/Dynamic_War_Manager/Source/Test/baseline/scenario_baseline.json --against .ai-run/confronto_capture.json | grep -c '^NEW S34-'`
   -> **36**, e lo stesso comando con `grep -E '^(CHANGED|MISSING|NEW)' | grep -v '^NEW S34-\(FLOOR\|NAVAL\|CEIL\)/'`
   -> nessuna riga.

**Regole di fermata** (l'esecutore si ferma e riferisce, senza correggere da solo):
- una riga di §5.1 punto 3 non corrisponde, o il diff dell'Appendice A non si applica;
- un test fallisce, prima o dopo la modifica (in particolare un test nuovo: le asserzioni sono misurate 4/4 sulla copia);
- `Ran` diverso da 20 (blocco 1) o da 4993 (suite), `skipped` diverso da 7;
- il confronto ha una riga `CHANGED` o `MISSING`, o un numero di `NEW` diverso da 36, o una `NEW` fuori dalle tre unita'.

### 5.7 Test: conteggio atteso [M sulla copia]

| Modulo / classe | Prima | Dopo | Differenza |
|---|---|---|---|
| `TestS34AltitudeBand` | 9 | 9 | nessuna |
| `TestS34AltitudeFloor` | — | 3 | `test_premise_registry_band`, `test_low_and_sink_osa_sees_but_never_fires`, `test_popup_osa_fires_only_above_the_floor` |
| `TestS34NavalBand` | — | 4 | `test_premise_registry_bands`, `test_skim_only_the_phalanx_fires_within_its_range`, `test_high_carrier_sees_but_never_fires`, `test_dive_sea_sparrow_fires_inside_its_band` |
| `TestS34AircraftCeiling` | — | 4 | `test_premise_registry_ceilings`, `test_above_f15_sees_but_never_fires`, `test_descend_f15_fires_below_its_ceiling`, `test_phoenix_f14_fires_only_the_aim54` |
| `Test_Session_Scenarios_S34` | 9 | **20** | +11 |
| suite completa | `Ran 4982` | **`Ran 4993`** | +11 |

Asserzioni principali (tutte misurate sulla copia):
- **FLOOR**: premessa 9M33 = fascia (25, 5000), tetto None, portata 10000 m; `low` e `sink`: per ogni seme l'Osa
  **rileva** almeno un A-10C e **non spara**; `popup`: almeno 3 semi su 4 con salve dell'Osa, ogni salva con il
  bersaglio a quota relativa >= 25 m - 1 mm e <= 5000 m, distanza <= 10 km.
- **NAVAL**: premessa: contro un A-10C a 1000 m la CV-59 ha **solo** RIM-7M (15-6000 m, 19 km) e Mk-15 (0-1500 m,
  1,5 km); `skim`: almeno 3 semi su 4, ogni salva della nave e' Mk-15, quota relativa < 15 m, distanza <= 1500 m;
  `high`: la nave rileva e non spara; `dive`: almeno 3 semi su 4, ogni salva e' RIM-7M, quota fra 15 m e 6000 m + 1 mm,
  distanza <= 19 km.
- **CEIL**: premessa: contro un MiG-25PD a 17000 m l'F-15C ha AIM-7M e AIM-9M con `max_target_z` 18000, l'F-14A anche
  l'AIM-54A con 24800; a 19000 m l'F-15C non ha armi; `above`: l'F-15C rileva il MiG e non spara; `descend`: almeno 3
  semi su 4, ogni salva con `spec.max_target_z == 18000`, bersaglio a quota assoluta <= 18000 m + 1 mm e distanza <=
  `spec.max_range`; `phoenix`: almeno 3 semi su 4, solo AIM-54A-MK47, bersaglio fra 18000 e 24800 m.

### 5.8 Esito atteso del confronto con la fotografia (installata: 1203 esecuzioni, `402da00b`)

| Gruppo | Esecuzioni | Esito | Perche' |
|---|---|---|---|
| Tutte le unita' esistenti, S34-BAND compresa | 1203 | **identiche** | nessuna riga del motore cambia; S34-BAND non cambia codice ne' semi; l'ordine di esecuzione delle unita' successive (S33-PASSES, S36-*) non influisce sulle chiavi ne' sul contenuto (§2.4) |
| S34-FLOOR (`low`, `sink`, `popup` x 4 semi) | 12 | **NEW** | unita' nuova |
| S34-NAVAL (`skim`, `high`, `dive` x 4 semi) | 12 | **NEW** | unita' nuova |
| S34-CEIL (`above`, `descend`, `phoenix` x 4 semi) | 12 | **NEW** | unita' nuova |
| **Totale** | 1239 | **1203 UNCHANGED, 0 CHANGED, 36 NEW, 0 MISSING** | `compared 1239 runs: 36 difference lines` |

Dopo l'installazione della fotografia nuova (solo l'utente) il confronto atteso e' `compared 1239 runs: IDENTICAL`.

### 5.9 Scelte minori lasciate all'esecutore (da elencare nel rapporto)

Nessuna sostanziale: il testo e' fissato dall'Appendice A. Se applica a mano, eventuali differenze di spaziatura o di
a-capo nei docstring (senza cambiare parole) vanno dichiarate.

### 5.10 Dopo l'esecutore (sessione principale, utente, `des-manual-writer`)

1. **Verifica** del rapporto secondo `CLAUDE.md` (diff, suite e confronto rieseguiti, confronto con §5.6-§5.8), merge.
2. **Fotografia nuova da 1239** (solo l'utente), dopo aver letto le 36 NEW (un rapporto per l'utente nella forma di
   `Rapporti/S36_Esecuzioni_Nuove.md` lo scrive la sessione principale, con la tabella di §2.3).
3. **Documenti** (sessione principale; righe da riverificare):
   - `F4_Differenze_Scenari.md`: in coda alla sezione VA (scritta il 2026-12-03), un paragrafo "Copertura della quota
     (S34-FLOOR, S34-NAVAL, S34-CEIL)": 36 NEW, nessuna cambiata, varianti e esiti (§2.3), fotografia da 1239.
   - `Piano_Implementazione_Missione.md` §5: nella riga VA aggiungere "copertura della quota: S34-FLOOR/NAVAL/CEIL, 36
     esecuzioni nuove (`Proposta_Scenari_S34_Copertura_Quota.md`)".
   - `Stato_Progetto_DES.md`: la voce dei buchi di S34 tra le attivita' aperte diventa fatta; esito di Q-S34C-4 (fire
     control di test: non ora / Proposta separata).
   - Memoria del progetto (solo la sessione principale con modello Claude).
4. **Manuale DES** (`des-manual-writer`, blocco separato; righe indicative): `09_Validazione.md` (descrizione di S34:
   tre unita' nuove, conteggi di `Test_Session_Scenarios_S34` 20 e della suite 4993, storia della fotografia 1239);
   `10_Limiti_Estensioni_Divergenze.md` §9.1 "Quota nel volume d'ingaggio" (la copertura in scenario ora include limite
   inferiore, fasce navali e tetto d'aereo; limite noto della prima arma con scorta, R-3); `05_Strato2_Risolutore_Ingaggio.md`
   nel paragrafo della regola VA, se cita S34 come unica copertura.

### 5.11 Dimensione e stima

2 file di test, +395/-1 righe (Appendice A), nessuna riga del motore. Lavoro dell'esecutore: applicare il diff in due
blocchi e le verifiche (~25 minuti di verifiche sul ProArt, ~40-55 sulla VM osboxes). Costo [S]: con `oc-developer`
dell'ordine di pochi decimi di dollaro; con `des-developer` nessun costo marginale.

---

## 6. Rischi e limiti

- **R-1 — Geometrie di test.** A-10C a 10-15 m, MiG-25PD a 19000 m, nave ferma: servono a mettere il bersaglio da una
  parte o dall'altra di un limite del registro, non a riprodurre tattiche. Il DES non ha orizzonte radar ne' terreno:
  un A-10C a 10 m e' rilevato dalla nave a centinaia di km (limite gia' dichiarato del modello, R-4 della Proposta VA).
- **R-2 — Salve sul bordo.** Le prime salve di `popup` (25,0 m), `dive` (6000,0 m) e `descend` (18000,0 m) cadono
  esattamente sul limite (istante d'ingresso nell'intervallo): le asserzioni hanno una tolleranza di 1 mm. La
  fotografia arrotonda a 6 cifre come sempre; nessuna differenza attesa fra macchine [I], non misurata su osboxes.
- **R-3 — Limite noto "prima arma con scorta, senza ripiego per la portata"** (R-4 della Proposta VA) visibile negli
  scenari: in `descend` l'F-15C sceglie l'AIM-9M (punteggio Pk/costo piu' alto) e aspetta la sua sfera di 18,5 km anche
  se l'AIM-7M (70 km) sarebbe in portata; con la FFG-46 il cannone OTO-Melara senza fascia prende il posto del Phalanx.
  Le asserzioni non dipendono da quale AAM viene scelto (`descend`) e la nave e' stata scelta per evitare la maschera
  (SP-2). Non e' una regressione: e' il comportamento documentato.
- **R-4 — Dati dei registri.** Fasce, tetti e portate sono quelli dei registri (qualita' dei `max_height` delle armi
  d'aereo non verificata su fonti esterne, Proposta VA R-4). Se un registro cambia, i test di premessa falliscono per
  primi e dicono quale copia e' diventata falsa.
- **R-5 — Ordine delle unita'.** Le unita' nuove non sono in coda a `UNITS` (vincolo di `TestS36BaselineDetections`):
  cambia l'ordine di esecuzione delle unita' successive, non le chiavi; misurato in §2.4.
- **R-6 — Guardia del default.** Con la regola spenta 4 varianti cambierebbero (scopo dichiarato, Q-S34C-3); la futura
  pulizia dell'interruttore VA (Proposta VA §7) non tocca le unita' nuove, ma dovra' ricordare che S34-FLOOR/NAVAL/CEIL
  esistono (le varianti `_off` da togliere sono solo quelle di S34-BAND).
- **R-7 — Fotografia non installata.** Finche' l'utente non installa la fotografia da 1239, ogni confronto mostra 36 NEW
  ed exit code 1: e' l'atteso, non un errore.
- **R-8 — Fire control di test.** Resta non allineata (Q-S34C-4): le salve di test fuori dal cilindro del pianificatore
  restano nella fotografia (Proposta VA R-5).

---

## Appendice A — Diff completo (verificato applicabile a `a657e8b9` con `git apply --check`; provato sulla copia, §2.3)

Salvato anche in `.ai-run/s34cov/s34cov.diff` (fuori da git, solo per comodita': il testo vincolante e' questo).

```diff
diff --git a/Code/Dynamic_War_Manager/Source/Test/Scenario_Baseline.py b/Code/Dynamic_War_Manager/Source/Test/Scenario_Baseline.py
index 08594e89..f53d7bfc 100644
--- a/Code/Dynamic_War_Manager/Source/Test/Scenario_Baseline.py
+++ b/Code/Dynamic_War_Manager/Source/Test/Scenario_Baseline.py
@@ -202,6 +202,10 @@ ogni variante fissa da se' l'interruttore): 32 esecuzioni nuove; nessuna voce nu
 non cambiava le esecuzioni esistenti; l'accensione del 2026-12-03 (`Proposta_VA_Accensione.md`, sonda in
 `Rapporti/VA_Esecuzioni_Cambiate.md`) non ne cambia nessuna: nelle altre unita' con la fire control dei registri gli
 aerei restano alla quota di partenza, e nessuna scelta d'arma, nessun istante di tiro e nessun rinvio cambia.
+La copertura della quota (`Proposta_Scenari_S34_Copertura_Quota.md`) non cambia le esecuzioni esistenti; aggiunge le
+unita' S34-FLOOR (limite inferiore del 9M33), S34-NAVAL (fasce di RIM-7M e Mk-15 della CV-59) e S34-CEIL (tetto
+`max_target_z` degli AAM), 3 varianti e 4 seed ciascuna, con l'interruttore al default: 36 esecuzioni nuove; nessuna
+voce nuova nel riassunto. Stanno prima del blocco S36, che resta in coda.
 
 ## Rilevamento per passaggio dopo la FP
 
@@ -443,6 +447,14 @@ UNITS: Sequence[Tuple[str, str, str, Optional[Tuple[str, ...]], Callable]] = (
     ('S34-BAND', 'Test_Session_Scenarios_S34', 'TestS34AltitudeBand', None,
      _by_occurrence('level_off', 'level_on', 'climb_off', 'climb_on', 'descend_off', 'descend_on',
                     'late_descend_off', 'late_descend_on')),
+    # ── S34 (VA: copertura della quota, Proposta_Scenari_S34_Copertura_Quota.md; interruttore al default) — nomi stabili.
+    # Prima del blocco S36, che deve restare in coda (TestS36BaselineDetections) ──
+    ('S34-FLOOR', 'Test_Session_Scenarios_S34', 'TestS34AltitudeFloor', None,
+     _by_occurrence('low', 'sink', 'popup')),
+    ('S34-NAVAL', 'Test_Session_Scenarios_S34', 'TestS34NavalBand', None,
+     _by_occurrence('skim', 'high', 'dive')),
+    ('S34-CEIL', 'Test_Session_Scenarios_S34', 'TestS34AircraftCeiling', None,
+     _by_occurrence('above', 'descend', 'phoenix')),
     # ── S33 (FP: un'occasione di rilevamento per passaggio nel volume proprio; dal blocco di pulizia FP solo le
     # varianti accese) — in coda, nomi stabili ──
     ('S33-PASSES', 'Test_Session_Scenarios_S33', 'TestS33DetectionPerPass', None,
diff --git a/Code/Dynamic_War_Manager/Source/Test/Test_Session_Scenarios_S34.py b/Code/Dynamic_War_Manager/Source/Test/Test_Session_Scenarios_S34.py
index ee87d736..93ab3206 100644
--- a/Code/Dynamic_War_Manager/Source/Test/Test_Session_Scenarios_S34.py
+++ b/Code/Dynamic_War_Manager/Source/Test/Test_Session_Scenarios_S34.py
@@ -1,4 +1,4 @@
-"""Scenario S34-BAND: quota nel volume d'ingaggio (VA, sfera ∩ fascia nel tempo).
+"""Scenari S34: quota nel volume d'ingaggio (VA, sfera ∩ fascia nel tempo).
 
 Prosegue S32 (`Test_Session_Scenarios_S32.py`) con la stessa disciplina: si verifica un comportamento
 QUALITATIVO o STRUTTURALE (relazioni fra varianti), mai un numero calibrato. Nel piano
@@ -27,6 +27,34 @@ dell'Osa in tempi diversi, non a riprodurre una tattica reale.
 
 8 varianti, 4 seed ciascuna (nomi stabili nella fotografia, nell'ordine; stesso `session_id` per le 8
 varianti di un seed).
+
+## Copertura della quota (`Analysis/Document/Proposta_Scenari_S34_Copertura_Quota.md`)
+
+Tre unita' in piu', con l'interruttore al DEFAULT del codice (nessuna variante lo fissa): limite inferiore della
+fascia (S34-FLOOR), fasce delle armi navali (S34-NAVAL), tetto assoluto delle armi d'aereo (S34-CEIL). Con la regola
+spenta cambierebbero `sink`, `popup`, `dive` e `descend`: le unita' sono anche la guardia del default nella
+fotografia. Fire control dei registri, `BOTH_HOLD`, 1800 s, 4 seed per variante (nomi stabili, nell'ordine; stesso
+`session_id` per le varianti di un seed). QUOTE, ROTTE E POSIZIONI SONO GEOMETRIA DI TEST [S], non dati tarati; i
+limiti delle armi sono COPIE dei registri, controllate dai test di premessa.
+
+Armi (copie dei registri): 9M33 dell'Osa (25-5000 m, 10 km); RIM-7M Sea Sparrow (15-6000 m, 19 km) e Mk-15
+Phalanx (0-1500 m, 1,5 km) della CV-59, nessun'altra sua arma contro aerei; AIM-7M e AIM-9M dell'F-15C 'Eagle
+Sweep' (tetto 18000 m), AIM-54A (24800 m), AIM-7M e AIM-9L (18000 m) dell'F-14A 'Phoenix Fleet Defense'.
+
+| Unita'/variante | Tiratore        | Profilo del bersaglio                          | Atteso                                  |
+|-----------------|-----------------|------------------------------------------------|-----------------------------------------|
+| FLOOR `low`     | Osa             | A-10C a 15 m costanti                          | nessuna salva (sotto il minimo)         |
+| FLOOR `sink`    | Osa             | 3000 -> 15 m prima della sfera                 | nessuna salva (sfera ∩ fascia vuota)    |
+| FLOOR `popup`   | Osa             | 15 m, cabrata a 1500 m dentro la sfera         | salve solo sopra i 25 m (rinvio)        |
+| NAVAL `skim`    | CV-59           | A-10C a 10 m costanti                          | solo Mk-15, entro 1,5 km                |
+| NAVAL `high`    | CV-59           | A-10C a 7000 m costanti                        | nessuna salva (sopra le due fasce)      |
+| NAVAL `dive`    | CV-59           | 7000 -> 3000 m dentro la sfera del RIM-7M      | solo RIM-7M, sotto i 6000 m (rinvio)    |
+| CEIL `above`    | F-15C           | MiG-25PD a 19000 m costanti                    | nessuna salva                           |
+| CEIL `descend`  | F-15C           | 19000 -> 17000 m dentro la sfera dell'AIM-9M   | salve sotto i 18000 m (rinvio)          |
+| CEIL `phoenix`  | F-14A           | MiG-25PD a 19000 m costanti                    | solo AIM-54A                            |
+
+Bersagli in `weapon_hold` in S34-NAVAL e S34-CEIL (si isola la difesa); in S34-FLOOR gli A-10C attaccano i BMP-2
+come in S34-BAND.
 """
 
 import sys
@@ -271,5 +299,359 @@ class TestS34AltitudeBand(F.LoggerSilencer, unittest.TestCase):
                 self.assertEqual(on, off)
 
 
+# ── Copertura della quota: S34-FLOOR, S34-NAVAL, S34-CEIL (Proposta_Scenari_S34_Copertura_Quota.md) ────────────────
+#
+# Interruttore al DEFAULT del codice (nessun patch). Geometria di test [S]; limiti delle armi copiati dai registri e
+# controllati dai test di premessa (`test_premise_*`).
+
+HOLD = MissionRules(roe='weapon_hold')     # bersagli che non sparano: si isola la difesa
+ALT_TOLERANCE_M = 1e-3                     # tolleranza numerica sulle quote al bordo della fascia [m] (non un dato)
+RANGE_TOLERANCE_M = 1e-6                   # come i controlli di distanza di S34-BAND [m]
+
+
+def run_built(session_id: str, blue, red, missions):
+    """Una sessione con l'interruttore al default: `(outcome, [EngagementResult, ...], {asset_id: Route})`.
+
+    Come `run_variant` (spia che chiama l'originale), senza sostituire l'interruttore."""
+    original = ER.resolve_engagement
+    captured = []
+
+    def spy(*args, **kwargs):
+        result = original(*args, **kwargs)
+        captured.append(result)
+        return result
+
+    routes = F.mission_routes(missions)
+
+    with patch.object(ER, 'resolve_engagement', side_effect=spy):
+        outcome = F.run(session_id, blue, red, make_registry_fire_control(), duration=DURATION,
+                        missions=missions, thresholds=BOTH_HOLD)
+
+    return outcome, [result for result in captured if result is not None], routes
+
+
+def _geometry(routes, salvo, shooter_position=None):
+    """`(quota del bersaglio relativa al tiratore, quota assoluta del bersaglio, distanza 3D)` al lancio della salva.
+
+    `shooter_position` per un tiratore fermo; None = posizione del tiratore dai tratti della sua rotta."""
+    target = _target_position(routes, salvo.target_id, salvo.t_launch)
+    shooter = shooter_position or _target_position(routes, salvo.shooter_id, salvo.t_launch)
+    distance = sum((a - b) ** 2 for a, b in zip(target, shooter)) ** 0.5
+    return target[2] - shooter[2], target[2], distance
+
+
+def _seen(results, observer_id):
+    """Le `Detection` riuscite di `observer_id` (premessa delle asserzioni negative: il tiratore vede il bersaglio)."""
+    return [d for d in _detections(results, observer_id) if d.detected]
+
+
+def _specs(shooter, target):
+    """Le ShotSpec della fire control dei registri per la coppia, alle quote di partenza degli asset (premesse)."""
+    return {spec.weapon: spec for spec in make_registry_fire_control()(shooter, target) or ()}
+
+
+# ── S34-FLOOR ──────────────────────────────────────────────────────────────────────────────────────────────────────
+
+FLOOR_SEEDS = [f'S34-FLOOR-{index}' for index in range(SEEDS_PER_SCENARIO)]
+FLOOR_LOW_Z = 15.0                         # 10 m sotto il minimo del 9M33 [m], geometria di test
+# variante -> (quota di partenza z0 [m], punti della rotta (x, y, z)). Geometria di TEST, non dati.
+FLOOR_PROFILES = {
+    'low':   (FLOOR_LOW_Z, [(20_000.0, 0.0, FLOOR_LOW_Z)]),
+    'sink':  (3_000.0, [(-20_000.0, 0.0, FLOOR_LOW_Z), (20_000.0, 0.0, FLOOR_LOW_Z)]),
+    'popup': (FLOOR_LOW_Z, [(-6_000.0, 0.0, FLOOR_LOW_Z), (-3_000.0, 0.0, 1_500.0), (20_000.0, 0.0, 1_500.0)]),
+}
+FLOOR_VARIANTS = tuple(FLOOR_PROFILES)
+
+
+def run_floor(session_id: str, variant: str):
+    """Una sessione di S34-FLOOR: la geometria di S34-BAND (`build`) con il profilo `FLOOR_PROFILES[variant]`."""
+    z0, points = FLOOR_PROFILES[variant]
+    red, cas = build(z0)
+    target = Target(kind=TargetKind.GROUP, target_id='Red-Line', asset_ids=IFV_IDS,
+                    provenance=TargetProvenance.OBSERVED, observed_at=0.0)
+    missions = F.missions_for(cas, points, mission_type='CAS', target=target, weapons=(MAVERICK,),
+                              rules=MissionRules(roe='only_designated'))
+    return run_built(session_id, [cas], [red], missions)
+
+
+class TestS34AltitudeFloor(F.LoggerSilencer, unittest.TestCase):
+    """S34-FLOOR: limite INFERIORE della fascia del 9M33 (25 m relativi): sotto, l'Osa vede l'A-10C ma non spara."""
+
+    SEEDS = FLOOR_SEEDS
+    VARIANTS = FLOOR_VARIANTS
+
+    @classmethod
+    def setUpClass(cls):
+        super().setUpClass()
+        cls.runs = {variant: [] for variant in cls.VARIANTS}
+
+        # Ciclo esterno sui seed, interno sulle varianti (stesso `session_id` per le varianti di un seed).
+        for session_id in cls.SEEDS:
+            for variant in cls.VARIANTS:
+                cls.runs[variant].append(run_floor(session_id, variant))
+
+    def test_premise_registry_band(self):
+        """La copia del registro vale ancora: il 9M33 dell'Osa ha fascia 25-5000 m relativa e portata 10 km."""
+        red, cas = build(3_000.0)
+        spec = _specs(red.assets[OSA], cas.assets['Blue-CAS/cas0'])[MISSILE]
+        self.assertEqual((spec.min_altitude, spec.max_altitude, spec.max_target_z), (BAND_MIN_M, BAND_MAX_M, None))
+        self.assertEqual(spec.max_range, RANGE_3D_M)
+
+    def test_low_and_sink_osa_sees_but_never_fires(self):
+        """`low` (15 m) e `sink` (sotto i 25 m prima della sfera): l'Osa rileva gli A-10C, nessuna salva."""
+        for variant in ('low', 'sink'):
+            for seed, (outcome, results, routes) in zip(self.SEEDS, self.runs[variant]):
+                with self.subTest(variant=variant, session=seed):
+                    self.assertTrue(_seen(results, OSA))
+                    self.assertEqual(_salvos(results, OSA), [])
+
+    def test_popup_osa_fires_only_above_the_floor(self):
+        """`popup`: la decisione presa a 15 m si rinvia all'ingresso in sfera ∩ fascia (VA-2.1 (i)): salve con il
+        bersaglio fra 25 e 5000 m ed entro la portata; almeno 3 semi su 4."""
+        seeds_with_salvos = 0
+
+        for seed, (outcome, results, routes) in zip(self.SEEDS, self.runs['popup']):
+            with self.subTest(session=seed):
+                osa_salvos = _salvos(results, OSA)
+                seeds_with_salvos += 1 if osa_salvos else 0
+
+                for salvo in osa_salvos:
+                    altitude, _, distance = _geometry(routes, salvo, OSA_POSITION)
+                    self.assertGreaterEqual(altitude, BAND_MIN_M - ALT_TOLERANCE_M)
+                    self.assertLessEqual(altitude, BAND_MAX_M)
+                    self.assertLessEqual(distance, RANGE_3D_M + RANGE_TOLERANCE_M)
+
+        self.assertGreaterEqual(seeds_with_salvos, 3)
+
+
+# ── S34-NAVAL ──────────────────────────────────────────────────────────────────────────────────────────────────────
+
+NAVAL_SEEDS = [f'S34-NAVAL-{index}' for index in range(SEEDS_PER_SCENARIO)]
+CARRIER_MODEL = 'CV-59 USS Forrestal'      # unica nave dei registri con le sole armi a fascia contro aerei
+CARRIER = 'Red-Navy/cv0'
+CARRIER_POSITION = (0.0, 0.0, 0.0)         # nave ferma, livello del mare
+# Copie del registro (Ship_Weapon_Data), controllate da `test_premise_registry_bands`.
+SEA_SPARROW = 'RIM-7M-Sea-Sparrow'
+SEA_SPARROW_BAND = (15.0, 6_000.0)
+SEA_SPARROW_RANGE_M = 19_000.0
+PHALANX = 'Mk-15-Phalanx'
+PHALANX_BAND = (0.0, 1_500.0)
+PHALANX_RANGE_M = 1_500.0
+# variante -> (quota di partenza z0 [m], punti della rotta (x, y, z)). Geometria di TEST, non dati.
+NAVAL_PROFILES = {
+    'skim': (10.0, [(20_000.0, 0.0, 10.0)]),
+    'high': (7_000.0, [(20_000.0, 0.0, 7_000.0)]),
+    'dive': (7_000.0, [(-14_000.0, 0.0, 7_000.0), (-8_000.0, 0.0, 3_000.0), (20_000.0, 0.0, 3_000.0)]),
+}
+NAVAL_VARIANTS = tuple(NAVAL_PROFILES)
+
+
+def build_naval(z0: float):
+    """La CV-59 ferma in (0, 0) e 4 A-10C `Maverick/Gun CAS` da (-40 km, 0, z0) con passo (0, 500)."""
+    navy = F.build_force('Red-Navy', 'Red', [F.Unit('ship', CARRIER_MODEL, 1, origin=(0.0, 0.0), prefix='cv')],
+                         mil_category=F.NAVAL_UNIT)
+    cas = F.build_force('Blue-CAS', 'Blue', [
+        F.Unit('aircraft', 'A-10C Thunderbolt II', 4, origin=(-40_000.0, 0.0, z0), step=(0.0, 500.0),
+               prefix='cas', loadout='Maverick/Gun CAS')], mil_category=F.AIR_UNIT)
+    return navy, cas
+
+
+def run_naval(session_id: str, variant: str):
+    """Una sessione di S34-NAVAL: gli A-10C sorvolano la nave in `weapon_hold` (missione CAS sul gruppo navale)."""
+    z0, points = NAVAL_PROFILES[variant]
+    navy, cas = build_naval(z0)
+    missions = F.missions_for(cas, points, mission_type='CAS', target=F.group_target('Red-Navy'), rules=HOLD)
+    return run_built(session_id, [cas], [navy], missions)
+
+
+class TestS34NavalBand(F.LoggerSilencer, unittest.TestCase):
+    """S34-NAVAL: fasce RELATIVE alla nave delle armi navali (RIM-7M 15-6000 m, Mk-15 0-1500 m)."""
+
+    SEEDS = NAVAL_SEEDS
+    VARIANTS = NAVAL_VARIANTS
+
+    @classmethod
+    def setUpClass(cls):
+        super().setUpClass()
+        cls.runs = {variant: [] for variant in cls.VARIANTS}
+
+        for session_id in cls.SEEDS:
+            for variant in cls.VARIANTS:
+                cls.runs[variant].append(run_naval(session_id, variant))
+
+    def test_premise_registry_bands(self):
+        """Le copie del registro valgono ancora: contro un A-10C a 1000 m la CV-59 ha solo RIM-7M e Mk-15, con le
+        fasce e le portate di `SEA_SPARROW_*` e `PHALANX_*`."""
+        navy, cas = build_naval(1_000.0)
+        specs = _specs(navy.assets[CARRIER], cas.assets['Blue-CAS/cas0'])
+        self.assertEqual(set(specs), {SEA_SPARROW, PHALANX})
+        self.assertEqual((specs[SEA_SPARROW].min_altitude, specs[SEA_SPARROW].max_altitude), SEA_SPARROW_BAND)
+        self.assertEqual(specs[SEA_SPARROW].max_range, SEA_SPARROW_RANGE_M)
+        self.assertEqual((specs[PHALANX].min_altitude, specs[PHALANX].max_altitude), PHALANX_BAND)
+        self.assertEqual(specs[PHALANX].max_range, PHALANX_RANGE_M)
+
+    def test_skim_only_the_phalanx_fires_within_its_range(self):
+        """`skim` (10 m, sotto i 15 m del RIM-7M): spara solo il Mk-15, entro 1,5 km; almeno 3 semi su 4."""
+        seeds_with_salvos = 0
+
+        for seed, (outcome, results, routes) in zip(self.SEEDS, self.runs['skim']):
+            with self.subTest(session=seed):
+                ship_salvos = _salvos(results, CARRIER)
+                seeds_with_salvos += 1 if ship_salvos else 0
+
+                for salvo in ship_salvos:
+                    altitude, _, distance = _geometry(routes, salvo, CARRIER_POSITION)
+                    self.assertEqual(salvo.spec.weapon, PHALANX)
+                    self.assertLess(altitude, SEA_SPARROW_BAND[0])
+                    self.assertLessEqual(distance, PHALANX_RANGE_M + RANGE_TOLERANCE_M)
+
+        self.assertGreaterEqual(seeds_with_salvos, 3)
+
+    def test_high_carrier_sees_but_never_fires(self):
+        """`high` (7000 m, sopra le due fasce): la nave rileva gli A-10C, nessuna salva."""
+        for seed, (outcome, results, routes) in zip(self.SEEDS, self.runs['high']):
+            with self.subTest(session=seed):
+                self.assertTrue(_seen(results, CARRIER))
+                self.assertEqual(_salvos(results, CARRIER), [])
+
+    def test_dive_sea_sparrow_fires_inside_its_band(self):
+        """`dive`: la discesa sotto i 6000 m avviene dentro la sfera del RIM-7M; la decisione presa a 7000 m si rinvia:
+        salve solo di RIM-7M, con il bersaglio nella fascia ed entro la portata; almeno 3 semi su 4."""
+        seeds_with_salvos = 0
+
+        for seed, (outcome, results, routes) in zip(self.SEEDS, self.runs['dive']):
+            with self.subTest(session=seed):
+                ship_salvos = _salvos(results, CARRIER)
+                seeds_with_salvos += 1 if ship_salvos else 0
+
+                for salvo in ship_salvos:
+                    altitude, _, distance = _geometry(routes, salvo, CARRIER_POSITION)
+                    self.assertEqual(salvo.spec.weapon, SEA_SPARROW)
+                    self.assertGreaterEqual(altitude, SEA_SPARROW_BAND[0])
+                    self.assertLessEqual(altitude, SEA_SPARROW_BAND[1] + ALT_TOLERANCE_M)
+                    self.assertLessEqual(distance, SEA_SPARROW_RANGE_M + RANGE_TOLERANCE_M)
+
+        self.assertGreaterEqual(seeds_with_salvos, 3)
+
+
+# ── S34-CEIL ───────────────────────────────────────────────────────────────────────────────────────────────────────
+
+CEIL_SEEDS = [f'S34-CEIL-{index}' for index in range(SEEDS_PER_SCENARIO)]
+FIGHTER = 'Blue-CAP/f0'
+FIGHTER_Z = 10_000.0                       # quota del caccia [m], geometria di test
+MIG = 'Red-Air/m0'
+MIG_HIGH_Z = 19_000.0                      # sopra il tetto di AIM-7M/AIM-9M/AIM-9L [m], geometria di test
+MIG_LOW_Z = 17_000.0                       # sotto quel tetto [m], geometria di test
+# Copie del registro (Aircraft_Weapon_Data, `max_height` km -> m), controllate da `test_premise_registry_ceilings`.
+AAM_CEILING_M = 18_000.0                   # AIM-7M, AIM-9M, AIM-9L
+PHOENIX = 'AIM-54A-MK47'
+PHOENIX_CEILING_M = 24_800.0
+# variante -> (caccia, loadout, quota di partenza del MiG [m], punti della rotta del MiG (x, y, z)).
+CEIL_SPEC = {
+    'above':   ('F-15C Eagle', 'Eagle Sweep', MIG_HIGH_Z, [(-60_000.0, 3_000.0, MIG_HIGH_Z)]),
+    'descend': ('F-15C Eagle', 'Eagle Sweep', MIG_HIGH_Z, [(8_000.0, 3_000.0, MIG_HIGH_Z),
+                                                           (2_000.0, 3_000.0, MIG_LOW_Z),
+                                                           (-60_000.0, 3_000.0, MIG_LOW_Z)]),
+    'phoenix': ('F-14A Tomcat', 'Phoenix Fleet Defense', MIG_HIGH_Z, [(-60_000.0, 3_000.0, MIG_HIGH_Z)]),
+}
+CEIL_VARIANTS = tuple(CEIL_SPEC)
+
+
+def build_ceiling(fighter_model: str, loadout: str, mig_z0: float):
+    """Un caccia Blu da (-60 km, 0, FIGHTER_Z) e un MiG-25PD Rosso da (60 km, 3 km, mig_z0)."""
+    cap = F.build_force('Blue-CAP', 'Blue', [
+        F.Unit('aircraft', fighter_model, 1, origin=(-60_000.0, 0.0, FIGHTER_Z), prefix='f', loadout=loadout)],
+        mil_category=F.AIR_UNIT)
+    mig = F.build_force('Red-Air', 'Red', [
+        F.Unit('aircraft', 'MiG-25PD', 1, origin=(60_000.0, 3_000.0, mig_z0), prefix='m',
+               loadout='Long Range Intercept')], mil_category=F.AIR_UNIT)
+    return cap, mig
+
+
+def run_ceiling(session_id: str, variant: str):
+    """Una sessione di S34-CEIL: il caccia in CAP (ROE di default) verso +x, il MiG in `weapon_hold` verso -x."""
+    fighter_model, loadout, mig_z0, mig_points = CEIL_SPEC[variant]
+    cap, mig = build_ceiling(fighter_model, loadout, mig_z0)
+    missions = F.missions_for(cap, [(60_000.0, 0.0)], mission_type='CAP', target=F.zone_target((0.0, 0.0), 30_000.0))
+    missions += F.missions_for(mig, mig_points, mission_type='CAP', target=F.zone_target((-60_000.0, 3_000.0), 5_000.0),
+                               rules=HOLD)
+    return run_built(session_id, [cap], [mig], missions)
+
+
+class TestS34AircraftCeiling(F.LoggerSilencer, unittest.TestCase):
+    """S34-CEIL: tetto ASSOLUTO delle armi d'aereo (`max_target_z` = `max_height` del registro)."""
+
+    SEEDS = CEIL_SEEDS
+    VARIANTS = CEIL_VARIANTS
+
+    @classmethod
+    def setUpClass(cls):
+        super().setUpClass()
+        cls.runs = {variant: [] for variant in cls.VARIANTS}
+
+        for session_id in cls.SEEDS:
+            for variant in cls.VARIANTS:
+                cls.runs[variant].append(run_ceiling(session_id, variant))
+
+    def test_premise_registry_ceilings(self):
+        """Le copie del registro valgono ancora: contro un MiG-25PD a 17000 m gli AAM di F-15C e F-14A hanno il tetto di
+        `AAM_CEILING_M`, l'AIM-54A quello di `PHOENIX_CEILING_M`; a 19000 m l'F-15C non ha armi."""
+        f15, low = build_ceiling('F-15C Eagle', 'Eagle Sweep', MIG_LOW_Z)
+        specs = _specs(f15.assets[FIGHTER], low.assets[MIG])
+        self.assertEqual({name: spec.max_target_z for name, spec in specs.items()},
+                         {'AIM-7M': AAM_CEILING_M, 'AIM-9M': AAM_CEILING_M})
+
+        f14, _ = build_ceiling('F-14A Tomcat', 'Phoenix Fleet Defense', MIG_LOW_Z)
+        specs = _specs(f14.assets[FIGHTER], low.assets[MIG])
+        self.assertEqual({name: spec.max_target_z for name, spec in specs.items()},
+                         {'AIM-7M': AAM_CEILING_M, 'AIM-9L': AAM_CEILING_M, PHOENIX: PHOENIX_CEILING_M})
+
+        f15, high = build_ceiling('F-15C Eagle', 'Eagle Sweep', MIG_HIGH_Z)
+        self.assertEqual(_specs(f15.assets[FIGHTER], high.assets[MIG]), {})
+
+    def test_above_f15_sees_but_never_fires(self):
+        """`above` (MiG a 19000 m): l'F-15C lo rileva ma non spara (sopra il tetto di AIM-7M e AIM-9M)."""
+        for seed, (outcome, results, routes) in zip(self.SEEDS, self.runs['above']):
+            with self.subTest(session=seed):
+                self.assertTrue(_seen(results, FIGHTER))
+                self.assertEqual(_salvos(results, FIGHTER), [])
+
+    def test_descend_f15_fires_below_its_ceiling(self):
+        """`descend`: il MiG scende sotto i 18000 m dentro la sfera dell'AIM-9M; la decisione presa sopra il tetto si
+        rinvia: salve con il bersaglio sotto il tetto della ShotSpec ed entro la sua portata; almeno 3 semi su 4."""
+        seeds_with_salvos = 0
+
+        for seed, (outcome, results, routes) in zip(self.SEEDS, self.runs['descend']):
+            with self.subTest(session=seed):
+                fighter_salvos = _salvos(results, FIGHTER)
+                seeds_with_salvos += 1 if fighter_salvos else 0
+
+                for salvo in fighter_salvos:
+                    _, target_z, distance = _geometry(routes, salvo)
+                    self.assertEqual(salvo.spec.max_target_z, AAM_CEILING_M)
+                    self.assertLessEqual(target_z, AAM_CEILING_M + ALT_TOLERANCE_M)
+                    self.assertLessEqual(distance, salvo.spec.max_range + RANGE_TOLERANCE_M)
+
+        self.assertGreaterEqual(seeds_with_salvos, 3)
+
+    def test_phoenix_f14_fires_only_the_aim54(self):
+        """`phoenix` (MiG a 19000 m): l'F-14A spara solo l'AIM-54A, l'unica sua arma con il tetto sopra il bersaglio;
+        almeno 3 semi su 4."""
+        seeds_with_salvos = 0
+
+        for seed, (outcome, results, routes) in zip(self.SEEDS, self.runs['phoenix']):
+            with self.subTest(session=seed):
+                fighter_salvos = _salvos(results, FIGHTER)
+                seeds_with_salvos += 1 if fighter_salvos else 0
+
+                for salvo in fighter_salvos:
+                    _, target_z, _ = _geometry(routes, salvo)
+                    self.assertEqual(salvo.spec.weapon, PHOENIX)
+                    self.assertGreater(target_z, AAM_CEILING_M)
+                    self.assertLessEqual(target_z, PHOENIX_CEILING_M)
+
+        self.assertGreaterEqual(seeds_with_salvos, 3)
+
+
 if __name__ == '__main__':
     unittest.main()
```
