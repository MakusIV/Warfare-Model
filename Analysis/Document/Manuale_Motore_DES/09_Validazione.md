# Capitolo 8 — Validazione

Harness e test: `Test/Scenario_Fixtures.py` (fabbrica di scenari, non un modulo di test:
il nome non inizia con `Test_`), `Test/Test_Session_Validation.py` (determinismo + agnosticismo
come test di contratto), `Test/Test_Session_Scenarios.py` (S1-S9), `Test/
Test_Session_Scenarios_S10_S18.py` (S10-S18), `Test/Test_Session_Scenarios_S19.py` e
`Test/Test_Session_Scenarios_S19_Air_Defence.py` (S19, S19AD), `Test/Test_Session_Scenarios_S20.py` (S20) e
`Test/Test_Session_Scenarios_S21.py` (S21, S21R), `Test/Test_Session_Scenarios_S22.py` ... `_S27.py` (S22-S27, §8.10),
`Test/Test_Session_Scenarios_S28.py` e `_S29.py` (S28, S29, §8.11), `Test/Test_Session_Scenarios_S30.py` (S30, §8.12),
`Test/Test_Session_Scenarios_S31.py` (S31, §8.13; dal 2026-11-04), `Test/Test_Session_Scenarios_S32.py` ... `_S35.py` (S32-DWELL, S33-PASSES, S34-BAND, S35-ADTGT, §8.14; dal 2026-11-06), `Test/Test_Session_Scenarios_S36.py` (S36-GRAZE, -CUT, -PASSES, -FAMILIES, -BAND, §8.14; dal 2026-11-18), più `Test/Test_EWR_Data.py` (radar EWR, §8.13), più lo strumento di non regressione `Test/Scenario_Baseline.py` (§8.7). Suite finale della Fase 7: **3371 test, OK
(skipped=5)** (wiki `decisions/virtual-session-engine-des`, sezione Fase 7). **Suite a `fa5fbf1e` (codice identico a quello di `dc53af99`): 4701 test, OK
(skipped=7)**, e **confronto con la fotografia: 986 esecuzioni IDENTICHE**: erano i numeri della verifica fatta dalla sessione principale al commit `dc53af99`
(messaggio del commit e Piano §5, riga F8-R), **riportati qui come dichiarati e NON rieseguiti** per questo aggiornamento; la fotografia di non regressione era
di **986 esecuzioni** a quel commit (§8.7, §8.12; ora 989, v. sotto; il file ha le chiavi `errors`/`meta`/`runs`).
**Aggiornamento 2026-10-29 (correzione del difetto 26, codice `be8559d7`): suite 4710 test, OK (skipped=7); confronto con la fotografia: 989 esecuzioni (986 IDENTICHE + 3 nuove,
`S30-ABSENT/S30-ABSENT-1..3`, 0 cambiate); fotografia di non regressione installata: 989 esecuzioni** (`643fff87`; contate sul file `Test/baseline/scenario_baseline.json`: `errors` vuoto, 989 chiavi in `runs`).
I numeri di suite e confronto sono quelli del rapporto `Rapporti/Rapporto_difetto26_des-developer.md` (`Ran 4710 tests in 549.779s`, `OK (skipped=7)`; `compared 989 runs`, `UNCHANGED (986)`), ottenuti dalla
sessione principale con `tools/ai/verifica.sh`, e **non sono stati rieseguiti** per questo aggiornamento (v. §8.12).
*(Suite a `fa5fbf1e`: 4701 test, 986 esecuzioni; a `dcedc541`: 4555 test, OK (skipped=7) e fotografia a 982 esecuzioni, `F4_Differenze_Scenari.md` sezione F7b; a `a784a9e7`: 4385 test, 918 esecuzioni.)*

**Aggiornamento 2026-11-04 (sensori: D-4c `37816355` e D-4b `cbc75634`; manuale riverificato a `b171f6a5`): suite 4742 test, OK (skipped=7); confronto con la fotografia: 1009 esecuzioni, IDENTICHE le 989 preesistenti, 0 cambiate,
20 nuove (`S31-VISUAL`) installate in `37816355`; il blocco B non aggiunge né cambia nessuna esecuzione; fotografia di non regressione: 1009 esecuzioni** (contate sul file `Test/baseline/scenario_baseline.json`: `errors` vuoto, 1009 chiavi in `runs`, di cui
20 `S31-VISUAL/...`). I numeri di suite e confronto sono quelli dei rapporti degli esecutori (`Rapporti/Rapporto_sensori_A_des-developer.md`: `Ran 4727 tests`, `OK (skipped=7)`, `UNCHANGED (989)` + 20 nuove; `Rapporti/Rapporto_sensori_B_oc-developer.md`:
`Ran 4742 tests`, `OK (skipped=7)`, `compared 1009 runs: IDENTICAL`) e l'ultima riga di `.ai-run/confronto.log` (`compared 1009 runs: IDENTICAL (474.2 s)`), **riportati come dichiarati e NON rieseguiti** per questo aggiornamento. Il blocco A porta
4710 → 4727 (+17 netti), il blocco B 4727 → 4742 (+15). Moduli di test nuovi `Test_Session_Scenarios_S31.py` e `Test_EWR_Data.py`; modificati `Test_Mobile.py`, `Test_Vehicle_Data.py`, `Test_Threat_AA_Factory.py` e `Scenario_Baseline.py` (v. §8.13).
*(Suite a `be8559d7`: 4710 test, 989 esecuzioni.)*

**Aggiornamento 2026-11-05 (blocco C della D-4b, siti EWR fissi, codice `efa8f353`; manuale riverificato a `f33902ba`): suite 4757 test, OK (skipped=7); confronto con la fotografia: 1009 esecuzioni, 1009 IDENTICHE, 0 cambiate, 0 nuove; fotografia di non regressione invariata a 1009 esecuzioni.** Il blocco porta 4742 → 4757 (**+15**, tutti in `Test_EWR_Data.py`: 15 → 30 test) e adatta **un** test esistente
(`TestSpeedEval.test_all_vehicles_speed_eval_positive` in `Test_Vehicle_Data.py`, che salta i record `fixed_site`: §8.13). I numeri sono quelli del rapporto `Rapporti/Rapporto_sensori_C_des-developer.md` (§6: `Ran 4757 tests in 1231.551s`, `OK (skipped=7)`, `compared 1009 runs: IDENTICAL (957.6 s)`, `grep -cE '^(CHANGED|NEW)'` = 0)
e della verifica della sessione principale, **riportati come dichiarati e NON rieseguiti** per questo aggiornamento. Nessuno scenario e nessuna unità della fotografia sono nuovi o cambiati.

**Aggiornamento 2026-11-13 (D-5, BI, VA, FP: quattro scenari nuovi, S32-S35; codice finale `a389cadb`, mergiato in `f46e3982`; fotografia `3b5edf49`): suite `Ran 4914` test, `OK (skipped=7)`; confronto con la fotografia: `UNCHANGED (1103)`, 0 cambiate; fotografia di non regressione installata: 1103 esecuzioni** (conteggio fatto per questo aggiornamento sul file `Test/baseline/scenario_baseline.json`: 1103 chiavi in `runs`, `errors` vuoto;
per unità: S32-DWELL 20, S33-PASSES 10, S34-BAND 32, S35-ADTGT 32; 1009 + 94 = 1103). I numeri di suite e confronto sono quelli dichiarati da `Proposta_FP_Pulizia_Interruttore.md` (§4.7-§4.8: valori *attesi*), dal messaggio del merge `f46e3982` (che li dà come **verificati dalla sessione principale su osboxes**: `Ran 4914`, `OK (skipped=7)`; `UNCHANGED (1103)`, 0 `CHANGED`, `compared 1103 runs: 10 difference lines` = le 10 `MISSING` di S33), da `F4_Differenze_Scenari.md` (sezioni BI e FP) e dagli altri messaggi dei commit di verifica (`git log`), **riportati come dichiarati e NON rieseguiti** per questo
aggiornamento. Il totale 4914 = 4919 − 5: la pulizia toglie 2 test da `Test_Engagement_Resolver` (373 → 371 eseguiti), 2 da `Test_Session_Scenarios_S33` (13 → 11: tolte le varianti `off` e `cas_off`) e 1 da `Test_Session_Simulator` (170 → 169) — ripartizione ricavata da `Proposta_FP_Pulizia_Interruttore.md` §4.7 e dal rapporto della pulizia, **non** ricontata sul codice precedente. Il passo da 4757 a 4914 test e da 1009 a 1103 esecuzioni è in §8.14 (cronologia) e nella tabella di §8.7 (righe D-5, BI, VA, FP). **Cambia solo la «forma» della suite**: i quattro scenari nuovi sono in coda alla tabella `UNITS` di `Scenario_Baseline` (nomi stabili) e **nessun scenario preesistente cambia con gli interruttori spenti**; la FP, accesa il 2026-11-12, cambiò **44** esecuzioni di S13, S14, S21, S24-ORBIT,
S26-BINGO e S28-CLASS (fotografia di 1113, F4), tutte per FP-3 (a) e tutte già nella fotografia di oggi.

**Aggiornamento 2026-11-18 (DW-9 rivista e D-5 accesa di default; codice `a99bb3d4`): suite `Ran 4925`, `OK (skipped=7)`; confronto con la fotografia: 1103 esecuzioni IDENTICHE; fotografia invariata a 1103.** I numeri sono quelli dichiarati dal messaggio del commit `a99bb3d4` e da `Rapporti/Sonde_Dwell_D5/LEGGIMI.md`, **riportati come dichiarati e NON rieseguiti** per questo aggiornamento. Il passo da 4914 a 4925 è di **+11 test** (ricavato dal confronto dei file di test fra `a389cadb` e `HEAD`: **10** nel modulo nuovo `Test/Test_Dwell_Data.py`, **1** in `Test/Test_Threat_AA_Factory.py`, `test_sam_detection_threat_carries_the_search_dwell`; gli altri test toccati cambiano contenuto ma non numero: `test_switch_is_off_by_default` diventa `test_switch_is_on_by_default` in `Test_Engagement_Resolver.py`, `test_records_without_dwell_give_none` in `Test_Mobile.py` usa Chain-Home e Mammut, `Test_EWR_Data.py` ha i 13 valori nuovi; il totale 4925 non l'ho ricontato). **Nessuno scenario è nuovo o cambiato** (le esecuzioni restano 1103): le sonde S-4 (tre passate: valori raccomandati, estremi minimi, estremi massimi delle bande) e S-5 (interruttore acceso sul codice committato) hanno dato 1103 IDENTICHE ciascuna. **Limite**: la fotografia **non mette alla prova la legge con i dwell reali**: delle 93 chiamate con `g < 1` registrate dalla S-5, 77 hanno `g = 0` con Pd già 0 (bersaglio fuori portata) e 16 sono di S32 con un dwell di prova da 600 s; con i dwell reali (1-12 s) `g = 1`. La legge è coperta dai test dedicati (S32, S33, `TestDwellFactor`, `TestDwellTimeInTheResolver`, `Test_Dwell_Data`), non da esecuzioni fotografate con permanenza breve (§8.14, capitolo 4 §4.36).

**Aggiornamento 2026-11-18 (serie S36, permanenza breve con i dwell reali; codice `ff84e2a4`, branch `analysis/dce-dcs-persistence`): suite `Ran 4961`, `OK (skipped=7)`; confronto completo con la fotografia installata: 1103 IDENTICHE + 116 NEW, 0 CHANGED, 0 MISSING; la fotografia nuova da 1219 esecuzioni NON era ancora installata il 2026-11-18** (la installa solo l'utente, dopo aver letto le 116; **installata il 2026-11-19**, `fdb78b86`: aggiornamento seguente). Il limite scritto qui sopra («la fotografia non mette alla prova la legge con i dwell reali») è **coperto da S36 per le sole cinque famiglie di geometrie provate**, non dappertutto (§8.14, «S36»). Stato verificato **il 2026-11-18, per questo aggiornamento** (**superato** dall'installazione del 2026-11-19, aggiornamento seguente): il file `Test/baseline/scenario_baseline.json` ha **1103 chiavi in `runs`, `errors` vuoto, nessuna chiave `S36-*`** e nessuna voce `detections` (letto con `json`); `Scenario_Baseline.UNITS` contiene le cinque unità S36 in coda (`:444-454`) e `DETECTION_UNITS` (`:458`) le nomina; il passo di suite 4925 → 4961 è di **+36 test**, contati sul codice con `ast` (metodi `test_` per classe): **29** nel modulo nuovo `Test_Session_Scenarios_S36.py`, **2** in `Test_Dwell_Data.py` (classe `TestDwellOfTwoSensorRecord`, 10 → 12) e **5** in `Test_Threat_AA_Factory.py` (classe `TestDetectionMetricsWithRegistryDwell`, 61 → 66; il 10 e il 61 precedenti sono contati con lo stesso `ast` sui file di `a99bb3d4`, estratti con `git show`); la somma 29 + 2 + 5 = 36 coincide con 4961 − 4925. I numeri di **suite e confronto completo** (`Ran 4961` in 603,2 s, `OK (skipped=7)`; `UNCHANGED (1103)`, `compared 1219 runs: 116 difference lines`, 510,9 s) sono quelli **dichiarati da `F4_Differenze_Scenari.md`** (sezione S36, «Verificato il 2026-11-18 … `tools/ai/verifica.sh`»), confermati dall'ultima riga di `.ai-run/confronto.log` (`compared 1219 runs: 116 difference lines (510.9 s)`; il log tiene solo il riepilogo, non le righe `NEW`): **non rieseguiti** per questo aggiornamento. Il conteggio per unità (S36-GRAZE 16, -CUT 8, -PASSES 16, -FAMILIES 28, -BAND 48) l'ho ricavato dalla tabella `UNITS` (varianti per unità × 4 semi) e coincide con F4. **Nessuna riga del motore cambia**: `git diff a99bb3d4 HEAD -- Code` tocca solo sette file sotto `Test/` (`Scenario_Baseline.py`, `Scenario_Fixtures.py`, `Test_Dwell_Data.py`, `Test_Session_Scenarios_S32.py`, `_S33.py`, `_S36.py`, `Test_Threat_AA_Factory.py`; i docstring di S32, S33 e `declare_dwell` sono solo allineati alla DW-9). **Novità dello strumento**: la voce `detections` nel riassunto, **solo per le unità di `DETECTION_UNITS`** (§8.7).

**Aggiornamento 2026-11-19 (fotografia da 1219 esecuzioni INSTALLATA; commit `fdb78b86`; nessuna riga di motore, test o scenario cambia).** Su richiesta dell'utente, dopo la lettura delle 116 esecuzioni `NEW` (`F4_Differenze_Scenari.md`, sezione S36), `Test/baseline/scenario_baseline.json` è stato **sostituito** con la cattura da **1219 esecuzioni** (1103 + 116 della serie S36): `git show --stat fdb78b86` dà un solo file toccato, `scenario_baseline.json`, 26156 righe aggiunte (commit del 2026-11-19 20:20). La cattura è quella del **2026-11-18**, su codice con la D-5 accesa (`ef8f657e`); dopo di allora nel motore sono cambiati solo commenti e docstring (verificato per questo aggiornamento: `git diff ef8f657e fdb78b86 --stat -- Code` tocca, fuori da `Test/`, il solo `Logic/Engagement_Resolver.py` — 19 righe, tutte di commento o docstring — e il file della fotografia; le altre modifiche sono sotto `Test/`). Il confronto di verifica fatto dopo l'installazione ha dato `UNCHANGED (1219)`, `compared 1219 runs: IDENTICAL` in 518,4 s sul ProArt, 0 righe `CHANGED`/`NEW`: numero **dichiarato** da chi ha eseguito `tools/ai/verifica.sh`, **non rieseguito** per questo aggiornamento. **Letto per questo aggiornamento** (con `python3 -I` e `json` sul file): **1219 chiavi in `runs`, `errors` vuoto, `meta` = `{'filter': None, 'format': 1, 'round_digits': 6}`**; le chiavi `S36-*` sono **116** (S36-BAND 48, S36-FAMILIES 28, S36-GRAZE 16, S36-PASSES 16, S36-CUT 8, come in F4) e **116 esecuzioni hanno la voce `detections`**, cioè esattamente le S36 (le altre 1103 non la registrano, §8.7). Da oggi il confronto completo si fa contro 1219 e il conteggio «1103» vale solo come storia (tabella sotto). **Le conclusioni di merito non cambiano**: «identiche» dice che il codice committato riproduce la fotografia, non che la fotografia sia la verità; il limite delle esecuzioni che non registrano i rilevamenti (le 1103 preesistenti) resta.

**Aggiornamento 2026-12-04 (regola VA ACCESA di default; codice `5140d5e8`, merge `08c87ff1`; nessuna fotografia nuova; suite `Ran 4982`).** `Engagement_Resolver.VA_ENGAGEMENT_ALTITUDE_BAND` è **`True`** di default (`Logic/Engagement_Resolver.py:638`; `Proposta_VA_Accensione.md`, decisioni Q-VA-1 = A, Q-VA-2 = (a), Q-VA-3 = (a); capitolo 4 §4.37). **Confronto con la fotografia installata da 1203 (`402da00b`): `IDENTICAL`, 1203 identiche, 0 cambiate, 0 nuove, 0 mancanti**; la fotografia **resta** `402da00b`. Perché zero (Proposta §1.2-§1.3, sonda in `Rapporti/VA_Esecuzioni_Cambiate.md`): fuori da S34 la regola entra in gioco nelle unità con la fire control dei registri e i tratti, ma lì gli aerei volano alla quota di partenza, quindi le scelte d'arma con le quote dell'istante, gli ingressi nel volume con fascia o tetto e i tentativi di rinvio finiscono come a regola spenta; nelle altre unità la fire control di test non dichiara `altitudes` e le sue armi non hanno portata né fascia; **S34-BAND** non cambia perché ogni variante fissa da sé l'interruttore (`run_variant`, `Test/Test_Session_Scenarios_S34.py:89-105`), quindi le `_on` erano già accese. **Suite `Ran 4982`, `OK (skipped=7)`** (4981 + 1): test nuovo `TestEngagementAltitude.test_switch_is_on_by_default` (`Test/Test_Engagement_Resolver.py:2343`), che protegge il default (prima dell'accensione nessun test lo asseriva, Proposta §1.4). Numeri di suite e confronto **dichiarati** dalla Proposta, dal messaggio di `5140d5e8` e dal merge, verificati dalla sessione principale, **non rieseguiti** per questo aggiornamento. L'allineamento delle armi di test (portata e fascia) **non era un prerequisito** dell'accensione ed è un lavoro indipendente (Proposta §1.5). L'interruttore resta nel codice; la sua eliminazione (con le varianti `_off` di S34) sarà una Proposta separata (Proposta §7).

**Aggiornamento 2026-12-03 (regola BI SENZA INTERRUTTORE; codice `a9b0d30a`, merge `93d0967b`; fotografia nuova da 1203 installata dall'utente `402da00b`; suite `Ran 4981`).** L'interruttore `BI_AD_TARGET_RULE` è **eliminato** (`Proposta_BI_Pulizia_Interruttore.md`, decisioni Q-BP-1 = A, Q-BP-2 = (a), Q-BP-3 = (a)): la regola BI si applica sempre (capitolo 4 §4.24). **Confronto con la fotografia da 1219 (`1b1d8251`)**: `UNCHANGED (1203)`, **16 `MISSING`** (le varianti `_off` di S35-ADTGT, semi 0-3), 0 `CHANGED`, 0 `NEW` (messaggi di `a9b0d30a` e del merge `93d0967b`: numeri **dichiarati**, verificati dalla sessione principale, **non rieseguiti** qui). **Fotografia nuova** `402da00b` (2026-12-03, installata dall'utente dalla cattura di `verifica.sh`): letto per questo aggiornamento con `python3 -I` e `json` sul file, **1203 chiavi in `runs`, `errors` vuoto, stessi `meta`, 116 esecuzioni con `detections` (le S36), 16 chiavi `S35-ADTGT` (le 4 varianti `_on` × 4 semi), 24 `S19AD`**. **Suite `Ran 4981`, `OK (skipped=7)`** (dichiarato; 4981 = 4991 − 12 + 2, conteggio della Proposta §4.6): `Test_Engagement_Resolver.TestAirDefenceTargetRule` da 11 a **9** test (tolti `test_switch_is_on_by_default` e `test_switch_off_empty_domains_are_stopped_as_before`, gli altri rinominati senza `switch_on`); `Test_Session_Scenarios_S19_Air_Defence.py` da 14 a **10** (tolta `TestS19AdTargetRule`, 4 test, e la funzione `run_variant_with_results`; l'asserzione «nessun `InterceptionEvent`» è passata a `test_rear_tor_does_not_intercept_mavericks`); `Test_Session_Scenarios_S35.py` da 16 a **12**: `TestS35AirDefenceTargets` da 16 a **10** (tolti i 6 test che leggevano le varianti `_off`) più la classe nuova **`TestS35L1UnseenLauncher`** (`:290`, **2 test, fuori dalla fotografia**: la regola L1 con un lanciatore dentro la zona non rilevato, armi ammesse dalla BI, `BLIND_FACTOR = 0.0` **valore di test**, `:97`; §8.14 «S35-ADTGT»). `Scenario_Baseline.UNITS`: la riga S35-ADTGT elenca ora le sole 4 varianti `_on` (nomi invariati, `_by_occurrence`). Il paragrafo seguente (2026-12-01) è storia: lo stato «BI spenta» non esiste più.

**Aggiornamento 2026-12-01 (regola BI ACCESA di default; codice `b7a76cb2`; fotografia nuova da 1219 installata dall'utente `1b1d8251`; suite `Ran 4991`).** `Engagement_Resolver.BI_AD_TARGET_RULE` era `True` (accensione `b03e611e`, merge `b7a76cb2`, `Proposta_BI_Accensione.md`; l'interruttore esiste ancora). **Fotografia:** contate sul file (`git show 1b1d8251:` e `1b1d8251^:` sul percorso della fotografia, 2026-12-01) **1219 chiavi in `runs` come prima, `errors` vuoto, stessi `meta`, 116 esecuzioni con `detections`; cambiano esattamente 7 esecuzioni**, tutte `S19AD`: `S19-0..5/tor_rear` e `S19-4/tor_forward_ifv_only` (nessuna `NEW`/`MISSING`; 1212 identiche). Il confronto dell'esecutore contro la fotografia precedente dava `UNCHANGED (1212)` e `compared 1219 runs: 154 difference lines`, 7 righe `CHANGED`, identiche alla sonda della sessione principale (`Rapporti/BI_Esecuzioni_Cambiate.md`, `Rapporti/Rapporto_BI_Accensione_des-developer.md`: numeri **dichiarati**, **non rieseguiti** per questo aggiornamento del manuale). **Suite `Ran 4991`, `OK (skipped=7)`**: **conteggio invariato**; i test cambiano così. (1) `Test_Engagement_Resolver.TestAirDefenceTargetRule.test_switch_is_off_by_default` diventa `test_switch_is_on_by_default` (`assertIs(..., True)`). (2) In `Test_Session_Scenarios_S19_Air_Defence.py`, `TestS19AirDefenceAllocation.test_rear_tor_intercepts_standoff_launches` è sostituito da **`test_rear_tor_does_not_intercept_mavericks`** (per seme: lanci oltre i 12 km, 0 intercettazioni del Tor, colpi del Tor > 0); la premessa del seme `S19-4` e `test_in_s19_4_the_tor_intercepts_the_launcher_it_had_not_seen` sono **spostate** in **`TestS19AdTargetRule`**, che ora ha **4 test** e tre sessioni (S19-0 Tor arretrato a BI spenta e accesa; S19-4 Tor avanzato a BI spenta, prodotta dalla funzione di modulo nuova `run_variant_with_results`), tutte con l'interruttore fissato da `patch.object` e **fuori dalla fotografia** (la classe non è in `UNITS`; così le 24 esecuzioni S19AD fotografate sono quelle a default). (3) S35 non cambia: ogni variante fissa l'interruttore da sé. (4) Solo docstring in `Scenario_Baseline.py` (`UNITS` invariato). Capitoli toccati: 8 (§8.6, §8.7, §8.14 «S35-ADTGT»). **Nota sulla copertura:** con la BI accesa ogni Maverick è escluso **prima** della L1, quindi la L1 con armi dei registri resta esercitata a BI spenta dalle varianti `naval_maverick_off` di S35 e dai due test di `TestS19AdTargetRule`, e dai test unitari `TestL1ImmediateTarget`.

**Aggiornamento 2026-11-25 (regola L1 rivista senza interruttore; codice `bbaa61c1`; fotografia da 1219 installata `79e500e9`; suite `Ran 4991`, confronto `IDENTICAL` 1219).** Storia in quattro passi. (1) **Blocchi 1-3** (`a1559ad9`, interruttore `L1_IMMEDIATE_TARGET_RULE` spento: suite `Ran 5005`, confronto 1219 identiche). (2) **Sonda del blocco 4** (`ae98b03d`, interruttore acceso in memoria) e **accensione** (`3bd4058b`, 2026-11-25): la fotografia di allora (`a910dc15`, 1219) non coincideva più con l'esito del codice, **6 esecuzioni cambiate, 1213 identiche, 0 `NEW`, 0 `MISSING`** — `S16/S16-3`, `S19AD/S19-4/tor_forward_ifv_only`, `S35-ADTGT/S35-ADTGT-0..3/naval_maverick_off` —, **tutte con più intercettazioni e meno perdite per il difensore** (capitolo 4 §4.24; `Rapporti/L1_Esecuzioni_Cambiate.md`). (3) **Fotografia nuova da 1219** installata dall'utente (`79e500e9`, 2026-11-25): confronto `IDENTICAL`. (4) **Pulizia dell'interruttore** (`Proposta_L1_Pulizia_Interruttore.md`): blocchi A `13046d5f` (test di scenario), B `b0e3f813` (test unitari), C `436a0ef0` (codice del risolutore), verifica `85c7b8cc`, merge `bbaa61c1`; **suite `Ran 4991` test, `OK (skipped=7)`; confronto con la fotografia `IDENTICAL` su 1219 esecuzioni, 0 `CHANGED`/`NEW`/`MISSING`** (`Rapporti/Rapporto_L1_Pulizia_des-developer.md`, riga di verifica finale; verificati dalla sessione principale secondo il messaggio del merge; **non rieseguiti** per questo aggiornamento del manuale). 4991 = 5005 − 14 (rapporto): il motore non cambia esiti, cambiano solo i test. **Test rimasti per la L1:** `TestL1ImmediateTarget` in `Test_Engagement_Resolver.py` (zona per arma, rilevamento, portata e scorta, ROE, bordo, dato mancante, nessuna estrazione, interazione con la BI; ha assorbito i casi della vecchia `TestLauncherInsideInterceptionZone`, **eliminata**), `TestInterceptorEnvelopes` in `Test_Mobile.py`, e due test di scenario dentro classi preesistenti, **non** classi separate: il seme `S19-4` in `TestS19AirDefenceAllocation` (`Test_Session_Scenarios_S19_Air_Defence.py`) e il test 13 di `TestS35AirDefenceTargets` (`Test_Session_Scenarios_S35.py`). **Tolte:** `TestS16L1Revised`, `TestS19AdL1ImmediateTarget`, `TestS35L1Revised` (fuori fotografia, con l'interruttore fissato con `patch.object`) e `TestLauncherInsideInterceptionZone`. **Nessuna delle 1219 esecuzioni esercita il ramo «bersaglio immediato dentro la zona dell'arma = non si intercetta»**: la regola rivista non esclude nessuna delle 414 coppie valutate; il ramo è coperto solo dai test unitari (limite in capitolo 9 §9.1, «Regola L1 rivista»).

**Aggiornamento 2026-11-20 (Pd al bordo della portata ricalibrata e ACCESA, PB; codice `fd2af921`; fotografia nuova da 1219 INSTALLATA, `a910dc15`).** Per la prima volta dopo la FP (2026-11-12) **la fotografia cambia per una regola del motore**, non per scenari nuovi. `Engagement_Resolver.PD_EDGE_RECALIBRATION` è `True` (capitolo 4 §4.2): la Pd al bordo della portata vale **0,2** (**stima senza fonte**, decisione dell'utente) invece di 0,5. **Fotografia**: 1219 esecuzioni anche prima e dopo; **716 cambiate, 503 identiche, 0 nuove, 0 mancanti** rispetto alla precedente (contate confrontando i due file, v. §8.7 e la riga «PB» della tabella dei confronti); `UNCHANGED (1219)` contro la nuova. **Suite**: `Ran 4973`, `OK (skipped=7)`, **dichiarato** dal messaggio di `fd2af921` (+12 sui 4961 di `ff84e2a4`: `TestPdEdgeRecalibration` 10 test, `TestPdEdgeOnGraze` 1, un test del pianificatore, `test_pd_edge_switch_follows_the_des_law`); il solo log della suite presente in `.ai-run/` è del 2026-11-19 (interruttore spento). Non rieseguiti per questo aggiornamento. **Test e scenari toccati**: (1) `Test_Engagement_Resolver.TestPdEdgeRecalibration` (`:190`, 10 test: acceso di default, valore ricalibrato minore del vecchio, legge e raggio con i due stati, valore non valido, stesse estrazioni con Pd minore, rilevamento più tardo; i valori attesi si leggono da `ER`, mai copie a mano); (2) `Test_Air_Route_Manager.test_pd_edge_switch_follows_the_des_law` (`:2049`): la metrica del pianificatore segue l'interruttore (PB-3); (3) `TestPdEdgeOnGraze` (`Test_Session_Scenarios_S36.py:883`, fuori da `UNITS`: S36-GRAZE con l'interruttore spento e acceso, stesse estrazioni, Pd minore, nessun rilevamento in più, rilevamento non più precoce); (4) **fissati a spento per la PB-6 (A)**: la classe base di `Test_Session_Simulator.py` (`:164`: `patch.object(ER, 'PD_EDGE_RECALIBRATION', False)`, commento «premessa tarata con p = 0,5: test di orchestrazione, non di rilevamento»; quindi anche le **15 esecuzioni `ORC-*`** della fotografia) e `TestS23GroundHold.setUpClass` (`Test_Session_Scenarios_S23.py:413`, le **21 esecuzioni `S23-HOLD`**: la premessa di sosta è tarata con p = 0,5; con 0,2 la sonda del blocco 2 dava, nel test `test_the_halted_tank_is_engaged_during_the_hold`, una frazione 0,375 sotto la soglia `MIN_FIRING_FRACTION = 0,5`); (5) **premessa riscritta per la PB-6 (B)**: `TestS36Graze.test_same_draws_and_no_extra_detection` (§8.14 «S36»). **Docstring da completare, segnalato e non toccato** (codice di test): `Test/Test_Session_Scenarios_S22.py:30` dice «Pd ~0,59 a 4 km»; vale con `p` = 0,5 (circa 0,34 con 0,2, calcolo non rieseguito): andrebbe completato con «(con p = 0,5)» (capitolo 9 §9.1 «Pd sul bordo della portata»). **Che cosa NON dimostra la fotografia nuova**: le esecuzioni `ORC-*` e `S23-HOLD` restano a 0,5 per costruzione, quindi **non provano la nuova legge**; i test della legge sono quelli unitari e `TestPdEdgeOnGraze`. **Le 716 sono lette, non spiegate una per una**: `Rapporti/PB_Esecuzioni_Cambiate.md` (R1, quadro per famiglie, scritto sul codice `598af98e` con 752 cambiate) e `Rapporti/PB_R3_Campione_Esecuzioni.md` (R3, 20 esecuzioni scelte a mano, **non un campione casuale**: serve a vedere i meccanismi, non a stimare frequenze); l'effetto sull'esito **non ha segno sistematico**.

**Aggiornamento rispetto alla stesura iniziale**: le estensioni successive alla Fase 7 (selezione
arma dai registri, nebbia di guerra, scorta per modello d'arma, cannone di bordo, finestre di
rilascio delle bombe, volumi di rilevamento/intercettazione distinti, pianificatore d'attacco —
v. capitolo 4 §4.16-4.20 e capitolo 7 §7.6-7.9) hanno portato la suite a **3645 test, OK
(skipped=5)** al commit `6754bf1c` (2026-09-27), tutte nello stesso harness di questo capitolo. **Aggiornamento a `533cd1f5`** (2026-10-05): la suite è a
**3922 test, OK (skipped=7)** (messaggio del commit `533cd1f5`), con le estensioni del 2026-09-28/30 (soglia
di rottura stocastica, E(N), RWR, A6, dottrina di tiro, R-INT) e le fasi F0-F3 della Missione; i moduli di
test nuovi e le classi aggiunte sono elencati in §8.8. **Aggiornamento a `fa5fbf1e`** (2026-10-23): la suite è a **4701 test, OK (skipped=7)** (4555 → 4619 con la F8a, → 4640 con la F8b, → 4699 con la F8c, → 4701 con i due test che la sessione principale ha aggiunto a S30 alla chiusura della F8c, `3fb25089`; la F8-R, di soli dati, non aggiunge
test; i totali sono quelli dei messaggi di commit, di `F4_Differenze_Scenari.md` sezione F8 e del Piano §5, **non rieseguiti**), con la fase F8 della Missione (validatore di
sessione, esito per la campagna, prontezza, conduttore di campagna, posizione persistente); **un solo scenario nuovo, S30** (§8.12), quattro moduli di test
nuovi (`Test_Campaign_Types`, `Test_Session_Validator`, `Test_Readiness`, `Test_Session_Campaign`) e il test intermittente `testCalcFightResult` reso
riproducibile con un seme fisso. **Aggiornamento a `dcedc541`** (2026-10-20): la suite è a **4555 test, OK (skipped=7)** (4385 → 4489 con la F7a, → 4490 con la
correzione dei dati A-10C, → 4555 con la F7b), con la fase F7 della Missione (regole d'ingaggio di missione e fuoco su
posizione); due scenari nuovi (S28, S29, §8.11), S19AD migrato dai filtri di test alle regole di missione e un modulo di test nuovo,
`Test/Test_Area_Fire.py` (49 test). **Aggiornamento a `a784a9e7`** (2026-10-18): la suite è a **4385 test, OK (skipped=7)** (`F4_Differenze_Scenari.md`,
sezione G5, verificata dall'utente il 2026-10-18; i totali intermedi sono in §8.10), con le fasi F5 (presenza, attese,
`grounded` nel tempo), F6 (carburante per tratto, criteri di fine, bingo) e i passi G1-G5 del modello di bingo (riserva di
disimpegno, soglia e albero, consumo in ingaggio, episodi, ri-pianificazione, uscita di scena); sei scenari nuovi (S22-S27,
§8.10) e S5 portato a otto varianti. Il processo di non regressione (§8.7) è lo stesso. **Aggiornamento a `84a47670`** (2026-10-11): la suite è a
**4039 test, OK** (messaggio del commit `af2efbe6`, F4c; i commit di F4b, `a4d8acf0`, e della F4a, `951b0ee2`,
dichiaravano 3951 e 3929, con 7 test saltati; l'ultimo messaggio non ripete il numero dei saltati), con la fase
F4 della Missione (missione come unità d'ingaggio, dominio di coordinamento, difesa di salva per dominio,
postura continua), la riprogettazione dei test S3 e S5 e tre scenari nuovi (S20, S21, S21R: §8.9); i moduli e
le classi aggiunte sono in §8.8. Fra
i moduli di test aggiunti dall'aggiornamento a `6754bf1c` (2026-09-27): `Test/Test_Aircraft_Weapon_Data.py` (classe
`TestBombsReleaseField`, campo `release` del registro bombe), `Test/Test_Fire_Control.py`
(`TestFireControlOnboardGun`, cannone di bordo candidato; `TestFireControlBombRelease`, gittata e
tempo di caduta dalla balistica), `Test/Test_Air_Route_Manager.py` e
`Test/Test_Threat_AA_Factory.py` (volumi di rilevamento/intercettazione distinti,
`TestDetectionAndInterceptionVolumes`, `TestBuildDetectionThreat`, `TestBuildAirDefenseThreats`),
`Test/Test_Military.py` (`test_air_detection_threats_*`), e il nuovo
`Test/Test_Weapon_Delivery.py` (balistica e pianificazione del profilo d'attacco, classi
`TestReleaseWindows`/`TestBallistics`/`TestBombEngagementEstimate`/`TestPlanFeasibility`/
`TestPlanGeometry`/`TestPlanThreats`/`TestExposureRule`/`TestTransitAndRealAssets`).

## 8.1 `Test/Scenario_Fixtures.py` — la fabbrica di scenari

Costruisce con **oggetti reali** gli ingredienti comuni agli scenari: nessuna logica del motore
è duplicata (niente Pd, salve, danno, carburante) — ogni numero di un esito viene da
`Session_Simulator.run_session` e dai moduli che chiama (`Test/Scenario_Fixtures.py:1-11`).

Fornisce (`:13-43`): asset reali dai registri (`make_vehicle`, `make_aircraft`, `make_ship`, con
id sempre esplicito — `Asset.__init__` genererebbe altrimenti un suffisso casuale); forze
(`make_force`, `add_assets`, `build_force`); infrastrutture reali (`make_infrastructure`,
`make_structure`: `Production`/`Storage`/`Transport`/`Urban`, costruibili solo dal 2026-09-23 dopo
la correzione di 5 bug preesistenti nei loro costruttori, v. §8.4); rotte
(`straight_route`, `route_for`, `routes_for`, `:549-617`); **missioni** (`missions_for`, `:710-792`, dal
2026-10-05, v. sotto); un `fire_control` di riferimento (`make_fire_control`, §8.2);
esecuzione (`run(...)`, `Scenario.run(session_id)`, `combined_arms_scenario()`); letture
dell'esito (`losses_of`, `damage_by_source`, ...).

### Migrazione alle missioni (fase F3, 2026-10-05, `Test/Scenario_Fixtures.py:99-130`)

Dopo che `run_session` ha perso `routes`/`starts`/`speeds` (capitolo 6 §6.1), **ogni asset che prima riceveva
una rotta è ora asset di una `Mission`**; gli asset fermi (difese, siti SAM, blocchi in posizione) non sono
missioni: dalla fase F4c restano nella forza del loro blocco con la **postura continua** (unità di superficie
in difesa, tiro invariato; un *aereo* senza missione è a terra, ruolo `'parked'` della tabella di fuoco, sotto).
`missions_for(force, points, mission_type=..., target=...)` riproduce **esattamente** la geometria di
`routes_for`:

- una missione = asset di **un** blocco e di **un** dominio sulla stessa geometria. In F3 la velocità sugli
  archi divideva anche le missioni (in un blocco misto, es. carri M1A2 + M2 Bradley, i due modelli procedevano a
  velocità diverse e diventavano **due missioni dello stesso blocco**); **dalla F4a vale la regola A**
  (capitolo 6 §6.10): `missions_for` riunisce gli asset che differiscono *solo* per velocità in una missione la
  cui rotta di riferimento ha, tratto per tratto, la velocità **minima** fra quelle dei suoi asset
  (`_slowest_reference`, `Test/Scenario_Fixtures.py:683-699`). Gli offset di formazione sono quelli di F3 (la
  velocità non entra nell'offset): la geometria non cambia, cambia solo la velocità degli asset più veloci, che
  procedono al passo del più lento. Chi vuole velocità diverse chiama `missions_for` più volte con `only=`
  (missioni separate). Restano divisi in più missioni i blocchi con tipi di missione diversi (S7, S18, S19) o
  con geometria non riducibile a un offset (S19AD standoff: formazione rigida con virata);
- dentro una missione la rotta di riferimento è quella del primo asset (per id) e gli altri hanno l'offset di
  formazione che riproduce la loro rotta traslata; l'offset è accettato solo se `Mission_Adapter.asset_route`
  ridà gli **stessi punti** (confronto esatto), altrimenti l'asset ha una missione propria (succede con
  rotte che cambiano direzione: una traslata rigida non è un offset nella terna di marcia, capitolo 6 §6.10);
- **semplificazione di scenario dichiarata**: le rotte aeree degli scenari partono in volo (`start_mode` AIR) e
  finiscono sull'obiettivo o oltre, **senza rientro in base**; per non indebolire la validazione di `Mission`
  (D2.c: una missione aerea finisce con `LAND`) l'ultimo punto ha ruolo `LAND`. Il rientro vero (RTB) è delle
  fasi F5-F6.

Anche `Scenario` ha ora `missions` al posto di `routes` (`routes` resta come proprietà di sola lettura
derivata, `:1006-1009`) e `run(...)` accetta `missions=` (`:944-951`).

**Aggiunte della F4** (`Test/Scenario_Fixtures.py`):

- **ruolo `'parked'`** (`PARKED_ROLE`, `:852`; `role_of(asset, roles, grounded=False)`, `:855`): un aereo a terra
  è un bersaglio di superficie come `'structure'` (lo colpiscono `'ground'`, `'artillery'`, `'air'`, `'strike'`;
  mai `'sam'`, `'aaa'`, `'fighter'`, `'sead'`) e non spara mai. `make_fire_control` dichiara il parametro
  `target_grounded` (`:922`, nella funzione interna `fire_control`), quindi `role_of` lo classifica `'parked'` solo quando il risolutore glielo dice
  (capitolo 4 §4.4, §4.30);
- **letture dell'esito per forze d'ingaggio**: `force_outcome(outcome, force_id)` (`:1071`) accetta un `mission_id`
  o l'id di un blocco con **una sola** forza d'ingaggio che ha combattuto, e solleva `ValueError` per un blocco con
  più missioni in combattimento (l'esito del blocco non è unico: chiedere quello della missione);
  `engagement_blocks(outcome)` (`:1092`) restituisce per ogni ingaggio i **blocchi** coinvolti (dal `block_id`
  degli esiti, con gli stessi valori attesi di prima della F4b) e `engagement_forces(outcome)` (`:1103`) gli id
  delle forze d'ingaggio (missioni). Le verifiche di struttura "quali blocchi combattono nello stesso ingaggio"
  leggono i blocchi, quelle sugli id di forza le missioni.

### Sensori dichiarati di test — lacuna dei registri documentata (`:45-58`)

I registri **non** dichiarano alcun sensore in modo `'ground'` per carri, corazzati e artiglieria
(portate nulle in tutti i record `Tank`/`Armored`/`Artillery_Semovent` di `Vehicle_Data`), né per le navi
(*corretto il 2026-11-20; la frase originale diceva «nessun sensore `ground`» senza eccezioni*): dei **79 veicoli**
dei registri **4** hanno un TVD in modo `'ground'` (Strela-1-9P31, MIM-72G Chaparral, 9K35 Strela-10, M6 Linebacker:
tutti `SAM_Small`, 8-12 km di `acquisition_range`, `Asset/Vehicle_Data.py:4070`, `:4135`, `:4262`, `:4456`), e le
**23 navi** hanno `'ground': (False, {})` (nessuna capacità) ma il radar in modo `'sea'` (`Asset/Ship_Data.py`). Con i soli registri, due forze terrestri di
carri, corazzati o artiglieria **non si vedono mai**: è un dato mancante, non un errore
del motore (`Mobile.detection_range` lo dichiara esplicitamente), ma oggi nessun chiamante di
produzione lo compensa. Per gli scenari si usa quindi un sensore dichiarato di test
(`declare_sensor`), un'iniezione esplicita e visibile in ogni scenario — non un'alterazione
silenziosa dei registri. **Dalla D-5** esiste un meccanismo analogo per il periodo di rivisita: `declare_dwell(asset, {modo: secondi})` (`:306`) dichiara sull'istanza un `dwell_time_s` **di test** (non un dato) e delega al registro per gli altri modi; solleva `ValueError` per un modo fuori da `DETECTION_MODES` o un valore non positivo. **Il suo scopo è cambiato con la DW-9 (2026-11-18)**: la frase «nessun tiratore del registro ha dati di scansione», che il manuale riportava fin qui (dal docstring della funzione, a sua volta aggiornato in `e824d9eb`), **non è più vera**, perché i registri dichiarano `dwell_time_s` per 53 modelli (capitolo 4 §4.36). Oggi `declare_dwell` serve a **provare la legge con un periodo diverso da quello del registro**: i valori di prova di S32 (30 e 600 s), la stima di 2 s di S33 e, in S36, gli estremi della banda di incertezza (`Test_Session_Scenarios_S36.py:139`, `:758`); un asset senza dichiarazione legge il dwell del registro. Lo usano S32, S33 e S36 (§8.14).

### `fire_control` di riferimento — una tabella di ruoli, non la selezione dell'arma (`:59-90`)

`make_fire_control` classifica tiratore e bersaglio in un **ruolo** (`'air'`, `'sea'`, `'sam'`/
`'aaa'`, `'artillery'`, `'ground'`, `'logistic'`, `'structure'`, più i ruoli di missione imposti
per id: `'fighter'`, `'strike'`, `'sead'`) e consulta una tabella `(ruolo tiratore, ruolo
bersaglio) -> ShotSpec | None`. Le `ShotSpec` sono **costanti di test dichiarate**, di ordine di
grandezza plausibile ma **non calibrate e non prese da una fonte**: gli scenari ne verificano
l'effetto qualitativo (chi perde di più, cosa accade prima), mai un numero assoluto.

## 8.2 Determinismo (`Test/Test_Session_Validation.py:72-131`)

`TestDeterminism` verifica su `combined_arms_scenario()` (la composizione di S1): stesso
`SessionOrder` + forze ricostruite identiche (stessi id, precondizione verificata
esplicitamente) → `SessionOutcome` identico, campo per campo e come oggetto intero (le dataclass
sono frozen e comparabili), **e** stato reale degli asset dopo l'applicazione identico
(`health`, `ammunition`, `fuel`). Accompagnato dal controllo di **non vacuità**: un `session_id`
diverso (quindi un seed diverso) deve cambiare gli eventi prodotti ma **non** la struttura
deterministica (le stesse componenti di forze in contatto, che dipendono solo dalla geometria,
non dal seed) — altrimenti l'uguaglianza del primo test potrebbe dipendere da un motore che
ignora il seed anziché da un motore davvero deterministico.

## 8.3 Agnosticismo come test di contratto (`Test/Test_Session_Validation.py:1-47`, `:134-375`)

Il vincolo "core indifferente al simulatore" (capitolo 1, §1.4) si formula come "cancellando
l'adapter DCS la campagna deve continuare a girare". A questo commit **non esiste alcun adapter
DCS** nell'albero Python: non c'è nulla da rimuovere. Il test è quindi un test di **contratto**,
in due parti:

**(a) Strutturale** (`TestAgnosticContractStructure`, `:188-237`): verificato con
`typing.get_type_hints` + AST-check, non a runtime. **Esteso nella fase F3** (§2.9 del capitolo 2):
`Operation`, `MissionOutcome` e `AssetMissionOutcome` sono fra i tipi della catena delle porte (**dalla F8b anche `OperationOutcome`**, una riga in più
nell'elenco `_PORT_TYPES`, `:141-143`, che è l'**unico** cambio di codice a questo modulo di test dalla F7, oltre a un commento); gli enum di
dominio e i mapping sono tipi ammessi; la `Mission` è accettata come foglia composta (porta `DataType.Route`
e `AttackProfile`) e coperta da `Test_Mission_Types`, ma i **nomi dei campi** di tutti i tipi di
`Command/Mission_Types` sono comunque controllati contro il lessico del simulatore:

- ogni campo delle porte (`SessionOrder`, `SessionOutcome`, `ForceOutcome`, `DamageEvent`,
  `AmmunitionEvent`, `InterceptionEvent`, `FuelEvent`) è di tipo atomico (str/float/int/bool/None)
  o composto solo di tipi atomici e tipi della catena stessa (Union/tuple/mapping ricorsivamente,
  `_type_is_domain`, `:165-185`);
- nessun nome di campo contiene lessico del simulatore (`dcs`, `miz`, `unitid`, `unitname`,
  `groupid`, `groupname`, `airdrome`, `dictkey`, `missiontime`, `modeltime`, `lua` —
  `_SIMULATOR_WORDS`, `:155-156`);
- ogni campo `time`/`t_*` è `float` (mai un orologio del simulatore);
- i moduli del motore (`Session_Types`, `Session_Simulator`, `Engagement_Resolver`,
  `Contact_Scheduler`, `Damage_Model`, `Fuel_Model`, `Session_Rng`) non importano `lupa`,
  `zipfile`, `minizip`, né nulla con `'dcs'` nel nome, e non chiamano `timer.getTime`
  (l'orologio nativo di DCS/Lua).

**(b) Funzionale end-to-end** (`TestAgnosticEndToEnd`, `:262-375`): l'intera catena gira con dati
costruiti **solo** in Python (nessun `.miz`, nessun `dcs_unit_data`) e produce un
`SessionOutcome` completo (ingaggi, danni, munizioni, carburante tutti presenti); ogni id
presente nell'esito è un id di dominio noto (di blocco, di missione — i `mission_id` sono id di dominio
dalla F4b — o di asset costruiti dal core), mai un id di missione del simulatore; i campi controllati sono
`target_id`, `source_id`, `asset_id`, `force_id` e, dalla F4b, `block_id`; ogni `time` cade dentro `[t_start, t_end]` della sessione. Una
mini-campagna di **tre sessioni consecutive** sulle stesse forze verifica che lo stato passa solo
attraverso gli asset mutati (nessuno stato nascosto fuori dagli asset). Limite annotato nel test
stesso (`:281-287`): `run_session` non aggiorna `asset.position` a fine rotta (nessun movimento
fisico, v. capitolo 6 §6.5) — nelle sessioni successive le forze ripartono dalle posizioni
iniziali; non conta per verificare la concatenazione di salute/munizioni/carburante. **Dalla F8c il commento dice**
che il limite resta *per chi chiama `run_session` direttamente* e che la persistenza della posizione è del conduttore di campagna
(`Logic/Session_Campaign`, scenario S30, §8.12): la mini-campagna `VAL-agn` e S11 non sono cambiate (restano 982 esecuzioni identiche, §8.7), perché
`run_session` non muta la posizione.

**Effetto della F4c sulla mini-campagna** (`F4_Differenze_Scenari.md`, sezione F4c): la seconda e la terza
sessione sono *senza missioni*, quindi i 2 A-10C di Blue-CAS, che prima restavano fermi **in volo** nella
posizione iniziale (x = −60 km, 3000 m) e sparavano, dalla F4c sono a terra (decisione 1) e non sparano più:
`S7-agn-2` passa da 2 colpi di Blue-CAS a 0 e Red-Line da `DISENGAGED` a `HELD`, `S7-agn-3` da 2 colpi a 0 e da 3
asset distrutti di Red-Line a 2. Sono le uniche due esecuzioni della fotografia con aerei fuori missione; l'utente
ha scelto di accettare il cambio (l'alternativa, dare a Blue-CAS una missione nelle sessioni 2-3, avrebbe
snaturato il test "senza missioni, forze ferme"). I test di `TestAgnosticEndToEnd` verificano la concatenazione
dello stato, non gli esiti, e passano.

Quando l'adapter DCS esisterà, questo stesso test diventerà eseguibile alla lettera; fino ad
allora è il suo equivalente verificabile (`Test/Test_Session_Validation.py:44-47`).

## 8.4 La batteria di scenari S1-S36 (S32-S36 in dettaglio in §8.14)

Origine: S1-S5 adattano le composizioni di forza dei documenti Lanchester ingeriti (**senza i
loro numeri**: solo composizione e domanda, v. wiki
`decisions/soglie-disingaggio-e-attrito-aggregato` §P3); S6-S11 sono definiti per questo
progetto per colmare le lacune di dominio/meccanismo che S1-S5 non toccano (navale, bersagli
non-militari, scala, fog-of-war, soglia di disingaggio, confine sessione DCS/sintetica); S12-S18
estendono la batteria (richiesta esplicita dell'utente) legandola alla classificazione reale di
`Block`/`mil_category` del progetto (C2, FARP, impianto `Production`, installazione navale,
prossimità `Urban`, scala gerarchica, rete `Transport` multi-nodo).

| Scenario | Classe di test | Cosa esercita |
|---|---|---|
| **S1** | `TestS1CombinedArmsWithCAS` | Armi combinate con CAS: corazzati+meccanizzati (con/senza A-10C) contro meccanizzata+artiglieria+AAA/VSHORAD in difesa. Verifica che il CAS sposti l'esito verso l'attaccante e che senza CAS prevalga la difesa. |
| **S2** | `TestS2PreliminarySEAD` | Missione SEAD prima dell'attacco principale contro un sito SAM (Buk). Due sessioni concatenate sugli stessi seed: senza SEAD lo strike attraversa il SAM intatto, con SEAD la seconda sessione eredita lo stato mutato dalla prima (test di concatenazione fra sessioni). |
| **S3** | `TestS3StealthVersusMass` | Pochi caccia "stealth" (4) contro molti convenzionali (8 F-15C), stesso modello per isolare il meccanismo: `detection_factor` degrada la Pd contro un bersaglio Blue. 20 repliche. **Riprogettato l'11 ottobre 2026** (§8.9): senza stealth si confronta la *frazione* di aerei persi, con stealth la differenza assoluta a coppie con una soglia statistica di 3 errori standard, e il rapporto di scambio migliora con lo stealth. |
| **S4** | `TestS4SAMAsThirdComponent` | Scontro terra-terra con un sito SAM (terza forza, `extra_forces`) che interviene contro il CAS di un lato. Verifica che il SAM riduca l'efficacia del CAS ed entri nello stesso ingaggio dello scontro terrestre. |
| **S5** | `TestS5DeepInterdictionThreeLayers` | Missione aerea profonda (4 F-15E) contro un bersaglio composito dietro 3 strati di difesa (lungo, medio, punto) su una rotta di 950 km. Verifica che gli strati ingaggino in ordine geometrico e che la missione raggiunga il bersaglio o sia fermata prima. 12 repliche, tre varianti (dottrina di default, ad oltranza, **«formazione resistente»**); **riprogettato l'11 ottobre 2026** (§8.9); **dal G4a/G4b otto varianti** (con la base aerea, episodi e uscita di scena spenti: §8.10). |
| **S6** | `TestS6CarrierGroupVersusCoastalDefence` | Gruppo da battaglia navale (CVN+CG+DDG) contro litorale difeso da terra e da mare. Esercita la fusione di finestre di contatto di dominio misto (aereo-veicolo, aereo-nave, nave-veicolo) nella stessa timeline. |
| **S7** | `TestS7LogisticInterdiction` | Attacco aereo contro un bersaglio **non militare** (`Block` generico `category='Logistic'`) con scorta di caccia. Verifica che il bersaglio non spari/intercetti mai ma riceva comunque un `ForceOutcome` e danno reale. |
| **S8** | `TestS8MultiFrontScale` | Decine di blocchi su più fronti (40 blocchi, 240 asset) — test di **scala**, non di correttezza tattica. Verifica che la potatura gerarchica scarti la maggioranza delle coppie in modo conservativo e che la sessione completi entro un limite di tempo. |
| **S9** | `TestS9PartialFogOfWar` | Stessa composizione di S1, con `detection_factor` degradato per il lato Blue. **Gap documentato**: il fog-of-war reale del progetto (`Region`/`Tactical_Analysis`, `recon_cp_snapshot`) non è collegato al motore di sessione — questo scenario esercita solo il punto di iniezione geometrico, non l'informazione C2 (v. capitolo 9). |
| **S10** | `TestS10DisengagementThreshold` | Scenario minimo costruito apposta: verifica che la dottrina di default (erosione 0.30, shock 0.20) faccia scattare `DISENGAGED` sia per erosione cumulata sia per shock di una singola salva, a metà di un ingaggio già in corso. |
| **S11** | `TestS11SessionBoundary` | Confine fra due `SessionOrder` consecutive sulle stesse istanze di forza: non è un test di combattimento, è il test end-to-end del contratto porte (v. anche §8.3). |
| **S12** | `TestS12C2Decapitation` | Colpo mirato contro un nodo C2 isolato (`mil_category='Command_&_Control_C2'`) con presidio minimo, più una forza di controllo lontana e fuori portata (verifica dell'isolamento). |
| **S13** | `TestS13ForwardFARPInterdiction` | Missione aerea contro un FARP: `Block` a composizione eterogenea (strutture — piazzole/elicotteri parcheggiati, serbatoio — più veicoli AD e di supporto). |
| **S14** | `TestS14StrategicBombingOfProduction` | Bombardamento di una centrale elettrica (`Production` reale, `sub_category='Power_Plant'`), non una `Military`. Verifica il ramo bersaglio-logistico del `fire_control` di riferimento. |
| **S15** | `TestS15UrbanProximityROEContract` | Una `Military` accanto a un'area `Urban` — test di **contratto**, non di modello: dimostra che un `fire_control` esterno può implementare una politica di non-ingaggio selettiva (ROE), non che il motore ha un modello di danno collaterale (non ce l'ha). |
| **S16** | `TestS16NavalInstallation` | Missione aeronavale contro un porto militare con navi ormeggiate (`Ship` senza rotta, ferme) e difesa costiera minima. |
| **S17** | `TestS17HierarchicalScaleSweep` | La composizione di S1 (senza CAS) ripetuta alle taglie gerarchiche di `MILITARY_CATEGORY['Ground_Base']` (Company→Division), con asset per Block scalati. Parametrizzazione, non scenario narrativo: verifica che il motore si risolva senza errori a ogni taglia. |
| **S18** | `TestS18TransportNetworkInterdiction` | Missione aerea scortata contro **più nodi fissi** di una rete `Transport` (ferrovia, rete elettrica, strada) lungo una rotta, con una CAP avversaria in pattugliamento. |
| **S19** | `TestS19RegistryFireControl` | Sessione con la `fire_control` **dei registri** (`make_registry_fire_control`, capitolo 4 §4.16) invece della tabella a ruoli: 2 A-10C, 2 F-16C CAP e 1 B-52H in transito a 3000 m su una difesa rossa (Buk, Strela-10, Shilka, 2 BMP-2); dottrina ad oltranza. Verifica riproducibilità, armi reali del registro del tiratore, solo armi con righe aeree sugli aerei e mai SAM/AAM sulla superficie, filtro di quota (l'AZP-23, tetto 1500 m, non colpisce aerei a 3000 m), fuoco prodotto, controllo di portata. |
| **S19AD** | `TestS19AirDefenceAllocation` | Allocazione della difesa aerea fra intercettazione e tiro sul lanciatore (A6, capitolo 4 §4.24): 3 BMP-2 con una difesa a corto raggio, 1-4 A-10C con i soli AGM-65D (**dalla F7a** per *arma designata* e *bersaglio ristretto*, non più per filtri di test, §8.6), quattro varianti (Strela-10 in sorvolo, Strela-10 in standoff, Tor arretrato, Tor avanzato). Esito qualitativo, mai numerico. **Dal 2026-12-01, con la BI accesa di default, il Tor non ferma più nessun Maverick** (7 esecuzioni cambiate, §8.6); dal 2026-12-03 la regola è senza interruttore e i casi a BI spenta (`TestS19AdTargetRule`) sono stati tolti. Nella variante standoff i 4 A-10C sono 4 missioni dello stesso blocco: dalla F4b+ condividono ripartizione del fuoco e saturazione nel dominio (test `test_standoff_missions_share_the_fire`, §8.9). |
| **S20** | `TestS20TwoMissionsOfOneBlock` | Due missioni dello stesso blocco ingaggiano e disingaggiano separatamente (F4b, capitolo 4 §4.27): la composizione di S1 senza CAS, con Blue-Armor in due missioni d'attacco sulla stessa rotta ('Blue-Armor:Tanks', 3 M1A2; 'Blue-Armor:IFV', 2 M2) contro la stessa linea Red; variante 'single' con una sola missione. 6 seed (§8.9). |
| **S21** | `TestS21ParkedAircraftStrike` | Attacco a una base con aerei parcheggiati (F4c, capitolo 4 §4.30), tabella a ruoli: Red-Airbase (4 MiG-29S sul piazzale, Strela-10, Shilka, nessuna missione) contro Blue-Strike (4 F-16C in missione Strike, sorvolo a 3000 m); variante di controllo senza aerei. 8 seed (§8.9). |
| **S21R** | `TestS21RParkedAircraftRegistry` | Come S21 con la `fire_control` dei **registri**: Red-Apron (4 MiG-29S a terra, un blocco di soli bersagli passivi) + Red-AD (Strela-10 + Shilka) contro 2 A-10C 'Maverick/Gun CAS'. 6 seed (§8.9). |
| **S22** | `TestS22E1FinishedMissionStaysEngageable`, `TestS22E3LateDepartureIsPresent`, `TestS22AircraftOnTheGround` | Presenza fuori dalla rotta (F5-B): unità di terra ferme dopo l'arrivo e prima della partenza, aerei a terra fino al decollo e dopo l'atterraggio su una base vera (capitolo 6 §6.15). 72 esecuzioni (§8.10). |
| **S23** | `TestS23CapOrbit`, `TestS23GroundHold`, `TestS23TotPerMission` | Azione WAIT (orbita di una CAP, sosta di un carro), **TOT per missione** nella stessa Operazione, ETA effettive (F5-C, capitolo 6 §6.16). 80 esecuzioni (§8.10). |
| **S24** | `TestS24DryTank`, `TestS24DryAircraft`, `TestS24OrbitExhaustion` | Carburante per tratto, esaurimento a monte, planata e perdita dell'aereo a secco (F6-A, capitolo 6 §6.17). 88 esecuzioni (§8.10). |
| **S25** | `TestS25Winchester`, `TestS25MaxDuration`, `TestS25DestroyedPosture`, `TestS25DamageThreshold`, `TestS25TargetDestroyed` | Criteri di fine attività, stato di missione, postura `destroyed` (F6-B1, capitolo 6 §6.18). 112 esecuzioni (§8.10). |
| **S26** | `TestS26Bingo` | Il bingo nel modello finale G1-G4 e la controprova di ogni interruttore (capitolo 6 §6.19-6.20). 96 esecuzioni (§8.10). |
| **S27** | `TestS27DoubleEngagement` | Doppio ingaggio dello stesso aereo: due consumi d'ingaggio, ri-pianificazione dopo ciascun episodio, bingo dopo il secondo con rientro sulla base alternativa (G5). 40 esecuzioni (§8.10). |
| **S28** | `TestS28RulesOfEngagement`, `TestS28WeaponPolicyByMissionType`, `TestS28ZoneDesignation` | Regole d'ingaggio di missione (F7a, capitolo 4 §4.32-4.33): ROE e armi designate (S28-ROE), politica d'armi per tipo di missione (S28-CLASS), designazione geometrica (S28-ZONE). 52 esecuzioni (§8.11). |
| **S29** | `TestS29AreaFire` | Fuoco su posizione (F7b, capitolo 6 §6.23): un'artiglieria spara sulla posizione stimata dove i blu erano. 12 esecuzioni (§8.11). |
| **S30** | `TestS30CampaignSequence` | Ciclo di campagna (F8c, capitolo 6 §6.24-6.27): quattro sessioni disgiunte condotte da `run_campaign_session`, senza contatti: posizione ripresa, asset non pronto escluso dal validatore, riparazione in corso e poi conclusa, riarmo e rifornimento a fine turnaround. 4 esecuzioni (§8.12). |
| **S30-ABSENT** | `TestS30AbsentForce` | Una forza **assente** da una sessione conserva i propri record di prontezza (difetto 26, capitolo 6 §6.26): stesse forze di S30-CAMPAIGN, tre sessioni, la 2 senza `Blue-Mech`; nello stesso file `Test_Session_Scenarios_S30.py`. 3 esecuzioni (§8.12). |
| **S31-VISUAL** | `TestS31VisualSensor` (più `TestS31VisualSensorRanges`, unitaria e fuori dalla fotografia) | Sensore visivo di ripiego di ZSU-57-2 e M163-VADS (D-4c, capitolo 3 §3.5, capitolo 7 §7.12): una difesa aerea a vista, quattro A-10C, cinque varianti (`zsu`, `zsu_off`, `vads_low`, `vads_low_off`, `vads_high`) con l'interruttore `D4C_VISUAL_SENSOR` acceso o spento. 20 esecuzioni (§8.13). |
| **S32-DWELL** | `TestS32DwellTime` | Permanenza nel volume (D-5, capitolo 4 §4.36): ZSU-57-2 con periodo di rivisita dichiarato di test, 5 varianti (`off`, `long`, `short`, `ewr_off`, `ewr_on`) con `D5_DWELL_TIME` spento o acceso (patch esplicita in ogni variante; dal 2026-11-18 il default è acceso). 20 esecuzioni (§8.14). |
| **S33-PASSES** | `TestS33DetectionPerPass` | Un'estrazione di rilevamento per passaggio nel volume proprio (FP, capitolo 4 §4.35, con D-5 accesa): 2 varianti (`on` rientro, `cas_on` CAS) × 5 semi. 10 esecuzioni (§8.14). |
| **S34-BAND** | `TestS34AltitudeBand` | Quota nel volume d'ingaggio (VA, capitolo 4 §4.37): un 9A33-Osa contro 4 A-10C con quattro profili di quota, `VA_ENGAGEMENT_ALTITUDE_BAND` spento/acceso, fissato da ogni variante (il default, acceso dal 2026-12-03, non cambia S34). 32 esecuzioni (§8.14). |
| **S35-ADTGT** | `TestS35AirDefenceTargets` | Bersagli intercettabili dalle difese aeree (BI, capitolo 4 §4.24): quattro geometrie (varianti `_on`: `land_tactical_on`, `land_cruise_on`, `naval_on`, `naval_maverick_on`) × 4 semi, con la regola BI sempre attiva. **16 esecuzioni** (§8.14). Fino al 2026-12-03 anche le 4 varianti `_off` a interruttore spento (32 esecuzioni), tolte con l'interruttore. |
| **S36-GRAZE** | `TestS36Graze` | Permanenza **breve** con i dwell **reali** (D-5, capitolo 4 §4.36), leva A, passaggio radente: una ZSU-57-2 (vista 6 km, dwell 3,2 s [S]) e quattro A-10C a 3000 m con scostamenti laterali per permanenze di 1,6 / 2,88 / 3,52 / 6,4 s (`g` = 0,5 / 0,9 / 1,1 / 2,0); varianti `off`, `on`, `band_min`, `band_max`. 16 esecuzioni (§8.14). |
| **S36-CUT** | `TestS36WindowCut` | Leva B, taglio della finestra a fine sessione: stessa ZSU, sessione di 120 s, tre A-10C che entrano 1 / 3 / 10 s prima della fine; varianti `off`, `on`. 8 esecuzioni (§8.14). |
| **S36-PASSES** | `TestS36PassJoin` | Unione FP-10 di due passaggi brevi (1 s ciascuno) con uscita di 1 s (`join`, ≤ dwell) o 5 s (`split`); varianti `join_off`, `join_on`, `split_off`, `split_on`. 16 esecuzioni (§8.14). |
| **S36-FAMILIES** | `TestS36Families` | Leva C e sei famiglie di sensori: Strela-10, Tor, Buk, S-300PS, P-37, FFG-46 con permanenza pari a metà del dwell del registro (`g` = 0,5) e un E-3A (osservatore mobile) contro un MiG-29S; sette varianti, D-5 accesa. 28 esecuzioni (§8.14). |
| **S36-BAND** | `TestS36Band` | Estremi della banda di incertezza: le sei famiglie a terra e in mare con il dwell dichiarato (`declare_dwell`) al `min` e al `max` della banda (valori di prova); 12 varianti. 48 esecuzioni (§8.14). |

Tutti gli scenari condividono la stessa regola: si prende la composizione delle forze e la
domanda che pongono, mai coefficienti o esiti numerici precalcolati — per S6-S19 la domanda è
"il meccanismo X del motore si comporta correttamente", non un risultato storico o di dominio da
riprodurre (wiki `decisions/soglie-disingaggio-e-attrito-aggregato` §P3).

## 8.5 Bug trovati durante la Fase 7

Cinque bug preesistenti, mai istanziati con successo in produzione (zero rischio di regressione),
corretti durante la costruzione della batteria S12-S18: costruttori rotti da sempre di
`Transport`/`Storage`/`Urban`/`Production`/`Structure`, e `Block.set_asset` che rifiutava ogni
sottoclasse di `Asset` (confrontava il nome classe esatto invece di usare `isinstance`) — wiki
`decisions/virtual-session-engine-des`, sezione Fase 7.

## 8.6 Scenari modificati o aggiunti dopo `6754bf1c`

- **S19** (`Test_Session_Scenarios_S19.py`, 7 test, `:119-174`): era già nella batteria ma non descritto nelle
  stesure precedenti del manuale; dalla F3 le rotte degli aerei sono tre missioni dello stesso blocco
  (CAS, scorta, bombardamento: tre modelli a velocità diverse), con bersagli `group_target`. **Dalla F4b**
  ciascuna è una forza d'ingaggio: la missione di Strike, un solo B-52H, è `DESTROYED` alla prima perdita
  (`S19-2/run`: prima il blocco di 5 aerei restava `HELD`), e gli esiti di forza hanno il `mission_id` come
  `force_id` (capitolo 4 §4.27).
- **S19AD** (`Test_Session_Scenarios_S19_Air_Defence.py`, commit `aedd7fa5`): scenario **persistente** della
  riproduzione della proposta SAM (`Proposta_Regole_Allocazione_SAM.md` §1.1 e §7.8). Sette test
  (classe `TestS19AirDefenceAllocation`, `:126-213` a `aedd7fa5`; `:155-278` a `b7a76cb2`, ancora sette test: dal 2026-12-01 due sono cambiati, v. sotto): i Maverick sono lanciati; lo Strela non intercetta mai (regola D); lo Strela spara i
  missili agli aerei in sorvolo e li conserva in standoff; **le quattro missioni dello standoff si dividono il
  fuoco** (`test_standoff_missions_share_the_fire`, F4b+: 8-10 Maverick lanciati e Red-Line distrutta, Strela
  compreso, in tutti e 6 i seed; senza il dominio di coordinamento erano 16 e lo Strela restava in piedi);
  il Tor arretrato intercetta lanci da fuori zona; il Tor avanzato spara ai lanciatori (con la regola L1 rivista, dal 2026-11-25, intercetta anche 2 colpi del seme `S19-4`, il cui lanciatore non aveva ancora rilevato al lancio: `test_in_s19_4_the_tor_intercepts_the_launcher_it_had_not_seen`, allora di `TestS19AirDefenceAllocation`; capitolo 4 §4.24). **Queste due frasi sono storia** (valevano a BI spenta, stato eliminato il 2026-12-03): con la regola BI i Maverick non sono bersagli di una difesa terrestre, quindi **il Tor arretrato non intercetta nulla** (in `TestS19AirDefenceAllocation`, `:130` a `a9b0d30a`, il test `test_rear_tor_intercepts_standoff_launches` è sostituito dal 2026-12-01 da `test_rear_tor_does_not_intercept_mavericks`, `:213`: in ogni seme lanci oltre i 12 km, 0 intercettazioni del Tor, nessun `InterceptionEvent` (dal 2026-12-03), colpi del Tor > 0) e **il Tor avanzato non ferma i colpi di `cas1`** (la parte sulle intercettazioni di `test_forward_tor_engages_launchers_and_intercepts_only_unseen_ones`, `:225`, è vera a vuoto, dichiarato nel docstring, che rimanda al caso non vuoto `Test_Session_Scenarios_S35.TestS35L1UnseenLauncher`); il test del seme `S19-4` e la sua premessa, passati il 2026-12-01 a `TestS19AdTargetRule`, sono stati **tolti** il 2026-12-03 (v. sotto). **Fino a `a784a9e7` due stand-in di A4**
  (filtro armi per missione, rimandato alla F7): `maverick_only_fire_control` (l'A-10C usa solo AGM-65D, altrimenti il
  criterio Pk/costo sceglierebbe la Mk-82AIR, non intercettabile) e `ifv_only` (gli aerei attaccano solo i BMP-2).
  **La F7a li ha sostituiti con le regole di missione** (`9f87a3ad`): la fire control è `make_registry_fire_control()`, le missioni CAS
  hanno `weapons=('AGM-65D',)` (`F.missions_for(weapons=)`) e le varianti `_ifv_only` il bersaglio `GROUP` 'Red-Line' ristretto ai 3
  BMP-2 (`Target.asset_ids`) con la ROE `only_designated` (`F.missions_for(rules=)`); nomi delle varianti invariati e **24
  esecuzioni su 24 identiche** alla fotografia (§8.11). Dopo la migrazione la classe `TestS19MissionRulesReplaceTheTestFilters` (3 test)
  prova che nessun aereo spara un'arma diversa dal Maverick, che le varianti `_ifv_only` non tirano su `ad0` e che con tutta la linea
  designata (ROE di default) `ad0` torna bersaglio. **Il file ha ora 10 test** (`TestS19AirDefenceAllocation` 7, `TestS19MissionRulesReplaceTheTestFilters` 3). *Storia:* dalla BI (2026-11-08) al 2026-12-03 lo stesso file aveva la classe `TestS19AdTargetRule` (`:319` a `b7a76cb2`; `:253` a `fd2af921`; 2 test fino al 2026-12-01, poi 4), fuori dalla fotografia, con l'interruttore fissato da `patch.object`: a `BI_AD_TARGET_RULE` spento il Tor arretrato intercettava i Maverick (sessione `S19-0`), acceso no; dal 2026-12-01 anche la sessione `S19-4` con il Tor avanzato a BI spenta, con la premessa e il test della L1 rivista (prodotta dalla funzione `run_variant_with_results`). Classe e funzione sono state **tolte** con l'interruttore (`a9b0d30a`); il caso L1 «lanciatore dentro la zona non rilevato» con armi dei registri è ora `TestS35L1UnseenLauncher` (§8.14 «S35-ADTGT»). **La fotografia registra `tor_rear` di S19AD (sessione `S19-0`) con la regola BI**, che fino al 2026-12-01 era spenta (da qui le 7 esecuzioni cambiate all'accensione). Con lo standoff ogni A-10C ha
  una missione propria (la rotta cambia direzione, §8.1): dalla F4b l'ingaggio e il disingaggio sono per
  missione, dalla F4b+ la ripartizione del fuoco è per dominio (stesso blocco, capitolo 4 §4.28).
- **S10** verifica il meccanismo del disingaggio con soglie **fisse** (`FIXED_THRESHOLDS`, `Test_Session_Scenarios_S10_S18.py:117`)
  e ha in più un caso DISPERSIONE con la dottrina di default (soglia di rottura stocastica, capitolo 4 §4.21);
  S5 verifica la distribuzione degli esiti; il docstring di S1 descrive la ritirata di Red con il nuovo modello.
- **S11, S13** e **S1 con CAS** hanno cambiato esito o composizione per la regola D (capitolo 4 §4.24):
  S13, il FARP con Shilka + Strela-10 non ha più intercettori; S11, difesa sostituita con Gepard + Tor perché
  le verifiche sulle scorte d'intercettazione avessero casi; S1 con CAS, i Maverick non sono più intercettati
  (`Proposta_Dati_Anti_Missile.md` §6).

## 8.7 Lo strumento di non regressione: `Test/Scenario_Baseline.py` (fase F0, commit `d3af6980`; esteso da F4a a F8c e dalla S36)

Dalla fase F3 la porta di sessione cambia e servono **numeri** per dimostrare che, a parità di input, il motore
produce la stessa storia (`Piano_Implementazione_Missione.md`, §0 punto 2 e Fase 0). `Scenario_Baseline.py`
(**1055 righe** a `ff84e2a4`, 2026-11-18, `wc -l`; 988 al 2026-11-13, 944 al 2026-11-04, 935 al 2026-10-29, 932 a `fa5fbf1e`, 929 a `dcedc541`, 901 a `a784a9e7`, 693 a `84a47670`, 590 a `533cd1f5`; **fuori** dalla discovery della suite: il nome non comincia con
`Test_`) esegue gli scenari di sessione esistenti, riassume ogni `SessionOutcome` in una forma deterministica e la
salva su JSON, oppure la confronta con una fotografia salvata.

**Come trova gli scenari: riuso, non duplicazione.** La tabella `UNITS` (`:298-455` a `ff84e2a4`; i `:riga` di questo paragrafo e dei successivi di §8.7 sono **ricalcolati** a quel commit) elenca le "unità" dei
test: per le classi di scenario (S1-S21, S19AD, S21R, validazione) esegue il loro `setUpClass`, che costruisce le
forze con `Scenario_Fixtures` e lancia tutte le repliche e varianti usate dai test; per
`Test_Session_Simulator` (nessun `setUpClass`) un elenco scelto di **metodi** di test (`ORC-*`). Le unità S21 e
S21R sono messe **in coda** alla tabella (nomi stabili: non spostano le chiavi delle altre); così **S30-CAMPAIGN**, aggiunta dalla F8c (`:419-421`, `_single_or_index`: una chiave per sessione, nessuna variante), dopo di lei **S30-ABSENT** del difetto 26
(`:422-424`, `TestS30AbsentForce`, stessa funzione di etichetta) e, come voce in coda dal 2026-11-04, **S31-VISUAL** della D-4c (`:425-427`, `TestS31VisualSensor`, `_by_occurrence('zsu', 'zsu_off', 'vads_low', 'vads_low_off', 'vads_high')`: le cinque varianti, nomi stabili); poi, nell'ordine **in cui sono state aggiunte** (non quello dei numeri), **S32-DWELL** (`:428-430`), **S35-ADTGT** (`:431-434`), **S34-BAND** (`:435-438`) e **S33-PASSES** (`:439-442`, solo le varianti `on` e `cas_on`); in fondo, dal 2026-11-18, le cinque unità **S36** (`:443-454`: `S36-GRAZE`, `S36-CUT`, `S36-PASSES`, `S36-FAMILIES`, `S36-BAND`, tutte con `_by_occurrence` e nomi stabili). Durante
l'esecuzione `Session_Simulator.run_session` è sostituita da un registratore (`_Recorder`, `:680-715`) che chiama
l'originale e poi riassume l'esito **e** lo stato reale degli asset (letto subito dopo la chiamata: in S11 e
nella mini-campagna la sessione successiva muta di nuovo le stesse istanze). Le asserzioni dei test non sono
eseguite per le classi di scenario; per i metodi un'asserzione fallita è segnalata su stderr ma non impedisce la
registrazione.

**Nomi stabili**: chiave `<scenario>/<session_id>[/<variante>]`; la variante è l'indice di occorrenza dello
stesso `session_id` nell'unità, tradotto in un nome leggibile dalla tabella (es. `with_cas`/`without_cas` per
S1; `default`/`press_on`/`resistant` per S5; `split`/`single` per S20; `parked`/`control` per S21). Se un
`setUpClass` cambia l'ordine delle varianti, le chiavi cambiano: va aggiornata la tabella.

**Cosa registra** (`summarize_run`, `:569-675`): intervallo della sessione, forze dei due lati e parametri di
chiamata riconoscibili, esiti di forza per ingaggio (con tempi, perdite, erosione, shock, soglia e, dalla F4b,
il `block_id` quando c'è), stato finale per asset (salute, operativo, distrutto, munizioni, scorta per arma,
intercettori, carburante), munizioni consumate per asset e per arma, intercettazioni per asset e per arma,
eventi di carburante, conteggi (salve, intercettazioni, danni, distruzioni) e le liste complete degli eventi.
**Dalla F4b la voce `force_outcomes` è chiavata per blocco** (gli esiti delle sue forze d'ingaggio, nell'ordine
degli ingaggi, `block_id or force_id`): con una missione per blocco ha la stessa forma di prima, e il confronto con
le fotografie precedenti resta possibile. I float sono arrotondati a 6 decimali
(`ROUND_DIGITS`, `:252`; `-0.0` normalizzato, `norm`, `:482-506`), le chiavi ordinate: **due catture dello stesso
codice sono identiche byte per byte**. `FORMAT_VERSION = 1` (`:251`).

**La voce `detections` (dal 2026-11-18, serie S36).** Il riassunto **non** contiene, per le esecuzioni preesistenti, i `Detection` del risolutore (`Logic/Engagement_Resolver.py:772`, classe `Detection`: il docstring del modulo `Scenario_Baseline` lo dichiarava per la D-5 e `_Recorder` vede solo il `SessionOutcome`), quindi un cambio della legge D-5 che non tocca il tiro restava **invisibile** al confronto. Con la S36 la voce esiste, ma **solo per le unità di `DETECTION_UNITS`** (`Scenario_Baseline.py:458`: le cinque S36; scelta **R2** dell'utente, per non toccare le 1103 esecuzioni esistenti): `capture` crea il registratore con `_Recorder(SS.run_session, with_detections=label in DETECTION_UNITS)` (`:772`); con `with_detections=False` (le altre unità) il ramo è quello di prima (`:691-694`) e il riassunto **non ha la voce** (`summarize_run(..., detections=None)`: nessuna chiave, `:671-673`), quindi le 1103 esecuzioni restano **identiche per costruzione**. Con `with_detections=True` il registratore sostituisce `resolve_engagement` con una **spia** che chiama l'originale e raccoglie ogni `EngagementResult` non nullo (`:696-711`; l'originale è letto al momento della chiamata, perché i test di S36 sostituiscono a loro volta la funzione), e il riassunto riceve `detection_rows(results)` (`:562-566`): una riga per `Detection`, nell'ordine dei risultati d'ingaggio e dentro ciascuno in quello del risolutore, con i campi di `DETECTION_FIELDS` (`:460-461`) **in ordine fisso**: `observer_id`, `target_id`, `sensor_range`, `distance_cpa`, `probability`, `draw`, `detected`, `time`, `exposure_s`, `dwell_time_s`, `pass_index`, `pass_count`, `pass_start`, `pass_end`. Vi compaiono dunque permanenza, dwell, Pd, estrazione e istante di rilevamento, cioè **proprio ciò che la legge D-5 cambia quando non cambia nessuna salva** (v. §8.14, «S36»). Nessuna delle 1103 esecuzioni installate ha la voce (letto sul file: nessuna chiave `detections`).

**Parametri di chiamata dopo la F3**: `run_session` non ha più `routes`; perché la fotografia della Fase 0 resti
confrontabile, la voce `call.parameters.routes` è **ricostruita dalle missioni** (`Mission_Adapter.mission_routes`,
`_call_parameters`, `:535-559`), e una lista vuota equivale all'assenza della voce (`_without_empty_routes`,
`:839-847`).

**Uso** (dalla radice del repository, con l'interprete della macchina):

```
python3 -m Code.Dynamic_War_Manager.Source.Test.Scenario_Baseline --capture out.json
python3 -m Code.Dynamic_War_Manager.Source.Test.Scenario_Baseline \
    --compare Code/Dynamic_War_Manager/Source/Test/baseline/scenario_baseline.json
python3 -m Code.Dynamic_War_Manager.Source.Test.Scenario_Baseline \
    --compare <a.json> --against <b.json> --summary
```

`--only <regex>` limita il confronto a unità o chiavi; `--compare a.json --against b.json` confronta due file
già catturati senza eseguire nulla. `compare` (`:879-921`) segnala `ERROR`, `MISSING`, `NEW` e `DIFF` (con al più
20 righe di differenza per esecuzione). **`--summary` (dalla F4a)** sostituisce l'elenco grezzo con un riepilogo
leggibile per esecuzione (`summarize_differences`, `:971-998`, che usa `run_digest`, `:930-968`): per ogni
esecuzione che differisce, le sole grandezze cambiate come `vecchio -> nuovo` — esito per forza (e, per i blocchi
con più forze d'ingaggio, l'esito di ciascuna: `<mission_id>.mission_outcome`), asset distrutti, colpi,
intercettazioni, carburante e fine del movimento, istante del primo colpo e del primo danno — poi l'elenco delle
esecuzioni invariate. Non cambia il formato della fotografia; si può usare solo con `--compare`. Codice d'uscita
(`main`, `:1002-1055`): 0 identiche, 1 differenze o errori di unità, 2 uso errato.

**Dalla F7b** l'evento di fuoco su posizione compare in `engagements` come un ingaggio **con zero forze** (`counts.engagements` lo conta; nessuna voce nuova nel riassunto), come in `SessionOutcome.engagement_outcomes`.

**Opzione `--ignore KEY`** (dalla F5-B) esclude dal confronto una voce di primo livello: `--ignore postures` (la sola
postura nell'esito, F5-B), `--ignore actual_etas` (le ETA effettive, F5-C), `--ignore fuel_events` (F6-A: la voce `fuel`
e i conteggi `counts.fuel_events`/`counts.fuel_exhausted`, cioè la sola *forma* degli eventi di carburante; il carburante
finale per asset resta nel confronto, quindi un cambio di sostanza resta visibile). Serve ad attribuire le differenze a una
sola causa. **Dal 2026-11-18** (S36) `--ignore detections` esclude la voce `detections` (v. sotto): le 116 esecuzioni S36 restavano `NEW` finché la fotografia non le conteneva (le contiene dal 2026-11-19, `fdb78b86`). **Voci nuove del riassunto**: `detections` (S36, solo per le unità di `DETECTION_UNITS`), `postures` (F5-B, se l'esito le porta) e `actual_etas` (F5-C, `{mission_id: [ETA |
None]}`, solo se l'esito porta esiti di missione); le fasi F6-B1, F6-B2, G1-G5 e, dalla F8, `IN_PROGRESS`, `final_positions`, `movement_ends` e `operation_outcomes` **non** aggiungono voci (lo stato di
missione, i motivi di fine per asset e `crew_recovered` sono nell'esito di missione, che la fotografia non registra: si
verificano nei test, S25-S27, e con catture estese fuori dal repository). Il G3 aggiunge solo eventi `FuelEvent` con
`regime` `'engagement'` nella voce `fuel`; il G4a una voce in `engagements` per episodio.

**La fotografia di riferimento** è `Test/baseline/scenario_baseline.json`: **1203 esecuzioni; la versione in vigore dal 2026-12-03 è `402da00b`** (pulizia dell'interruttore BI: tolte le 16 esecuzioni `S35-ADTGT` `_off`, le altre 1203 identiche a `1b1d8251`; contate sul file il 2026-12-03: 1203 chiavi in `runs`, `errors` vuoto, stessi `meta`, 116 con `detections`). **Dal 2026-12-01 al 2026-12-03: 1219 esecuzioni, `1b1d8251` (BI accesa: cambiano 7 esecuzioni `S19AD` rispetto a `79e500e9`, stesse chiavi e `meta`, verificato sui due file)**; le informazioni che seguono, fino alla «Storia», sono quelle della fotografia **`a910dc15`** (installata il 2026-11-20 dall'utente, con la Pd al bordo ricalibrata a 0,2; la fotografia `79e500e9` della L1 rivista ne ha poi cambiate 6 e la `1b1d8251` della BI altre 7, v. la tabella sotto) e **non** sono state ricontate sul file attuale se non per il numero di chiavi (1219), `errors` vuoto e `meta`: contate sul file il 2026-11-20 con `python3 -I` e `json`: 1219 chiavi in `runs`, `errors` vuoto, `meta` = `{'filter': None, 'format': 1, 'round_digits': 6}`, 116 esecuzioni con la voce `detections` (esattamente le `S36-*`); l'ultimo confronto del codice committato contro questa fotografia (`.ai-run/confronto.log`, 2026-11-20 19:54) dà `UNCHANGED (1219)` e `compared 1219 runs: IDENTICAL (522.6 s)`, 0 righe `CHANGED`/`NEW`. **Rispetto alla fotografia precedente** (`fdb78b86`, anch'essa da 1219, con l'interruttore `PD_EDGE_RECALIBRATION` spento, cioè con la Pd al bordo a 0,5; installata il 2026-11-19 dopo la lettura delle 116 esecuzioni S36 di `F4_Differenze_Scenari.md`; cattura del 2026-11-18 su codice con D-5 accesa): **716 esecuzioni cambiate, 503 identiche, 0 nuove, 0 mancanti** (contate confrontando i due file con `git show fdb78b86:` e `git show a910dc15:` sul percorso della fotografia, chiave per chiave, 2026-11-20; coincide con il messaggio di `fd2af921`). **Delle 716, l'esito di forza (`force_outcomes`) è cambiato in 75**; le 116 `S36-*` sono **tutte cambiate**; le voci più toccate sono `damage_events` (572 esecuzioni), `ammunition_events` (541), `assets` (429), `fuel` (407), `engagements` (385), `counts` (341). **Le 503 identiche** comprendono **le 36 attese ma non cambiate**, cioè la differenza fra le 752 della sonda del blocco 2 (`Rapporti/Sonde_Pd_Bordo/changed_list_on.txt`) e le 716: **15 `ORC-*` e 21 `S23-HOLD`**, perché i loro test fissano l'interruttore **spento** (decisione PB-6 (A): `Test/Test_Session_Simulator.py:164`, classe base; `Test/Test_Session_Scenarios_S23.py:413`, `setUpClass` di `TestS23GroundHold`). **Quelle 36 esecuzioni non seguono il default e non provano la nuova legge**: hanno la premessa tarata con 0,5. Storia: **1219 con la legge di prima dal 2026-11-19 (`fdb78b86`) al 2026-11-20**; **1103 dal 2026-11-13 (`3b5edf49`) al 2026-11-18** (1103 + 116 della serie S36 = 1219: la cattura da 1219 fu fatta il 2026-11-18 e installata il 2026-11-19); 1113 dal 2026-11-12 al 2026-11-13; **1009 esecuzioni** al 2026-11-04; chiavi `errors`/`meta`/`runs`, `errors` vuoto; 989 al 2026-10-29, 986 a `fa5fbf1e`, 982 a `dcedc541`, 918 a `a784a9e7`, 370 a `84a47670`). Ne è stata fatta la cattura iniziale su una copia
isolata di `18a772d6` (292 esecuzioni, identica in due catture separate); è stata **rigenerata più volte**, sempre dopo un
confronto spiegato e con due catture consecutive identiche (determinismo). La storia, dal documento delle differenze
`Analysis/Document/F4_Differenze_Scenari.md` (le righe da F5-A in poi sono nuove di questo aggiornamento; le esecuzioni
sono quelle della fotografia **installata** nel commit indicato, come risulta da `git log` sul file):

| Passo | Commit | Esecuzioni | Esito del confronto con la fotografia precedente |
|---|---|---|---|
| F0, F2, F3 | `d3af6980`, `4e18d7d8`, `533cd1f5` | 292 | F2 e F3: **292 identiche** (nessun cambio di comportamento, solo tipi e porta) |
| F4a, regola A | `951b0ee2` | 292 | 90 cambiate, **nessun esito di forza diverso**: i Bradley procedono a 55 invece di 56 km/h (tempo di arrivo +12 s su S1) e, in poche esecuzioni, cambiano istanti e asset colpiti; rigenerata |
| F4b, missione = forza | `a4d8acf0` | 328 (+36: S20 ×12, S3 ×20, S5 ×4) | 270 delle 292 coincidono *byte per byte* con F4a una volta riportato l'RNG agli id di blocco (cambia solo lo stream); 22 cambiano anche nel comportamento (blocchi con più missioni: S7, S18 `network`, S19, S19AD standoff); rigenerata |
| F4b+, dominio | `098671d7` | 328 | 8 cambiate: S19AD standoff (6, decisione 6) e S20 'split' (2, decisione 7); rigenerata |
| F4b++, difesa di dominio | `e6f59d21` | 328 | **328 identiche**: nessuno scenario esercita il caso; non rigenerata |
| S3/S5 riprogettati | `8bf7b11f` | 348 (+20: S5 ×20) | **328 identiche** + 20 nuove; il motore non è toccato |
| F4c, postura continua | `af2efbe6` | 370 (+22: S21 ×16, S21R ×6) | 346 identiche, **2 cambiate** (`VAL-agn/S7-agn-2` e `S7-agn-3`: A-10C senza missione ora a terra), cambio accettato dall'utente; rigenerata |
| F5-A, `grounded` nel tempo | `e723e82a` | 370 | **370 identiche**; non rigenerata (cambia la forma, non i dati) |
| F5-B, presenza e postura | `90f2d4de` | 442 (+72: S22) | storia: 368 identiche, **2 cambiate** (S6-0, S6-2: il gruppo navale resta dopo l'arrivo), accettate dall'utente il 2026-10-12; in tutte le 370 la voce `postures` è nuova; rigenerata |
| F5-C, attese, TOT | `4da618b1` | 522 (+80: S23) | storia: **442 identiche**; la voce `actual_etas` è nuova in 401; rigenerata. Rifatto il TOT per missione (`03d77640`): in S23-TOT 8 rimosse, 16 cambiate, 8 nuove, le altre 498 identiche; ancora 522 |
| F6-A, carburante per tratto | `00b6b531` | 610 (+88: S24) | storia: **522 identiche**; 126 cambiate nel carburante (88 solo nella *forma* degli eventi, 32 nel consumo delle attese, 6 per un arrotondamento all'ultima cifra); accettate il 2026-10-12; rigenerata |
| F6-B1, fine di attività | `15ac3d3d` | 722 (+112: S25) | storia ed esiti di missione: **610 identiche**; 429 cambiate nella sola voce `postures` (1431 asset distrutti passano a `destroyed`); rigenerata |
| F6-B2, bingo | `6b1b7225` | 722 | **722 identiche** con S24-GLIDE che dichiara `bingo=False`; le 40 esecuzioni nuove di S26 non sono installate in questo commit; con il bingo di default cambierebbero 24 esecuzioni di S24-GLIDE (F6-B3 aperto) |
| F6-B2bis, ritroso (+G1) | `96942ca7` | 770 (+48: S26 rifatto) | rientro a ritroso con la regola 1,2; installata |
| G2, soglia e albero | `e5465b31` | 794 | di 770: 762 identiche, **8 cambiate** (S26 'bingo', carburante di test 0,27), 24 nuove; approvato il 2026-10-16 |
| G3, consumo in ingaggio | `20f0e0db` | 802 (+8) | di 794: 372 identiche, **422 cambiate nelle sole voci di carburante** (verificato chiave per chiave), 8 nuove; approvato il 2026-10-17 |
| G4a + G4b + uscita di scena | `9de461e0` | 878 (+76) | di 802: **637 identiche, 165 cambiate** (40 per gli episodi: S5 ×36, S6 ×4; 16 per la ri-pianificazione per carburante; 109 per l'uscita di scena), 76 nuove; approvato il 2026-10-17 |
| G5, S26 riorganizzato + S27 | `6e7a9b81` | 918 (+40: S27) | di 878: **878 identiche** (S26: 96 su 96), 0 cambiate, 40 nuove; il motore non è toccato; approvato il 2026-10-18 |
| F7a, regole d'ingaggio di missione | `9f87a3ad` | 970 (+52: S28) | di 918: **918 identiche** (S19AD compreso: 24 su 24), 0 cambiate, 52 nuove (S28-ROE 20, S28-CLASS 24, S28-ZONE 8); approvato il 2026-10-18 |
| Correzione dati A-10C | `3cbb4226` | 970 | di 970: **966 identiche, 4 cambiate** (`S28-CLASS/S28-CLASS-{0,1,2,3}/self_defence`: l'A-10C in CAS ora ha l'autodifesa aria-aria), 0 nuove; nessun cambio di codice; approvato il 2026-10-18 |
| F7b, fuoco su posizione | `dcedc541` | 982 (+12: S29) | di 970: **970 identiche**, 0 cambiate, 12 nuove (S29-AREA: 3 varianti × 4 seed); approvato il 2026-10-20 (confronto su osboxes, 1091 s) |
| F8a, validatore di sessione e tipi di campagna | `c1182d8a` | 982 | **982 identiche**, 0 cambiate, 0 nuove: il validatore è fuori da `run_session` e il warning E4 non cambia nulla (verificata dalla sessione principale il 2026-10-22, Piano §5 e `F4_Differenze_Scenari.md`) |
| F8b, esito per la campagna | `33698fb4` | 982 | **982 identiche** (`compared 982 runs: IDENTICAL`, 1113 s su osboxes, `Rapporti/Rapporto_F8b_oc-developer.md` §9): `IN_PROGRESS`, posizioni, fine del movimento ed esiti d'Operazione **non sono nella fotografia** |
| F8c, prontezza, conduttore, S30 | `87aa7dea`, `6d3497bc`, `398ae3ef`; fotografia installata in `3fb25089` | 986 (+4: S30) | di 982: **982 identiche**, 0 cambiate, 4 nuove (`S30-CAMPAIGN/S30-CAMPAIGN-1..4`); installata dalla sessione principale dopo l'approvazione dell'utente. I blocchi 1 e 2 non hanno richiesto il confronto (nessun cambio di motore) |
| F8-R, dati dei tempi | `dc53af99` | 986 | **986 identiche** (dichiarato dal messaggio del commit e dal Piano §5; **non rieseguito** per questo aggiornamento): i sette valori cambiati non entrano negli istanti di S30, che dipendono da `GROUND_TURNAROUND_S` e dalla riparazione, rimasti invariati |
| Difetto 26, S30-ABSENT | `be8559d7` (codice); fotografia installata in `643fff87` | 989 (+3: S30-ABSENT) | di 986: **986 identiche**, 0 cambiate, 3 nuove (`S30-ABSENT/S30-ABSENT-1..3`), come atteso dalla Proposta (S30-CAMPAIGN identico: la correzione non cambia i registri né lo stato degli asset di una sequenza con le stesse forze in ogni sessione); `compared 989 runs`, `UNCHANGED (986)` dichiarati dal rapporto, **non rieseguiti** per questo aggiornamento; le 3 nuove sono state verificate confrontando le chiavi della cattura con la fotografia (`.ai-run/confronto.log` riporta solo il riepilogo). Installata dalla sessione principale |
| D-4c, sensore visivo, S31-VISUAL | `37816355` | 1009 (+20: S31-VISUAL) | di 989: **989 identiche**, 0 cambiate, 20 nuove (`S31-VISUAL/S31-VISUAL-0..3/{zsu, zsu_off, vads_low, vads_low_off, vads_high}`); nessuno scenario preesistente usa ZSU-57-2 o M163-VADS, quindi l'interruttore `D4C_VISUAL_SENSOR` acceso non cambia nulla (`Rapporti/Rapporto_sensori_A_des-developer.md` §6: `UNCHANGED (989)`, `compared 1009 runs: 20 difference lines` = le 20 nuove; confronto con codice di uscita 1 per le nuove, atteso) ; fotografia installata nello stesso commit |
| D-4b, radar EWR (blocco B) | `cbc75634` | 1009 | **1009 identiche**, 0 cambiate, 0 nuove (`compared 1009 runs: IDENTICAL`, `Rapporti/Rapporto_sensori_B_oc-developer.md` §6 e `.ai-run/confronto.log`): nessuno scenario istanzia un EWR e il combat score globale dei record preesistenti non cambia (G2); **non rieseguito** per questo aggiornamento |
| D-4b, siti EWR fissi (blocco C) | `efa8f353` | 1009 | **1009 identiche**, 0 cambiate, 0 nuove (`compared 1009 runs: IDENTICAL`, 957.6 s, `Rapporti/Rapporto_sensori_C_des-developer.md` §6; 0 righe `CHANGED`/`NEW` in `.ai-run/confronto.log`): nessuno scenario istanzia un EWR, il combat score globale dei record preesistenti non cambia (G2), il DES non legge gli score del registro e **nessuna regola legge `fixed_site`**; **non rieseguito** per questo aggiornamento. Nessuna fotografia nuova installata. Una sonda preventiva della Proposta (7 siti in memoria) aveva già dato 1009 identiche |
| D-5, permanenza, S32-DWELL (blocco A) | `8943b292` | 1009 (S32-DWELL: 20 esecuzioni non installate) | **1009 identiche** (D-5 spenta: la legge non agisce); le 20 di S32-DWELL (5 varianti × 4 semi) compaiono come nuove nel confronto (`compared 1029 runs: 20 difference lines`, dai rapporti BI blocchi 1-2); la fotografia **non** le include fino al 2026-11-12; dichiarato, **non rieseguito** |
| BI, bersagli intercettabili, blocchi 1-3 | `61df9437`, `0f275d55`, `8ac1b0f7` (merge `a74d7505`, `4803424b`, `fa6bc1d8`) | 1009 (+32 S35-ADTGT non installate) | **1009 identiche** a `BI_AD_TARGET_RULE` spento (blocco 1: suite 4801, blocco 2: 4829, blocco 3: 4844; `compared 1061 runs: 52 difference lines` = 20 S32 + 32 S35 nuove); acceso, la sonda B-1 cambia ESATTAMENTE le 6 `S19AD/S19-0..5/tor_rear` (`F4_Differenze_Scenari.md`); dichiarato, **non rieseguito** |
| VA, quota nel volume d'ingaggio, blocchi 1-2 | `585dbc65`, `5d87f03d` (merge `6070fd33`, `2e4203fe`) | 1009 (+32 S34-BAND non installate) | **1009 identiche** a `VA_ENGAGEMENT_ALTITUDE_BAND` spento (default di allora; acceso il 2026-12-03, ultima riga della tabella); suite 4867 (blocco 1) e 4876 (blocco 2), `compared 1093 runs: 84 difference lines` (20 + 32 + 32 nuove) secondo i messaggi dei commit di verifica `b48b3e55` e `436b5905`; dichiarato, **non rieseguito** |
| FP, rilevamento per passaggio, blocco 1 (1A-1D) | `c1f39787`, `fb1dc1f7`, `770cdb2b`, `a22b3930` (merge `c66b2e4b`) | 1009 | **1009 identiche** con l'interruttore `FP_PER_PASS_DETECTION` **spento** (default di allora); suite 4906 (messaggio di `f52de254`: confronto `1093:84`, cattura di base IDENTICAL su 1093); dichiarato, **non rieseguito** |
| FP, scenario S33-PASSES (blocco 2) | `f97f2738` (merge `2b5df9d4`) | 1009 (+20 S33 non installate) | suite 4919; `compared 1113 runs: 104 difference lines` (messaggio di `cd30a212`: 84 + 20 nuove di S33 a 4 varianti `off`, `on`, `cas_off`, `cas_on` × 5 semi); dichiarato, **non rieseguito** |
| FP accesa + fotografia nuova | `28df28b8` (2026-11-12) | **1113** (1009 + 20 S32 + 32 S35 + 32 S34 + 20 S33) | rispetto alla fotografia di 1009: **965 identiche, 44 cambiate** (esattamente le `AFTER_PASS` della sonda P-0: FP-3 (a), 153 salve della difesa in meno, mai in aumento; sonda P-1: 0 `RINT_D`, 0 passaggi di durata zero), 104 nuove; installata su richiesta dell'utente dopo la lettura delle cambiate (`F4_Differenze_Scenari.md`, sezione FP) |
| FP, pulizia dell'interruttore | `2c89ca88` (C1), `a389cadb` (C2); fotografia installata in `3b5edf49` (2026-11-13) | **1103** (1113 − 10: tolte `off` e `cas_off` di S33) | **`UNCHANGED (1103)`**, 0 cambiate; fino all'installazione le 10 `off`/`cas_off` risultavano `MISSING` (`compared 1103 runs: 10 difference lines`); suite **`Ran 4914`**, `OK (skipped=7)` (4919 − 5: `Proposta_FP_Pulizia_Interruttore.md` §4.7); dichiarato, **non rieseguito** |
| D-5, DW-9 rivista (dati, blocchi 1-5) e sonda S-4 | `dd93b8c7`, `2699bcef`, `c075aeef` (sonda `b2b6403f`) | 1103 | sonda S-4 a interruttore acceso, **tre passate** (dwell raccomandati / estremi minimi / estremi massimi delle bande): **1103 IDENTICHE** in ciascuna (506,7 / 504,5 / 508,8 s; `Rapporti/Sonde_Dwell_D5/s4_rec`, `s4_min`, `s4_max`); con l'interruttore spento i dati non agiscono; dichiarato, **non rieseguito** |
| D-5 accesa di default e sonda S-5 | `ef8f657e` (sonda `85076272`, memoria `a99bb3d4`) | 1103 | **1103 identiche** (confronto) con `D5_DWELL_TIME = True` sul codice committato, nessun valore iniettato (502,8 s); suite **`Ran 4925`**, `OK (skipped=7)` (4914 + 11: v. sopra); 93 chiamate con `g < 1`: 77 con `g = 0` e Pd già 0, 16 di S32 con dwell di prova 600 s: **la fotografia non esercita la legge con i dwell reali** (provata in parte dalla serie S36, riga seguente); dichiarato, **non rieseguito** |
| S36, permanenza breve con i dwell reali | `e107da28` (blocchi 1-2), `72cd0d5a` (blocchi 3-5), `e824d9eb` (blocco 6); numeri verificati in `ff84e2a4` | 1103 installate al 2026-11-18 (cattura da 1219 con S36, **non ancora installata** allora; v. riga seguente) | `UNCHANGED (1103)`, 0 `CHANGED`, 0 `MISSING`, **116 `NEW`** (S36-BAND 48, S36-FAMILIES 28, S36-GRAZE 16, S36-PASSES 16, S36-CUT 8): `compared 1219 runs: 116 difference lines` (510,9 s); suite **`Ran 4961`**, `OK (skipped=7)` (4925 + 36); nessuna riga del motore cambia; numeri dichiarati da `F4_Differenze_Scenari.md` (sezione S36, verificati dalla sessione principale con `tools/ai/verifica.sh`) e dall'ultima riga di `.ai-run/confronto.log`, **non rieseguiti** per questo aggiornamento; la fotografia nuova la installa solo l'utente |
| Fotografia da 1219 installata (S36) | `fdb78b86` (2026-11-19; cattura del 2026-11-18 su `ef8f657e`) | **1219** (1103 + 116 S36) | `UNCHANGED (1219)`, `compared 1219 runs: IDENTICAL` (518,4 s sul ProArt), 0 `CHANGED`, 0 `NEW`; nessuna riga di motore cambia (dal codice della cattura solo commenti e docstring); installata su richiesta dell'utente dopo la lettura delle 116 (`F4_Differenze_Scenari.md`, sezione S36); confronto **dichiarato**, non rieseguito; numero di chiavi (1219, 116 con `detections`) **contato sul file** il 2026-11-19 |
| PB, Pd al bordo, blocco 1 (interruttore e costante, **spento**) | `598af98e` (2026-11-19) | 1219 | atteso **1219 identiche** (`Proposta_Pd_Bordo_Portata.md` §4.6: stessa espressione in virgola mobile con `p = 0,5`); controllo parziale della sonda con l'interruttore spento su `S36-GRAZE` e `S23`: **96 esecuzioni, 0 cambiate** (`Rapporti/Sonde_Pd_Bordo/LEGGIMI.md`); suite `Ran 4973`, `OK (skipped=7)` (letta in `.ai-run/suite.log`, 2026-11-19 20:59, con l'interruttore spento: 4961 + 12 test nuovi = 10 `TestPdEdgeRecalibration`, 1 `TestPdEdgeOnGraze`, 1 del pianificatore, contati con `ast`); il confronto completo a questo commit **non è documentato in un file che io abbia letto** |
| PB, blocco 2: sonda con l'interruttore **acceso in memoria** (sola lettura) | `4fbf8b4b` (2026-11-19), codice `598af98e` | 1219 (`fdb78b86`) | **752 cambiate, 467 identiche**, 0 nuove, 0 mancanti; 84 con l'esito di forza cambiato; salve delle cambiate da 23 979 a 19 983, distruzioni da 1513 a 1476; a parità di estrazione si perdono 1016 rilevamenti su 34 631 in portata (2,9 %) e **nessuno si guadagna** (`Rapporti/PB_Esecuzioni_Cambiate.md`, R1; **non rieseguita** qui); **suite con l'interruttore acceso in memoria: `Ran 4973`, 10 falliti** (`Rapporti/Sonde_Pd_Bordo/suite_on_falliti.txt`: 6 di `Test_Session_Simulator.TestEndToEnd` e `TestPresenceAndPostures.test_postures_of_every_asset_in_the_outcome`, 1 di S23-HOLD, 1 di `S36-GRAZE`, 1 test del default dell'interruttore: i 9 di scenario sono trattati con la decisione PB-6) |
| **PB, blocco 3: accensione di `PD_EDGE_RECALIBRATION` e fotografia nuova** | `fd2af921` (2026-11-20, accensione); `a910dc15` (2026-11-20, fotografia) | **1219** | contro la fotografia precedente: **716 cambiate, 503 identiche, 0 nuove, 0 mancanti** (conteggio sul file, v. sopra: le 752 della sonda meno le 36 `ORC-*` e `S23-HOLD` con l'interruttore fissato a spento); poi `UNCHANGED (1219)`, `compared 1219 runs: IDENTICAL (522.6 s)` contro la fotografia nuova (`.ai-run/confronto.log`); suite `Ran 4973`, `OK (skipped=7)` **dichiarata** dal messaggio del commit `fd2af921` (nessun log della suite a quel commit in `.ai-run/`: il solo `suite.log` presente è del 2026-11-19 20:59, a interruttore spento); 30 test in `Test_Session_Scenarios_S36.py` (29 + `TestPdEdgeOnGraze`), 376 metodi `test_` in `Test_Engagement_Resolver.py` (366 + 10), fotografia **installata dall'utente** |
| L1 rivista, blocchi 1-3 (interruttore `L1_IMMEDIATE_TARGET_RULE` **spento**) | `a1559ad9` (2026-11-24/25) | 1219 | **1219 identiche** (interruttore spento = regola del 2026-09-28); suite `Ran 5005` (dal messaggio del commit; **non rieseguito**) |
| L1 rivista, sonda del blocco 4 e accensione | `ae98b03d` (sonda), `3bd4058b` (accensione, 2026-11-25) | 1219 (`a910dc15`) | **6 cambiate, 1213 identiche**, 0 nuove, 0 mancanti; nessuna esclusione esercitata dalle 1219 (414 coppie valutate, 0 escluse); dichiarato da `Rapporti/L1_Esecuzioni_Cambiate.md`, **non rieseguito** |
| L1, fotografia nuova | `79e500e9` (2026-11-25) | **1219** | `IDENTICAL` (1219); installata dall'utente su autorizzazione esplicita |
| **L1, pulizia dell'interruttore** | `13046d5f` (A), `b0e3f813` (B), `436a0ef0` (C), `85c7b8cc` (verifica), merge `bbaa61c1` (2026-11-25) | **1219** | **`IDENTICAL` (1219)**, 0 `CHANGED`/`NEW`/`MISSING` (`compared 1219 runs: IDENTICAL (523.8 s)`); suite **`Ran 4991`**, `OK (skipped=7)` (5005 − 14); dal rapporto dell'esecutore e dal messaggio del merge, **non rieseguiti** qui |
| BI, sonda di accensione (interruttore acceso in memoria) | codice `740bd668` (2026-12-01) | 1219 (`79e500e9`) | **7 cambiate, 1212 identiche**, 0 nuove, 0 mancanti (`compared 1219 runs: 154 difference lines`); 435 coppie valutate dal filtro, 40 escluse (S19AD 23, S35-ADTGT 17 delle sole varianti `_on`); suite con la regola accesa in memoria: `Ran 4991`, 4 test falliti (poi adeguati); dichiarato da `Rapporti/BI_Esecuzioni_Cambiate.md`, **non rieseguito** qui |
| **BI, accensione e fotografia nuova** | `b03e611e` (accensione), `b7a76cb2` (merge, 2026-12-01); fotografia installata dall'utente in `1b1d8251` | **1219** | contro la fotografia `79e500e9`: **7 cambiate** (`S19AD/S19-0..5/tor_rear`, `S19AD/S19-4/tor_forward_ifv_only`), 1212 identiche, 0 nuove, 0 mancanti (le 7 verificate qui confrontando i due file); suite **`Ran 4991`**, `OK (skipped=7)` (conteggio invariato: i test sono adeguati o spostati, non aggiunti); dal rapporto dell'esecutore e dal messaggio del merge, **non rieseguiti** qui |
| **BI, pulizia dell'interruttore e fotografia nuova** | `a9b0d30a` (codice), merge `93d0967b` (2026-12-03); fotografia installata dall'utente in `402da00b` | **1203** (1219 − 16: tolte le `_off` di S35-ADTGT) | contro la fotografia `1b1d8251`: **`UNCHANGED (1203)`, 16 `MISSING`** (`S35-ADTGT/S35-ADTGT-0..3/{land_tactical_off, land_cruise_off, naval_off, naval_maverick_off}`), 0 `CHANGED`, 0 `NEW` (`compared 1203 runs: 16 difference lines`); poi la fotografia nuova, identica alla cattura (`--against`: `IDENTICAL` 1203, messaggio di `402da00b`); suite **`Ran 4981`**, `OK (skipped=7)` (4991 − 12 + 2); dal messaggio del commit e del merge, **non rieseguiti** qui; numero di chiavi (1203, 16 `S35-ADTGT`, 116 con `detections`) **contato sul file** il 2026-12-03 |
| **VA, accensione di `VA_ENGAGEMENT_ALTITUDE_BAND`** | `5140d5e8` (codice), merge `08c87ff1` (2026-12-03); sonda di accensione in `Rapporti/VA_Esecuzioni_Cambiate.md` | **1203** (`402da00b`, invariata) | **`IDENTICAL` (1203)**, 0 cambiate, 0 nuove, 0 mancanti (`compared 1203 runs: IDENTICAL`): fuori da S34 gli aerei restano alla quota di partenza, le varianti di S34-BAND fissano da sé lo stato; suite **`Ran 4982`**, `OK (skipped=7)` (4981 + 1, `test_switch_is_on_by_default`); nessuna fotografia nuova; dichiarato da `Proposta_VA_Accensione.md` e dal merge, **non rieseguito** qui |

**Il processo di non regressione, come applicato dalla F4** (ogni passo dichiara la propria differenza prima di
essere committato): (1) la fotografia *prima* del passo viene ricontrollata **identica** al codice di partenza;
(2) si modifica il codice; (3) si confronta con `--compare ... --against ... --summary` per vedere cosa cambia in
ogni esecuzione; (4) le differenze sono **attribuite alla loro causa** con catture di controllo su copie del
codice con un interruttore per ciascuna causa (solo misura, non nel repository: ad esempio, per la F4b, l'RNG
riportato agli id di blocco; per il dominio, la percezione per forza, le componenti non unite e i lanciatori per
forza); (5) le differenze sono documentate con la loro spiegazione fisica in `F4_Differenze_Scenari.md`; (6) solo
allora la fotografia è rigenerata (`--capture` nel percorso standard). Una differenza è ammessa solo se la fase la
prevede e il documento la spiega; il piano prevedeva una fotografia identica per la F4c, e il cambio di
`VAL-agn` è stato quindi sottoposto all'utente prima di rigenerare.

## 8.8 Test aggiunti dopo `6754bf1c` (per modulo; per quelli dopo `84a47670` v. §8.10)

| Modulo di test | Cosa copre |
|---|---|
| `Test_Mission_Types.py` (nuovo, 838 righe) | tipi della Missione: `TestTarget`, `TestStartCondition`, `TestMissionAction`, `TestMissionWaypoint`, `TestMissionAsset`, `TestEndCriteria`, `TestMissionRules`, `TestMissionValid`/`Invalid`, `TestRouteWaypoints`, `TestCheckMissionAssets`, `TestOperation`, `TestAssetMissionOutcome`, `TestMissionOutcome` |
| `Test_Mission_Adapter.py` (nuovo) | `TestZeroOffsetIdentity`, `TestFormationOffset`, `TestSpeeds`, `TestStart`, `TestSessionMovements` (capitolo 6 §6.10); dalla F4: `TestRuleASlowestSpeed` (regola A), `TestMissionForce` (vista di missione e vista residua, `can_disengage`, interceptor ristretti), `TestContinuousPosture` (postura per classe, vista residua mista, `grounded_assets`, nessuna mutazione), `TestCoordinationDomains` (stesso blocco, stessa Operazione, transitività, lati separati, determinismo, accettazione da parte del risolutore) (capitolo 6 §6.12-6.14) |
| `Test_Session_Types.py` | `TestSessionOrderMissions`, `TestSessionOutcomeMissions` (capitolo 2 §2.2-2.3) |
| `Test_Context.py` | tassonomia dei tipi di missione, tabelle di categoria e posture, rename `Retreat` |
| `Test_Air_Defense_Efficacy.py` (nuovo) | `TestExpectedKills`, `TestSharedDirector`, `TestDirectorsFromTheRegistry`, `TestSamCategoryAndRwr`, `TestRwrClassThreat`, `TestRwrTable` (completezza della tabella RWR) |
| `Test_Doctrine.py` | `TestBreakpointParameters`, `TestFireDoctrine` |
| `Test_Engagement_Resolver.py` | `TestStochasticBreakpoint`, `TestAirForceRatio`, `TestRwrPerception`, `TestRwrClassThreat`, `TestFireDoctrine`, `TestL1ImmediateTarget` (la regola L1, la rivista, senza interruttore: zona per arma, rilevamento, portata e scorta, ROE, bordo, dato mancante, nessuna estrazione, interazione con la BI; con i casi migrati dalla `TestLauncherInsideInterceptionZone` della regola del 2026-09-28, eliminata il 2026-11-25), `TestLauncherPriority` (L2/L3), `TestInterceptionReaction` (R-INT), con i 19 test esistenti portati a `REACTION_TOF = 20 s`; dalla F4: `TestCoordinationDomainFire` (saturazione dall'altra forza, attesa, ripartizione, tetto per tiratore, mappa identità, nessuna estrazione in più, lanciatori sul dominio, lati, tipi), `TestCoordinationDomainPerception` (fuoco con risposta e rapporto percepito da un rilevamento della gemella, stesse estrazioni, nessun cueing), `TestCoordinationDomainSalvoDefence` (scorta del dominio, regressione senza mappa, lancio dentro la zona della scorta, che lo rileva e lo ha a portata: non fermato; da fuori zona o non rilevato: fermato (regola L1 rivista), scorta senza tempo di reagire, scorta scalata, canali non contati due volte nello stesso istante, ordine indipendente dalle forze), `TestGroundedAircraft`, `TestGroundedForceDisengagement`, `TestGroundedTargetIsASurfaceLauncherTarget` (§4.30) |
| `Test_Session_Simulator.py` | flusso separato della tempra (`test_temper_stream_is_distinct_and_order_independent`), `TestMissions` (missioni nell'orchestratore, esito di prima forma); dalla F4: regola A (`test_mission_faster_than_its_slowest_asset_raises`, `test_unknown_max_speed_does_not_block`), `TestMissionAsEngagementUnit` (stream chiavati per `mission_id`, due missioni = due forze, `committed` per blocco applicato per missione, vista residua con l'id del blocco, mappa dei domini passata a ogni ingaggio, Operazione fra blocchi diversi in una sola run, insieme `grounded` passato a scheduler e risolutore, postura della vista residua, `mission_id` uguale a un id di blocco rifiutato), componenti unite per dominio |
| `Test_Contact_Scheduler.py` | `TestGroundedAircraftRanges` (modo 'ground' per il bersaglio a terra, nessuna portata come osservatore, default invariato, `schedule_contacts(grounded=...)`) (capitolo 3 §3.5-3.6) |
| `Test_Fire_Control.py` | `TestFireControlGroundedAircraft` (chiave 'Soft', tabella dei tipi parcheggiati, SAM e AAM esclusi, righe 'Soft' delle armi CAS, gittata della bomba dalla quota reale, estensione dichiarata) (capitolo 4 §4.30) |
| `Test_Session_Scenarios.py`, `_S10_S18.py`, `_S19.py`, `_S19_Air_Defence.py` | asserzioni sugli id di forza adeguate (dalla F4b l'id di forza è il `mission_id`; le verifiche di struttura leggono i blocchi con `engagement_blocks`); S3/S5 riprogettati (§8.9); S19AD: `test_standoff_missions_share_the_fire` |
| `Test_Session_Scenarios_S20.py`, `Test_Session_Scenarios_S21.py` (nuovi) | S20, S21, S21R (§8.9) |
| `Test_Session_Validation.py` | contratto di agnosticismo esteso alle porte della Missione (§8.3); `mission_id` come id di dominio ammessi nell'esito |
| `Test_Mobile.py`, `Test_Military.py`, `Test_Aircraft*.py` | capacità `Anti_Missile`, ordine F, CIWS, task di supporto, dati delle armi aggiunte |

## 8.9 Scenari e verifiche della fase F4 (2026-10-05/11)

> **Nota (2026-10-18).** Le misure di S3 e S5 riportate in questa sezione sono quelle della riprogettazione dell'11 ottobre
> (fotografia a 348 esecuzioni). Dopo i passi G4a e G4b (episodi, ri-pianificazione, uscita di scena) alcune sono cambiate —
> per S5 in modo sostanziale: le nuove misure e le varianti aggiunte sono in §8.10.

Le misure qui riportate vengono da `Analysis/Document/F4_Differenze_Scenari.md` e dai docstring dei moduli di
test; i test asseriscono sempre **proprietà qualitative o statistiche con soglie dichiarate**, mai un numero
calibrato.

**S20 — due missioni dello stesso blocco** (`Test_Session_Scenarios_S20.py`, F4b). Criterio "Fatto quando" della
F4b: *un nuovo scenario con due missioni dello stesso blocco mostra disingaggi indipendenti*. Composizione di S1
senza CAS (Blue-Armor: 3 M1A2 + 2 M2 contro la linea ferma Red-Line con 3 BMP-2, obice 2S19-Msta, Shilka,
Strela-10), fire control a ruoli di test, 6 seed, due varianti con la stessa geometria: 'split' (due missioni
d'attacco sulla stessa rotta, 'Blue-Armor:Tanks' e 'Blue-Armor:IFV') e 'single' (una missione, come S1).
Verifiche (sei test): nella variante 'split' il blocco combatte come due forze d'ingaggio, ciascuna con il proprio
`ForceOutcome`; una forza rotta non lancia più salve; **le missioni si rompono indipendentemente** e in almeno un
seed gli asset di una sparano dopo il disingaggio dell'altra; con una missione, dopo la rottura nessun asset del
blocco spara più. Misura: nella variante divisa le due missioni finiscono diversamente in 5 seed su 6 (es. S20-0:
Tanks `DISENGAGED` a 231,9 s, IFV continua a sparare fino a 318,7 s e disingaggia a 319,0 s; S20-5: Tanks
`DISENGAGED` a 294,4 s, IFV `HELD` e Red-Line rompe a 319,3 s), e in 4 seed gli asset di una missione sparano dopo
il disingaggio dell'altra. Con il dominio di coordinamento (F4b+) cambiano solo grandezze fini in due seed
(S20-1, S20-3: rapporto percepito e soglia di rottura di 'Blue-Armor:IFV', che ora percepisce i nemici rilevati
dai carri; gli esiti non cambiano).

**S21 / S21R — aerei parcheggiati** (`Test_Session_Scenarios_S21.py`, F4c). Criterio "Fatto quando" della
Fase 4: *un nuovo scenario con aerei parcheggiati mostra che sono colpibili*.

- **S21** (tabella a ruoli, 8 seed, varianti 'parked' e 'control'): Red-Airbase (`Military` 'Airbase' senza
  missioni, mista: 4 MiG-29S sul piazzale con loadout 'CAP', Strela-10, Shilka) attaccata da Blue-Strike (4
  F-16C 'Strike', missione Strike in sorvolo a 3000 m); controllo: la stessa base senza aerei. Misura: 21 MiG-29S
  su 32 distrutti (0,66; per seed 3, 2, 3, 3, 3, 3, 1, 3 su 4). In ogni seed i MiG-29S non sparano, non
  intercettano, non infliggono danno; sono colpiti solo dall'arma aria-suolo dello strike (`'test:agm'`); le
  difese colpiscono solo gli F-16C; la base perde 4 asset su 6 ma resta `HELD` (prima della F4c l'erosione 4/6
  l'avrebbe fatta disingaggiare e gli aerei sarebbero diventati irraggiungibili). Nel controllo lo strike non
  spara mai (nessun bersaglio di superficie che il ruolo 'strike' possa ingaggiare).
- **S21R** (fire control dei registri, 6 seed): Red-Apron (4 MiG-29S, un blocco di soli aerei a terra) + Red-AD
  (Strela-10 + Shilka), Blue-CAS 2 A-10C 'Maverick/Gun CAS'. Misura: MiG-29S distrutti 4, 4, 4, 4, 3, 4 (23 su
  24); armi sui parcheggiati: AGM-65D e Mk-82AIR (riga 'Soft'), mai l'AIM-9M; Red-Apron `DESTROYED` in 5 seed,
  `HELD` in 1, mai `DISENGAGED`; Red-AD distrutto in tutti i seed (la fire control dei registri non ha ruoli: gli
  A-10C attaccano anche le difese); Blue-CAS perde 0-2 aerei.
- **Asserzioni**: invarianti per replica (nessun colpo, intercettazione o danno dai parcheggiati; bersagli delle
  difese solo Blue; danni sui parcheggiati solo da `'test:agm'` in S21 o da armi non AAM in S21R; Red-Airbase e
  Red-Apron mai `DISENGAGED`; controllo senza colpi Blue, variante 'parked' con colpi Blue in ogni seed) più una
  frazione aggregata di distruzione `>= MIN_DESTROYED_FRACTION = 0,5` (soglia di test dichiarata, non tarata,
  circa due deviazioni standard sotto la misura).

**S3 e S5 riprogettati** (`Test_Session_Scenarios.py`, 2026-10-11, commit `8bf7b11f`, solo test e docstring: il
motore non è toccato). Dalla F4b i due test passavano solo aumentando le repliche, perché misuravano una metrica
sbagliata (S3) o un evento raro (S5). Le misure vengono da 40 seed (S3) e 24 seed (S5), con script fuori dal
progetto.

- **S3** (stealth contro massa, 4 contro 8 F-15C, 20 repliche). Senza stealth le perdite *assolute* dei due lati
  sono indistinguibili (Blue 3,90, Red 3,68, z = −1,4), ma la *frazione* persa è 97,5 % contro 46 % (Blue peggio in
  40 seed su 40); con stealth Blue 1,85 e Red 3,80 aerei persi, frazione 46 % contro 47,5 %, differenza assoluta a
  coppie Red − Blue +1,95 (sd 1,22, z = 10), rapporto di scambio 2,05-2,4 contro 0,94-1,0. Nuove verifiche: (1)
  senza stealth la frazione persa da Blue supera quella di Red (aggregato e differenza a coppie per seed ≥ 3 errori
  standard; sui 20 seed di test z = 16,4); (2) con stealth Red perde più aerei assoluti di Blue (differenza media a
  coppie ≥ 3 errori standard; sui 20 seed media 2,3, z = 12,8); (3) il rapporto di scambio migliora con lo stealth
  e Blue perde meno aerei. Helper `_paired_z` e soglia `MIN_Z = 3` dichiarata, non tarata. Con lo stealth il
  vantaggio è nel rapporto di scambio, non nella frazione persa.
- **S5** (3 strati, 4 F-15E, ora 12 seed). Con la dottrina di default 23 formazioni su 24 si fermano al primo
  strato; con `PRESS_ON` (ad oltranza) il terzo strato è raggiunto 1 volta su 24. Nuova struttura: *default* con
  asserzione di maggioranza (si fermano al primo strato più che proseguire; 11 su 12 nei seed di test) più
  invarianti per replica (strati in ordine geometrico, nessun lancio rosso dopo la rottura, chi si ferma al primo
  strato non vede sparare nemmeno il terzo); una **variante «formazione resistente»** con la dottrina Blue di
  default ma `RESISTANT_EROSION = 0,65` (costante di scenario, stima non calibrata; frequenza di «prosegue oltre il
  primo strato»: 0,5 → 4/24, 0,6 → 7/24, 0,65 → 23/40, 0,7 → 28/40, 0,75 → 18/24), in cui l'asserzione è «entrambi
  gli esiti compaiono» (7 proseguono e 5 si fermano nei 12 seed di test) più le stesse invarianti; `PRESS_ON` resta
  con «almeno due strati in ogni replica» e l'ordine geometrico, senza asserzione sul terzo strato (nessuna
  variante per numero di aerei misurata cade fra il 30 % e il 70 %: 4 → 1/24, 5 → 19/24, 6 e 8 → 24/24).
- Fotografia: nessuna esecuzione esistente cambiata, 20 nuove (S5-8..11 default e `PRESS_ON`, S5-0..11
  `resistant`), 348 totali.

## 8.10 Scenari e verifiche delle fasi F5, F6 e G1-G5 (2026-10-11/18)

Le misure vengono da `Analysis/Document/F4_Differenze_Scenari.md` (sezioni «F5 passo (a)», «(b)», «(c)-(d)», «F6 passo
A», «B1», «B2», «B2bis», «G2», «G3», «G4a», «G4b», «G5») e dai docstring dei moduli di test; i test asseriscono sempre
**proprietà qualitative, strutturali o statistiche con soglie dichiarate**, mai un numero calibrato. Sei scenari nuovi,
tutti in coda alla tabella `UNITS` di `Scenario_Baseline` (nomi stabili: non spostano le chiavi delle altre unità).

| Scenario | Classe di test | Fase | Cosa esercita | Esecuzioni |
|---|---|---|---|---|
| **S22** | `TestS22E1FinishedMissionStaysEngageable`, `TestS22E3LateDepartureIsPresent`, `TestS22AircraftOnTheGround` | F5-B | presenza fuori dalla rotta: unità di terra ferme prima/dopo; aerei a terra fino al decollo e dopo l'atterraggio su una base vera | 72 (E1 16, E3 16, AIR 40) |
| **S23** | `TestS23CapOrbit`, `TestS23GroundHold`, `TestS23TotPerMission` | F5-C | azione WAIT (orbita di una CAP, sosta di un carro), TOT per missione, ETA effettive | 80 (CAP 32, HOLD 24, TOT 24) |
| **S24** | `TestS24DryTank`, `TestS24DryAircraft`, `TestS24OrbitExhaustion` | F6-A | carburante per tratto, esaurimento a monte, planata e perdita dell'aereo a secco, orbita che esaurisce il carburante | 88 (E5 32, GLIDE 32, ORBIT 24) |
| **S25** | `TestS25Winchester`, `TestS25MaxDuration`, `TestS25DestroyedPosture`, `TestS25DamageThreshold`, `TestS25TargetDestroyed` | F6-B1 | criteri di fine attività, stato di missione, postura `destroyed` | 112 (WIN 24, DUR 24, POST 16, DMG 24, TGT 24) |
| **S26** | `TestS26Bingo` | F6-B2 → G5 | il bingo nel modello finale G1-G4 e la controprova di ogni interruttore | 96 (12 varianti × 8 seed) |
| **S27** | `TestS27DoubleEngagement` | G5 | doppio ingaggio dello stesso aereo: due consumi d'ingaggio, ri-pianificazione dopo ciascun episodio, bingo dopo il secondo | 40 (5 varianti × 8 seed) |

Metodi di test definiti nei moduli (contati sul codice a `a784a9e7`): S22 13, S23 16, S24 13, S25 12, S26 16, S27 8; i test dei
mixin di appoggio (`_GroundChecks` in S22, `_EtaChecks` in S23) sono eseguiti una volta per ogni classe che li eredita, quindi gli
eseguiti sono di più (S22: 16, come dice `F4_Differenze_Scenari.md`). Ogni scenario con un
interruttore ha una **variante di controllo con l'interruttore spento**, registrata nella fotografia come le altre: è
come si dimostra che lo scenario *distingue* la fase (con l'interruttore spento molti test falliscono: 7 su 17 per S23,
10 su 12 per S25, misurati con sonde fuori dal repository).

**S22 — presenza fuori dalla rotta** (F5-B). *S22-E1* (esperimento E1 dell'analisi, 8 seed): 3 BMP-2 fermi con sensore
`'ground'` dichiarato di 4,2 km contro un M1A2 la cui missione arriva a 4 km e finisce a 800 s; varianti 'finished'
(la missione è finita) e 'static' (lo stesso carro senza missione, riferimento): Red spara in 8/8 repliche in entrambe, in
'finished' ogni colpo parte **dopo** l'arrivo (811-828 s) e il carro è messo fuori combattimento in 8/8. *S22-E3*
(partenza a 1000 s verso l'esterno del sensore; 'not_departed' oltre la fine): Red spara in 7/8, ogni colpo **prima** della
partenza. *S22-AIR* (5 varianti): Red-Airbase (2 MiG-29S 'CAP' più un deposito, riferimento della base) contro Blue-Strike
(2 F-16C in sorvolo a 3000 m, fuoco solo sui bersagli parcheggiati): 'parked' (decollo a 900 s, strike a 0) MiG colpiti
in 8/8 (16/16 danneggiati, 9/16 distrutti), solo da `'test:agm'`, tutti i colpi prima del decollo; 'airborne' (strike a
1500 s, MiG già usciti di scena) nessun colpo; 'landed' (LAND sul deposito a 240 s) di nuovo a terra e colpiti, postura
`parking_cold`; 'no_base' (LAND senza riferimento a 30 km) escono di scena, postura `off_scene`; 'base_area' (LAND a
1,9 km dal deposito, senza riferimento) a terra e colpiti. Con `F5_PRESENCE` spento E1 'finished' e E3 'late' danno 0
colpi su 8 seed e nessun danno ai MiG in 'parked' e 'landed'.

**S23 — attese, TOT, ETA** (F5-C, rifatto il 2026-10-12 per il TOT per missione). *S23-CAP* (4 varianti: 'during',
'after', 'no_wait', 'waits_off'): 2 MiG-29S da -75 km al punto O in orbita per 1500 s; bombardieri che non sparano per O
a 1000 s ('during') o a 2200 s ('after'): la CAP spara in 8/8 (32 lanci tutti fra 877 e 927 s, dentro l'orbita,
13/16 bombardieri distrutti) solo nel passaggio dentro l'orbita; senza WAIT o con `F5_WAITS` spento nessun lancio. *S23-HOLD*:
un M1A2 con sosta di 600 s al punto W1 contro 3 BMP-2 con tiro dichiarato senza effetto: i colpi proseguono fino a
1541 s (con la sosta) contro 941 s (senza), ETA effettive (0, 800, 2600) contro (0, 800, 2000). *S23-TOT*: il caso
dell'utente, **TOT diversi per missioni della stessa Operazione** — uno *sweep* (2 F-16C 'Fighter_Sweep') anticipa lo
strike di `SWEEP_LEAD` = 120 s (stima di test), varianti 'own_tot' (partenza 0: attese di 300 s e 180 s al punto di
partenza), 'derived' (nessuna partenza: derivata), 'waits_off'; ciascuna missione raggiunge il **proprio** TOT.

**S24 — carburante** (F6-A). *S24-E5* (8 seed, 4 varianti): M1A2 con `fuel` = 0,002 (autonomia 426 km: 852 m) su 7 km,
esaurimento a 85,2 s; 'far' (rotta verso i BMP, fermo a 6,65 km): nessun colpo in 8/8; 'far_off' (vincolo spento,
l'esperimento E5 di prima): Red spara in 8/8 a 361-363 s, **oltre** il punto di esaurimento; 'near' (fermo a 3,9 km):
Red spara in 8/8 anche dopo 664 s. Esito: carro non distrutto, `FUEL_EXHAUSTED` a 85,2 s, missione `ABORTED`/`FUEL`.
*S24-GLIDE* (F-16C con carburante per 50 km a 5000 m, esaurimento a 200 s): 'glide' (base Blue a 20 km) planata fino a
~277 s e a terra (strike Red lancia solo dopo l'atterraggio); 'no_base' e 'enemy_base' perso a 200 s,
`DESTROYED`/`FUEL_EXHAUSTED`, salute 0 senza `DamageEvent`, missione `DESTROYED`; 'off' (vincolo spento) rotta completata
a secco. Le fixture dichiarano `EndCriteria(bingo=False)`: **con il bingo di default cambierebbero 24 esecuzioni di
S24-GLIDE** (decisione dell'utente da prendere: F6-B3 aperto, capitolo 9 §9.1). *S24-ORBIT* (MiG-29S in orbita):
'full' tre `FuelEvent` per tratto, la CAP spara in 8/8; 'dry' (carburante per mezza orbita) orbita esaurita dopo 750 s,
MiG perso, nessun lancio; 'per_leg_off' (`F6_FUEL_PER_LEG` spento) l'orbita non consuma, un solo evento.

**S25 — fine di attività** (F6-B1; ogni scenario ha i controlli 'undeclared' e 'switch_off', identici fra loro). *S25-WIN*:
F-16C con scorta imposta {AIM-9M: 2, M61A1: 500} (`winchester=('MISSILES_AAM',)`): due salve AIM-9M, poi nessuna, cannone
intatto, `WINCHESTER` a 16,5 s, missione `ABORTED`/`AMMUNITION`, e **prosegue passivo** (la scorta Red gli lancia contro
32 salve dopo la fine); i controlli lanciano 12 salve. *S25-DUR*: `max_duration_s` = 120, nessun lancio dopo, `COMPLETED`
(la durata è una fine regolare). *S25-POST*: postura `destroyed` per i distrutti, `off_scene` per gli altri; spento,
nessuna `destroyed`. *S25-DMG*: soglia 0,05 con un colpo che graffia, un solo lancio, `DAMAGE` alla prima risoluzione
(32,5 s), `ABORTED`/`DAMAGE`. *S25-TGT*: 2 F-16C su un deposito bersaglio GROUP, distrutto in 8/8 fra 133 e 149 s, nessun
lancio successivo sul deposito, `TARGET_DESTROYED`, `COMPLETED`.

**S26 — il bingo nel modello finale** (F6-B2 → G5; riorganizzato il 2026-10-18, **le 96 esecuzioni sono identiche** a quelle
di prima). *Blue-Flight*: un F-16C 'Strike' (autonomia di crociera del registro col loadout: 1570 km, 'max' 1140 km;
riserva di disimpegno ~0,085 del pieno) in volo a 5000 m da (10 km, 0) a (310 km, 0) a 250 m/s: rotta 0,191 alla
crociera (0,263 al regime di combattimento), soglia del G2 ~0,276. *Blue-Base* a (0, 0), ~11,2 km dal punto di comparsa e
a 10 km dalla rotta (non è una base alternativa); *Red-Site*, un BMP-2 a 260 km con sensore `'air'` dichiarato di 40 km e
tiro dichiarato senza effetto. Le varianti sono divise per ruolo:

- **modello finale**: 'none' (pieno: nessun bingo, un solo consumo d'ingaggio); 'bingo' (combattimento, 0,27, sotto la
  soglia: bingo alla partenza, scende subito sulla base, ~42 s, Red non spara mai; il validatore rifiuta);
  'transfer_return' (`Transport`, 0,15: ritroso e diretto alla base); 'transfer_continue' (`Transport`, 0,27: **continua**,
  ma se Red spara il consumo d'ingaggio rende il residuo insufficiente e, con la ri-pianificazione, l'aereo è **perso per
  carburante a fine rotta** con l'equipaggio recuperato); 'no_base' (nessuna base: perso per carburante a ~235,5 km);
  'bingo_off' (`EndCriteria(bingo=False)`, criterio della missione, non un interruttore: nessun controllo, perdita come
  'no_base'); 'post_engagement_bingo' (0,28, sopra la soglia alla partenza; secondo sito Red-Near a 100 km e **base
  alternativa sulla rotta** a (180 km, 2 km), sensore `'ground'` dell'F-16C dichiarato di 20 km perché le finestre dei due
  siti siano due episodi: dopo l'episodio con Red-Near il residuo è ~0,110 sotto il resto della rotta ~0,106 più la riserva
  ~0,085: **bingo alla fine dell'episodio**, regola di combattimento, la base alternativa (~42 km lungo la rotta e discesa)
  batte il ritroso (~145 km), atterraggio ~690 s, `ABORTED(BINGO)`, Red-Site mai incontrato);
- **controprova degli interruttori** (`SWITCH_CHECKS`): 'switch_off' (`F6_BINGO` spento), 'reverse_off' (`F6_BINGO_REVERSE_ROUTE`
  e `F6_BINGO_DISENGAGE_RESERVE` spenti: la F6-B2, rientro rettilineo con la riserva 0,1 a x ≈ 146,3 km), 'reserve_off'
  (`F6_BINGO_DISENGAGE_RESERVE` spento: la F6-B2bis, bingo a x ≈ 203,7 km), 'engagement_fuel_off' (`G3_ENGAGEMENT_FUEL`
  spento: la regola `'max'` della F6-A), 'replan_off' (`G4_REPLAN` spento, lo scenario di 'post_engagement_bingo': nessuna
  ri-pianificazione, l'aereo prosegue, incontra Red-Site, consuma due volte e il contatore arriva a zero con la rotta
  completata: il limite del G3). Un test (`test_variants_split_into_final_model_and_switch_checks`) verifica che le due
  liste partizionino le varianti; un test per regola storica verifica validatore, istante del bingo, tratti ed esito.

Le costanti di carburante dello scenario (`G2_FUEL` 0,27, `BINGO_FUEL` 0,28, `DRY_FUEL` 0,15) sono **di test**, verificate
nel test (`test_declared_fuels`) contro la rotta e la riserva ricalcolate dal registro.

**S27 — doppio ingaggio** (G5, 2026-10-18). *Blue-Flight*: un F-16C 'Strike' (consumo d'ingaggio = riserva 0,0852 del
pieno) in volo a 5000 m da (10 km, 0) a (510 km, 0) a 250 m/s (2000 s; rotta 0,318 alla crociera, 0,439 al regime `'max'`),
sensore `'ground'` dichiarato di 20 km; *Red-First* (BMP-2 a 100 km) e *Red-Second* (a 300 km), sensore `'air'` dichiarato di
40 km, tiro marcatore senza effetto; *Blue-Alternate* a (400 km, 2 km), entro 3 km dalla rotta e 60 km oltre la finestra
di Red-Second. Finestre ~[160, 520] s e ~[1000, 1320] s: **due episodi**. Carburante `DOUBLE_FUEL` = 0,53, dimostrato nel
test fra rotta + 2 riserve (~0,489) e rotta + 3 riserve (~0,574). Esito per variante (8 seed, in tutti sparano entrambi i
siti):

| Variante | Interruttore spento | Consumi d'ingaggio | Decisioni dopo l'episodio | Esito | Carburante finale |
|---|---|---|---|---|---|
| 'double' | — | 2 | ~524-532 s: nessun bingo (residuo ~0,361); ~1323-1327 s: `BINGO_ALTERNATE` (residuo ~0,149) | `ABORTED(BINGO)`, a terra su Blue-Alternate (`parking_cold`) | 0,1077 |
| 'transfer' (`Transport`) | — | 2 | nessun bingo; poi `BINGO_CONTINUE` | `COMPLETED`, `off_scene` a fine rotta | 0,0411 |
| 'replan_off' | `G4_REPLAN` | 2 | nessuna | `COMPLETED` | 0,0411 |
| 'episodes_off' | `G4_EPISODES` | 1 (un solo ingaggio: la componente connessa) | nessuna | `COMPLETED` | 0,1263 |
| 'engagement_fuel_off' | `G3_ENGAGEMENT_FUEL` | 0 (movimento al regime `'max'`) | nessuna | `COMPLETED` | 0,0914 |

Mostra: due consumi d'ingaggio dello stesso aereo nella stessa sessione (il limite «un consumo per sessione» del G3 è
risolto dal G4a, e 'episodes_off' ne è la controprova); la ri-pianificazione dopo **ciascun** episodio con il residuo
analitico (letta da una spia su `Mission_Adapter.mission_bingo_decision`, nessuna voce nuova nell'esito né nella
fotografia); il bingo con la regola di combattimento, dove la base alternativa in avanti (~60 km più la discesa) batte il
ritroso (~340 km, che ripasserebbe sopra entrambi i siti); il trasferimento che, sotto la soglia ma con carburante per la
rotta, continua consumando la riserva. Scelte: gli «ingaggi» sono di siti terrestri con tiro marcatore, **non di
intercettori aerei veri** (storia deterministica: nessun danno, nessun disingaggio, che farebbe scattare il rientro
forzato al posto del bingo); nessuna variante «senza base alternativa» (il ritroso ripasserebbe su Red-Second e
mescolerebbe due effetti, e il ritroso dopo l'episodio è già coperto da S5 e S24-ORBIT).

**S5 e le altre esecuzioni toccate da G4a e G4b.** Gli episodi (G4a) e la ri-pianificazione con l'uscita di scena (G4b)
hanno cambiato le esecuzioni in cui un aereo partecipa a più episodi o si disingaggia (in totale 165 delle 802 della
fotografia del G3; §8.7). S5 passa da tre a **otto varianti** (96 esecuzioni): 'press_on', 'default', 'resistant' più
'episodes_off' (G4a spento: la vecchia 'default'), 'with_base' e 'with_base_resistant' (una base aerea Blue 10 km dietro il
punto di comparsa, perché la formazione disingaggiata abbia dove rientrare), 'replan_off' (base, G4b spento) ed 'exit_off'
(senza base, uscita di scena spenta). Misura su 12 seed, «Blue distrutti» (L1/L2/L3 = strato che li ha distrutti): 'default'
(G4b + uscita di scena, senza base) 20, L2 spara in 1 replica, esito `ABORTED(DISENGAGED)` in 12; 'resistant' 31, L2 in 9,
`ABORTED(DISENGAGED)` 8, `COMPLETED` 1, `DESTROYED` 3; 'exit_off' 28, L2 in 12, `COMPLETED` 12; 'with_base' come 'default'
(storia identica, cambia solo il tratto finale, il carburante e la postura: `parking_cold` invece di `off_scene`);
'press_on' (non disingaggia) invariata 41; 'episodes_off' invariata 17. Con la dottrina di default e la base la formazione
disingaggiata a L1 (11 repliche) **rientra** dalla fine dell'episodio lungo la rotta a ritroso fino al punto di comparsa:
L2 non spara mai; sul ritroso ripassa su L1 (nuovo episodio, passiva) e in alcune repliche perde un altro aereo. Le misure
di S3 e S5 del §8.9 sono quelle della riprogettazione dell'11 ottobre e **non sono più quelle di oggi** per S5; gli
invarianti dei test sono stati aggiornati, non la composizione degli scenari (`Scenario_Fixtures.losses_of` somma le
perdite sugli episodi della stessa forza d'ingaggio; S13/S14/S21 leggono gli esiti per episodio; S7/S18 accettano episodi
successivi fra le sole forze aeree dopo un disingaggio).

**Test aggiunti dopo `84a47670`, per modulo** (a `a784a9e7`; i test di scenario sono nelle righe precedenti):

| Modulo di test | Cosa copre |
|---|---|
| `Test_Fuel_Model.py` (91 test; nuovo contenuto) | `TestLegFuelEvent`, `TestFuelExhaustion`, `TestGlide` (F6-A); `TestBingo`, `TestReverseRouteBingo` (F6-B2, F6-B2bis); `TestDisengagementReserve`, `TestEngagementFuel` (G1, G3); `TestBingoDecision` (G2: soglia, posizioni e residui arbitrari, rami dei due alberi, alternative avanti/indietro, limite 3,0/3,1 km, parità, nessuna base); `TestFuelAt`, `TestExhaustionFromAResidual`, `TestForcedReturn`, `TestExitScene` (G4b) |
| `Test_Mission_Adapter.py` | `TestHoldsAndEffectiveEtas`, `TestPresenceBeforeAndAfter`, `TestFinalPosture`, `TestF5Switches`, `TestTotPerMission`, `TestAirBaseArea` (F5); `TestBingoValidator`, `TestReverseRouteBingoValidator`, `TestReserveBingoValidator`, `TestMissionFuelMinimum` (i validatori, F6-B2 → G2) |
| `Test_Session_Simulator.py` | `TestPresenceAndPostures`, `TestWaitsAndEtas`, `TestEndCriteria`, `TestFuelExhaustion` (riscritta), `TestBingo`, `TestReserveBingo`, `TestEngagementFuel`, `TestEpisodes`, `TestEngagementEpisodes`, `TestReplanAfterEpisode` (G4b, con l'uscita di scena) |
| `Test_Contact_Scheduler.py` | `TestGroundedSchedule`, `TestGroundedTransitionsSplitWindows` (F5-A); il ritaglio `trim_contact_window` e `only_assets` (G4a/G4b) |
| `Test_Engagement_Resolver.py` | `TestGroundedInTime` (F5-A), `TestActivityEnd` (F6-B1) |
| `Test_Fire_Control.py`, `Test_Aircraft.py`, `Test_Mission_Types.py` | `TestWeaponCategory`; `emergency_fuel_flow` (3 test); `crew_recovered`, `Operation` senza `tot`, `FUEL_EXHAUSTED` |

**Suite a `a784a9e7` (v. §8.11 per quella attuale): 4385 test, OK (7 skipped)** (`F4_Differenze_Scenari.md`, sezione G5, verificata dall'utente il 2026-10-18; 10
in più dei 4375 del G4b: S26 +2, S27 +8). Numeri dichiarati dai documenti attraverso le fasi: 4039 (F4c) → 4072 (F5-A) → 4101 (F5-B) → 4131 (F5-C) → 4133 (TOT per missione) → 4166 (F6-A) → 4195 (F6-B1) → 4224 (F6-B2) → 4245 (F6-B2bis) → 4344 (G4a) → 4368 (G4b) → 4375 (uscita di scena) → 4385 (G5); G1, G2 e G3 non dichiarano un totale nel documento. I conteggi dei test di questo manuale sono quelli dei messaggi di
commit e di `F4_Differenze_Scenari.md`; **non sono stati rieseguiti** per questo aggiornamento (a differenza della
fotografia, il cui numero di esecuzioni è stato contato sul file).

## 8.11 Scenari e verifiche della fase F7 (F7a 2026-10-18, F7b 2026-10-20)

Le misure vengono da `Analysis/Document/F4_Differenze_Scenari.md` (sezioni «F7a», «Correzione dati A-10C», «F7b») e dai docstring
di `Test_Session_Scenarios_S28.py` e `_S29.py`; come sempre i test asseriscono proprietà **qualitative o strutturali**, mai un numero
calibrato, e ogni asserzione negativa ha una **premessa** provata dalla variante «libera» o «a interruttore spento» dello stesso
scenario (nessuna asserzione negativa vacua). Due scenari nuovi, in coda alla tabella `UNITS` di `Scenario_Baseline` (nomi stabili),
fire control dei **registri** (`make_registry_fire_control`), dottrina ad oltranza (`BOTH_HOLD`) per S28, 4 seed per variante.

| Scenario | Classe di test | Fase | Cosa esercita | Esecuzioni |
|---|---|---|---|---|
| **S28-ROE** | `TestS28RulesOfEngagement` | F7a | ROE e armi designate (capitolo 4 §4.32) | 20 (5 varianti × 4 seed) |
| **S28-CLASS** | `TestS28WeaponPolicyByMissionType` | F7a | politica d'armi per tipo di missione (capitolo 4 §4.33) | 24 (6 varianti × 4 seed) |
| **S28-ZONE** | `TestS28ZoneDesignation` | F7a | designazione geometrica con bersaglio `ZONE` | 8 (2 varianti × 4 seed) |
| **S29-AREA** | `TestS29AreaFire` | F7b | fuoco su posizione (capitolo 6 §6.23) | 12 (3 varianti × 4 seed) |

**S28-ROE.** Blue-Flight: 2 F-16C Block 52d 'Strike' (Mk-83, Mk-82, AIM-9M) a 3000 m da (-40 km, 0) al punto `ATTACK` (14 km, 0) e ritorno a
(-40 km, 0) lungo la stessa rotta (il waypoint `ATTACK` è l'indice 1); Red-Column (3 BMP-2) in (0, 0), **sulla rotta** all'andata e al
ritorno, e Red-Depot (3 BMP-2) in (12 km, 0), poco prima del punto `ATTACK`; sensore visivo dichiarato dei BMP-2 (come S19). Bersaglio
della missione: `GROUP` 'Red-Depot'. Varianti (nomi stabili): **'free'** (ROE di default: la colonna è un'opportunità e viene
bombardata già all'andata: premessa); **'priority'** (`priority_designated`, arma designata Mk-82): all'andata il volo *sorvola* la
colonna senza sparare e bombarda il deposito con la sola Mk-82; passato il punto `ATTACK` (sui tratti reali) e al ritorno bombarda la
colonna con le armi residue (Mk-83: la Mk-82, riservata, resta esclusa); **'only'** (`only_designated`): nessuna salva sulla colonna né
all'andata né al ritorno, almeno una sul deposito; **'hold'** (`weapon_hold`): nessuna salva offensiva; **'rules_off'** (come 'only'
con `F7_TARGET_RULES` spento): identica a 'free', evento per evento. Test: 6 (`test_free_bombs_the_column_as_an_opportunity`,
`test_only_designated_never_fires_at_the_column`, `test_free_bombs_the_column_while_approaching_premise`,
`test_priority_overflies_the_column_on_the_way_in_and_bombs_it_on_the_way_out`, `test_weapon_hold_fires_nothing`,
`test_switch_off_is_the_free_session_event_by_event`).

**S28-CLASS** (`*_off` = `F7_WEAPON_POLICY` spento). **'cap_low'/'cap_low_off'**: 2 F-15C in CAP a 300 m sopra 3 BMP-2: con la politica il
CAP non mitraglia il suolo, senza il cannone spara (premessa). **'sead'/'sead_off'**: 2 F-16C 'SEAD' (AGM-88) a 500 m contro Red-AD (2 BMP-2
e **uno Strela-10**, non un SAM a radar come il Tor, che abbatte la formazione prima che il cannone possa sparare: premessa non
ottenibile): con la politica solo l'AGM-88 e solo sul SAM, senza il cannone spara anche ai BMP-2. **'self_defence'/'self_defence_off'**: un F-16C
'Strike' e un A-10C 'Maverick/Gun CAS' (entrambi con `self_escort_capability` `True`, per l'A-10C dopo la correzione dei dati,
capitolo 4 §4.33) incrociano 2 MiG-29S 'CAP': con la politica entrambi si difendono con l'AIM-9M, senza anche l'A-10C spara ai MiG;
sensore 'air' dell'A-10C (30 km) e dei MiG (8 km) **dichiarato di test** (col sensore del registro i MiG sparerebbero per primi da 30 km
e abbatterebbero i Blu prima della portata dell'AIM-9M). Il caso *negativo* dell'autodifesa (loadout senza capacità = nessuna opzione
aria-aria) è provato nei test unitari con un loadout di test (`patch.dict`). 6 test.

**S28-ZONE.** 1 F-15C 'Eagle Sweep' in CAP con bersaglio `ZONE` di raggio 20 km in (0, 0) su una rotta a y = 8 km; Red-In (un MiG-29S)
parte dentro la zona e la attraversa a y = -5 km, Red-Out (un MiG-29S) passa a y = 24 km, sempre fuori zona ma a portata dell'AIM-9M (16 km
dalla rotta). 'zone_free': salve su entrambi (premessa); 'zone_only' (`only_designated`): nessuna salva su Red-Out, almeno una su
Red-In. **Limite verificato**: la designazione è valutata alla prima decisione sulla coppia, quindi Red-In deve essere in zona già
alla partenza (capitolo 4 §4.32). 2 test.

**S29-AREA.** Red-Art: 1 2S19-Msta (152 mm, 50 colpi) in (-15 km, 0), missione `Fire_Support` con un breve tratto `DEPARTURE` (-15 km, 0)
→ `OBJECTIVE` (-14,5 km, 0) e, sull'`OBJECTIVE`, `Fire_At_Point` di 40 colpi con avvio `AT_TIME` a 600 s, sul bersaglio `POINT` in (0, 0)
con provenienza `ESTIMATED` (`estimated_at` = -1800 s, `uncertainty_m` = 200 m): è dove stava Blue-Col mezz'ora prima della sessione.
Nessuno ha rilevato nessuno (i registri non dichiarano sensori di terra per carri e artiglieria): l'unico fuoco è quello su posizione.
Blue-Stay (2 BMP-2) è fermo nel punto; Blue-Col (4 BMP-2) vi era, e: **'stale'**, dalla partenza si sposta di 3 km verso est e vi
resta (all'impatto, 600 s più il tempo di volo, è a 3 km dal punto, fuori dal disco di dispersione di 200 m); **'on_target'**, non ha
missione, resta nel punto stimato; **'switch_off'**, come 'stale' con `F7_AREA_FIRE` spento (premessa: nessuno è colpito, nessuna
munizione consumata, nessun ingaggio). Le costanti d'impatto sono **STIME** (capitolo 6 §6.23): qui si verificano solo effetti
qualitativi, aggregando sui seed dove l'esito è casuale. 7 test: la premessa dell'interruttore spento; 'stale' colpisce chi è rimasto e
mai chi se n'è andato; 'on_target' colpisce la colonna; l'evento porta gli istanti dichiarati (munizioni a `t_fire` = 600 s, danni
all'impatto, 40 colpi pagati alla scorta, `engagement_outcomes == ((),)`); la scorta dell'artiglieria cala dei colpi sparati; il replay
con lo stesso `session_id` è identico; un `session_id` diverso cambia gli impatti.

**Strumenti nuovi di `Scenario_Fixtures`** (F7a/F7b; tutti con default che lasciano invariati gli scenari preesistenti): `missions_for(...,
weapons=, rules=, attack_waypoint=, actions=)` — le armi designate (applicate a tutti gli asset delle missioni), la `MissionRules` (ROE)
di tutte le missioni, l'indice del punto con ruolo `ATTACK` e le azioni per punto (es. `Fire_At_Point`); `run_with_salvos` — `run(...)` più
le salve (`Salvo`, con tiratore, bersaglio e `spec.weapon`) di tutti gli episodi, registrate avvolgendo `resolve_engagement` senza
toccarne l'esito (il `SessionOutcome` non porta il bersaglio delle salve); e il logger di `Logic.Area_Fire` fra quelli silenziati.

**La fotografia** (§8.7): F7a 918 → 970 esecuzioni (918 identiche, 0 cambiate, 52 nuove); correzione A-10C 970 (966 identiche, 4 cambiate, tutte
`S28-CLASS/*/self_defence`); F7b 970 → 982 (970 identiche, 0 cambiate, 12 nuove). **Nessuna esecuzione preesistente alla F7 cambia**: nessuna
missione degli scenari preesistenti dichiara ROE, armi designate o azioni `Fire_At_Point` (salvo S19AD, migrato alle regole di missione e identico), la politica d'armi non scarta nulla negli scenari (sonda
dichiarata da `F4_Differenze_Scenari.md`, non rieseguita), e gli stream degli ingaggi e della tempra non cambiano.

**Test aggiunti dalla F7**, per modulo (contati sul codice a `dcedc541`: metodi `test_` aggiunti nei commit `9f87a3ad` e `dcedc541`):

| Modulo di test | Cosa copre | Test |
|---|---|---|
| `Test_Context.py` | `TestMissionWeaponPolicy`: tabella della politica d'armi e `mission_weapon_policy` | 6 |
| `Test_Mission_Types.py` | `Target.asset_ids`, `MissionAsset.weapons`, `designated_weapons` (F7a, 5); `TestFireAtPoint`: validazione dell'azione `Fire_At_Point` (F7b, 9) | 5 + 9 |
| `Test_Fire_Control.py` | `weapon_tasks`, `target_class`, `restrict_by_policy`, `WeaponPolicy` | 19 |
| `Test_Engagement_Resolver.py` | `TestTargetRules` (ROE, designato per id e per area, fasi di `priority_designated`, `return_fire`, armi designate, `apply_target_rules` pura, validazione di `TargetRules`) | 29 |
| `Test_Mission_Adapter.py` | `designated_targets`, `target_rules`, `weapon_policies` (F7a) | 20 |
| `Test_Session_Simulator.py` | `TestMissionEngagementRules`: cablaggio e interruttori (F7a) | 8 |
| `Test_Session_Scenarios_S19_Air_Defence.py` | `TestS19MissionRulesReplaceTheTestFilters` | 3 |
| `Test_Session_Scenarios_S28.py` (nuovo) | S28-ROE 6, S28-CLASS 6, S28-ZONE 2 | 14 |
| `Test_Area_Fire.py` (nuovo) | `TestDispersion` 3, `TestFireOrders` 7, `TestResolveAreaFire` 23, `TestAreaFireWeapon` 7, `TestAreaFireInSession` 9 (costanti d'ordine, applicazione agli asset, `G4_EPISODES` spento, interruttore, postura `destroyed`, fine di attività, tiratore distrutto, tiro e impatto oltre la fine) | 49 |
| `Test_Session_Scenarios_S29.py` (nuovo) | S29-AREA | 7 |

I conteggi per classe sono quelli dei metodi `test_` definiti; sommano a **104** per la F7a (contro i 4385 → 4489 dichiarati) e a **65** per la F7b
(4490 → 4555), più 1 netto per la correzione A-10C (4489 → 4490: riscritti i test che si appoggiavano al dato errato, caso negativo con un
loadout di test, caso positivo sui loadout reali, `S28 'self_defence'` caso positivo). **Divergenza minore**: `F4_Differenze_Scenari.md` elenca
`TestTargetRules (30)`, ma la classe definisce **29** metodi e la somma 104 torna solo con 29. Come per le fasi precedenti i totali di
suite sono quelli dei messaggi di commit e di `F4_Differenze_Scenari.md`; **non sono stati rieseguiti** (la fotografia è stata contata
sul file: 982).

## 8.12 Scenari e verifiche della fase F8 (F8a-F8c 2026-10-22/23; dati F8-R 2026-10-23; difetto 26 2026-10-29)

Le misure vengono da `Analysis/Document/F4_Differenze_Scenari.md` (sezione «F8»), dai rapporti `Rapporti/Rapporto_F8a_oc-developer.md` … `Rapporto_F8c3_oc-developer.md`,
dal Piano §5 (deviazione 25) e dal docstring di `Test_Session_Scenarios_S30.py`; i numeri di suite e confronto sono quelli già dichiarati da quei documenti e **non sono
stati rieseguiti**. Come sempre i test asseriscono proprietà **qualitative o strutturali**: le uniche novità numeriche sono le tabelle dei tempi (STIME, capitolo 7 §7.13), e
i test ne calcolano gli attesi dalle costanti e dal registro, mai da numeri scritti a mano; i tempi sono quelli della ricerca F8-R (`dc53af99`), in parte ancora STIME dichiarate nei
commenti di `Context` (capitolo 7 §7.13). **La F8 non cambia nessuna esecuzione preesistente**: tutto il ciclo di
campagna è fuori da `run_session` (capitolo 6 §6.24-6.27). Lo stesso vale per la correzione del difetto 26 (`be8559d7`, sezione «S30-ABSENT» sotto): 986 identiche + 3 nuove.

### S30-CAMPAIGN (`TestS30CampaignSequence`, 4 esecuzioni, 10 test)

Quattro sessioni disgiunte condotte da `Session_Campaign.run_campaign_session`, tutte nel `setUpClass` (così `Scenario_Baseline.capture` le registra come quattro
esecuzioni: `S30-CAMPAIGN/S30-CAMPAIGN-1` … `-4`, una chiave per sessione, nessuna variante). **Nessun contatto, nessuna estrazione RNG**: la storia dipende solo da geometria,
tempi e costanti. Forze (`_build_forces`, `Test_Session_Scenarios_S30.py:167-186`): **Blue-Base** (base aerea con un deposito `'Farp'` in (0, 0)), **Blue-Wing** (2 F-16C Block 52d
con loadout `Strike` parcheggiati sulla base; missione ad anello `DEPARTURE` → `NAV` (100 km, 0, 5000 m) → `LAND`, partenza dal parcheggio), **Blue-Mech** (2 M1A2-Abrams in (0, −20 km):
`mbt0` in missione `Movement` fino a (10 km, −20 km); `mbt1` senza missione e **già danneggiato prima del registro**, `health = 60`) e **Red-Depot** (una struttura Red a (300 km, 0),
nessun sensore utile). Le posizioni sono costanti dichiarate di test, non dati tarati; le velocità sono quelle nominali del registro.

| Sessione | Finestra [s] | Che cosa mostra |
|---|---|---|
| `S30-CAMPAIGN-1` | [0, 7200] (`SessionRules().window(0)`) | le due missioni; `mbt0` a (10 km, −20 km) in `final_positions` e in `asset.position`; gli F-16C a terra sulla base (`parking_cold`); il registro: F-16C pronti a `movement_ends + turnaround` (classe `Fighter`), `mbt0` a `arrivo + GROUND_TURNAROUND_S`, `mbt1` a `7200 + REPAIR_TIME_FULL_S['ground'] × 0,4` (riparazione in corso, salute 60) |
| `S30-CAMPAIGN-2` | [7200, 14400] (`t2 = ledger.last_end`) | **asset non pronto escluso**: un ordine con una missione per `mbt0` è rifiutato con `ASSET_NOT_READY` (precondizione verificata con un messaggio esplicito: `ready_at('mbt0') > t2`); poi la sessione senza missioni: `final_positions['mbt0']` = (10 km, −20 km) — **posizione ripresa**, `mbt0` è dove l'ha lasciato la 1 — e `mbt1` ancora a salute 60 |
| `S30-CAMPAIGN-3` | `t3 = max(ledger.last_end, ledger.ready_at('mbt0'))` | `mbt0` **rifornito** (carburante = pieno del registro meno il solo consumo di questa sessione) e di nuovo impiegabile; una nuova missione da (10 km, −20 km) a (20 km, −20 km), costruita **dopo** la sessione 2 con `F.missions_for` (che legge `asset.position`, quindi parte dalla posizione persistita), accettata; `mbt1` ancora in riparazione |
| `S30-CAMPAIGN-4` | `t4 = max(ledger.last_end, ledger.ready_at('mbt1'))` | `mbt1` **riparato** (salute 100) e tolto dal registro, impiegabile |

Gli istanti sono calcolati in `setUpClass` dalle costanti e dal registro. Con i valori attuali (letti dalla fotografia e dalle costanti, **non** da una nuova esecuzione): `mbt0` arriva a 654,5 s
(10 km a velocità nominale), quindi `ready_at('mbt0')` = 654,5 + 21 600 = **22 254,5 s** e la sessione 3 è [22 254,5; 29 454,5]; gli F-16C finiscono la rotta a 750,9 s e sono pronti a 750,9 + 10 800 =
11 550,9 s (pronti dalla sessione 3, non dalla 2); la riparazione di `mbt1` finisce a 7 200 + 0,4 × 86 400 = **41 760 s** (sessione 4: [41 760; 48 960]), e **non riparte** nelle sessioni 2 e 3 (regola 2 della
prontezza, capitolo 6 §6.26).

*Diagramma D55 — la sequenza di S30-CAMPAIGN sull'asse del tempo di campagna e i punti in cui gli asset tornano pronti (F8c).*

```mermaid
flowchart LR
    S1["S30-CAMPAIGN-1<br/>[0, 7200]<br/>due missioni:<br/>F-16C ad anello, mbt0 a 10 km"]
    S2["S30-CAMPAIGN-2<br/>[7200, 14400]<br/>mbt0 rifiutato (non pronto),<br/>poi nessuna missione:<br/>posizione ripresa"]
    S3["S30-CAMPAIGN-3<br/>[22254,5, 29454,5]<br/>mbt0 rifornito,<br/>nuova missione da 10 a 20 km"]
    S4["S30-CAMPAIGN-4<br/>[41760, 48960]<br/>mbt1 riparato,<br/>fuori dal registro"]
    S1 --> S2 --> S3 --> S4
    RF["F-16C pronti<br/>a 11550,9"] -.-> S3
    RM["mbt0 pronto<br/>a 22254,5"] -.->|"inizio della sessione 3"| S3
    RR["mbt1 riparato<br/>a 41760"] -.->|"inizio della sessione 4"| S4
```

Test (10: gli 8 scritti dall'esecutore del blocco 3 più 2 aggiunti dalla sessione principale alla chiusura della F8c, `3fb25089`): `test_positions_persist` (le posizioni delle sessioni 1-3), `test_not_ready_asset_is_rejected`
(`ASSET_NOT_READY` per `mbt0`), `test_aircraft_land_on_base` e `test_session1_readiness_records` (i due aggiunti: la postura `parking_cold` e la posizione di parcheggio degli F-16C, e i `ready_at` di F-16C, `mbt0` e `mbt1` calcolati sulle
costanti e sul registro), `test_ready_assets` (esattamente gli asset non distrutti e pronti a `t`), `test_repair_in_progress_then_done` (`mbt1` salute 60 nelle sessioni 1-3 e 100 nella 4), `test_turnaround_rearms_and_refuels`
(carburante e scorta tornati al pieno del registro), `test_sessions_are_disjoint` (`SESSION_OVERLAP`), `test_ledger_round_trip` (`add_ledger`/`get_ledger`/`from_dict` identico) e `test_restore_position`
(`restore(..., restore_position=True)` su forze ricostruite). **Premesse esplicite**: alcune asserzioni dipendono da una precondizione sui tempi (per esempio `ready_at('mbt0') > t2`) e la dichiarano con un messaggio; se una ricerca futura le rendesse false
va allungata la rotta della sessione 1, non tolta l'asserzione.

**Limiti dello scenario** (dichiarati): nessun contatto, quindi nessun danno in sessione (il danno di `mbt1` è anteriore al registro); un solo aereo-tipo (F-16C) e due mezzi terrestri; il test del rifiuto usa forze costruite a parte (`_build_forces()` di nuovo) per non
toccare quelle della sequenza.

### S30-ABSENT (`TestS30AbsentForce`, 3 esecuzioni, 4 test; difetto 26, `be8559d7`)

Lo scenario prova la correzione del capitolo 6 §6.26: una **forza assente** da una sessione conserva i suoi record di prontezza, e il processo concluso mentre è assente si applica al suo ritorno. Usa le stesse
forze di S30-CAMPAIGN (`_build_forces`), ma una sola missione (`mbt0` verso (10 km, −20 km): `_movement_mission`, `Test_Session_Scenarios_S30.py:150`) e tre sessioni condotte da `run_campaign_session`, tutte
nel `setUpClass` (`TestS30AbsentForce`, `:445`): chiavi `S30-ABSENT/S30-ABSENT-1` … `-3` (`A1`, `A2`, `A3`, `:106`). **Nessun contatto, nessuna estrazione RNG**. È registrato in `Scenario_Baseline.UNITS` (`:411-413`).

| Sessione | Forze passate | Che cosa mostra |
|---|---|---|
| `S30-ABSENT-1` | `Blue-Base`, `Blue-Wing`, `Blue-Mech`; finestra [0, 7200] | turnaround di `mbt0` (in missione) e riparazione di `mbt1` (salute 60, danno anteriore al registro): due record |
| `S30-ABSENT-2` | **senza** `Blue-Mech`; da `t2 = max(last_end, ready_at('mbt0'))` | il turnaround di `mbt0` è **già concluso** quando la sessione inizia, ma `mbt0` non c'è: il suo record concluso **resta**; il record di `mbt1` (riparazione ancora in corso) attraversa la sessione **identico** (non perso, non ripartito, non esteso); un ordine con una missione per `mbt1` alla fine della sessione è rifiutato con `ASSET_NOT_READY` |
| `S30-ABSENT-3` | di nuovo con `Blue-Mech`; da `t3 = max(last_end, ready_at('mbt1'))` | la sessione parte alla fine della riparazione registrata nella sessione 1 (non ripartita): `mbt1` esce **riparato** (salute 100) e fuori dal registro; `mbt0` **rifornito al ritorno** (carburante = pieno) e fuori dal registro |

*Diagramma D56 — la sequenza di S30-ABSENT: dove sta il record di ciascun asset (difetto 26).*

```mermaid
flowchart LR
    S1["S30-ABSENT-1<br/>con Blue-Mech<br/>registro: mbt0 (turnaround),<br/>mbt1 (riparazione)"]
    S2["S30-ABSENT-2<br/>SENZA Blue-Mech<br/>mbt0 concluso: record conservato<br/>mbt1 in corso: record identico"]
    S3["S30-ABSENT-3<br/>con Blue-Mech<br/>mbt0 rifornito, mbt1 riparato:<br/>registro vuoto"]
    S1 --> S2 --> S3
```

Con i tempi attuali (valori della Proposta, misurati con una sonda in sola lettura, **non** da una nuova esecuzione per questo aggiornamento; coincidono con quelli di S30-CAMPAIGN): `t2` = 22 254,5 s (`mbt0` pronto) e
`mbt1` pronto a 41 760 s, quindi la sessione 3 è [41 760; 48 960]. Prima della correzione il registro dopo la sessione 2 era **vuoto**: un ordine per `mbt1` a 29 454,5 s era accettato, la sessione 3 partiva a 29 454,5 s con `mbt1` a
salute 60 e la sua riparazione ripartiva da capo (fine a 71 214,5 s). Gli istanti non sono scritti a mano nei test: li calcola `setUpClass` dal registro e da `Context`.

Test (4): `test_absent_force_keeps_pending_record` (il record di `mbt1` attraversa la sessione 2 identico; `mbt1` non è fra le posture della sessione 2), `test_absent_asset_still_not_ready` (l'ordine con una missione per
`mbt1` — `_mbt1_movement_mission` — è rifiutato con `ASSET_NOT_READY`, su forze costruite a parte), `test_repair_continues_across_absence` (`t3` = fine della riparazione della sessione 1; salute 60 / 60 / 100 nelle tre
sessioni; `mbt1` fuori dal registro alla fine) e `test_concluded_process_of_absent_asset` (il record di `mbt0` resta identico nella sessione 2, il carburante resta quello vecchio — pieno meno il consumo della sessione 1 —
e torna al pieno nella 3; `mbt0` fuori dal registro). **Premesse esplicite** con messaggio: `ready_at('mbt0') ≤ t2` e `ready_at('mbt1')` oltre la fine della sessione 2 valgono con i tempi di `Context` (turnaround a terra
21 600 s, STIMA DI PROGETTO; riparazione a terra 86 400 s, confidenza bassa); se un cambio dei tempi le rendesse false va rivista la sequenza, non tolta l'asserzione. **Limite**: la scelta 3b (il record concluso resta) è fissata dalla
fotografia installata; la scelta opposta (3a) avrebbe dato un carburante di `mbt0` diverso nella sessione 3.

### Test aggiunti dalla F8 (contati sul codice: metodi `test_` aggiunti da `dcedc541` a `fa5fbf1e`)

| Modulo di test | Cosa copre | Test |
|---|---|---|
| `Test_Campaign_Types.py` (nuovo) | `SessionRules` (default, `window`, durate errate, default > max), `SessionViolation`, `SessionValidationError` (è un `ValueError`, una riga per violazione), `SessionRecord`, `ReadyRecord` (tempi nulli, `ready_at` troppo presto, `rearm`/`repair`), `CampaignLedger` (immutabile, `last_end`, `is_ready`, `with_session`, `with_readiness`, `to_dict`/`from_dict` serializzabili con `json.dumps`) | 41 |
| `Test_Session_Validator.py` (nuovo) | `validate_session`/`check_session`: un ordine valido, un caso per codice (sessione aperta, troppo lunga, sovrapposta, blocco assente, asset distrutto, non pronto, missione oltre la fine, `FUEL_MINIMUM` e `BINGO_AT_START` insieme e con `F6_BINGO` spento), violazioni multiple raccolte in ordine, `bingo=False` non controllato, missione sul posto ammessa, nessuna mutazione degli asset | 16 |
| `Test_Readiness.py` (nuovo) | `asset_domain`, `turnaround_class` (stringa, enum, dal registro, ignota, non aerei), `turnaround_s` (ogni classe, default con warning, terra, mare), `repair_s` (intatto, lineare, terra, distrutto), `readiness_after_session` (distrutto, `movement_ends`, ripiego su `end_time`, consumo senza missione, danno senza novità, riparazione non riavviata, ultimo danno, processo precedente più lungo, `record_session`), `apply_campaign_processes` (riparazione, riarmo dell'aereo, rifornimento del veicolo, record non concluso, distrutto, idempotenza), `ready_assets`. **Difetto 26** (+4 netti): `readiness_after_session` riporta il record di un asset non passato, guardia (un asset distrutto *e passato* perde il suo record), `record_session` conserva il record dell'asset assente; `apply_campaign_processes` conserva il record concluso di un asset assente senza warning (il vecchio test «asset assente → record tolto con warning» è riscritto) e lo applica quando l'asset torna | 36 (32 a `fa5fbf1e`) |
| `Test_Session_Campaign.py` (nuovo) | `apply_final_positions` (terra, aereo parcheggiato, `off_scene` non spostato, in volo con warning, distrutto senza warning, asset senza posizione, arrotondamento a `OFFSET_DECIMALS`); `run_campaign_session` (ordine non valido: solleva e `run_session` non è chiamata; ordine valido: chiamata e registrazione) ; difetto 26: una forza non passata alla sessione conserva il record di prontezza di un suo asset | 10 (9 a `fa5fbf1e`) |
| `Test_Session_Scenarios_S30.py` (nuovo) | S30-CAMPAIGN (10); dal difetto 26 anche S30-ABSENT (`TestS30AbsentForce`, 4) | 14 (10 a `fa5fbf1e`) |
| `Test_Mission_Types.py` | `test_in_progress`; `TestOperationOutcome` (ordine, coercizione da stringa, immutabilità, validazione) | 5 |
| `Test_Session_Types.py` | `TestOperationOutcomeFunction` (le tre regole, ordine degli stati, missione mancante), `TestSessionOutcomeF8Fields` (default vuoti, validazione e ordinamento dei tre mapping, `assemble_session_outcome`) | 10 |
| `Test_Session_Simulator.py` | `TestSessionBlocks` (2), `TestMissionBeyondSessionWarning` (1), `TestF8bCampaignOutcome` (5: posizioni finali, fine del movimento, esaurimento, esito d'Operazione con interruttore spento, chiave per `operation_id`); `test_route_cut_by_the_session_end_fails` → `..._is_in_progress` più la controprova `..._off_is_failed` | 9 (netti: 10 aggiunti, 1 rinominato) |
| `Test_Mission_Adapter.py` | `TestMissionPlannedEnd` (massimo degli arrivi, con attese, sul posto con e senza `max_duration_s`) | 4 |
| `Test_Context.py` | `TestReadinessTables` (ogni `Air_Asset_Type` ha un turnaround, valori > 0, `REPAIR_TIME_FULL_S` ha `air`/`ground`/`sea`): verificano la struttura, **non i numeri** | 3 |
| `Test_Campaign_State.py` | `TestCampaignStateLedger` (`add_ledger`/`get_ledger`, `KeyError`), `TestCampaignStateRestorePosition` (default non tocca la posizione, `True` la imposta, snapshot senza posizione) | 7 |

I conteggi dei moduli nuovi e modificati dalla F8 (la somma usa i valori a `fa5fbf1e`, cioè 32, 9 e 10 per i tre moduli che il difetto 26 ha poi toccato) sommano a **146**, esattamente la differenza fra i 4555 test di `dcedc541` e i 4701 di `fa5fbf1e` (suite dichiarate, non rieseguite). **Il difetto 26 (`be8559d7`) ne aggiunge 9 netti**
(Test_Readiness 32 → 36, Test_Session_Campaign 9 → 10, Test_Session_Scenarios_S30 10 → 14; contati sul codice con `grep -c "    def test"`, verificando anche i valori a `630689f9`): 4701 → **4710**, totale dichiarato dal rapporto, non rieseguito. Cambia anche
`Test_Tactical_Evaluation.testCalcFightResult` (seme fisso e ripristino dello stato globale): usava il `random` globale con una tolleranza `delta=3` superata nello 0,68% delle
estrazioni (136 su 20 000), da cui un fallimento intermittente **preesistente e non legato alla F8** (`F4_Differenze_Scenari.md`, sezione F8). **Controllo di copertura**: `Test_Session_Validator` non ha un test dedicato per `MISSION_SPEED` né
per il caso positivo di `MISSION_START_INVALID` (verificato cercando i codici nel modulo; sono citati solo `assertNotIn` per la missione sul posto); `check_mission_speed` ha comunque i propri test in `Test_Mission_Adapter`. **La sorte dei record di prontezza di un asset non
passato a `readiness_after_session`** — che fino al difetto 26 nessun test copriva (capitolo 9 §9.6 voce 26, ora chiusa) — è coperta dai test di cui sopra e da S30-ABSENT.

## 8.13 Scenari e verifiche dei sensori (D-4c e D-4b, 2026-11-04; blocco C dei siti fissi, 2026-11-05)

Le misure vengono dai rapporti `Rapporti/Rapporto_sensori_A_des-developer.md`, `Rapporto_sensori_B_oc-developer.md` e `Rapporto_sensori_C_des-developer.md` e dal confronto `.ai-run/confronto.log`; **suite e confronto non sono stati rieseguiti** per questo aggiornamento (numeri in
testa al capitolo). Come per ogni scenario, i test asseriscono proprietà **qualitative o strutturali**, mai un numero di calibrazione. I piani sono `Analysis/Document/Proposta_Dati_Sensori_EWR_Visivo.md` (§4, blocchi A e B) e `Analysis/Document/Proposta_Dati_Sensori_EWR_Siti_Fissi.md` (§4, blocco C).

### S31-VISUAL (`TestS31VisualSensor`, 20 esecuzioni, 5 test) e `TestS31VisualSensorRanges` (1 test)

Il modulo è `Test/Test_Session_Scenarios_S31.py`. Prosegue S19AD (§8.6) con la stessa geometria: una linea Red di 3 `BMP-2` con sensore dichiarato di test, in (0, 0), una difesa aerea in (1000, −300) (`DEFENCE_POSITION`, `:55`; asset `Red-Line/ad0`,
`DEFENCE`, `:54`), **4 A-10C** `Maverick/Gun CAS` da (−40 km, 0), rotta di sorvolo, bersaglio ristretto ai 3 BMP-2 (ROE `only_designated`), soglie `BOTH_HOLD`. **Cinque varianti, quattro semi** (`S31-VISUAL-0..3`, `SEEDS`, `:44`), con lo stesso `session_id` per le cinque varianti
di un seme (la fotografia numera le esecuzioni per occorrenza del `session_id`); la tabella `VARIANT_SPEC` (`:46-52`) dà modello della difesa, quota degli A-10C e stato dell'interruttore:

| Variante | Difesa | Quota A-10C | `D4C_VISUAL_SENSOR` | Che cosa verifica |
|---|---|---|---|---|
| `zsu` | `ZSU-57-2` | 3000 m | acceso | la ZSU vede a 6 km e spara (solo `S-68-57mm`: quota massima 4000 m) |
| `zsu_off` | `ZSU-57-2` | 3000 m | **spento** | premessa: il comportamento precedente, **nessun colpo** |
| `vads_low` | `M163-VADS` | 500 m | acceso | il Vulcan (quota fino a 1000 m) spara (solo `M61-Vulcan-20mm`) |
| `vads_low_off` | `M163-VADS` | 500 m | **spento** | nessun colpo |
| `vads_high` | `M163-VADS` | 3000 m | acceso | il sensore vede a 6 km, ma l'arma arriva a 1000 m di quota: **nessun colpo** — rilevare non è intercettare |

L'interruttore è sostituito con `patch.object(<modulo di Mobile>, 'D4C_VISUAL_SENSOR', ...)` attorno alla costruzione delle forze **e** alla sessione (`run_variant`, `:69-82`): è il modulo che contiene davvero `Mobile`, ricavato con `sys.modules[Mobile.__module__]` (`:41`), perché
`detection_range` legge l'interruttore a ogni chiamata (capitolo 3 §3.5). I cinque test (`TestS31VisualSensor`, `:109`): `test_mavericks_are_launched` (premessa non vacua: in ogni variante gli A-10C lanciano Maverick), `test_without_the_visual_sensor_the_aaa_never_fires`,
`test_zsu_with_the_visual_sensor_fires`, `test_vads_with_the_visual_sensor_fires_at_low_altitude`, `test_vads_sees_but_cannot_reach_aircraft_at_3000_m`. `TestS31VisualSensorRanges` (`:93`, **fuori dalla fotografia**, nessuna sessione) controlla che
`Contact_Scheduler.mutual_detection_ranges(zsu, a10)[0]` valga 6000 m con l'interruttore acceso e `None` spento. Un valore di colpi sparati o di perdite Blue **non** è asserito (la sonda dell'esecutore dà colpi della difesa di 150 per `zsu` e circa 650-700 per `vads_low`, **non** riprodotti in
nessun test: sono solo un ordine di grandezza della sonda, non un dato). La fotografia registra l'unità come `S31-VISUAL` in coda alla tabella `UNITS` (§8.7).

### Test aggiunti dal blocco A (D-4c: +17 netti, 4710 → 4727)

| Modulo di test | Cosa copre | Test |
|---|---|---|
| `Test_Mobile.py`, `TestDetectionRangeVisualSensor` (`:1175`) | il visivo è il **terzo** sensore (`DETECTION_SENSORS == ('radar', 'TVD', 'visual')`); un asset solo visivo ha 6000 m in `air` e `None` in `ground`; composizione col **massimo** (radar 5 km → 6000 m, radar 20 km → 20 000 m); `sensor='visual'` lo isola; con l'interruttore spento `detection_range` e `detection_range(..., sensor='visual')` dànno `None` e il radar resta | 5 |
| `Test_Vehicle_Data.py`, `TestVisualSensorRecords` (`:1646`; era `:1643` prima del blocco C, che aggiunge 3 righe a `:713-721`) | ZSU-57-2 e M163-VADS: `radar` e `TVD` `False`, `visual['capabilities']['air'] == (True, {tracking, 6, engagement, 1})`, `ground`/`sea` falsi; **nessun altro record** ha `visual` (è `None`); `_TVD_eval` e `_radar_eval` dei due restano 0,0 (non entra negli score); il costruttore usa `visual=None` di default | 4 |
| `Test_Threat_AA_Factory.py`, `TestBuildDetectionThreat` (classe `:393`; i tre test a `:443`, `:457`, `:466`) | `test_visual_fallback_systems_detect_by_sight` (volume di 6 km, sensore `'visual'`, a 1000 m e a 30 m: l'orizzonte non limita) e `..._switch_off_gives_none` (spento: nessun volume di rilevamento, l'intercettazione resta) **sostituiscono** `test_systems_without_sensor_data_give_none`; `test_sensor_tables_are_consistent` (la tabella `EFFECTIVE_EARTH_RADIUS_FACTOR` copre gli stessi sensori di `DETECTION_SENSORS`) | 3 (−1 sostituito: +2 netti) |
| `Test_Session_Scenarios_S31.py` (nuovo) | S31-VISUAL (5) e `TestS31VisualSensorRanges` (1), v. sopra | 6 |

Il totale 5 + 4 + 2 + 6 = **17** coincide con 4727 − 4710 (conteggio dei metodi `test_` letto nei file; la suite non è stata rieseguita).

### Test aggiunti dal blocco B (D-4b: +15, 4727 → 4742): `Test/Test_EWR_Data.py` (nuovo)

| Classe | Cosa copre | Test |
|---|---|---|
| `TestEWRRecords` (`:84`; era `:61` prima del blocco C, che aggiunge docstring, import e costanti in testa al file) | gli otto modelli sono registrati con `category` e `roles` `'EWR'`; il radar è di sola scoperta aria (`air[0]` vero, `ground`/`sea` falsi, `tracking_range` ed `engagement_range` 0); le `acquisition_range` attese per modello; `multi_target_capacity` (P-18 = 10, gli altri 0); nessuna arma, `TVD` `False`, nessun `visual`; **`reliability` = la stima generica dichiarata `{'mtbf': 45, 'mttr': 4}`** per tutti e otto; coerenza degli `acquisition_profile` (quote e portate strettamente crescenti, portata alla quota di riferimento uguale ad `acquisition_range`); `antenna_height` solo per lo SCR-270 (16,8) | 8 |
| `TestEWRDoNotShiftTheCombatScores` (`:162`) | la popolazione globale del combat score **esclude** gli EWR (un EWR estremo di prova non sposta il valore di T-90M); i valori globali degli otto EWR sono in [0, 1]; il valore globale dei modelli non-EWR coincide con `_normalize` sui soli non-EWR | 3 |
| `TestEWRAsAssets` (`:205`) | un EWR asset ha `isEWR` vero e combat power di terra 0; dà un volume di rilevamento (P-18: 180 km a 10 000 m, sotto l'orizzonte a 500 m) senza minacce d'intercettazione; emette (`emits_radar`) ma ha `sam_category` e profilo AD `None` ed è **fuori dal catalogo RWR**; in una sessione DES (un P-18 contro un A-10C a 3000 m, `Maverick/Gun CAS`, 1800 s) la sessione gira senza errori e **nessun `AmmunitionEvent` ha l'EWR come asset** (il test **non** asserisce che l'EWR rilevi l'aereo: la rilevazione in sessione è documentata dalla sonda E-4 della Proposta §1.3, non da un'asserzione) | 4 |

La somma 8 + 3 + 4 = 15 coincide con 4742 − 4727. **Nessuna unità nuova nella fotografia per il blocco B**: lo scenario EWR con SAM e cueing appartiene alla D-7 (fuori perimetro, capitolo 9). **Non coperto da test** (letto nel codice, non verificato da un'asserzione):
l'uso di `acquisition_profile` nel motore (nessun codice lo legge: i test ne verificano solo la coerenza interna), la rilevazione di un EWR in sessione e la sorte degli inventari di campagna EWR (vuoti secondo la Proposta, decisione 17).

### Test aggiunti dal blocco C (D-4b, siti EWR fissi: +15, 4742 → 4757): `Test/Test_EWR_Data.py` (esteso, da 15 a 30 test) e un test adattato

Le costanti di modulo dei test (`:66-81`) fissano i valori attesi: `FIXED_SITE_MODELS` (modello → `acquisition_range` in km: AN-FPS-117 330, Chain-Home 160, AMES-Type-7 140, AMES-Type-80 390, Wassermann 190, Mammut 300, P-14-Lena 400), `FIXED_SITE_RELIABILITY` (solo l'AN-FPS-117, `{'mtbf': 2000, 'mttr': 0.75}`; gli altri 45/4), `FIXED_SITE_PROFILES`
(Type 7 e Wassermann), `FIXED_SITE_REFERENCE_QUOTAS` (6100 e 6000 m) e `FIXED_SITE_ANTENNA` (Chain-Home 73, Type 80 11,4, Wassermann 37). Come per il blocco B i valori sono quelli del piano: i test li **fotografano**, non li tarano.

| Classe | Cosa copre | Test |
|---|---|---|
| `TestEWRFixedSiteRecords` (`:265`) | i sette modelli sono registrati con `category` `'EWR'`, `roles == ['EWR']` e `fixed_site is True`; **tutti i 79 record** del registro hanno un `fixed_site` booleano e vero **se e solo se** sono fra i sette (copre quindi gli otto EWR del nucleo e i 64 record precedenti, default `False`); i record marcati hanno i tre regimi di `speed_data` a **0** (`metric` `'metric'`), `_speed_eval()` 0,0 e `range == 1` (segnaposto); il radar è di sola scoperta aria (`ground`/`sea` falsi, `tracking_range`, `engagement_range` e `multi_target_capacity` 0, nessuna arma, `TVD` `False`, `visual` `None`); le `acquisition_range` attese; la `reliability` attesa; coerenza degli `acquisition_profile` dei due record che lo hanno (quote e portate strettamente crescenti, portata alla quota di riferimento uguale ad `acquisition_range`, profilo uguale a quello atteso) e **assenza** della chiave negli altri cinque; `antenna_height` dei tre record che la dichiarano e **assenza** negli altri quattro; il costruttore ha `fixed_site` `False` di default (copia di `MTLB_data` con un modello di prova) e **rifiuta** un valore non booleano con `ValueError`, **senza registrare** il record invalido (le chiavi di prova sono tolte dal registro in `finally`) | 10 |
| `TestEWRFixedSitesKeepTheCombatScores` (`:377`) | il combat score globale normalizzato dei sette siti sta in [0, 1]. L'**invarianza** dei punteggi dei record preesistenti **non** ha un test nuovo: la copre già `test_global_combat_scores_of_existing_models_ignore_ewr` (blocco B), che esclude per categoria e quindi include i siti | 1 |
| `TestEWRFixedSitesAsAssets` (`:397`; `setUpClass` costruisce una forza Red `EWR-Fixed` con tre siti reali, FPS-117, Chain-Home e Type 80) | un sito asset ha profilo di velocità tutto 0,0 (compreso `off_road`), `cruise_speed` e `max_speed` `None`, `fuel_autonomy()` 1000 m e carburante 1,0, `isEWR` vero e combat power di terra 0 in ogni azione; dà volumi di rilevamento senza intercettazione (`air_defense_threats()` vuota; a 10 000 m di quota di rotta l'FPS-117 ha raggio 330 000 m e sensore `'radar'`; a 500 m il raggio è l'orizzonte `radar_horizon_range(altezza, 500)` con 20 m per l'FPS-117, 73 m per il Chain-Home e 11,4 m per il Type 80: **qui si vede l'effetto dell'altezza d'antenna**); `emits_radar` vero, `sam_category` e profilo AD `None`, `target_class` = `air_defence`, nessuno dei sette modelli nel catalogo RWR; in una sessione DES (un FPS-117 contro un A-10C a 3000 m, `Maverick/Gun CAS`, missione CAS sul gruppo, 1800 s) **nessun `AmmunitionEvent` e nessun `FuelEvent` ha il sito come asset** | 4 |

La somma 10 + 1 + 4 = 15 coincide con 4757 − 4742. **Il test adattato**: `TestSpeedEval.test_all_vehicles_speed_eval_positive` (`Test/Test_Vehicle_Data.py:713-721`, classe a `:697`) chiedeva `_speed_eval() > 0` per **ogni** record del registro; con velocità 0 un sito darebbe 0,0 e il test fallirebbe con un sotto-test per sito (la sonda della Proposta, suite con i sette siti in memoria,
dava 7 fallimenti e **nessun altro**). Ora salta i record con `getattr(obj, 'fixed_site', False)` vero: è l'eccezione dichiarata nei dati, e lo zero lo verifica `TestEWRFixedSiteRecords`. Non cambia il conteggio dei test. **Non è stato toccato** `test_range_is_positive_number` (`:320`): il segnaposto `range` 1 km lo soddisfa.
**Nessuna unità nuova nella fotografia** e nessuna modifica a `Test/Scenario_Baseline.py`.

**Non coperto da test** (letto nel codice, non verificato da un'asserzione): l'**immobilità non è imposta** (nessun test mostra che una missione che muova un sito lo faccia muovere, né che `check_mission_speed` lo escluda con un warning: il comportamento è letto in `Logic/Mission_Adapter.py:1141-1149` e `:1188-1194`, dove un asset senza velocità massima nota è escluso dalla regola A con un warning); la
rilevazione di un sito in sessione (il test 15 asserisce solo l'assenza di tiri e di consumo, come quello del blocco B); il **costo di calcolo** delle finestre di contatto con raggi di 300-400 km (nessuno scenario ha un sito); l'uso di `acquisition_profile` (nessun codice lo legge); e il fatto che nessuna regola legga `fixed_site` (è verificato dalla ricerca delle occorrenze nel codice, non da un test).

## 8.14 Scenari e verifiche della D-5, della BI, della VA e della FP (S32-DWELL, S35-ADTGT, S34-BAND, S33-PASSES; 2026-11-06/13; S32 aggiornato il 2026-11-18) e della permanenza breve con i dwell reali (S36, 2026-11-18)

Quattro scenari nuovi, uno per funzione, tutti in coda alla tabella `UNITS` di `Test/Scenario_Baseline.py` con nomi stabili (`Scenario_Baseline.py:428-442` a `ff84e2a4`; la serie S36, aggiunta dopo, è trattata in fondo a questo paragrafo, `:443-454`) e tutti con la stessa disciplina di S31 (§8.13): i test asseriscono proprietà **qualitative o strutturali** (relazioni fra varianti), **mai un numero di calibrazione**. Le misure vengono dai moduli di
test, dai rapporti degli esecutori (`Rapporti/Rapporto_*`) e da `F4_Differenze_Scenari.md`; **suite e confronto non sono stati rieseguiti** per questo aggiornamento (numeri in testa al capitolo). L'interruttore di ogni regola è sostituito con `patch.object` **sul modulo che contiene davvero il risolutore** (`sys.modules[ER.__name__]`), perché `Session_Simulator.engage` (D-5) e `_EngagementRun.__init__` (VA; fino al 2026-12-03 anche la BI) lo leggono a ogni chiamata o una volta per run. La BI non ha più interruttore dal 2026-12-03 (S35 qui sotto).
Le tre geometrie di S32, S33 e S34 riprendono quella di S19 e S31 (una linea Red di 3 `BMP-2` con sensore visivo dichiarato di test, una difesa aerea a corto raggio in (1000, −300), 4 `A-10C` `Maverick/Gun CAS` da (−40 km, 0), bersaglio ristretto ai BMP-2, ROE `only_designated`, soglie `BOTH_HOLD`, fire control dei registri); i valori di quota, di posizione e di dwell dichiarati di test sono **geometria o stime di test [S], non dati tarati**.

| Scenario | Funzione | File e classe | Varianti × semi | Esecuzioni | Test |
|---|---|---|---|---|---|
| **S32-DWELL** | D-5, permanenza | `Test/Test_Session_Scenarios_S32.py`, `TestS32DwellTime` | 5 × 4 | 20 | 6 |
| **S33-PASSES** | FP, rilevamento per passaggio (con D-5) | `Test/Test_Session_Scenarios_S33.py`, `TestS33DetectionPerPass` | 2 × 5 | 10 | 11 |
| **S34-BAND** | VA, quota nel volume d'ingaggio | `Test/Test_Session_Scenarios_S34.py`, `TestS34AltitudeBand` | 8 × 4 | 32 | 9 |
| **S35-ADTGT** | BI, bersagli intercettabili | `Test/Test_Session_Scenarios_S35.py`, `TestS35AirDefenceTargets` | 4 × 4 (fino al 2026-12-03: 8 × 4) | 16 (fino al 2026-12-03: 32) | 10 (fino al 2026-12-03: 15, poi 16) |

Totale **94 esecuzioni** delle serie S32-S35 al 2026-11-13 (1009 + 94 = 1103: la fotografia installata dal 2026-11-13 al 2026-11-18); **dal 2026-12-03 sono 78** (S35-ADTGT da 32 a 16, pulizia dell'interruttore BI); i test sono contati sul codice (metodi `test_` per classe), non eseguiti. **A queste si aggiungono le 116 della serie S36** (sotto), nella tabella `UNITS` e **nella fotografia installata dal 2026-11-19** (`fdb78b86`): 1103 + 116 = **1219 esecuzioni**, fino al 2026-12-03. Conto per famiglia della fotografia attuale (`402da00b`, dal 2026-12-03): 1009 preesistenti + 78 (S32-DWELL 20, S33-PASSES 10, S34-BAND 32, S35-ADTGT 16) + 116 (S36-GRAZE 16, -CUT 8, -PASSES 16, -FAMILIES 28, -BAND 48) = **1203**.

### S32-DWELL (D-5): permanenza nel volume

Cinque varianti, 4 semi (`S32-DWELL-0..3`), con lo stesso `session_id` per le 5 varianti di un seme (la fotografia numera le esecuzioni per occorrenza del `session_id`). La difesa è una `ZSU-57-2`; nelle varianti `long` e `short` il periodo di rivisita della ZSU è **dichiarato di test** (`F.declare_dwell`), non un dato; **nelle altre varianti la ZSU non ha nessuna dichiarazione di test e dal 2026-11-18 legge il dwell visivo del registro** (`Vehicle_Data`, `ZSU-57-2`, dizionario `visual`: **3,2 s**, stima [S] da Poe 1974, approssimazione: capitolo 4 §4.36), che con permanenze di oltre 60 s dà `g = 1`.

| Variante | `D5_DWELL_TIME` | dwell della ZSU (di test) | Con P-18 | Che cosa prova |
|---|---|---|---|---|
| `off` | spento | — (nessun dwell letto: l'interruttore è spento) | no | riferimento (legge di sola distanza) |
| `long` | acceso | 30 s (permanenza 62-67 s: `g` = 1) | no | riduzione esatta alla legge di prima |
| `short` | acceso | 600 s (`g` ≈ 0,10-0,11) | no | Pd ridotta: rilevamenti della ZSU in meno |
| `ewr_off` | spento | — | sì (a 30 km) | riferimento con un radar EWR |
| `ewr_on` | acceso | — (**la ZSU legge dal registro il dwell visivo 3,2 s**, `g = 1`; il P-18 usa il dato di fonte, 6 s) | sì | con permanenza di minuti nulla cambia |

Sei test: la premessa non vacua (`test_premise_the_zsu_fires_with_the_previous_law`: in `off` la ZSU spara in almeno un seme), `test_long_dwell_reproduces_the_previous_law` (stesse munizioni e stessi danni di `off`, con `dwell_time_s` = 30 e `exposure_s ≥ 30` nelle `Detection`), `test_short_dwell_never_adds_a_detection` (nel primo episodio i rilevamenti di `short` sono un sottoinsieme di quelli di `off`), `test_short_dwell_reduces_the_aaa_detections` (totale sui semi: `short` < `off`, stretto),
`test_short_dwell_probability_is_bounded_by_the_exposure` e `test_ewr_source_dwell_changes_nothing_at_medium_altitude`.

### S33-PASSES (FP, con D-5): un'estrazione per passaggio

La ZSU-57-2 (volume visivo 6 km, quota di crociera 3000 m) contro 4 A-10C; **due varianti, 5 semi** (`S33-PASSES-0..4`), entrambe con **D-5 accesa e `ZSU_DWELL_S = 2,0 s`** dichiarato sulla ZSU: **STIMA [S] dell'utente (2026-11-08)**, il periodo di aggiornamento della traccia di un osservatore umano con ottica; **non è un dato**.

| Variante | Geometria | Che cosa prova |
|---|---|---|
| `on` | **rientro**: andata sulla linea Red, uscita a 14 km, ritorno, uscita (`REENTRY`) | due passaggi per aereo nel volume della ZSU, due estrazioni (`pass_index` 0 e 1, `pass_count` 2) |
| `cas_on` | **CAS**: tre BMP-2 attaccati in sequenza, A e C dentro i 6 km della ZSU, B a 13 km; punto sopra A, B, virata e ritorno sopra C | due passaggi **non contigui** (pausa ~104 s) per aereo |

Con passaggi di 50-67 s la permanenza dà `g = 1` e con uscite di 100-130 s l'unione FP-10 non unisce (il dwell di 2 s è molto più breve): la D-5 **non cambia né le estrazioni né la Pd**; per questo non ci sono varianti con dwell lunghi. I test (11): le premesse geometriche (`test_cas_premise_geometry`, `test_premise_two_passes_per_aircraft`, `test_cas_premise_two_separate_passes_per_aircraft`, `test_premise_the_zsu_fires`), **FP-2 (O3)** (`test_first_passes_draw_from_the_engagement_stream`
e la sua versione CAS: le prime estrazioni delle `Detection` sono le prime uscite dello stream dell'ingaggio; `test_cas_second_pass_draws_from_the_pass_stream`: le estrazioni dal secondo passaggio vengono da `pass_rng`, nel loro ordine, con almeno un rilevamento nel secondo passaggio per ogni A-10C), **FP-3 (a)** (`test_no_launch_after_the_pass_without_a_new_detection` e la sua versione CAS: ogni salva della ZSU nasce da un
rilevamento dello stesso bersaglio nello stesso episodio, prima della fine del passaggio), `test_d5_reads_the_dwell_and_leaves_the_probability_unchanged` e `test_variant_switches_are_scoped` (l'interruttore D-5 è ripristinato anche se l'esecuzione solleva). **Una spia** (`spy` su `resolve_engagement`) salva una **copia profonda** dello stream dell'ingaggio e di `pass_rng` **prima** dell'esecuzione, per poter riprodurre le estrazioni attese.
**Cosa S33 non prova**: FP-5 (d) (nessun intercettore che rileva un lanciatore in rientro: solo test unitari), l'**unione FP-10** effettiva e la permanenza con `g < 1` (S33 percorre solo il ramo «nessuna unione, `g = 1`»). **Dal 2026-11-18 le ultime due sono provate da esecuzioni di scenario di S36 (catturate dallo strumento; `NEW` fino al 2026-11-18, nella fotografia da 1219 installata dal 2026-11-19)** (S36-PASSES per l'unione, S36-GRAZE e le altre unità per `g < 1`; v. «S36» più sotto); FP-5 (d) resta provata solo dai test unitari.
**Storia**: S33 nacque con **4 varianti** (`off` e `cas_off` con FP e D-5 spente, `on` e `cas_on`; 13 test; 20 esecuzioni) quando la FP aveva un interruttore; con l'eliminazione dell'interruttore (2026-11-13) lo stato spento non esiste più: **tolte `off` e `cas_off`** (decisione dell'utente U-1 (a)), 11 test e 10 esecuzioni; le 10 tolte risultarono `MISSING` nel confronto fino all'installazione della fotografia di 1103.

### S34-BAND (VA): quota nel volume d'ingaggio

Geometria di S19/S32 con un **9A33-Osa** in (1000, −300, 0) (missile `9M33-SAM`: portata 10 km, fascia relativa 25-5000 m, dal registro; radar di 30 km) e 4 A-10C con quattro **profili di quota** (geometria di test): `level` (3000 m costanti), `climb` (3000 → 6000 m prima della sfera), `descend` (6000 → 3000 m prima del rilevamento), `late_descend` (6000 m fino a 12 km, poi 3000 m). **8 varianti** = 4 profili × interruttore
`VA_ENGAGEMENT_ALTITUDE_BAND` spento/acceso (`level_off/on`, `climb_off/on`, `descend_off/on`, `late_descend_off/on`), 4 semi (`S34-BAND-0..3`).

| Profilo | Interruttore spento | Interruttore acceso |
|---|---|---|
| `level` | salve in fascia | identiche |
| `climb` | salve **sopra** la fascia (filtro statico sulla quota di partenza) | **nessuna** salva |
| `descend` | nessuna salva | salve in fascia |
| `late_descend` | nessuna salva | salve **dopo il rinvio** (VA-2.1) |

Nove test: `test_level_switch_does_not_change_the_events`, `test_climb_off_osa_fires_above_the_band`, `test_climb_on_osa_never_fires`, `test_descend_off_osa_never_fires`, `test_descend_on_osa_fires_in_band`, `test_late_descend_off_osa_never_fires`, `test_late_descend_on_osa_fires_after_the_deferral`, `test_late_descend_on_is_reproducible` e `test_level_engagement_stream_is_unchanged_by_the_switch` (lo stream dell'ingaggio non cambia: nessuna estrazione nuova né spostata).
Il commit del blocco 2 riporta una sonda di geometria conforme all'atteso (`climb_off` 4/4 semi con salve sopra la fascia, `descend_on` 0/4 rilevamenti sopra 5000 m, `late_descend_on` 4/4 semi con rinvio: messaggio di `5d87f03d`, dichiarato, non rieseguito).
**Dopo l'accensione (2026-12-03, `5140d5e8`)** S34-BAND è **invariata**: ogni variante fissa da sé l'interruttore (`run_variant`, `Test/Test_Session_Scenarios_S34.py:89-105`, `patch.object` a `:105`), quindi il default nuovo non tocca né le `_off` né le `_on` (le 32 esecuzioni sono fra le 1203 identiche). Le varianti `_off` restano come controprova finché esiste l'interruttore; la loro sorte (eliminarle o riscriverle) spetta alla Proposta di eliminazione dell'interruttore (`Proposta_VA_Accensione.md` §7). **Limite noto di copertura**, da affrontare in una Proposta separata: S34-BAND prova solo il **limite superiore** della fascia di un'arma terrestre; non prova il **limite inferiore** di quota (per esempio sotto i 25 m minimi del 9M33), le fasce delle **armi navali** né il tetto assoluto `max_target_z` delle **armi d'aereo** (capitolo 4 §4.37, «Limiti»).

### S35-ADTGT (BI): bersagli intercettabili dalle difese aeree

**Stato dal 2026-12-03** (pulizia dell'interruttore BI, `a9b0d30a`): **quattro varianti × 4 semi** (`S35-ADTGT-0..3`) = **16 esecuzioni** nella fotografia, una per geometria, con la regola BI sempre attiva: `land_tactical_on`, `land_cruise_on`, `naval_on`, `naval_maverick_on` (`VARIANT_SPEC`, `Test_Session_Scenarios_S35.py:59-64`; il suffisso `_on` è rimasto per non cambiare le chiavi della fotografia e non distingue più nulla). `TestS35AirDefenceTargets` (`:204`) ha **10 test**: 3 premesse non vacue (Maverick, Kh-59, AGM-84A lanciati), 6 asserzioni (numerate 1, 4, 6, 8, 9, 11 come prima: il Tor non ferma i Maverick; il Buk ferma i Kh-59; la Rezky ferma gli AGM-84A; la nave non ferma i Maverick; almeno un Maverick colpisce la nave; nessun `InterceptionEvent` nelle varianti a salve tutte escluse) e il determinismo (12). **Dettaglio** (geometrie, esiti, le due scelte di costruzione: la nave Rezky, il sensore `sea` di 20 km come **valore di test [S]**, la dipendenza da L1) in capitolo 4 §4.24 e in `F4_Differenze_Scenari.md`, sezione BI.

**Classe nuova, fuori dalla fotografia: `TestS35L1UnseenLauncher`** (`:290`, 2 test; non in `UNITS`). Prova la regola L1 rivista nel ramo «lanciatore dentro la zona dell'arma intercettrice ma non rilevato: i suoi colpi si intercettano» con armi che la BI ammette: `naval_area_blind` (AGM-84A contro una Type 054A, zona dell'HHQ-16 di 70 km) e `land_layered_blind` (Kh-59 contro un S-300PS 20 km davanti al deposito, zona del 5V55R di 75 km). L'intercettore non rileva gli attaccanti per costruzione: `BLIND_FACTOR = 0.0` (`:97`) è un **valore di test [S]**, non un dato. Dettaglio in capitolo 4 §4.24 («Regola BI», «Verifica della L1 con armi ammesse dalla BI»).

*Storia.* Dal blocco 3 della BI (2026-11-08) al 2026-12-03 le varianti erano **otto** (32 esecuzioni): ogni geometria anche con l'interruttore `BI_AD_TARGET_RULE` spento (`_off`), fissato dalla variante stessa con `patch.object` (per questo l'accensione di default del 2026-12-01 non cambiò nessuna delle 32 esecuzioni); i test erano 16 (13 asserzioni e 3 premesse). **Dal 2026-11-25** le 4 varianti `naval_maverick_off` cambiarono con l'accensione della L1 rivista (la nave intercettava più Maverick e sopravviveva nei 4 semi: 13° test, già `TestS35L1Revised`). Con l'eliminazione dell'interruttore le 4 varianti `_off` (16 `MISSING` nel confronto) e i 6 test che le leggevano (2, 3, 5, 7, 10, 13) sono stati tolti.

### S36 — permanenza breve con i dwell reali (D-5, 2026-11-18)

Documento: `Analysis/Document/Proposta_Scenari_S34_Permanenza_Breve.md` (richiesta «S34» dell'utente; la serie si chiama **S36** perché S34 e S35 erano già occupati) e `F4_Differenze_Scenari.md`, sezione «S36». Moduli: `Test/Test_Session_Scenarios_S36.py` (877 righe e **29 test** in 6 classi al 2026-11-18; **933 righe e 30 test in 7 classi dal 2026-11-20**: la classe `TestPdEdgeOnGraze` è nuova, v. sotto, contati con `ast`) e la voce `detections` di `Scenario_Baseline` (§8.7). Commit: `e107da28` (blocchi 1-2), `72cd0d5a` (blocchi 3-5), `e824d9eb` (blocco 6). **Nessuna riga del motore cambia, nessun interruttore nuovo, nessun dato dei registri toccato.**

**Perché serve.** Dopo l'accensione della D-5 le 1103 esecuzioni sono identiche, ma con i dwell reali (1-12 s) i bersagli degli scenari restano nel volume più di un periodo (`g = 1`): la fotografia non provava la legge (capitolo 4 §4.36). S36 mette l'osservatore reale (con il dwell **del registro**, non un valore di test) davanti a un bersaglio che resta nel volume **meno** del suo dwell.

**Risultato di merito: con i dwell reali una permanenza minore del dwell non produce mai una salva diversa.** Un tiratore lancia solo se `t_ready = istante del rilevamento + profilo di reazione ≤ fine del candidato` (`Engagement_Resolver.py:2379` e `:2381` per l'estrazione unica; `:2597` e `:2600` per il passaggio di un'estrazione per passaggio). Ricavo (non è un test): se il candidato finisce con il passaggio (FP-3 (a): osservatore con la portata minore, o passaggio che coincide con la finestra), il rilevamento cade dentro il passaggio e la permanenza è la durata del passaggio, per `g < 1` minore del dwell; serve quindi **reazione < dwell**. Nei registri ciò non accade, salvo un caso (valori letti con `Reaction_Profile.profile_for_asset` e `detection_dwell_time('air')` su asset costruiti da `Scenario_Fixtures`, per questo aggiornamento; coincidono con la Proposta §1.4, sonda P-1):

| Osservatore | Portata aria [m] | dwell [s] | Reazione totale [s] | Può sparare con `g < 1`? |
|---|---|---|---|---|
| ZSU-57-2 (vista) | 6000 | 3,2 | 5,101 | no |
| 9K35 Strela-10 (TVD) | 10 000 | 3,2 | 5,601 | no |
| 9K331 Tor | 25 000 | 3,0 | 6,5 (`Reaction_Profile.py:170`) | no |
| 9K37 Buk | 85 000 | 9,0 | 27,101 | no |
| S-300PS | 150 000 | 12,0 | 28,0 (`Reaction_Profile.py:178`) | no |
| FFG-46 (SPS-49) | 350 000 | 5,0 | 31,0 (profilo di ripiego) | no |
| **ZSU-23-4 Shilka** | 20 000 | 7,3 | **5,101** | solo con permanenza fra 5,1 e 7,3 s, ma a ~20 km (oltre la portata del cannone) |

L'unica eccezione, la Shilka, ha il passaggio radente alla portata del radar (20 km) e non a quella del cannone: la variante «SHORT» (Shilka in una sessione di meno di 7,3 s) è stata **scartata** (geometria artificiale; effetto non osservato in 12 semi provati, Proposta §2.3, sonde P-5 e P-8: **non rieseguite** per questo aggiornamento). Conseguenza di progetto: **la legge si prova sulle `Detection`** (permanenza `exposure_s`, `dwell_time_s`, Pd, estrazione, istante), non su salve o danni; per questo la fotografia ha bisogno della voce `detections` (§8.7). I test lo verificano con `len(outcome.ammunition_events) == 0` in ogni variante e seme (`test_premise_no_salvo` di `TestS36Graze`, `TestS36WindowCut`, `TestS36PassJoin`, `test_no_salvo_on_a_pass_shorter_than_the_dwell` di `TestS36Families`); gli A-10C sono in `weapon_hold` (`HOLD`, `Test_Session_Scenarios_S36.py:69`), quindi isolano il rilevamento. **Attenzione**: per i due bersagli di `S36-GRAZE` con permanenza ≥ dwell (3,52 e 6,4 s) la permanenza supera la reazione della ZSU (5,1 s) solo per il secondo: che nessuna salva parta anche lì è asserito dal test, e la **ragione è la portata del cannone** (aggiornato il 2026-11-19, commit `8fa92710`): gli A-10C, in `weapon_hold`, passano a un CPA di 5,98-6,00 km, oltre la portata di tiro dell'arma `S-68-57mm`, `range.direct` = 4000 m (`Asset/Ground_Weapon_Data.py:2262`), che `Fire_Control._air_range_m` (`Logic/Fire_Control.py:433`) sceglie contro un bersaglio aereo e passa a `ShotSpec.max_range` (`:836`); **non** il campo `engagement_range` del sensore (di pari valore). *Verificato con una sonda temporanea a 7000 m, non rieseguibile dalla suite*: `S36-GRAZE-2` e `S36-GRAZE-3` hanno allora una salva a rilevamento + reazione (259,04 s). Docstring di `test_premise_no_salvo` (`Test_Session_Scenarios_S36.py:211`) corretto di conseguenza. La ragione per `casC` e `casD` non è la permanenza.

**Aiuti comuni** (`Test_Session_Scenarios_S36.py`): `lateral_offset(sensor_range, height_difference, relative_speed, exposure_s)` (`:74`) calcola lo scostamento laterale `h = √(R² − dz² − (v·τ/2)²)` della retta del bersaglio dal centro dell'osservatore perché la corda nella sfera valga `v·τ`, cioè la permanenza `τ`; `run_variant(session_id, build, switch)` (`:85`) sostituisce `D5_DWELL_TIME` con `patch.object` **sul modulo che contiene davvero il risolutore** (`ER_MODULE`, `:56`) e cattura gli `EngagementResult` con una spia che chiama l'originale; `detections_of` (`:110`), `expected_probability` (`:116`: la Pd attesa dai campi di una `Detection`, `detection_probability(distance_cpa, sensor_range, dwell_factor(exposure_s, dwell_time_s))`), `previous_probability` (`:122`: la Pd della legge di prima). **Costanti**: portata, dwell e velocità sono **copie dei registri**, controllate da test di premessa (il dwell di vista e TVD, di Buk e di S-300PS è una stima [S] del registro: S36 ne verifica l'uso, non la taratura); scostamenti laterali, quote, durate di sessione, origini e uscite sono **geometria di test, non dati**; gli estremi della banda (`BAND`, `:758`; per la vista 1,75 e 6,0 s) sono **valori di prova** presi dalle bande di `Proposta_Dwell_Estensione_DW9.md` §2.1-§2.4, non dati. Se un registro cambia, falliscono i test di premessa e cambiano le esecuzioni S36: è voluto.

Cinque unità, 4 semi ciascuna (`<unità>-0..3`), stesso `session_id` per le varianti di un seme; **116 esecuzioni nuove**:

| Unità | Leva | Geometria | Varianti | Esecuzioni | Test (classe, riga) |
|---|---|---|---|---|---|
| **S36-GRAZE** | A, passaggio radente | ZSU-57-2 (vista 6 km, 3,2 s [S]) e 4 A-10C a 3000 m (155,556 m/s) con scostamenti per permanenze 1,6 / 2,88 / 3,52 / 6,4 s (`g` = 0,5 / 0,9 / 1,1 / 2,0; scostamenti 5194,662 / 5191,322 / 5188,935 / 5172,255 m dentro il raggio orizzontale di 5196,152 m) | `off`, `on`, `band_min` (1,75 s), `band_max` (6,0 s) | 16 | `TestS36Graze` (`:166`), 9 |
| **S36-CUT** | B, taglio della finestra a fine sessione | stessa ZSU, sessione di 120 s, 3 A-10C che entrano nella sfera 1 / 3 / 10 s prima della fine (`g` = 0,3125 / 0,9375 / 1) | `off`, `on` | 8 | `TestS36WindowCut` (`:358`), 5 |
| **S36-PASSES** | unione FP-10 | un A-10C, due passaggi da 1 s con uscita di 1 s (`join`, ≤ dwell) o di 5 s (`split`) | `join_off`, `join_on`, `split_off`, `split_on` | 16 | `TestS36PassJoin` (`:484`), 5 |
| **S36-FAMILIES** | C, osservatore mobile, e sei famiglie | Strela-10, Tor, Buk, S-300PS, P-37 (`P-37-Mech`), FFG-46 con permanenza = metà del dwell del registro (`g` = 0,5); E-3A (400 km, 10 s, 208,3 m/s a 9000 m) contro un MiG-29S in verso opposto (255,6 m/s a 3000 m, permanenza 5,0 s) | `strela10`, `tor`, `buk`, `s300`, `p37`, `ffg46`, `e3a` (D-5 accesa, dwell del registro) | 28 | `TestS36Families` (`:656`), 5 |
| **S36-BAND** | estremi della banda | le sei famiglie a terra e in mare, geometria di S36-FAMILIES (permanenza = metà del dwell **del registro**), con il dwell dichiarato (`declare_dwell`) al `min` e al `max` della banda | 12 (`<famiglia>_min`, `<famiglia>_max`) | 48 | `TestS36Band` (`:775`), 3 |
| (strumento) | — | nessuna esecuzione: test della voce `detections` | — | — | `TestS36BaselineDetections` (`:848`, **fuori da `UNITS`**), 2 |
| (strumento, **dal 2026-11-20**) | — | nessuna esecuzione in fotografia: S36-GRAZE con la legge di prima e con la nuova a confronto | `PD_EDGE_RECALIBRATION` spento (esecuzione `old`, p = 0,5) e acceso (`new`, p = 0,2) con la D-5 accesa | — | `TestPdEdgeOnGraze` (`:883`, **fuori da `UNITS`**), 1 |

Totale 16 + 8 + 16 + 28 + 48 = **116** (ricavato dalle varianti di `UNITS` × 4 semi; coincide con F4); test 9 + 5 + 5 + 5 + 3 + 2 = **29**. Le sei famiglie e le leve provate: la **leva A** (passaggio radente) funziona per ogni famiglia perché la corda da `v·τ` va da 233 m (Tor, `g` = 0,5) a 1,1 km (E-3A, velocità relativa), con scostamenti sempre a pochi metri dal bordo del volume (esatti in doppia precisione, ma **sensibili a ogni cambio del volume di rilevamento**); la **leva B** non dipende dalla portata; la **leva C** (E-3A contro MiG-29S, incontro a `t = 200 s`, `x0 = 92 777,778 m`, `build_awacs`, `:619`) è l'unico osservatore mobile con dwell e velocità paragonabile a quella del bersaglio. L'E-3A ha una missione AWACS (senza missione un aereo è a terra e non osserva).

**Che cosa asseriscono i test** (proprietà strutturali, mai un numero calibrato):

- **S36-GRAZE** — `test_exposure_is_the_chord_time` (`:219`: permanenza = `g·3,2 s` a `places=6`, `dwell_time_s` = quello dichiarato, `pass_index` `None`); `test_probability_is_scaled_by_the_dwell_factor` (`:228`: `Pd` = `min(1, permanenza/dwell)·Pd` di `off`, stesso seme e stesso A-10C, a `places=12`); `test_same_draws_and_no_extra_detection` (`:242` dal 2026-11-20; `:238` prima: **stesse estrazioni e stessa distanza al massimo avvicinamento** con la legge accesa e spenta; un rilevamento acceso lo è anche spento; **premessa non vacua riscritta il 2026-11-20 (PB-6 (B))**: prima «con `band_max` almeno un rilevamento di `off` va perso» (variabile `lost`), ora «con `band_max` almeno una `Detection` ha `probability` **minore** di quella di `off`» (variabile `reduced`): con la Pd al bordo a 0,2 nessun rilevamento radente è perso per la D-5, perché a `off` quei passaggi non sono già rilevati, e la premessa vale quindi sulla **legge** (`g < 1` riduce la Pd) e non più sul sorteggio); `test_factor_one_reproduces_the_previous_law` (`:259`: con permanenza ≥ dwell, `g = 1`, Pd, esito e istante **identici** a `off`); `test_band_orders_the_probability` (`:275`: dwell più corto → Pd più alta, `p(band_min) ≥ p(on) ≥ p(band_max)`, con i rilevati di `band_max` ⊆ `on` ⊆ `band_min`); `test_switch_off_leaves_no_dwell_fields` (`:291`); `test_variant_switch_is_scoped` (`:309`: l'interruttore è ripristinato anche se l'esecuzione solleva); più le premesse (`:200` valori di registro, `:211` nessuna salva).
- **S36-CUT** — la permanenza è il **tempo rimasto alla sessione** (`test_exposure_is_the_time_left_in_the_session`, `:384`), `Pd` = `min(1, k/3,2)·Pd` di `off` (stretta per i due bersagli con meno di 3,2 s, uguale per quello da 10 s), stesse estrazioni, e **`test_detection_is_never_earlier`** (`:420`): con `g < 1` il raggio estratto è minore, quindi un rilevamento che avviene comunque **non può essere più precoce** di quello di `off` (premessa non vacua: almeno uno è posticipato, `S36-CUT-0`/`casB0`, 119,07 contro 118,15 s secondo la sonda P-16 della Proposta, non rieseguita).
- **S36-PASSES** — `test_premise_two_one_second_passes` (`:503`): spento, **due** passaggi da 1 s (`pass_index` 0 e 1, `pass_count` 2) separati da 1 o 5 s; `test_join_on_merges_the_passes_over_the_exit` (`:519`): acceso con uscita di 1 s, **una sola** `Detection` (`pass_index` `None`) la cui permanenza è l'**arco intero con l'uscita, 3,0 s, non la somma dei passaggi, 2,0 s** (`g` = 3,0/3,2); `test_split_on_scales_each_pass` (`:532`): uscita di 5 s (> dwell), nessuna unione, due `Detection` da 1,0 s con `g` = 1,0/3,2; `test_draw_streams_are_shared` (`:545`) e `test_merge_removes_the_second_draw` (`:556`): **l'unione toglie la seconda estrazione** (1 `Detection` in `join_on`, 2 in `join_off`), mentre la prima estrazione è la stessa nelle quattro varianti (stream dell'ingaggio) e la seconda è la stessa in `join_off`, `split_off` e `split_on` (stream `pass_rng`).
- **S36-FAMILIES** — in tutte le sette varianti una sola `Detection` dell'osservatore sul bersaglio, con permanenza = metà del dwell del registro (`test_exposure_is_half_the_dwell`, `:709`, `places=6`), `Pd` = legge D-5 ricalcolata (esatta, `places=12`) e = **metà della Pd della legge di prima** (`test_probability_is_half_the_previous_law`, `:718`, **`places=6`**: la permanenza esce dalla corda con un errore di arrotondamento che cresce con la portata, fino a 1,2e-8 s per la FFG-46 a 350 km, quindi `g = 0,5` vale a ~7 cifre e non a 12); gli aerei bersaglio non hanno dwell nei registri (`test_targets_read_no_dwell`, `:740`: permanenza e dwell `None` nelle loro `Detection`); premessa sui valori dei registri (`:686`).
- **S36-BAND** — `test_declared_dwell_is_read` (`:802`: il `dwell_time_s` della `Detection` è quello dichiarato, la permanenza resta metà del dwell **del registro**), `test_probability_is_monotone_in_the_dwell` (`:812`: per famiglia e seme `p(min) ≥ p_registro ≥ p(max)`), `test_detected_with_max_is_subset_of_min` (`:828`: stessa estrazione, rilevato con il dwell lungo ⇒ rilevato con il corto). `tor_max`, `s300_max` e `ffg46_min` coincidono con il valore del registro (tenuti per regolarità, commento a `:755-757`).
- **Strumento** — `TestS36BaselineDetections`: `DETECTION_UNITS` è esattamente l'insieme delle ultime cinque unità di `UNITS` (`:847`); una `capture` di `S36-CUT` (8 esecuzioni) ha la voce `detections` a righe di `DETECTION_FIELDS`, con il dwell del registro (3,2 s) nelle `/on` e `None` nelle `/off` (`:854`).
- **Pd al bordo (PB, dal 2026-11-20, fuori dalla fotografia)** — `TestPdEdgeOnGraze.test_same_draws_lower_pd_and_no_new_detection` (`:883`; metodo a `:902`): per ogni seme e ogni bersaglio di S36-GRAZE, con la D-5 accesa e il dwell del registro, l'esecuzione `old` (interruttore spento, p = 0,5) e `new` (acceso, p = `PD_AT_ACQUISITION_RANGE_RECALIBRATED`) hanno **la stessa estrazione**, la stessa distanza al massimo avvicinamento e la stessa permanenza; la Pd di `new` è `g·(1 − (1 − p)·(d/R)⁴)` a `places=12` ed è **minore** di quella di `old`; un rilevamento di `new` lo è anche di `old` e, se lo sono entrambi, `new` non è più precoce. Non è in `UNITS`: la fotografia non lo vede.

**Pianificatore e legge D-5 (fuori dalla fotografia).** Con la D-5 accesa le metriche di rilevamento di `Air_Route_Manager` (`Path.compute_detection_metrics`) **riducono** `max_detection_probability` per gli attraversamenti brevi, ma **la rotta scelta non cambia**: la chiave di scelta (`PathCollection.best_path_key`) non legge la Pd (Proposta §1.7 n. 8). Il pianificatore non è in nessuna unità di scenario, perciò la verifica sta in **5 test unitari** (`TestDetectionMetricsWithRegistryDwell`, `Test/Test_Threat_AA_Factory.py:550`) con attraversamenti costruiti a mano di durata nota: `test_horizon_limited_short_crossing_halves_the_pd` (S-300PS a 100 m, cilindro limitato dall'orizzonte a 50,4 km, attraversamento di 6 s = metà del dwell di 12 s: Pd dimezzata), `test_crossing_longer_than_the_dwell_is_unchanged` (24 s: metriche identiche allo spento), `test_low_altitude_short_crossings_of_tor_and_buk` (Tor a 150 m con 2,5 s, Buk a 500 m con 7,5 s: Pd = legge con `g = τ/dwell`, minore dello spento), `test_full_range_cylinder_edge_has_zero_pd_either_way` (Tor a 3000 m, 1,5 s: l'edge sta nel cilindro ma fuori dalla sfera 3D, Pd = 0 acceso e spento: **divergenza nota fra cilindro di pianificazione e sfera del DES**) e `test_best_path_key_ignores_the_switch` (la chiave di scelta è uguale con D-5 accesa e spenta, in ogni modalità). Nel cilindro a portata piena un attraversamento con Pd > 0 richiede una corda ≥ 2 × quota: per questo Tor e Buk sono provati a bassa quota.

**Sensore vincente (WINNER, fuori dalla fotografia).** **2 test** in `Test/Test_Dwell_Data.py` (`TestDwellOfTwoSensorRecord`, `:255`) su un record reale con **due sensori a portata aria** (F-16C Block 52d: radar e TVD), con dwell **di prova** (6,0 s sul radar e 2,0 s sul TVD: nessun record dei registri ha due sensori a portata aria **e** un dwell, perché gli aerei non AWACS non dichiarano dwell): `test_dwell_follows_the_acquisition_winner_of_a_real_record` (con la portata di **acquisizione** vince il TVD, 110 contro 70 km in aria: il dwell letto è 2,0 s, non 6,0) e `test_registry_reader_ignores_the_tracking_winner` (**limite noto**: con `tracking_range` vincerebbe il radar, 150 contro 90 km, dwell 6,0 s, ma `registry_dwell_time` — `Logic/Engagement_Resolver.py:1350` (a `fd2af921`; era `:1307`) — non passa `range_type` e legge sempre il vincitore di acquisizione; il test fissa il comportamento attuale e va cambiato insieme al limite).

**Limiti di S36** (Proposta §5; riepilogo in capitolo 9 §9.1 «Permanenza nel volume (D-5)»): (1) la legge con i dwell reali non tocca il tiro, S36 la prova sulle `Detection`; (2) la voce `detections` vale solo per le cinque unità S36: le altre 1103 esecuzioni **non registrano rilevamenti** (un cambio della legge che non tocca il tiro resta lì invisibile) e restano fuori dalla fotografia con dwell reale Shilka, Gepard, Osa, Tunguska, Roland, Kub, M163, Strela-1, Chaparral, M6, gli altri EWR, le altre navi, E-2D e A-50 (coperti solo dai test di dati `Test_Dwell_Data`); (3) le geometrie radenti a pochi metri dal bordo guardano il volume di rilevamento: un suo cambio (es. VA-6, un orizzonte radar nel DES) cambierà le S36 e andrà riletto, e con un orizzonte radar le geometrie a 280-400 km (P-37, FFG-46, E-3A) non sarebbero più raggiungibili così; (4) **taglio di sessione** (leva B): la Pd dipende dalla durata scelta per la sessione (un bersaglio che entra 1 s prima della fine ha `g` = 0,31) e un passaggio a cavallo di due sessioni concatenate ha **due estrazioni indipendenti**, ciascuna con la permanenza tagliata (**verificato con sonde temporanee il 2026-11-19**, non rieseguibili dalla suite: permanenza totale 6,4 s, probabilità di almeno un rilevamento 0,5069 in sessione unica contro 0,7568 in due; per gli aerei il caso è fuori contratto, `MISSION_BEYOND_SESSION`; il rilevamento non passa da una sessione alla successiva): dettaglio in capitolo 9 §9.1 «Taglio di sessione e sessioni concatenate»; (5) il limite `range_type` (sopra); (6) il pianificatore insensibile alla D-5 nella scelta; (7) gli A-10C in `weapon_hold` isolano il rilevamento: il comportamento CAS reale non è messo alla prova.

### Test unitari della D-5, della BI, della VA e della FP (letti sui file, non eseguiti)

| Modulo di test | Classi (metodi `test_`) | Funzione |
|---|---|---|
| `Test/Test_Engagement_Resolver.py` (**366** metodi `test_` definiti, **371** test eseguiti: v. sotto; **dal 2026-11-20 376 definiti**, con i 10 di `TestPdEdgeRecalibration` a `:190`; il numero degli eseguiti **non è stato riconteggiato**) | `TestDwellFactor` (6), `TestDwellTimeInTheResolver` (12), `TestDetectionPerPass` (24), `TestEngagementAltitude` (14; **15 dal 2026-12-03**, con `test_switch_is_on_by_default` a `:2343`, contati a `5140d5e8`), `TestAirDefenceTargetRule` (12), **`TestPdEdgeRecalibration` (10, PB)** | D-5, FP, VA, BI, **PB** |
| `Test/Test_Session_Simulator.py` (169) | `TestDwellTimeSwitch` (2), `TestPerPassDetectionStream` (2) | cablaggio D-5 e `pass_rng` |
| `Test/Test_Contact_Scheduler.py` (119) | `TestAltitudeIntervals` (5), `TestIntersectIntervals` (2) | primitive della VA |
| `Test/Test_Fire_Control.py` (111; invariato dall'accensione della VA, ricontato a `5140d5e8`) | `TestInterceptDomains` (14), `TestAltitudeBand` (2), `TestFireControlAltitude` (7) | BI e VA |
| `Test/Test_Mobile.py`, `Test/Test_EWR_Data.py`, `Test/Test_Air_Route_Manager.py` | lettori e dati `dwell_time_s`, metriche D-5 del pianificatore | D-5 |
| `Test/Test_Dwell_Data.py` (**nuovo dal 2026-11-18**, 10; **12 dalla S36**) | `TestSamAaaDwell` (2), `TestVisualAndTvdDwell` (2), `TestShipDwell` (2), `TestDwellScope` (4), **`TestDwellOfTwoSensorRecord` (2, S36)** | dati DW-9: valori per famiglia, completezza del perimetro (ogni sensore ha un valore o un motivo), `search_model` se e solo se c'è `dwell_time_s`, nessun dwell per gli aerei non AWACS; **S36**: il sensore vincente (acquisizione) di un record reale con due sensori a portata aria (F-16C Block 52d) con dwell di prova, e il limite `range_type` fissato (§8.14, «S36») |
| `Test/Test_Threat_AA_Factory.py` (**66** metodi `test_`; 61 a `a99bb3d4`) | `test_sam_detection_threat_carries_the_search_dwell` (+1 dal 2026-11-18); **`TestDetectionMetricsWithRegistryDwell` (5, S36, `:550`)** | la `DetectionThreat` di un SAM con radar porta il dwell di ricerca (Tor 3,0 s); **S36**: metriche di rilevamento del pianificatore con i dwell reali, D-5 accesa e spenta; la rotta scelta non dipende dalla D-5 |
| `Test/Test_Session_Scenarios_S36.py` (**nuovo dal 2026-11-18**, 29) | `TestS36Graze` (9), `TestS36WindowCut` (5), `TestS36PassJoin` (5), `TestS36Families` (5), `TestS36Band` (3), `TestS36BaselineDetections` (2) | le cinque unità di scenario (116 esecuzioni) e la voce `detections` dello strumento: §8.14, «S36» |

**Suite a `ff84e2a4`: `Ran 4961`, `OK (skipped=7)`** (dichiarato da `F4_Differenze_Scenari.md`, sezione S36, verificato dalla sessione principale; **non rieseguito** qui) = 4925 + 36 (29 + 2 + 5, contati con `ast`).

I conteggi per classe sono metodi `test_` definiti nella classe, letti con `ast` (verificati sul codice per questo aggiornamento, non eseguiti). **Differenza 366 contro 371 per `Test_Engagement_Resolver.py`**: `Proposta_FP_Pulizia_Interruttore.md` §4.7 e il rapporto della pulizia dichiarano 371 perché contano i test *eseguiti* (`Ran 371`); i metodi `test_` definiti sono 366, e i 5 in più sono **ereditati**: `TestGroundedTargetIsASurfaceLauncherTarget` (`Test_Engagement_Resolver.py:3365`) estende `TestLauncherPriority` e definisce 1 solo test, ma ne esegue 6 (1 proprio + i 5 della classe base). Verificato caricando il modulo con `unittest.TestLoader().loadTestsFromName(...).countTestCases()` (senza eseguire nulla): 371 per `Test_Engagement_Resolver`, 169 per `Test_Session_Simulator`, 11 per S33. I conteggi delle altre righe della tabella (169, 119, 111) sono metodi definiti e coincidono con quelli eseguiti.
