# Proposta: accensione della regola VA (`Engagement_Resolver.VA_ENGAGEMENT_ALTITUDE_BAND` di default `True`)

**Stato: PIANO ESEGUIBILE dopo le risposte a Q-VA-1..Q-VA-4 (§3).** Scritta il 2026-12-03 da `des-planner` sul
checkout principale, branch `analysis/dce-dcs-persistence`, HEAD `9dde900d` (codice del motore e dei test identico a
`a9b0d30a`; fotografia installata `402da00b` da **1203** esecuzioni; suite di riferimento `Ran 4981`, `OK (skipped=7)`).
E' il passo di **accensione** della regola VA (quota nel volume d'ingaggio, `Proposta_Allineamento_Volumi_DES_Pianificatore.md`,
decisioni VA-1..VA-8, VA-2.1, VA-8r del 2026-11-07, blocchi 1-2 eseguiti il 2026-11-10), decisione n. 2 aperta in
`Stato_Progetto_DES.md` §3. Come per L1 e BI i passi sono due: **questo piano accende soltanto** (default `True`,
docstring, un test della costante); l'**eliminazione dell'interruttore** sara' una Proposta separata (§7 elenca che
cosa dovra' decidere).

**Convenzioni**: **[V]** = verificato leggendo il codice a `9dde900d` (`file:riga`) o con `grep`; **[M]** = misurato
con una sonda di sola lettura (interruttore acceso **in memoria** nel checkout principale, oppure su una **copia** del
codice fuori dal repo, nello scratchpad della sessione, con il diff dell'Appendice A applicato); **[I]** = deduzione non
eseguita; **[S]** = scelta di chi pianifica (non un dato, non un modello). Percorsi di codice relativi a
`Code/Dynamic_War_Manager/Source/`. **Nessuna costante nuova**, ne' stimata ne' di registro.

**Sigle**: VA = "volumi allineati": il volume d'ingaggio di un'arma nel DES diventa **sfera di portata ∩ fascia di
quota**, valutato nel tempo lungo le rotte (piano VA); "fascia" = quota minima e massima del bersaglio **relative al
tiratore** (armi di superficie: `min_altitude`/`max_altitude` del registro, in metri); "tetto" = quota **assoluta**
massima del bersaglio (armi d'aereo: `max_height` del registro, km -> m); "rinvio" = VA-2.1 (i): un bersaglio aereo
fuori fascia all'istante della decisione che vi entrera' piu' tardi non viene abbandonato, la decisione si sposta a
quell'istante; "fire control dei registri" = `Logic/Fire_Control.make_registry_fire_control` (armi e Pk dai registri
veri); "fire control di test" = `Test/Scenario_Fixtures.make_fire_control` (tabella per ruolo con le `ShotSpec` di test
`test:*`); S34 = unita' di fotografia `S34-BAND` (`TestS34AltitudeBand`, 8 varianti x 4 semi, `_off`/`_on` con
l'interruttore fissato da ogni variante); "fotografia" = `Test/baseline/scenario_baseline.json`; SP-n = scelte di chi
pianifica (§2.4); Q-VA-n = decisioni aperte per l'utente (§3).

---

## 0. Sintesi

| Cosa | Esito |
|---|---|
| Interruttore | `VA_ENGAGEMENT_ALTITUDE_BAND = True` (oggi `False`, `Logic/Engagement_Resolver.py:635`); commento nella forma di `D5_DWELL_TIME`/`PD_EDGE_RECALIBRATION` ("ACCESO dalla decisione dell'utente del ...; prima spento") |
| Codice di motore | nessuna riga eseguibile cambia oltre al default; nessuna estrazione RNG nuova o spostata |
| Sonda di accensione [M] | confronto con la fotografia **`compared 1203 runs: IDENTICAL`**: **0 esecuzioni cambiate**, 0 NEW, 0 MISSING; la regola agisce solo nelle 16 varianti `_on` di S34, gia' accese nella fotografia (`Rapporti/VA_Esecuzioni_Cambiate.md`) |
| Suite a regola accesa in memoria [M] | `Ran 4981`, skipped=7, **0 falliti**: nessun test dipende dal default spento |
| Prerequisito "portata e fascia alle armi di test" | **non necessario** (§1.5): la regola non tocca la fire control di test in nessun caso; e' un lavoro indipendente, con effetto proprio sulla fotografia (Q-VA-2) |
| Test | 1 nuovo, `test_switch_is_on_by_default` (raccomandazione di Q-VA-3): `Ran 4981` -> **`Ran 4982`** |
| Docstring e commenti | 4 file, solo testo |
| Fotografia nuova | **non serve**: il confronto atteso e' `IDENTICAL` (1203) |
| Dimensione | piccola: 5 file, +27/-15 righe (diff completo in Appendice A, `git apply --check` OK sul checkout), una sola riga eseguibile nel motore |
| Esecutore raccomandato | `oc-developer` (DeepSeek V4 Pro) o `des-developer` (Claude): Q-VA-4 |

---

## 1. Problema e comportamento attuale

### 1.1 Interruttore e letture [V]

- `Logic/Engagement_Resolver.py:626-635`: commento "`VA_ENGAGEMENT_ALTITUDE_BAND` (SPENTO)" con i tre effetti e
  `VA_ENGAGEMENT_ALTITUDE_BAND = False`.
- Letto **una sola volta per run**: `_EngagementRun.__init__`, `self.altitude_band = bool(VA_ENGAGEMENT_ALTITUDE_BAND)`
  (`:2093-2095`), accanto a `self.fire_control_knows_altitudes` (`:2096`, introspezione alla prima chiamata).
- Usato in tre punti, tutti deterministici e senza estrazioni:
  1. `_altitudes_at` (`:3476-3505`): None a VA spento, se la fire control non dichiara `altitudes`
     (`accepts_altitudes`, `:1913-1915`), o senza tratti; altrimenti le quote dei tratti all'istante. Lo usa
     `_call_fire_control` (`:3244-3294`): con quote note la fire control riceve `altitudes=(z_tiratore, z_bersaglio)`,
     altrimenti la chiamata di sempre (`:3262-3279`).
  2. `_band_of` (`:3466-3474`): None a VA spento o se la `ShotSpec` non ha ne' fascia ne' tetto; altrimenti
     `(min_altitude, max_altitude, max_target_z)`, passata a `_range_entry` (`:3422-3464`, chiave di cache allargata
     con la `band`) e quindi a `engagement_intervals(..., band)` (`:1932-1962`: sfera ∩ fascia relativa ∩ tetto
     assoluto). Chiamanti: `_schedule_next` (`:2958-2959`), `_in_range_at` (`:3321`), `_altitude_deferral` (`:3540-3541`).
     Il controllo nel tempo vale solo per le `ShotSpec` con `max_range` (`:2952`).
  3. `_altitude_deferral` (`:3507-3558`), il rinvio VA-2.1 (i), chiamato quando la fire control con le quote
     all'istante non ha armi: in `_schedule_next` (`:2936-2942`, il candidato riceve `not_before`) e in `_in_range_at`
     (`:3309-3314`, senza mutare il candidato).
- La fire control dei registri copia **sempre** fascia e tetto nella `ShotSpec` (`Logic/Fire_Control.py:864-882`,
  `shot_spec_for`), anche a VA spento: e' il risolutore a ignorarli (`_band_of`). Accetta `altitudes`
  (`:934-966`): con le quote dell'istante filtra le armi contro aerei (`in_altitude_envelope`, `:649-677`) e, per un
  aereo che bombarda, calcola la gittata delle bombe con la quota di sgancio dell'istante (`:958-977`).
  `restrict_by_policy` (`:1034-1110`) dichiara `altitudes` solo se la base lo accetta.
- Nessun codice di produzione fuori da `Engagement_Resolver` legge l'interruttore (`grep -rn VA_ENGAGEMENT_ALTITUDE_BAND
  Code/`: `Engagement_Resolver.py`, docstring di `Fire_Control.py` `:95`, `:864`, `:906`, e i test
  `Test_Engagement_Resolver.py`, `Test_Session_Scenarios_S34.py`, docstring di `Scenario_Baseline.py:199`).
  `Session_Simulator` non lo nomina (la fascia arriva nella `ShotSpec`, le quote le calcola il risolutore dai tratti che
  ha gia'). Nessun riferimento nell'adapter DCS: il core resta indifferente al simulatore.

### 1.2 Che cosa cambia accendendo, e differenze dal piano originale [V]

Acceso, valgono i tre effetti del commento `:627-634` (piano VA §2.4-§2.7): quote all'istante della decisione per la
fire control che le dichiara (VA-2 (d)); sfera ∩ fascia/tetto nel tempo nel controllo di portata (VA-1, VA-3 (b));
rinvio fuori fascia (VA-2.1 (i)). Spento resta tutto come prima: chiamate, chiavi di cache e istanti.

Confronto fra il codice e il piano VA (§4.1.2-§4.1.3, §4.2): **nessuna differenza di comportamento** trovata alla
lettura (interruttore, `ShotSpec`, `engagement_intervals`, introspezione, `__init__`, `_band_of`, `_altitudes_at`,
`_call_fire_control`, `_fire_control`, `_range_entry`, i due chiamanti, `_altitude_deferral` e i suoi due usi,
`make_registry_fire_control`, `shot_spec_for`; S34 a 8 varianti x 4 semi con `late_descend`). Differenze di contorno:

1. **Documenti mai aggiornati** dopo i blocchi VA (piano VA §6): `Piano_Implementazione_Missione.md` §5 **non ha una
   riga VA** (ci sono D-4b/D-4c, BI, FP, D-5, S36, L1); `F4_Differenze_Scenari.md` **non ha una sezione VA** (ne' S34)
   [V grep]. Si recuperano in §4.8 punto 3.
2. **Limite di §5.2 del piano VA ora verificato** [M]: "fascia/tetto senza portata" non capita nei registri. Delle
   armi con fascia, 16 terrestri e 15 navali hanno tutte una portata; delle armi d'aereo con tetto (`max_height`),
   43 hanno tutte una portata (il piano lo lasciava [I] per le armi aria-aria).
3. **La sonda V-3** prevista dal piano VA §4.3 punto 1 non era mai stata eseguita: e' quella di §1.3 (sulla fotografia
   di oggi, 1203 esecuzioni, invece delle 1009 di allora).
4. `Stato_Progetto_DES.md` §3 n. 2 indica come prerequisito "dare portata e fascia alle armi di test": il piano VA lo
   elencava invece come **limite** e attivita' separata (§5.2, ultima voce). §1.5 chiarisce.

### 1.3 Sonda di accensione (2026-12-03, VM osboxes, Python 3.10.12, 4 processi) [M]

Script in `Rapporti/Sonde_VA_Accensione/` (LEGGIMI); rapporto per l'utente `Rapporti/VA_Esecuzioni_Cambiate.md`;
uscite in `.ai-run/va/` (fuori da git). Interruttore acceso **in memoria** sul codice `9dde900d`:

| Verifica | Misurato |
|---|---|
| Cattura con la regola accesa e le spie (`probe_va_par.py on`) | 1203 esecuzioni, 0 errori (509 s) |
| Confronto con la fotografia | **`compared 1203 runs: IDENTICAL`** |
| Cattura di controllo senza spie (`onplain`) | 1203, 0 errori (516 s); `IDENTICAL` con la fotografia e con la cattura `on` |
| Suite con la regola accesa (`suite_va_on_par.py 4 on`) | **`Ran 4981`, skipped=7, 0 falliti** (708 s) |

Che cosa la regola fa nelle esecuzioni fotografate (spie che chiamano sempre l'originale):

| Grandezza | Fuori da S34 | In S34 (solo `_on`) |
|---|---|---|
| Chiamate della fire control con le quote dell'istante, bersaglio aereo / di superficie | 1877 / 2343 | 184 / 208 |
| ... con un risultato diverso dalla chiamata di prima | **0 / 0** | 113 / 104 |
| Ingressi nel volume con fascia o tetto (`_range_entry` con `band`) | 1805 | 184 |
| ... con un istante diverso dalla sola sfera | **0** | 16 (tutti candidati esauriti: `climb_on`) |
| Tentativi di rinvio (quote note, nessuna arma all'istante) | 837 | 95 |
| ... che rinviano o scelgono subito | **0** | 15 rinvii (`late_descend_on`) |

La regola e' "in gioco" in 16 unita' su 64 (300 esecuzioni: le unita' con la fire control dei registri e i tratti delle
rotte, elenco in `VA_Esecuzioni_Cambiate.md` §3) e **non cambia nulla fuori da S34**: in quegli scenari gli aerei volano
alla quota di partenza (sonda V-0 del piano VA: quota al lancio entro 1 m da quella di partenza), quindi nessuna scelta
d'arma cambia con la quota dell'istante, e i 1805 ingressi nel volume e gli 837 tentativi di rinvio finiscono come oggi. E' la previsione delle sonde V-1/V-2 del piano VA (§1.7, 1009 esecuzioni),
confermata sulle 1203 di oggi. S34 non cambia perche' ogni variante fissa l'interruttore da se'.

### 1.4 Nessun test a guardia del default [V lettura, M suite]

Gli unici test della regola sono `Test_Engagement_Resolver.TestEngagementAltitude` (14 test, `:2309-2556`: ogni test
passa lo stato con `_run(..., switch=...)` o `patch.object`) e `Test_Session_Scenarios_S34` (9 test, varianti con lo
stato fissato da `run_variant`, `:87-117`). **Nessun test asserisce il valore di default** (la BI aveva
`test_switch_is_off_by_default`, rinominato all'accensione). Con 0 esecuzioni cambiate e 0 test falliti, dopo
l'accensione **ne' la suite ne' la fotografia si accorgerebbero** di un ritorno accidentale a `False`: per questo §2.3
propone un test della costante.

### 1.5 Il "prerequisito" delle armi di test: che cosa significa nel codice [V, M]

La frase di `Stato_Progetto_DES.md` §3 n. 2 viene dal limite del piano VA §5.2: le `ShotSpec` di test
(`Test/Scenario_Fixtures.py:804-829`, `SHOTS`: `test:sam`, `test:aaa`, `test:aam`, ...) non hanno ne' `max_range` ne'
fascia, e la fire control di test (`make_fire_control`, `:905-943`, funzione interna `fire_control(shooter, target,
target_grounded=False)` a `:924`) **non dichiara** `altitudes`. Conseguenze, con la regola accesa:

1. `_altitudes_at` restituisce None (`accepts_altitudes` falso): la fire control di test riceve la chiamata di sempre,
   nessun rinvio (`_altitude_deferral` esce subito, `:3514-3515`);
2. `_band_of` restituisce None (i tre campi sono None): nessuna fascia nel controllo di portata; e comunque senza
   `max_range` il controllo di portata non c'e' (`:2952`);
3. quindi **ogni esecuzione con la fire control di test e' identica a regola accesa o spenta** [V lettura; M: tutte le
   unita' con la fire control di test fuori dalle 16 "in gioco", 0 differenze].

Che cosa **non** succede: nessun errore, nessun comportamento indefinito, nessuna arma di test "senza dati" trattata in
modo diverso. Il prerequisito **non e' necessario** per accendere. Non e' nemmeno "consigliabile prima": e' un lavoro
indipendente dalla regola. Dare `max_range` alle armi di test cambierebbe la fotografia **anche a VA spento** (il
controllo di portata della sfera esiste dal 2026-09-24); dare loro la fascia cambierebbe qualcosa solo a VA acceso e solo
insieme a una portata; il rinvio richiederebbe anche `altitudes` nella fire control di test. Ordine di grandezza (sonda
V-0 del piano VA, 2026-11-07, 1029 esecuzioni, **non rimisurato oggi**): 523 salve di test sopra il tetto del cilindro
del pianificatore (ZSU-23-4 504, Strela-10 16, Tunguska 3) e 1238 oltre il raggio (ZSU-23-4 487, S-300PS 374, Buk 256,
...), in 162 esecuzioni con almeno una salva fuori dal cilindro. Inoltre la tabella di test e' **per ruolo** (`('sam',
'air')`, `('aaa', 'air')`, `('sea', 'air')`): una sola `ShotSpec` 'sam' serve S-300PS, Buk, Strela, Tunguska; dare una
portata e una fascia "per ruolo" richiederebbe valori inventati [S] che non corrispondono a nessuna arma, oppure una
tabella per modello, cioe' di fatto la fire control dei registri. E' una decisione di design degli scenari, non di VA
(Q-VA-2).

Che cosa vuol dire, in pratica, accendere senza il prerequisito: la regola agisce dove la fire control e' quella dei
registri, cioe' in S34 nella fotografia e, soprattutto, nelle sessioni di campagna (la fire control di produzione e'
quella dei registri: `Session_Simulator` la avvolge con `restrict_by_policy`, `Logic/Session_Simulator.py:2299-2304`).
Esempio [I]: un aereo che decolla da una base (quota di partenza ~ quella del terreno) e sale a 3000 m; a VA spento la
fire control di un Osa lo classifica per tutta la sessione con la quota di partenza (quota relativa ~ 0 m, sotto i 25 m
minimi del 9M33: nessuna arma), a VA acceso con la quota dell'istante (3000 m, dentro la fascia: ingaggiabile). Nessuno
scenario della fotografia ha oggi un caso cosi' fuori da S34.

### 1.6 Prove del diff di questa Proposta (2026-12-03, VM osboxes) [M]

Copia di `Code/` a `9dde900d` (`git archive`) nello scratchpad della sessione, fuori dal repo, con il diff
dell'Appendice A applicato; `PYTHONPATH` e cartella di lavoro sulla copia (verificato: `ER.__file__` e' quello della
copia, `VA_ENGAGEMENT_ALTITUDE_BAND` vale `True`). `git apply --check -v` del diff sul checkout principale:
**applicabile** ai 5 file, senza conflitti.

| Prova sulla copia | Esito |
|---|---|
| `python3 -m unittest ...Test_Session_Scenarios_S34` | `Ran 9 tests`, `OK` |
| `python3 -m unittest ...Test_Fire_Control` | `Ran 111 tests`, `OK` |
| `python3 -m unittest ...Test_Engagement_Resolver.TestEngagementAltitude` | `Ran 15 tests` (14 + il nuovo), `OK` |
| Suite completa (`suite_va_on_par.py 4 off`, cioe' il default della copia, gia' `True`) | **`Ran 4982 tests`, skipped=7, 0 falliti** (621 s su 4 processi) |
| Cattura completa (`probe_va_par.py off`) confrontata con la fotografia | 1203 esecuzioni, 0 errori (567 s); **`compared 1203 runs: IDENTICAL`**; contatori delle spie identici a quelli della sonda in memoria (§1.3: 113/104 scelte diverse, 16 ingressi, 15 rinvii, tutti in S34 `_on`) |

Non eseguiti: la suite e il confronto **sequenziali** con `tools/ai/verifica.sh` sul codice modificato nel repo (li
esegue l'esecutore, §4.6).

---

## 2. Alternative e raccomandazione

### 2.1 Accendere, e quando (Q-VA-1)

| Opzione | Cosa si fa | Pro | Contro |
|---|---|---|---|
| **A** (raccomandata) | accendere ora, con il diff dell'Appendice A; nessun prerequisito | la regola decisa il 2026-11-07 diventa il comportamento di default: in campagna (fire control dei registri, rotte con salite e discese, decolli) le difese contraeree ingaggiano solo dentro sfera ∩ fascia e con la quota vera dell'istante; costo nullo sulla fotografia (`IDENTICAL`) e sulla suite; chiude l'ultima regola spenta | l'effetto non e' visibile nella fotografia fuori da S34 (che lo mostra gia'); la regola entra in campagna senza uno scenario di fotografia "di default" che la eserciti (R-1) |
| B | prima un blocco "armi di test con portata e fascia" (Q-VA-2 (b)), poi accendere | piu' esecuzioni della fotografia eserciterebbero la regola | blocco grande e indipendente, con valori per ruolo inventati [S] e una fotografia molto cambiata anche a VA spento (§1.5); ritarda una regola gia' pronta senza un guadagno per la regola stessa |
| C | lasciare spenta | nulla da fare | in campagna resta il filtro di quota **statico** sulla quota di partenza (es. di §1.5: un aereo decollato da una base resta "a terra" per la scelta d'arma); il cilindro del pianificatore e la sfera del DES restano non allineati, contro la decisione VA-1/VA-4 |

**Raccomandazione: A.** La sonda conferma, sulla fotografia di oggi, la previsione del piano VA: nessuna esecuzione
cambia, nessun test fallisce. Il prerequisito non e' un requisito tecnico (§1.5).

### 2.2 Le armi di test (Q-VA-2, indipendente dall'accensione)

| Opzione | Cosa si fa | Pro | Contro |
|---|---|---|---|
| **(a)** (raccomandata) | nessun intervento ora; il limite resta dichiarato (manuale cap. 9, piano VA §5.2) e `Stato_Progetto_DES.md` §3 n. 2 si corregge ("non e' un prerequisito") | nessun lavoro, nessuna fotografia nuova; la fire control di test resta quello che e': una tabella qualitativa non calibrata | le salve di test fuori dal cilindro del pianificatore (§1.5) restano nella fotografia |
| (b) | Proposta separata: `max_range` e fascia alle `SHOTS` di test (per ruolo) e `altitudes` alla fire control di test | piu' scenari "vedono" la regola e il controllo di portata | valori per ruolo inventati [S] (un 'sam' unico per S-300PS e Strela); fotografia molto cambiata (centinaia di esecuzioni, stima [I] da V-0) **anche a VA spento**; da decidere scenario per scenario |
| (c) | migrare scenari antiaerei mirati alla fire control dei registri (come S19AD nella F7a) | dati veri invece di valori per ruolo; la regola agisce dove serve | lavoro per scenario, fotografia cambiata per quegli scenari; e' gia' la strada seguita dai nuovi scenari (S19AD, S28, S31-S36) |

**Raccomandazione: (a)** ora; se in futuro serve piu' copertura della regola nella fotografia, **(c)** con una
Proposta propria, scenario per scenario.

### 2.3 Copertura del default nei test (Q-VA-3)

| Opzione | Cosa si fa | Pro | Contro |
|---|---|---|---|
| **(a)** (raccomandata) | un test unitario della costante, `TestEngagementAltitude.test_switch_is_on_by_default` (come la BI e `PD_EDGE_RECALIBRATION`) | guarda il default (oggi nulla lo fa, §1.4); costo nullo; `Ran` +1 | non esegue una sessione "a default" (ma il default e' la stessa costante che `__init__` legge, e i test con `patch.object(..., True)` provano gia' il percorso acceso) |
| (b) | (a) piu' un test di scenario fuori dalla fotografia (una sessione S34 `late_descend` senza `patch`, in una classe non in `UNITS`) | prova il percorso di sessione senza `patch` | ~7 s di suite in piu' e una classe nuova per provare cio' che (a) gia' garantisce |
| (c) | (a) piu' una variante S34 "a default" nella fotografia | la fotografia documenterebbe il default | 4 esecuzioni **NEW** e una fotografia nuova da installare per un'informazione ridondante; nomi destinati a cambiare alla pulizia |

**Raccomandazione: (a).** Il diff dell'Appendice A la contiene; con (b) o (c) servirebbe un'integrazione del piano.

### 2.4 Scelte di chi pianifica (dichiarate, confermabili) [S]

- **SP-1** Data nei commenti e docstring: quella della **decisione** dell'utente; il diff e' scritto con "2026-12-03".
  Se la decisione porta un'altra data, la sessione principale sostituisce la stringa `2026-12-03` nell'Appendice A
  prima della delega (sostituzione meccanica: la stringa compare solo nelle righe `+` del diff).
- **SP-2** **Nessuna fotografia nuova**: il confronto atteso e' `IDENTICAL`; la fotografia `402da00b` resta valida.
- **SP-3** Le varianti `_off` di S34 e i test a regola spenta (`test_off_band_ignored_three_args_and_no_altitudes`)
  **restano**: sono materia della pulizia (§7).
- **SP-4** Non si toccano, perche' restano veri: docstring di `ShotSpec` (`:725-729`, "Usati ... solo con VA acceso"),
  di `_band_of` (`:3467`) e `_altitudes_at` (`:3480`, "None a VA spento"), di `make_registry_fire_control`
  (`Fire_Control.py:905-908`), il commento di `shot_spec_for` (`:864-866`), la sezione "Quota nel volume d'ingaggio"
  del docstring del modulo del risolutore salvo la riga dello stato (`:153`).
- **SP-5** `Fire_Control.py:94-97` ("resta vero a VA SPENTO"): si aggiunge solo che l'acceso e' il default.
- **SP-6** Il test nuovo sta **in testa** a `TestEngagementAltitude` (prima di `test_shotspec_altitude_validation`,
  `:2343`), con il docstring nella forma di quello della BI.

---

## 3. Decisioni aperte per l'utente

Da presentare una per volta, nell'ordine.

**Q-VA-1 — Accendere la regola VA adesso?** La regola VA fa sparare un'arma contraerea solo quando il bersaglio e'
dentro la sua portata **e** dentro la sua fascia di quota, guardando la quota vera nell'istante (non quella di
partenza), e rimanda la decisione se l'aereo entrera' nella fascia piu' tardi.
- **A (raccomandata)**: accendere ora. Effetto sulla fotografia: **nessuno** (1203 esecuzioni identiche); suite
  invariata (+1 test). Esempio: in S34 la variante `late_descend_on` (A-10C rilevato a 6000 m, poi sceso a 3000 m) mostra
  gia' l'Osa che aspetta la discesa e poi spara; dopo l'accensione questo diventa il comportamento normale anche in
  campagna, dove gli aerei decollano, salgono e scendono.
- B: prima il lavoro sulle armi di test (Q-VA-2 (b)), poi accendere — sconsigliata: non serve alla regola (§1.5).
- C: lasciare spenta — sconsigliata: in campagna resta la quota di partenza per tutta la sessione.

**Q-VA-2 — Che fare delle armi di test, che non hanno ne' portata ne' fascia?** Non riguarda l'accensione: la regola non
le tocca comunque.
- **(a) (raccomandata)**: niente ora; si corregge `Stato_Progetto_DES.md` (non e' un prerequisito) e il limite resta
  dichiarato nel manuale.
- (b): Proposta separata per dare portata e fascia "per ruolo" alle armi di test: valori inventati (un solo 'sam' per
  S-300 e Strela) e centinaia di esecuzioni cambiate anche a regola spenta.
- (c): in futuro, se serve, migrare scenari antiaerei scelti alla fire control dei registri (come gia' fatto per S19AD).
Esempio (sonda V-0 del 2026-11-07, non rimisurata): negli scenari con la tabella di test una ZSU-23-4 con l'arma 'aaa'
sparava 504 salve ad aerei sopra il tetto del suo cilindro nel pianificatore; con (a) continua a farlo (e' una tabella
qualitativa), con (c) lo scenario userebbe il cannone vero e la sua fascia.

**Q-VA-3 — Come proteggere il nuovo default nei test?** Oggi nessun test controlla che la regola sia accesa per
default, e nessuna esecuzione della fotografia cambierebbe se tornasse spenta per errore.
- **(a) (raccomandata)**: un test che controlla il valore della costante (`test_switch_is_on_by_default`), come per la BI.
- (b): anche una sessione di scenario a default fuori dalla fotografia.
- (c): anche una variante a default nella fotografia (4 esecuzioni nuove e una fotografia nuova da installare).

**Q-VA-4 — Esecutore.** `oc-developer` (DeepSeek V4 Pro high, OpenCode) oppure `des-developer` (Claude, high).
Raccomandazione: **`oc-developer`**: il piano e' meccanico (diff completo, verificato applicabile e provato sulla copia),
con regole di fermata esplicite; costo atteso molto basso. `des-developer` se si preferisce non spendere crediti
OpenRouter (nota di memoria del 2026-12-03: i subagenti Sonnet possono essere bloccati; in quel caso Opus). Il piano
vale per entrambi.

---

## 4. Piano di intervento (Q-VA-1 = A, Q-VA-2 = (a), Q-VA-3 = (a))

### 4.1 Precondizioni (la sessione principale le verifica; l'esecutore si ferma se mancano)

1. Branch creato dalla sessione principale: `ai/oc-va-accensione` (se `oc-developer`) o `ai/des-va-accensione` (se
   `des-developer`), da `9dde900d` o da un discendente che non tocchi i 5 file dell'Appendice A. Mai un git worktree.
2. Fotografia installata = quella da 1203 esecuzioni `402da00b`; suite di partenza `Ran 4981`, `OK (skipped=7)`.
3. Se la data della decisione non e' il 2026-12-03, la sessione principale ha gia' sostituito la data nel diff (SP-1).
4. Righe da **riverificare** prima di modificare (l'esecutore si ferma se non corrispondono):
   `Logic/Engagement_Resolver.py:151-153` (titolo e riga di stato della sezione VA del docstring), `:626-635`
   (commento e `VA_ENGAGEMENT_ALTITUDE_BAND = False`); `Logic/Fire_Control.py:94-97`;
   `Test/Scenario_Baseline.py:197-201`; `Test/Test_Engagement_Resolver.py:2333-2343` (`_run` e
   `test_shotspec_altitude_validation`); `Test/Test_Session_Scenarios_S34.py:7-10`.
   Il modo piu' rapido: `git apply --check` del diff dell'Appendice A (se il comando e' consentito all'agente;
   altrimenti confronto a vista delle righe di contesto).

### 4.2 Modifiche (un solo blocco; testo esatto nell'Appendice A)

L'esecutore applica il diff dell'Appendice A **cosi' com'e'** (a mano o con `git apply`, se consentito):

1. **`Logic/Engagement_Resolver.py`** (unica riga eseguibile: il default).
   - `:635` `VA_ENGAGEMENT_ALTITUDE_BAND = False` -> `VA_ENGAGEMENT_ALTITUDE_BAND = True`.
   - `:627-634` commento riscritto: "(ACCESO dalla decisione dell'utente del 2026-12-03; prima spento)", stesso
     contenuto, piu' la frase "Acceso di default dopo la sonda di accensione (1203 esecuzioni identiche alla
     fotografia: la regola agisce solo nelle varianti `_on` di S34-BAND, che la accendono da sole; v.
     Rapporti/VA_Esecuzioni_Cambiate.md)".
   - `:153` docstring del modulo: "(SPENTO)" -> "(ACCESO di default dal 2026-12-03, prima spento:
     `Proposta_VA_Accensione.md`)".
   - Nient'altro: `__init__` (`:2095`), `_band_of`, `_altitudes_at`, `_altitude_deferral`, `_range_entry`,
     `_call_fire_control` invariati.
2. **`Logic/Fire_Control.py:95-96`** (solo docstring): "acceso" -> "acceso (default dal 2026-12-03, prima spento:
   Proposta_VA_Accensione.md)" (SP-5).
3. **`Test/Test_Engagement_Resolver.py`**: test nuovo in testa a `TestEngagementAltitude` (SP-6):
   `test_switch_is_on_by_default(self)`, docstring "Acceso di default dal 2026-12-03 (Proposta_VA_Accensione.md); gli
   altri test fissano lo stato con `switch`.", corpo `self.assertIs(ER.VA_ENGAGEMENT_ALTITUDE_BAND, True)`. Gli altri
   14 test della classe passano lo stato esplicitamente e non cambiano.
4. **`Test/Test_Session_Scenarios_S34.py:9-10`** (solo docstring): "L'interruttore e' acceso di default dal
   2026-12-03 (Proposta_VA_Accensione.md); ogni variante lo fissa da se' (`run_variant`), quindi il default non cambia
   S34."
5. **`Test/Scenario_Baseline.py:197-201`** (solo docstring, sezione "Quota nel volume d'ingaggio (VA)"): "ora ACCESO
   di default, prima spento"; l'accensione non cambia nessuna esecuzione. `UNITS`, `DETECTION_UNITS`,
   `DETECTION_FIELDS` **invariati**.

### 4.3 Effetti sugli altri moduli e sui chiamanti [V grep, M]

- `resolve_engagement` e tutti i chiamanti (`Session_Simulator`, test): stessa firma; il default letto in `__init__`
  vale anche per le chiamate dirette dei test unitari che non fissano lo stato. Nessun test dipende dal default spento
  (sonda: 0 falliti su 4981).
- Fire control dei registri e `restrict_by_policy`: gia' pronte (`altitudes` accettata); a VA acceso ricevono le quote
  dell'istante. Memoizzazione: le chiavi includono le quote; sulla fotografia nessuna differenza di scelta (§1.3); in
  campagna le chiavi cresceranno con le rotte a quota variabile (costo non misurato, R-3).
- Fire control di test e ogni fire control che non dichiara `altitudes`: nessun effetto (§1.5).
- Pianificatori (`Air_Route_Manager`, cilindro del pianificatore), `Contact_Scheduler`, adapter DCS: non leggono
  l'interruttore. Il pianificatore resta conservativo (VA-4 (a): sfera ∩ fascia ⊆ cilindro). Core indifferente al
  simulatore: nessun import nuovo.
- Script di sonda storici che leggono o impostano l'interruttore (`Rapporti/Sonde_Allineamento_Volumi/probe_altitude.py`,
  `probe_s34.py`; `Rapporti/Sonde_VA_Accensione/*.py`): dopo l'accensione `on`/`onplain` non cambiano piu' nulla; non si
  modificano in questo piano.

### 4.4 Vincoli per l'esecutore

- **RNG**: nessuna estrazione nuova, nessuno spostamento; nessuna riga eseguibile oltre al default.
- **Interruttore**: nome invariato `VA_ENGAGEMENT_ALTITUDE_BAND`, default `True`; nessuna eliminazione di
  `self.altitude_band`, `_band_of`, `_altitudes_at`, `_altitude_deferral`, delle varianti `_off` di S34 o dei test a
  regola spenta (pulizia separata, §7).
- **Nomi stabili** in `Test/Scenario_Baseline.py`: nessuna unita', variante o chiave nuova; `UNITS` invariato.
- **Costanti**: nessuna nuova.
- **Core indifferente al simulatore**: nessun import dall'adapter DCS. Import con il percorso completo (il test nuovo
  usa l'`ER` gia' importato nel modulo).
- **Fotografia**: mai installata dall'esecutore (e qui non serve). Mai lavorare in un git worktree.

### 4.5 Test: conteggio atteso [M sulla copia]

| Modulo | Prima | Dopo | Differenza |
|---|---|---|---|
| `Test_Engagement_Resolver.TestEngagementAltitude` | 14 | 15 | `test_switch_is_on_by_default` |
| `Test_Session_Scenarios_S34` | 9 | 9 | solo docstring |
| `Test_Fire_Control` | 111 | 111 | nessuna |
| suite completa | `Ran 4981` | **`Ran 4982`** | +1 |

Asserzione attesa del test nuovo: `ER.VA_ENGAGEMENT_ALTITUDE_BAND is True`.

### 4.6 Verifiche, esito atteso e regole di fermata

Ordine (mai in parallelo; ogni chiamata ~2 minuti, ripetere `wait` finche' compare `ESITO`; sulla VM osboxes la suite
dura ~21 minuti e il confronto ~17-32 minuti):
1. Un modulo alla volta, dalla root: `<python> -m unittest Code.Dynamic_War_Manager.Source.Test.Test_Session_Scenarios_S34`
   -> `Ran 9`, `OK`; poi `<python> -m unittest Code.Dynamic_War_Manager.Source.Test.Test_Engagement_Resolver` -> `OK`
   (il numero e' quello di partenza + 1: annotarli entrambi).
2. `bash tools/ai/verifica.sh suite start` / `wait` -> atteso **`Ran 4982`**, **`OK (skipped=7)`**.
3. `bash tools/ai/verifica.sh confronto start` / `wait` -> atteso **`UNCHANGED (1203)`** e
   **`compared 1203 runs: IDENTICAL`**; `grep -E '^(CHANGED|NEW|MISSING)' .ai-run/confronto.log` non stampa nulla.

**Regole di fermata** (l'esecutore si ferma e riferisce, senza correggere da solo):
- una riga di §4.1 punto 4 non corrisponde, o il diff dell'Appendice A non si applica;
- un test fallisce, prima o dopo la modifica;
- `Ran` diverso da 4982 o `skipped` diverso da 7;
- il confronto non e' `IDENTICAL` (una sola riga CHANGED, NEW o MISSING e' fuori dall'atteso: la sonda e la prova
  sulla copia danno `IDENTICAL`).

### 4.7 Scelte minori lasciate all'esecutore (da elencare nel rapporto)

Nessuna sostanziale: il testo e' fissato dall'Appendice A. Se applica a mano, eventuali differenze di spaziatura o di
a-capo nei docstring (senza cambiare parole) vanno dichiarate.

### 4.8 Dopo l'esecutore (sessione principale, utente, `des-manual-writer`)

1. **Verifica** del rapporto secondo `CLAUDE.md` (diff, suite e confronto rieseguiti, confronto con §4.6), merge nel
   branch di lavoro.
2. **Fotografia**: nessuna nuova (confronto `IDENTICAL`, SP-2).
3. **Documenti** (sessione principale), righe a `9dde900d` [V grep, da riverificare]:
   - `Stato_Progetto_DES.md`: §1 (`:27-32`, "resta spenta la sola VA" e "Che cosa serve da te": accendere VA) e §2,
     riga `VA_ENGAGEMENT_ALTITUDE_BAND` (`:43`): stato "ACCESO dal <data>", nota "0 esecuzioni cambiate su 1203
     (agisce solo nelle varianti `_on` di S34); eliminazione dell'interruttore da decidere"; §3 decisione n. 2
     (`:60`) chiusa con rimando a questa Proposta e **correzione del prerequisito** (non era un prerequisito, §1.5;
     esito di Q-VA-2).
   - `F4_Differenze_Scenari.md`: sezione nuova in coda "VA — quota nel volume d'ingaggio (blocchi 2026-11-10; accesa
     il <data>)" con la forma di "BI accesa" (`:2898-2925`): **recupera la sezione mai scritta** dopo i blocchi (piano VA
     §6: 1009 identiche + 32 NEW di S34 al 2026-11-10, sonde V-0/V-1/V-2) e aggiunge l'accensione (sonda V-3 =
     `Rapporti/VA_Esecuzioni_Cambiate.md`: 1203 identiche, suite 4982 OK, nessuna fotografia nuova); limiti noti (piano
     VA §5.2, fire control di test non allineata: esito di Q-VA-2).
   - `Piano_Implementazione_Missione.md` §5: **riga nuova** VA (mai scritta), dopo la riga D-5 o S36, nella forma della
     riga BI (`:311`): "blocchi 1-2 FATTI 2026-11-10 (merge `6070fd33`, `2e4203fe`; S34-BAND 32 esecuzioni); ACCESA il
     <data> (`Proposta_VA_Accensione.md`: 0 esecuzioni cambiate su 1203, suite 4982 OK, nessuna fotografia nuova);
     interruttore ancora presente, pulizia da pianificare".
   - Memoria del progetto (solo la sessione principale con modello Claude).
4. **Manuale DES** (`des-manual-writer`, blocco separato). Punti trovati con `grep VA_ENGAGEMENT_ALTITUDE_BAND|spent|regola
   VA` [V a `9dde900d`; righe indicative, da riverificare]:
   - `05_Strato2_Risolutore_Ingaggio.md`: `:7-9` e `:26` (testate e "BI e VA erano spente"), `:34` (tabella delle
     regole), `:263`, `:278` (estensione `altitudes`), `:985-986` ("Questo vale a VA spenta (default)": il default
     cambia), `:1036`, `:1190`, `:3246` (titolo di §4.37 "interruttore ... spento") e `:3258`;
   - `07_Orchestratore_Session_Simulator.md:1489-1496` (tabella degli interruttori: default `True`);
   - `08_Supporto_Trasversale.md:460`;
   - `09_Validazione.md`: aggiornamento in testa, `:287` e `:1047` (S34: invariata, le varianti fissano lo stato),
     `:455` (riga di storia: aggiungere l'accensione, 1203 identiche), `:1126` (conteggio di `Test_Fire_Control`
     invariato; `TestEngagementAltitude` 15);
   - `10_Limiti_Estensioni_Divergenze.md`: aggiornamento in testa; `:17`; §9.1 "Quota nel volume d'ingaggio" `:558-562`
     ("Regola spenta di default, nessun codice di produzione la accende" -> accesa dal <data>, 0 cambiate); `:885`,
     `:991` (tabella di stato), `:1095-1103`;
   - `11a_Atlante_Risolutore.md`: `:630`, `:647-648` ("VA `False`"), `:1452`, `:1508-1509`, `:1588-1590`;
   - `02_Scopo_e_Motivazioni.md:5-9`, `Manuale_Motore_DES.md:8-21` (indice: nota di stato);
   - `Guida_Concettuale_DES.md:3016` ("la regola facoltativa, **spenta**") e `Guida_Concettuale_DES_Scaletta.md:877`,
     `:929` ("VA spenta", "Accendere o no le regole BI e VA").

### 4.9 Dimensione e stima

5 file, +27/-15 righe (diff dell'Appendice A), una sola riga eseguibile nel motore e un test di 3 righe. Lavoro
dell'esecutore: applicare il diff e le verifiche (~40-55 minuti di verifiche sulla VM osboxes, ~20 sul ProArt). Costo
[S]: con `oc-developer` dell'ordine di pochi decimi di dollaro (blocco unico, piccolo); con `des-developer` nessun costo
marginale.

---

## 5. Esito atteso del confronto con la fotografia (installata: 1203 esecuzioni, `402da00b`)

| Gruppo | Esecuzioni | Esito | Perche' |
|---|---|---|---|
| S34-BAND | 32 (16 `_off`, 16 `_on`) | identiche | ogni variante fissa l'interruttore (`run_variant`); le `_on` erano gia' accese |
| Unita' con la fire control dei registri e i tratti (S19, S19AD, S21R, S28-CLASS/ROE/ZONE, S31-VISUAL, S32-DWELL, S33-PASSES, S35-ADTGT, S36-*) | 268 | identiche | aerei alla quota di partenza: nessuna scelta d'arma, nessun ingresso nel volume e nessun rinvio diverso (§1.3: 0 su 1877 + 2343 + 1805 + 837) |
| Tutte le altre (fire control di test, area fire, orchestratore, VAL) | 903 | identiche | la fire control di test non dichiara `altitudes` e le sue armi non hanno portata ne' fascia (§1.5) |
| **Totale** | 1203 | **IDENTICAL: 1203 UNCHANGED, 0 CHANGED, 0 NEW, 0 MISSING** | `compared 1203 runs: IDENTICAL` |

Nessuna esecuzione nuova (nessuna unita' o variante aggiunta). Le 1203 esecuzioni sono identiche a quelle delle catture
`on` e `onplain` della sonda e della cattura sulla copia (§1.6).

---

## 6. Rischi e limiti

- **R-1 — La regola entra in campagna senza uno scenario "di default" che la eserciti.** Nella fotografia la regola
  agisce solo in S34 (con lo stato fissato a mano). Il primo effetto osservabile a default sara' in sessioni con rotte a
  quota variabile (decolli, salite, discese d'attacco): esiti diversi da oggi **sono attesi** li', non sono regressioni.
  Mitigazione: test della costante (Q-VA-3 (a)); per piu' copertura, Q-VA-2 (c) in futuro.
- **R-2 — Effetto sulle bombe.** Con le quote all'istante anche la quota di sgancio delle bombe (gittata e tempo di
  caduta, B6) diventa quella dell'istante della decisione (piano VA §5.1): in S34 `_on` cambia il tempo di volo delle
  Mk-82 (104 scelte di superficie diverse, §1.3). In campagna un bombardiere che sale o scende cambia la sua gittata
  anche senza difese aeree. E' voluto (una fisica, la quota vera), ma va saputo leggendo gli esiti.
- **R-3 — Memoizzazione della fire control.** Le chiavi includono le quote: con rotte a quota variabile la cache cresce
  e `rank_weapons`/`shot_spec_for` si ricalcolano piu' spesso (piano VA §5.1). Sulla fotografia le due catture a regola
  accesa durano 509-516 s su 4 processi; il confronto con lo stato spento non e' misurato e il costo in campagna non e'
  misurato.
- **R-4 — Limiti di modello invariati** (piano VA §5.2): prima arma con scorta senza ripiego per la portata; sfera ∩
  fascia come prima approssimazione dell'inviluppo (nessuna zona morta, nessuna portata ridotta a bassa quota);
  riferimento verticale relativo al tiratore o assoluto, senza terreno; rilevamento ancora sferico nel DES e cilindrico
  nel pianificatore (VA-5). I dati di fascia e tetto dei registri sono quelli dei registri (qualita' dei `max_height`
  delle armi d'aereo non verificata su fonti esterne).
- **R-5 — Fire control di test non allineata** (§1.5): le salve di test fuori dal cilindro del pianificatore restano
  nella fotografia; dichiarato, esito di Q-VA-2.
- **R-6 — Script di sonda storici** (`Sonde_Allineamento_Volumi/`, `Sonde_VA_Accensione/`): impostano l'interruttore
  in memoria; dopo l'accensione `on` non cambia nulla (aggiornare i LEGGIMI alla pulizia).
- **R-7 — Righe dei documenti** di §4.8 lette a `9dde900d`: da riverificare al momento dell'aggiornamento.

---

## 7. Per la pulizia (Proposta separata, dopo l'accensione; qui NON si esegue)

La Proposta di eliminazione di `VA_ENGAGEMENT_ALTITUDE_BAND` dovra' decidere (criterio dell'utente del 2026-11-08: un
interruttore si tiene solo se lo stato precedente e' un'alternativa valida):
1. **Se lo stato spento e' un'alternativa valida** (filtro di quota statico sulla quota di partenza): probabilmente no,
   e' il comportamento che VA corregge. Eliminandolo: via `self.altitude_band` e i rami `if not self.altitude_band` di
   `_band_of` (`:3468`) e `_altitudes_at` (`:3484`); i docstring "a VA spento" (`:3467`, `:3480`, `Fire_Control.py:94`,
   `:864`, `:906`, `ShotSpec` `:728`) e la sezione del docstring del modulo (`:151-173`).
2. **Varianti `_off` di S34** (`level_off`, `climb_off`, `descend_off`, `late_descend_off`: 16 esecuzioni nella
   fotografia): eliminarle (MISSING, fotografia nuova) o riscriverle; i test di S34 che le leggono
   (`test_climb_off_osa_fires_above_the_band`, `test_descend_off_osa_never_fires`, `test_late_descend_off_osa_never_fires`,
   e i confronti `level_off`/`level_on`).
3. **Test unitari a regola spenta**: `test_off_band_ignored_three_args_and_no_altitudes` (`:2413-2432`); il parametro
   `switch` di `TestEngagementAltitude._run`; `test_switch_is_on_by_default` (sparisce con la costante).
4. **Script di sonda storici** e loro LEGGIMI (R-6).
5. Se resta senza effetto nella fotografia fuori da S34, valutare insieme Q-VA-2 (c).

---

## Appendice A — Diff completo (verificato applicabile a `9dde900d` con `git apply --check`; provato sulla copia, §1.6)

```diff
--- a/Code/Dynamic_War_Manager/Source/Logic/Engagement_Resolver.py
+++ b/Code/Dynamic_War_Manager/Source/Logic/Engagement_Resolver.py
@@ -150,7 +150,8 @@
 
 ## Quota nel volume d'ingaggio (VA, 2026-11-10)
 
-`Proposta_Allineamento_Volumi_DES_Pianificatore.md`, interruttore `VA_ENGAGEMENT_ALTITUDE_BAND` (SPENTO). Acceso:
+`Proposta_Allineamento_Volumi_DES_Pianificatore.md`, interruttore `VA_ENGAGEMENT_ALTITUDE_BAND` (ACCESO di default dal
+2026-12-03, prima spento: `Proposta_VA_Accensione.md`). Acceso:
 
 1. la fire control che dichiara la keyword `altitudes` (introspezione, come `target_grounded`)
    riceve le quote di tiratore e bersaglio ALL'ISTANTE della decisione, ricavate dai tratti
@@ -624,15 +625,17 @@
 D5_DWELL_TIME = True
 
 # Quota nel volume d'ingaggio (Proposta_Allineamento_Volumi_DES_Pianificatore.md, VA), interruttore dedicato:
-#   * `VA_ENGAGEMENT_ALTITUDE_BAND` (SPENTO). Acceso: (1) la fire control che dichiara la keyword `altitudes`
-#     (introspezione, come `target_grounded`) riceve le quote di tiratore e bersaglio ALL'ISTANTE della decisione,
-#     ricavate dai tratti, invece di leggere la posizione di partenza degli asset (VA-2 (d)); (2) il controllo di portata
-#     vale nel tempo su sfera (max_range) ∩ fascia della ShotSpec: `min_altitude`/`max_altitude` RELATIVE al tiratore,
-#     `max_target_z` ASSOLUTA (VA-1, VA-3 (b)); (3) un bersaglio aereo fuori fascia all'istante della decisione non
-#     esaurisce il candidato se un'arma adatta entrera' in sfera ∩ fascia piu' tardi nella finestra d'ingaggio: la
-#     decisione e' rinviata a quell'istante (VA-2.1 (i)). Spento: chiamate, chiavi e istanti di prima. Nessuna
-#     estrazione nuova ne' spostata in nessuno dei due stati.
-VA_ENGAGEMENT_ALTITUDE_BAND = False
+#   * `VA_ENGAGEMENT_ALTITUDE_BAND` (ACCESO dalla decisione dell'utente del 2026-12-03; prima spento). Acceso: (1) la
+#     fire control che dichiara la keyword `altitudes` (introspezione, come `target_grounded`) riceve le quote di
+#     tiratore e bersaglio ALL'ISTANTE della decisione, ricavate dai tratti, invece di leggere la posizione di partenza
+#     degli asset (VA-2 (d)); (2) il controllo di portata vale nel tempo su sfera (max_range) ∩ fascia della ShotSpec:
+#     `min_altitude`/`max_altitude` RELATIVE al tiratore, `max_target_z` ASSOLUTA (VA-1, VA-3 (b)); (3) un bersaglio
+#     aereo fuori fascia all'istante della decisione non esaurisce il candidato se un'arma adatta entrera' in sfera ∩
+#     fascia piu' tardi nella finestra d'ingaggio: la decisione e' rinviata a quell'istante (VA-2.1 (i)). Spento:
+#     chiamate, chiavi e istanti di prima. Nessuna estrazione nuova ne' spostata in nessuno dei due stati. Acceso di
+#     default dopo la sonda di accensione (1203 esecuzioni identiche alla fotografia: la regola agisce solo nelle
+#     varianti `_on` di S34-BAND, che la accendono da sole; v. Rapporti/VA_Esecuzioni_Cambiate.md).
+VA_ENGAGEMENT_ALTITUDE_BAND = True
 
 # Domini di difesa aerea ammessi in `ShotSpec.intercept_domains` ('land' = intercettore non navale, 'naval' = nave).
 AD_DOMAINS = frozenset({'land', 'naval'})
--- a/Code/Dynamic_War_Manager/Source/Logic/Fire_Control.py
+++ b/Code/Dynamic_War_Manager/Source/Logic/Fire_Control.py
@@ -92,7 +92,8 @@
 mancanza di dato, stessa politica "None = non modellato" di munizioni e carburante).
 
 Il "la quota letta e' quindi quella di partenza" resta vero a VA SPENTO. Con
-`VA_ENGAGEMENT_ALTITUDE_BAND` acceso il risolutore passa le quote all'istante della decisione
+`VA_ENGAGEMENT_ALTITUDE_BAND` acceso (default dal 2026-12-03, prima spento: Proposta_VA_Accensione.md)
+il risolutore passa le quote all'istante della decisione
 (`altitudes`), e copia nella `ShotSpec` la fascia (armi di superficie) o il tetto (armi d'aereo)
 che verifica poi nel tempo (`Engagement_Resolver.engagement_intervals`).
 
--- a/Code/Dynamic_War_Manager/Source/Test/Scenario_Baseline.py
+++ b/Code/Dynamic_War_Manager/Source/Test/Scenario_Baseline.py
@@ -196,9 +196,12 @@
 
 ## Quota nel volume d'ingaggio (VA)
 
-La quota nel volume d'ingaggio (`Engagement_Resolver.VA_ENGAGEMENT_ALTITUDE_BAND`, SPENTO;
-`Proposta_Allineamento_Volumi_DES_Pianificatore.md`) non cambia le esecuzioni esistenti (interruttore spento).
-Aggiunge in coda l'unita' S34-BAND (8 varianti, 4 seed): 32 esecuzioni nuove; nessuna voce nuova nel riassunto.
+La quota nel volume d'ingaggio (`Engagement_Resolver.VA_ENGAGEMENT_ALTITUDE_BAND`, ora ACCESO di default, prima
+spento; `Proposta_Allineamento_Volumi_DES_Pianificatore.md`) aggiunge in coda l'unita' S34-BAND (8 varianti, 4 seed;
+ogni variante fissa da se' l'interruttore): 32 esecuzioni nuove; nessuna voce nuova nel riassunto. A interruttore spento
+non cambiava le esecuzioni esistenti; l'accensione del 2026-12-03 (`Proposta_VA_Accensione.md`, sonda in
+`Rapporti/VA_Esecuzioni_Cambiate.md`) non ne cambia nessuna: nelle altre unita' con la fire control dei registri gli
+aerei restano alla quota di partenza, e nessuna scelta d'arma, nessun istante di tiro e nessun rinvio cambia.
 
 ## Rilevamento per passaggio dopo la FP
 
--- a/Code/Dynamic_War_Manager/Source/Test/Test_Engagement_Resolver.py
+++ b/Code/Dynamic_War_Manager/Source/Test/Test_Engagement_Resolver.py
@@ -2340,6 +2340,10 @@
                 return ER.resolve_engagement(blue, red, windows, fire_control, _ScriptedRng([0.0] * 10),
                                              legs=legs, reaction_profile_for=_profiles({}, default=(2.0, 1.0)))
 
+    def test_switch_is_on_by_default(self):
+        """Acceso di default dal 2026-12-03 (Proposta_VA_Accensione.md); gli altri test fissano lo stato con `switch`."""
+        self.assertIs(ER.VA_ENGAGEMENT_ALTITUDE_BAND, True)
+
     def test_shotspec_altitude_validation(self):
         """min_altitude > max_altitude o un campo non numerico -> ValueError; default None accettati."""
         with self.assertRaises(ValueError):
--- a/Code/Dynamic_War_Manager/Source/Test/Test_Session_Scenarios_S34.py
+++ b/Code/Dynamic_War_Manager/Source/Test/Test_Session_Scenarios_S34.py
@@ -7,7 +7,8 @@
 SFERA di portata 3D ∩ FASCIA di quota relativa al tiratore, valutata nel tempo, e la fire control sceglie
 l'arma con le quote dell'istante della decisione (VA-2 (d)); un bersaglio fuori fascia all'istante ma che vi
 entrera' piu' tardi non esaurisce il candidato: la decisione si rinvia (VA-2.1 (i)). Spento, il filtro di
-quota resta STATICO sulla posizione di partenza degli asset.
+quota resta STATICO sulla posizione di partenza degli asset. L'interruttore e' acceso di default dal 2026-12-03
+(Proposta_VA_Accensione.md); ogni variante lo fissa da se' (`run_variant`), quindi il default non cambia S34.
 
 ## S34-BAND (`TestS34AltitudeBand`)
 
```
