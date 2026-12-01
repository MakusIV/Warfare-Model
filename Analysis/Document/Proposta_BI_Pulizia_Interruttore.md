# Proposta: eliminazione dell'interruttore BI (`Engagement_Resolver.BI_AD_TARGET_RULE`)

**Stato: PIANO ESEGUIBILE dopo le risposte a Q-BP-1..Q-BP-4 (§3).** Scritta il 2026-12-01 da `des-planner` sul
checkout principale, branch `analysis/dce-dcs-persistence`, codice a `1b1d8251` (working tree senza modifiche ai file di
codice; i commit successivi fino a `38e18805` toccano solo documenti e manuale, `git diff --stat 1b1d8251 38e18805 --
Code` vuoto [V]). E' il secondo dei "due passi come L1" scelti dall'utente per la regola BI (bersagli intercettabili dalle difese
aeree, `Proposta_Bersagli_Intercettabili_Difesa_Aerea.md`): l'**accensione** e' fatta (`Proposta_BI_Accensione.md`,
merge `b7a76cb2`, fotografia nuova da 1219 `1b1d8251`); questo piano **elimina l'interruttore** e completa i punti di
§7 dell'accensione. Forma e vincoli imitano `Proposta_L1_Pulizia_Interruttore.md` (ultima pulizia, merge `bbaa61c1`) e
`Proposta_FP_Pulizia_Interruttore.md` (pulizia con esecuzioni `MISSING`: S33).

**Convenzioni**: **[V]** = verificato leggendo il codice a `1b1d8251` (`file:riga`) o con `grep`; **[M]** = misurato
con una sonda di sola lettura, su una **copia** di `Code/` fuori dal repo (scratchpad della sessione) con le modifiche
di questo piano applicate (§1.6), oppure sul codice del checkout principale senza modificarlo; **[I]** = deduzione non
eseguita; **[S]** = scelta di chi pianifica o valore di test (non un dato, non un modello). Percorsi di codice relativi a
`Code/Dynamic_War_Manager/Source/`. **Nessuna costante di modello nuova**; l'unico valore nuovo e' un **valore di test**
dichiarato (`BLIND_FACTOR = 0.0`, §2.3), piu' due portate lette dai registri e una posizione di test.

**Sigle**: BI = filtro dei bersagli intercettabili (`_admissible`: un intercettore ferma un colpo solo se il suo dominio
'land'/'naval' e' fra gli `intercept_domains` della `ShotSpec`); L1 = regola "lanciatore bersaglio immediato dentro la
zona dell'arma" (`_may_intercept`, senza interruttore dal 2026-11-25); "zona" = cilindro di un'arma intercettrice
(`Mobile.interceptor_envelopes`); "bersaglio immediato" = lanciatore rilevato dall'intercettore all'istante del lancio e
a portata di un'arma con scorta (`_immediate_target`); R-INT = vincolo del tempo di reazione (`_in_time`); S19AD =
unita' di fotografia `TestS19AirDefenceAllocation`; S35 = unita' `TestS35AirDefenceTargets` (S35-ADTGT);
"fotografia" = `Test/baseline/scenario_baseline.json` (1219 esecuzioni, `1b1d8251`); SP-n = scelte di chi pianifica
(§2.5); Q-BP-n = decisioni aperte per l'utente (§3).

---

## 0. Sintesi

| Cosa | Esito (con le raccomandazioni di §3) |
|---|---|
| Interruttore `BI_AD_TARGET_RULE`, `self.ad_target_rule` | eliminati; nessun interruttore nuovo |
| `_admissible` e conteggio di `SalvoResolution.interceptable_rounds` | perdono il ramo "spento" (`not self.ad_target_rule`); stesso valore dello stato acceso in ogni caso |
| RNG | nessuna estrazione nuova, tolta o spostata (i rami tolti non estraevano) |
| S35-ADTGT | tolte le 4 varianti `_off` (16 esecuzioni `MISSING`); restano le 4 `_on` con gli stessi nomi (16 identiche) |
| Copertura L1 con armi dei registri | nuova classe di scenario **fuori dalla fotografia** `TestS35L1UnseenLauncher`: AGM-84A contro una Type 054A e Kh-59 contro un S-300PS, lanciatore dentro la zona e mai rilevato (valore di test `BLIND_FACTOR = 0.0`) |
| Test | 12 tolti, 2 nuovi, 9 riscritti o rinominati (§4.6) |
| Suite | **`Ran 4981`** (da 4991: -10), `OK (skipped=7)` [M sulla copia] |
| Confronto con la fotografia | **`UNCHANGED (1203)`**, nessuna `CHANGED`/`NEW`, **`compared 1203 runs: 16 difference lines`** = le 16 `MISSING` di S35 `_off`; exit code 1 (atteso) [M sulla copia] |
| Fotografia nuova | **serve** (da 1203 esecuzioni): la installa **solo l'utente**, dopo il merge |
| Dimensione | piccola-media: 8 file, +242/-299 righe (diff completo in Appendice A, verificato applicabile), 3 blocchi |
| Esecutore raccomandato | `des-developer` (Claude Sonnet, high), alternativa `oc-developer` (DeepSeek V4 Pro): Q-BP-4 |

---

## 1. Problema e comportamento attuale

### 1.1 Interruttore e letture nel risolutore [V, `Logic/Engagement_Resolver.py` a `1b1d8251`]

- Costante `BI_AD_TARGET_RULE = True` (`:632`), commento `:626-631` ("ACCESO dalla decisione dell'utente del 2026-12-01;
  prima spento").
- Letta **una sola volta per run**: `_EngagementRun.__init__`, `self.ad_target_rule = BI_AD_TARGET_RULE` (`:2064`), con
  il commento `:2062-2063`.
- Usata in due punti, entrambi deterministici e senza estrazioni:
  - `_admissible` (`:3719-3725`): `if not self.ad_target_rule or salvo.spec.intercept_domains is None: return True`;
    chiamato nell'allocazione per salva di `_on_resolve` (`:3974`, in OR con `free <= 0`, prima di `_may_intercept` e
    `_in_time`);
  - il conteggio dei colpi intercettabili di `_on_resolve` (`:3913-3917`), che finisce in
    `SalvoResolution.interceptable_rounds`: `s.spec.interceptable and (not self.ad_target_rule or
    s.spec.intercept_domains is None or s.spec.intercept_domains)`.
- Con l'interruttore `True` (l'unico stato dopo la pulizia) `not self.ad_target_rule` e' sempre falso: togliere quel
  termine dalle due espressioni lascia **lo stesso valore in ogni caso** (dominio `None` -> nessun vincolo; insieme
  vuoto -> escluso; altrimenti appartenenza). `_ad_domain` (`:3712-3717`) e `ad_domain_cache` restano.
- Testi che nominano l'interruttore: docstring del modulo `:64-67`; commento `:626-631`; docstring di `ShotSpec`
  `:729-731` ("v. `BI_AD_TARGET_RULE`", "Lo legge il risolutore solo con l'interruttore acceso"); commento `:2062-2063`;
  docstring di `_admissible` `:3720-3721`; commento `:3913`.

### 1.2 Chi nomina l'interruttore fuori dal risolutore [V, `grep -rn "BI_AD_TARGET_RULE\|ad_target_rule"` su `Code/`, `tools/`, `Analysis/`]

| File | Righe | Uso |
|---|---|---|
| `Logic/Fire_Control.py` | 141 | solo docstring ("lo legge il risolutore solo con `BI_AD_TARGET_RULE` acceso") |
| `Asset/Aircraft_Weapon_Data.py` | 2115 | solo commento di testa dei campi BI ("interruttore acceso di default dal 2026-12-01") |
| `Asset/Ship_Weapon_Data.py` | 1239 | idem |
| `Test/Scenario_Baseline.py` | 188-194 (docstring), 434-437 (`UNITS`, riga di S35) | testo e nomi delle varianti |
| `Test/Test_Engagement_Resolver.py` | 1990, 2318, 4915, 4923, 4934, 4947, 4951-4958, 5001-5015 | `patch.object`, commenti, test sul default e a regola spenta |
| `Test/Test_Session_Scenarios_S19_Air_Defence.py` | 14-30 (docstring), 109-128, 238-253, 319-391 (`TestS19AdTargetRule`) | classe a BI spenta/accesa |
| `Test/Test_Session_Scenarios_S35.py` | 1-30 (docstring), 45-56 (`VARIANT_SPEC`), 127-139 (`run_variant`, patch a `:132`), test | varianti `_off`/`_on` |
| `Analysis/Document/Rapporti/Sonde_BI_Accensione/probe_bi_par.py` | 1, 24, 41 | sonda storica: assegna la costante in memoria e legge `self.ad_target_rule` |
| `Analysis/Document/Rapporti/Sonde_BI_Accensione/suite_bi_on_par.py` | 1, 16 | sonda storica: assegna la costante in memoria |
| `Analysis/Document/Rapporti/Sonde_Bersagli_Intercettabili/probe_switch_on.py` | 3, 31-34 | sonda storica: esce se la costante non esiste |

Nessun uso in `Session_Simulator`, nei pianificatori, in `Air_Route_Manager`, nell'adapter DCS o in `tools/` [V]: il
core resta indifferente al simulatore.

### 1.3 Test che fissano o leggono lo stato dell'interruttore [V, `grep "BI_AD_TARGET_RULE"` sui test; conteggi M, caricatore di `unittest`]

1. `Test_Engagement_Resolver.TestAirDefenceTargetRule` (11 test): `_run(..., rule=True)` con
   `patch.object(ER, 'BI_AD_TARGET_RULE', rule)` (`:4934`, `:4947`); `test_switch_is_on_by_default` (`:4951`);
   `test_switch_off_empty_domains_are_stopped_as_before` (`:4955`, `rule=False`);
   `test_switch_on_draws_the_same_rng_when_the_admitted_rounds_do_not_change` (`:5001`, confronta i due stati);
   `test_interceptable_rounds_excludes_rounds_with_empty_domains` (`:5011`, una riga a `rule=False`); gli altri 6 test
   `test_switch_on_*` usano il default `rule=True`.
2. `Test_Engagement_Resolver.TestL1ImmediateTarget.test_bi_admitted_round_then_the_revised_l1_applies` (`:1985-1996`,
   `patch.object(..., True)`).
3. `Test_Session_Scenarios_S19_Air_Defence.TestS19AdTargetRule` (4 test, `:319-391`): sessioni `cls.off` (S19-0 Tor
   arretrato, BI spenta), `cls.forward_off` (S19-4 Tor avanzato, BI spenta, con `run_variant_with_results`) e `cls.on`
   (S19-0, BI accesa): `test_switch_off_the_tor_intercepts_mavericks`, `test_switch_on_the_tor_never_intercepts_mavericks`,
   `test_premise_in_s19_4_the_launcher_fires_before_the_tor_sees_it`, `test_in_s19_4_the_tor_intercepts_the_launcher_it_had_not_seen`.
4. `Test_Session_Scenarios_S35.TestS35AirDefenceTargets` (16 test): `run_variant` fissa l'interruttore per variante
   (`:132`); leggono le varianti `_off` i test 2 (`test_land_tactical_on_launches_fewer_mavericks`), 3
   (`test_land_tactical_off_the_tor_intercepts`), 5 (`test_land_cruise_switch_changes_nothing`), 7
   (`test_naval_switch_changes_nothing`), 10 (`test_naval_maverick_off_the_ship_intercepts`), 13
   (`test_naval_maverick_off_the_ship_intercepts_and_holds_in_every_seed`) e le tre premesse.

Nessun altro (`grep` completo). Dopo l'eliminazione della costante un `patch.object(ER, 'BI_AD_TARGET_RULE', ...)`
solleverebbe `AttributeError`: ogni uso va tolto **prima** di togliere la costante (ordine dei blocchi, SP-1).

### 1.4 S35 nella fotografia [V]

- `Test/Scenario_Baseline.py:435-437`: unita' `S35-ADTGT` = `TestS35AirDefenceTargets`, metodi `None` (solo
  `setUpClass`), nomi per occorrenza del `session_id` (`_by_occurrence`, 8 nomi). `setUpClass` gira seed per seed e,
  dentro, variante per variante: per ogni seed le occorrenze 0..7 sono `land_tactical_off`, `land_tactical_on`, ...,
  `naval_maverick_on`.
- Fotografia: 32 chiavi `S35-ADTGT/S35-ADTGT-k/<variante>` (k = 0..3).
- Se `setUpClass` esegue soltanto le 4 varianti `_on`, nello stesso ordine relativo, le occorrenze diventano 0..3 e con
  `_by_occurrence('land_tactical_on', 'land_cruise_on', 'naval_on', 'naval_maverick_on')` le chiavi delle `_on` restano
  **identiche**; le 16 `_off` diventano `MISSING` (stesso meccanismo della pulizia FP per S33).
- Le classi **non** in `UNITS` non sono fotografate (§1.4 dell'accensione): `TestS19AdTargetRule`,
  `TestS19MissionRulesReplaceTheTestFilters` e la classe nuova di §2.3.

### 1.5 Copertura della L1 rivista con armi dei registri: il problema e le geometrie trovate

**Cosa si perde.** Oggi l'unico caso di scenario con armi dei registri in cui la L1 rivista lascia intercettare il colpo
di un lanciatore **dentro la zona ma non ancora rilevato** e' `TestS19AdTargetRule` sul seme S19-4 (Tor avanzato, Maverick
di `cas1`), possibile solo a BI spenta. Eliminato lo stato spento, quel caso sparisce: un Maverick non e' piu' bersaglio
di nessuna difesa. Anche `naval_maverick_off` di S35 (L1 con il ramo "lancio fuori zona": Maverick a 7,1-14,7 km dalla
Rezky, zona AK-630 di 4 km) sparisce; quel ramo resta pero' nella fotografia con un'arma ammessa: `naval_on` (AGM-84A
lanciati fuori dai 4 km, la nave li ferma, test 6) e `land_cruise_on` (Kh-59 lanciati a ~90 km, fuori dai 35 km del
Buk, test 4).

**Vincolo dei registri** [V, registri; M, sonda `p1`/`p5`/`p3` nello scratchpad]:

| Arma ammessa (BI) | Dominio | Portata (registro) |
|---|---|---|
| cruise (Kh-59 90 km, Kh-59M 115, KD-63 180, Kh-55 ...) | terrestre e navale | >= 90 km |
| antinave (AGM-84A 50 km, Kormoran 30, RB-04E 32, ...) | navale | >= 30 km |
| `tactical`/`arm` con `ad_detectable` True (Kh-29L 10 km, Kh-29T 12, Kh-58 250, Kh-31P 110) | navale | 10-250 km |

| Intercettore (zona L1) | Zona | Sensore aereo |
|---|---|---|
| 9K331 Tor (9M331) | 12 km | 25 km |
| 9K37 Buk (9M38) | 35 km | 85 km |
| S-300PS (5V55R) | 75 km | (non misurato) |
| FF 1135M Rezky (AK-630) | 4 km | 250 km |
| Type 054A (HHQ-16; Type-730 3 km) | 70 km | 280 km |
| FFG 11540 Neustrashimy (SA-N-9; AK-630) | 15 km | 300 km |
| USS Arleigh Burke IIa (SM-2ER 240 km; ESSM 50; Phalanx) | 240 km | 500 km |

Conseguenze: (1) contro una difesa **terrestre** un'arma ammessa (cruise) parte da >= 90 km, quindi il lancio e' dentro
la zona solo con un SAM a lunga portata (S-300PS, 75 km) messo davanti al bersaglio; (2) il lanciatore e' quasi sempre
rilevato prima del lancio: con la Pd attuale (`detection_probability`, Pd sul bordo 0,2, esponente 4) il rilevamento
avviene quando il bersaglio entra nel raggio `detection_radius(draw)`, e un lancio a distanza L non e' visto solo se
l'estrazione supera `1 - 0,8 (L/R)^4`: per il Tor (L = 9,5 km, R = 25 km) circa l'1,7% per coppia [I, calcolo, senza il
fattore della D-5], ed e' cio' che accadeva nel solo seme S19-4. Con sensori di 85-500 km la probabilita' e' ancora piu'
bassa. Un caso "non rilevato" stabile richiede quindi di degradare il rilevamento dell'intercettore verso il lanciatore,
con il `detection_factor` di `run_session` (punto di aggancio gia' usato dagli scenari S3, `STEALTH_FACTOR = 0.15`, e
S16, `LOW_LEVEL_FACTOR = 0.3`, entrambi "costante di scenario dichiarata, non calibrata").

**Sonda delle geometrie** (2026-12-01, script `probe_l1_geo.py` nello scratchpad, sul codice del checkout principale
**senza modificarlo**: spia di `_EngagementRun._may_intercept` che registra, per ogni coppia (intercettore, salva),
distanza orizzontale e quota del lancio, appartenenza alla zona, istante di rilevamento e verdetto) [M]:

| Geometria (seed `S35-ADTGT-0`, `-1`) | Esito |
|---|---|
| 2 F/A-18C 'Anti-Ship' con AGM-84A (come `naval`) contro una **Type 054A**, rilevamento normale | la nave abbatte gli F/A-18C con l'HHQ-16 prima del lancio: 0 AGM-84A lanciati, la L1 non e' mai valutata |
| idem, `detection_factor` 0 per (nave -> F/A-18C) | lanci a **49 910 m** e **23 295 m** dalla nave (dentro i 70 km dell'HHQ-16), lanciatore **mai rilevato**, L1 consente: **4 AGM-84A intercettati** (consumo del Type-730), nave `held` |
| idem, `detection_factor` 0,3 | seed 0 come sopra; seed 1: `as0` abbattuto prima del lancio, `as1` lancia non visto, 2 intercettati: esito dipendente dal seed |
| 2 Su-34 'Anti-Ship' con Kh-59 (come `land_cruise`) contro il deposito, difeso da un **S-300PS a x = -20 km** (davanti al deposito, verso gli attaccanti), rilevamento normale | l'S-300 spende i suoi 4 5V55R sui Su-34; Kh-59 lanciati (2 e 4) ma nessuna intercettazione (scorta finita: la L1 non e' valutata) |
| idem, `detection_factor` 0 per (S-300 -> Su-34) | lanci a **69 800 m** e **63 142 m** dall'S-300 (dentro i 75 km del 5V55R), lanciatore **mai rilevato**, L1 consente: **4 Kh-59 intercettati** dal 5V55R, deposito `held` |

Sui 4 seed di S35, con il fattore 0 (classe nuova sulla copia, sonda `p6`) [M]: `naval_area_blind` lanci a 49 910/23 295 m
(seed 0-2) e 49 479/22 864 m (seed 3), 4 intercettazioni del Type-730 in ogni seed; `land_layered_blind` lanci a
69 800/63 142 m (seed 0) e 69 800/69 800 m (seed 1-3), 4 intercettazioni del 5V55R in ogni seed. Il ramo "lanciatore
**rilevato** dentro la zona: colpi non intercettati" (R-3 della revisione L1) **non** e' esercitato da nessuna di queste
geometrie (con il rilevamento normale la L1 non arriva a essere valutata): resta ai test unitari (§6, R-3).

### 1.6 Sonde di questa Proposta sulla copia (2026-12-01, VM osboxes, Python 3.10.12, 4 CPU) [M]

Copia di `Code/` a `1b1d8251` nello scratchpad (fuori dal repo), con il diff dell'Appendice A applicato
(`git apply --check` sul checkout principale: **applicabile** senza conflitti, ogni blocco da solo e i tre insieme [M]).
Interprete della copia verificato (`ER.__file__` nella copia, `hasattr(ER, 'BI_AD_TARGET_RULE')` falso).

| Sonda | Esito |
|---|---|
| `python3 -m unittest ...Test_Engagement_Resolver` | `Ran 386`, `OK` (388 a `1b1d8251`) |
| `...Test_Session_Scenarios_S19_Air_Defence` | `Ran 10`, `OK` (14 a `1b1d8251`) |
| `...Test_Session_Scenarios_S35` | `Ran 12`, `OK` (16 a `1b1d8251`), 12,8 s |
| `Scenario_Baseline --compare <fotografia> --only '^(S19AD|S35-ADTGT)/' --quiet` | esattamente **16 righe `MISSING`** `S35-ADTGT/S35-ADTGT-{0..3}/{land_tactical_off,land_cruise_off,naval_off,naval_maverick_off}`, nessuna `DIFF`/`NEW`/`ERROR`; `compared 40 runs: 16 difference lines` |
| Stato intermedio: copia a `1b1d8251` con i soli blocchi A e B (costante ancora presente, `True`) | `Test_Engagement_Resolver` `Ran 386` `OK`; `Test_Session_Scenarios_S19_Air_Defence` `Ran 10` `OK`; `Test_Session_Scenarios_S35` `Ran 12` `OK` (SP-1: ogni blocco lascia la suite verde) |
| Suite completa sulla copia con i tre blocchi (4 processi, un modulo per processo; script come `Sonde_BI_Accensione/suite_bi_on_par.py` senza l'assegnazione in memoria) | **`Ran 4981 tests`, skipped=7, falliti=0** (694 s) |
| Cattura completa sulla copia (4 processi, un'unita' per processo, `Scenario_Baseline.capture`), confrontata con la fotografia (`--compare ... --against`) | `FINE: 1203 esecuzioni, 0 errori` (598 s); confronto: esattamente le **16 righe `MISSING`** delle `_off` di S35, nessuna `DIFF`/`NEW`/`ERROR`, `compared 1203 runs: 16 difference lines`, exit code 1; con `--summary`: **`UNCHANGED (1203)`** e nessuna riga `CHANGED` |

Non eseguiti: suite e confronto **sequenziali** con `tools/ai/verifica.sh` sul codice modificato nel repo (li esegue
l'esecutore, §4.5).

---

## 2. Alternative e raccomandazioni

### 2.1 L'interruttore (Q-BP-1)

Criterio dell'utente (2026-11-08): un interruttore si tiene solo se lo stato precedente e' un'alternativa valida. Lo
stato spento ("una difesa terrestre ferma i Maverick, un CIWS ferma un ATGM") e' il difetto che la regola dell'utente del
2026-11-07 corregge.

| Opzione | Pro | Contro |
|---|---|---|
| **A (raccomandata)**: eliminare `BI_AD_TARGET_RULE` e `self.ad_target_rule`, semplificare `_admissible` e il conteggio | un solo comportamento; codice e test piu' semplici; coerente con il criterio e con le pulizie L1 e FP | lo stato di prima non e' piu' riproducibile se non dalla storia git |
| B: tenere l'interruttore acceso | permetterebbe uno studio di sensibilita' sulla classificazione delle armi, che e' una stima [S] (R-4 dell'accensione) | tiene vivo un difetto come "alternativa"; le varianti `_off` e i test a BI spenta restano da mantenere |

Ragione contraria esaminata: la classificazione (`munition_class`, `ad_detectable`) e' una stima di progetto. Ma uno
studio di sensibilita' andrebbe fatto **sui dati** (es. `ad_detectable` di una classe), non riaccendendo "nessun
filtro", che non e' un'ipotesi plausibile. **Raccomandazione: A.**

### 2.2 Le varianti `_off` di S35 (Q-BP-2)

| Opzione | Contenuto | Effetto sul confronto | Pro | Contro |
|---|---|---|---|---|
| **(a) toglierle, nomi `_on` invariati** (raccomandata) | S35 a 4 varianti x 4 seed = 16 esecuzioni; tolti i 6 test che le leggono, premesse ridotte | **16 `MISSING`**, le altre 1203 identiche | lo stato spento non esiste piu': lo scenario prova la configurazione reale; nomi stabili (come `on`/`cas_on` di S33 nella pulizia FP) | il suffisso `_on` resta senza un `_off` (spiegato nel docstring) |
| (b) toglierle e rinominare le `_on` senza suffisso | nomi `land_tactical`, `land_cruise`, `naval`, `naval_maverick` | 32 `MISSING` + 16 `NEW` | nomi puliti | 16 esecuzioni "nuove" identiche alle vecchie da rivedere nella fotografia nuova, per un solo cambio di nome |
| (c) tenerle eseguite | senza interruttore diventano copie delle `_on` | 16 `CHANGED` (le `_off` prendono i valori delle `_on`) | nessuna chiave persa | 16 esecuzioni duplicate per sempre; i test che le confrontano diventano veri a vuoto o falsi |

**Raccomandazione: (a)**: stessa scelta della pulizia FP (U-1 (a)), minimo rumore nella fotografia nuova.

### 2.3 Copertura della L1 rivista con armi dei registri (Q-BP-3)

| Opzione | Contenuto | Effetto sul confronto | Pro | Contro |
|---|---|---|---|---|
| **(a) classe di scenario fuori dalla fotografia** (raccomandata) | `TestS35L1UnseenLauncher` in `Test_Session_Scenarios_S35.py`, **non** in `UNITS`: 2 geometrie (`naval_area_blind`: AGM-84A contro Type 054A; `land_layered_blind`: Kh-59 contro S-300PS 20 km davanti al deposito) x 4 seed, intercettore che non rileva mai gli attaccanti (`BLIND_FACTOR = 0.0`, valore di test); 2 test (premessa; intercettazioni dei colpi di lanciatori non visti) | nessuno (0 `NEW`) | ritrova il caso perso con armi **ammesse** dalla BI, deterministico rispetto al rilevamento (non dipende da un seme fortunato come S19-4); la pulizia resta "nessun cambio di comportamento" salvo le `MISSING`; 8 sessioni in piu' (il modulo S35 intero, con le repliche del test 12, gira in ~13 s [M]) | il caso non e' nella fotografia; il valore 0 del fattore e' un artificio di test (dichiarato) |
| (b) le stesse 2 geometrie come varianti nuove di S35-ADTGT | in coda a `VARIANT_SPEC` e a `_by_occurrence` (`naval_area_blind`, `land_layered_blind`) | 16 `MISSING` + **8 `NEW`** | il caso entra nella fotografia | mescola un'estensione di scenario con una pulizia; 8 esecuzioni nuove da rivedere; i test dovrebbero ricavare "mai rilevato" dall'esito (la fotografia non cattura i `Detection` di S35) |
| (c) solo test unitari | nessuna sessione: restano `TestL1ImmediateTarget` (rami "non rilevato" e "rilevato dopo il lancio") e S16 (armi `test:*`) | nessuno | minimo lavoro | nessuno scenario con armi dei registri esercita piu' il ramo "dentro la zona, non rilevato" |
| (d) geometria senza fattore, affidata al seme | come (a) o (b) con rilevamento normale | — | nessun artificio | **non funziona** con i registri [M, §1.5]: con il rilevamento normale la nave abbatte gli attaccanti prima del lancio e l'S-300 esaurisce la scorta; il "non visto" capita con probabilita' dell'ordine dell'1-2% per coppia [I] |

Valore del fattore (parte di Q-BP-3): `0.0` (raccomandato: il lanciatore non e' mai rilevato, esito uguale in tutti i
seed [M]) oppure un fattore parziale come `LOW_LEVEL_FACTOR = 0.3` di S16 (piu' "fisico" come bassa quota, ma l'esito
dipende dal seed: con 0,3 nel seed 1 un F/A-18C e' abbattuto prima del lancio [M]). Il fattore e' applicato **solo** alle
coppie (intercettore -> attaccante); gli attaccanti rilevano normalmente; R-INT continua a valere (l'intercettore scopre
il colpo con il proprio raggio aereo, deterministico, senza `detection_factor`).

**Raccomandazione: (a) con `BLIND_FACTOR = 0.0`.**

### 2.4 Test che leggevano lo stato spento: decisioni per gruppo

| Gruppo | Decisione [S] | Motivo |
|---|---|---|
| `TestAirDefenceTargetRule.test_switch_is_on_by_default` | **tolto** | non si prova l'assenza di una costante (come SP-3 della pulizia L1 e il test 1 della pulizia FP) |
| `...test_switch_off_empty_domains_are_stopped_as_before` | **tolto** | descrive lo stato eliminato |
| `...test_switch_on_draws_the_same_rng_when_the_admitted_rounds_do_not_change` | **riscritto** come `test_filter_draws_nothing_from_the_rng` | "nessuna estrazione" provato senza lo stato spento: domini dichiarati che ammettono l'intercettore (filtro valutato) contro domini `None` (filtro non valutato, BI-8): stessi colpi fermati, stesse estrazioni [M: passa] |
| `...test_interceptable_rounds_excludes_rounds_with_empty_domains` | tolta la riga a `rule=False` | le altre tre asserzioni restano |
| `...test_switch_on_*` (6 test) | **rinominati** senza `switch_on_` (SP-3) | il nome citava un interruttore che non c'e' piu'; corpo invariato |
| `_run` della classe | tolti il parametro `rule` e il `patch.object` | — |
| `TestL1ImmediateTarget.test_bi_admitted_round_then_the_revised_l1_applies` | tolto il `with patch.object(..., True):` (corpo rientrato), docstring | resta valido: colpo ammesso dalla BI, poi la L1 |
| `TestS19AdTargetRule` (4 test, 3 sessioni) | **classe tolta**; l'asserzione `outcome.interception_events == ()` di `test_switch_on_the_tor_never_intercepts_mavericks` migra in `TestS19AirDefenceAllocation.test_rear_tor_does_not_intercept_mavericks` (6 semi invece di 1) | T2 e lo stato spento non esistono piu'; il test "acceso" su S19-0 era un sottoinsieme del test della fotografia; premessa e T4 sono sostituiti dalla classe nuova di §2.3 |
| `run_variant_with_results` (S19) | **tolta** | unico utente era `TestS19AdTargetRule`; la classe nuova usa una funzione propria in S35 (`run_with_results`, generica) |
| S35: test 2, 3, 5, 7, 10, 13 | **tolti** | confrontano o leggono le varianti `_off` (2, 5, 7: confronti fra stati; 3, 10, 13: comportamento a BI spenta) |
| S35: le tre premesse | ridotte alle varianti `_on` | — |
| S35: test 1, 4, 6, 8, 9, 11 | docstring senza "Acceso:" (11: rimando a S19AD `tor_rear` invece che a `TestS19AdTargetRule`) | corpo invariato |
| S35: test 12 (`test_runs_are_deterministic`) | invariato | itera le 4 varianti rimaste |

### 2.5 Scelte di chi pianifica (dichiarate, confermabili) [S]

| Sigla | Scelta | Motivo |
|---|---|---|
| SP-1 | Ordine dei blocchi: A (scenari e `Scenario_Baseline`), B (test unitari), C (risolutore, `Fire_Control`, registri) | finche' esiste la costante ogni blocco lascia la suite verde: A e B smettono di nominarla (il default e' gia' `True`), C la toglie |
| SP-2 | Nomi delle varianti S35 invariati (`*_on`) e `_by_occurrence` con 4 nomi | chiavi della fotografia identiche (§1.4) |
| SP-3 | Rinomina dei 6 test `test_switch_on_*` di `TestAirDefenceTargetRule` (nuovi nomi in Appendice A) | nessun riferimento a un interruttore inesistente; il manuale cita la classe, non i singoli nomi [V, grep] |
| SP-4 | `build_land_cruise` e `build_naval` di S35 ricevono parametri opzionali (`sam_model`, `sam_x`, `blind`; `ship_model`, `blind`) con default **uguali a oggi**; senza `blind` la chiamata a `F.run` e' identica (nessun `detection_factor` passato) | la classe nuova riusa i costruttori; le varianti della fotografia non cambiano [M: 16 identiche] |
| SP-5 | Posizione dell'S-300PS `LAYERED_SAM_X = -20_000.0` e portate `AREA_ZONE_M = 70_000.0`, `LAYERED_ZONE_M = 75_000.0` | posizione = geometria di test [S] (lanci a 63-70 km, dentro i 75 km); portate = valori dei registri (HHQ-16 `range` 70 km in `Ship_Weapon_Data`, 5V55R `range['direct']` 75 000 m in `Ground_Weapon_Data`) [V] |
| SP-6 | Docstring e commenti: lo stato spento si nomina solo come **storia** ("interruttore eliminato con Proposta_BI_Pulizia_Interruttore.md"), mai come stato riproducibile | criterio dell'utente |
| SP-7 | La distanza di lancio nei test nuovi si calcola come in S19 (`x0 + v_nominale * t_launch`, y costante): valida perche' ogni lancio avviene sul primo tratto rettilineo (F/A-18C da x = -40 km verso +80 km; Su-34 da -150 km, lanci a ~-90/-83 km, prima della virata a -60 km) [M: stessi valori della spia sul codice] | nessuna lettura di metodi privati nei test |

---

## 3. Decisioni aperte per l'utente

Una per volta, nell'ordine; ogni risposta e' indipendente dalle altre salvo Q-BP-3 (b), che cambia §4.2 (variante del
piano in §7).

**Q-BP-1 — Eliminare l'interruttore della regola BI?** La regola BI (bersagli intercettabili) dice che una difesa
terrestre non ferma Maverick, missili antiradar, anticarro e bombe guidate, e una nave solo cio' che il suo radar vede.
E' accesa dal 2026-12-01; lo stato spento e' il difetto che la regola corregge.
- **A (raccomandata)**: eliminarlo (resta un solo comportamento, quello di oggi).
- B: tenerlo acceso come opzione di studio.
Esempio dell'effetto di A: `S19AD/S19-1/tor_rear` resta com'e' oggi (0 intercettazioni del Tor, Blue-CAS distrutta);
nessuno puo' piu' rieseguire S19AD con il Tor che ferma i Maverick.

**Q-BP-2 — Che fare delle 4 varianti "spente" (`_off`) dello scenario S35 (16 esecuzioni della fotografia)?**
- **(a) (raccomandata)**: toglierle e tenere i nomi delle 4 accese (`land_tactical_on`, ...): nel confronto 16 esecuzioni
  "mancanti", le altre 1203 identiche; poi fotografia nuova da 1203.
- (b): toglierle e rinominare le accese senza `_on`: 32 mancanti e 16 nuove.
- (c): lasciarle girare (diventano copie delle accese): 16 cambiate.

**Q-BP-3 — Come ritrovare in uno scenario il caso "l'intercettore ferma i colpi di un lanciatore che spara da dentro
la sua zona ma non e' ancora stato rilevato"**, che oggi esiste solo con i Maverick a BI spenta (seme S19-4)?
- **(a) (raccomandata)**: classe di test nuova, fuori dalla fotografia, con due geometrie trovate dalla sonda: una nave
  Type 054A contro AGM-84A lanciati a 23-50 km (dentro i 70 km del suo HHQ-16) e un S-300PS, 20 km davanti a un deposito,
  contro Kh-59 lanciati a 63-70 km (dentro i suoi 75 km); in entrambe l'intercettore **non rileva mai** gli aerei
  (fattore di rilevamento 0, valore di test dichiarato, come i fattori "stealth" di S3 e "bassa quota" di S16). Effetto:
  nessuna esecuzione nuova nella fotografia; la nave ferma 4 AGM-84A e l'S-300 4 Kh-59 in ogni seed.
- (b): le stesse due geometrie come varianti nuove di S35 nella fotografia (8 esecuzioni nuove).
- (c): nessuno scenario, solo i test unitari esistenti.
Sotto-domanda: fattore `0.0` (raccomandato: esito uguale in ogni seed) oppure parziale (es. 0,3, come S16: piu' "fisico",
esito che dipende dal seed).

**Q-BP-4 — Esecutore.** `des-developer` (Claude Sonnet, high) oppure `oc-developer` (DeepSeek V4 Pro high, OpenCode).
Raccomandazione: **`des-developer`**: stessa catena dell'accensione (scelta dall'utente con Q-BA-2) e della pulizia L1;
il piano e' meccanico (diff completo in Appendice A, verificato applicabile e provato sulla copia), nessun costo
OpenRouter. `oc-developer` e' l'alternativa economica: il diff e le regole di fermata bastano anche a lui. Il piano vale
per entrambi.

---

## 4. Piano di intervento (con A di Q-BP-1, (a) di Q-BP-2, (a) con `0.0` di Q-BP-3)

### 4.1 Precondizioni (la sessione principale le verifica; l'esecutore si ferma se mancano)

- **P-1**: branch creato dalla sessione principale: `ai/des-bi-pulizia` (se `des-developer`) o `ai/oc-bi-pulizia` (se
  `oc-developer`), da `1b1d8251` o da un discendente che non tocchi gli 8 file dell'Appendice A. Mai un git worktree.
- **P-2**: fotografia installata = quella di `1b1d8251` (1219 esecuzioni, BI accesa); confronto al punto di partenza
  `IDENTICAL` (1219) [V dalla sessione principale: confronto con la cattura parallela, messaggio di `1b1d8251`].
- **P-3**: base della suite `Ran 4991`, `OK (skipped=7)` (verifica del merge `b7a76cb2`). L'unico fallimento noto
  ammesso e' il test di tempo `TestS17HierarchicalScaleSweep.test_every_size_runs_within_a_loose_bound` (rumore della
  macchina).
- **P-4**: il diff dell'Appendice A si applica senza conflitti (`git apply --check`, se il comando e' consentito; altrimenti
  confronto a vista delle righe di contesto). Righe da riverificare se si applica a mano: §1.1, §1.2, §1.3.

`<python>` = interprete stampato nell'ESITO di `tools/ai/verifica.sh` (ProArt `.direnv/python-3.12/bin/python3`, VM
osboxes `python3`). Comandi dalla root del repo.

### 4.2 Blocco A — test di scenario e tabella della fotografia (Appendice A.1)

**File**: `Test/Test_Session_Scenarios_S19_Air_Defence.py`, `Test/Test_Session_Scenarios_S35.py`,
`Test/Scenario_Baseline.py`. Il risolutore non si tocca; la costante esiste ancora (default `True`) ma questi file
smettono di nominarla come stato.

`Test_Session_Scenarios_S19_Air_Defence.py`:
1. Docstring del modulo (`:14-30`): il punto **L** perde "A BI spenta ..."; il punto **BI** diventa "accesa il
   2026-12-01, interruttore eliminato ...: il Tor non ferma nessun Maverick ... la regola L non decide piu' nulla sui
   Maverick di questo scenario"; il paragrafo "Misura del 2026-09-28" racconta il seme S19-4 come storia e rimanda a
   `Test_Session_Scenarios_S35.TestS35L1UnseenLauncher` e a `TestL1ImmediateTarget`.
2. **Tolta** la funzione `run_variant_with_results` (`:109-128`). `patch` ed `ER` restano usati (spia di
   `setUpClass`, `:177-192`).
3. `test_rear_tor_does_not_intercept_mavericks` (`:238-247`): docstring senza rimando a `TestS19AdTargetRule`;
   **aggiunta** `self.assertEqual(outcome.interception_events, ())` per seme (migrata da `test_switch_on_the_tor_never_intercepts_mavericks`).
4. `test_forward_tor_engages_launchers_and_intercepts_only_unseen_ones`: solo docstring (`:252-253`, il caso non vuoto
   e' in `TestS35L1UnseenLauncher`).
5. **Tolta** la classe `TestS19AdTargetRule` (`:319-391`), lasciando due righe vuote prima di `if __name__ == '__main__':`.
6. `TestS19AirDefenceAllocation.setUpClass` **non cambia** (unita' S19AD della fotografia).

`Test_Session_Scenarios_S35.py`:
7. Docstring del modulo: regola senza interruttore; S35-ADTGT a 4 varianti `_on` (perche' il suffisso resta); test 13 ->
   test 6 per la zona della Rezky; sezione nuova "Regola L1 con armi ammesse dalla BI (`TestS35L1UnseenLauncher`, NON in
   `Scenario_Baseline`)" con le due geometrie e il valore di test.
8. `VARIANT_SPEC`: variante -> geometria (4 voci `_on`, nell'ordine di oggi); `VARIANTS` invariato nella forma.
9. Costanti nuove (dopo `NAVAL_POINTS`): `AREA_SHIP_MODEL = 'Type 054A'`, `AREA_ZONE_M = 70_000.0`,
   `LAYERED_SAM_MODEL = 'S-300PS'`, `LAYERED_SAM_X = -20_000.0`, `LAYERED_ZONE_M = 75_000.0`, `BLIND_FACTOR = 0.0`, con i
   commenti di Appendice A (portate "dal registro", posizione "geometria di test", fattore "VALORE DI TEST [S], non un
   dato").
10. Funzione nuova `_blind(interceptor_id, attackers)` -> `lambda observer, target: BLIND_FACTOR if observer.id ==
    interceptor_id and target.id in ids else 1.0` (ids = asset degli attaccanti).
11. `build_land_cruise(session_id, sam_model='9K37-Buk', sam_x=1_000.0, blind=False)` e `build_naval(session_id, weapon,
    ship_model=SHIP_MODEL, blind=False)`: con `blind` passano `detection_factor=_blind(BUK|SHIP, attaccanti)` a `F.run`;
    senza, la chiamata e' quella di oggi (SP-4).
12. `run_variant(session_id, variant)`: niente `patch.object`; stessa scelta della geometria.
13. Funzione nuova `run_with_results(build, *args, **kwargs) -> ((blocco, attaccanti, outcome), [EngagementResult, ...])`:
    spia di `ER.resolve_engagement` come in S19AD (chiama l'originale, accumula i risultati non `None`, non altera nulla).
14. `TestS35AirDefenceTargets`: premesse ridotte alle `_on`; tolti i test 2, 3, 5, 7, 10, 13 (§2.4); docstring dei
    test 1, 4, 6, 8, 9, 11 senza "Acceso:"; commento di sezione "asserzioni (numerazione di prima; tolte la 2, 3, 5, 7,
    10 e 13 ...)". `setUpClass` invariato nel codice (itera `VARIANTS`, ora 4).
15. Classe nuova `TestS35L1UnseenLauncher(F.LoggerSilencer, unittest.TestCase)` in coda al file (prima di
    `if __name__`), **non** aggiunta a `UNITS`:
    - `GEOMETRIES = {'naval_area_blind': (SHIP, HARPOON, AREA_ZONE_M, SHIP_X), 'land_layered_blind': (BUK, KH59,
      LAYERED_ZONE_M, LAYERED_SAM_X)}`;
    - `setUpClass`: per ogni seed di `SEEDS` (4), `run_with_results(build_naval, seed, HARPOON, ship_model=AREA_SHIP_MODEL,
      blind=True)` e `run_with_results(build_land_cruise, seed, sam_model=LAYERED_SAM_MODEL, sam_x=LAYERED_SAM_X,
      blind=True)`;
    - `test_premise_launches_from_inside_the_zone_by_unseen_launchers`: per geometria e seed, salve degli attaccanti con
      l'arma ammessa non vuote; ogni distanza orizzontale di lancio (SP-7) `< zona`; nessun `Detection` con `detected`
      dall'intercettore su un attaccante;
    - `test_the_interceptor_stops_rounds_of_launchers_it_had_not_seen`: per geometria e seed, intercettazioni
      dell'intercettore `> 0`; ogni `InterceptionEvent` dell'intercettore contiene una salva dell'arma ammessa di un
      attaccante.

`Scenario_Baseline.py`:
16. Docstring "Bersagli intercettabili dopo la BI" (`:186-194`): storia (accensione, 7 cambiate) piu' "L'eliminazione
    dell'interruttore toglie le 4 varianti `_off` di S35-ADTGT (16 esecuzioni mancanti rispetto alla fotografia di
    1219); le altre restano identiche".
17. `UNITS` (`:434-437`): commento della riga S35 e `_by_occurrence('land_tactical_on', 'land_cruise_on', 'naval_on',
    'naval_maverick_on')`. Nessun'altra unita' cambia; `DETECTION_UNITS`, `DETECTION_FIELDS` invariati.

**Verifica dell'esecutore**: `<python> -m py_compile` dei tre file; poi, uno per volta:

    <python> -m unittest Code.Dynamic_War_Manager.Source.Test.Test_Session_Scenarios_S19_Air_Defence   # Ran 10, OK
    <python> -m unittest Code.Dynamic_War_Manager.Source.Test.Test_Session_Scenarios_S35               # Ran 12, OK

**Verifica parziale** (l'esecutore, se il comando e' consentito; altrimenti la sessione principale):

    <python> -m Code.Dynamic_War_Manager.Source.Test.Scenario_Baseline \
        --compare Code/Dynamic_War_Manager/Source/Test/baseline/scenario_baseline.json \
        --only '^(S19AD|S35-ADTGT)/' --quiet

Atteso [M sulla copia]: esattamente 16 righe `MISSING S35-ADTGT/S35-ADTGT-k/<v>_off: in the baseline, not in the
current capture` (k = 0..3; v = `land_tactical`, `land_cruise`, `naval`, `naval_maverick`), nessuna `DIFF`/`NEW`/`ERROR`;
ultima riga `compared 40 runs: 16 difference lines`.

### 4.3 Blocco B — test unitari del risolutore (solo `Test/Test_Engagement_Resolver.py`, Appendice A.2)

1. `TestL1ImmediateTarget.test_bi_admitted_round_then_the_revised_l1_applies` (`:1985-1996`): tolto il
   `with patch.object(ER, 'BI_AD_TARGET_RULE', True):`, corpo rientrato di 4 spazi, docstring "Colpo ammesso dalla
   regola BI ...".
2. Commento di `TestEngagementAltitude` (`:2318`): "come S35 per `BI_AD_TARGET_RULE`" -> "come S34".
3. Intestazione di sezione (`:4915`): "(regola BI, 2026-11-07; senza interruttore)".
4. `TestAirDefenceTargetRule`:
   - docstring (`:4922-4925`): "interruttore eliminato con Proposta_BI_Pulizia_Interruttore.md: un intercettore ferma ...";
   - `_run` (`:4934-4949`): firma senza `rule`; `with patch(_ER_LOGGER):`;
   - **tolti** `test_switch_is_on_by_default` e `test_switch_off_empty_domains_are_stopped_as_before`;
   - **rinominati** (corpo invariato): `test_switch_on_empty_domains_nobody_intercepts` -> `test_empty_domains_nobody_intercepts`;
     `test_switch_on_naval_only_stops_the_ship_not_the_land_interceptor` -> `test_naval_only_stops_the_ship_not_the_land_interceptor`;
     `test_switch_on_land_only_stops_the_land_interceptor_not_the_ship` -> `test_land_only_stops_the_land_interceptor_not_the_ship`;
     `test_switch_on_both_domains_are_stopped_by_both` -> `test_both_domains_are_stopped_by_both`;
     `test_switch_on_undeclared_domains_behave_as_before` -> `test_undeclared_domains_are_not_filtered`;
     `test_switch_on_filter_is_applied_before_not_instead_of_r_int` -> `test_filter_is_applied_before_not_instead_of_r_int`;
   - **riscritto** `test_switch_on_draws_the_same_rng_when_the_admitted_rounds_do_not_change` ->
     `test_filter_draws_nothing_from_the_rng`: `undeclared = self._run(None)`, `calls`, `admitted = self._run(self.ALL)`;
     asserzioni: stesse chiamate all'RNG, stessi `intercepted`, stesse terne `(observer_id, target_id, draw)`;
   - `test_interceptable_rounds_excludes_rounds_with_empty_domains`: tolta la riga a `rule=False`; le altre tre senza
     `rule=True`;
   - `test_intercept_domains_validation` invariato.
5. Controllo finale del blocco: `grep -n "BI_AD_TARGET_RULE\|rule=" Code/Dynamic_War_Manager/Source/Test/Test_Engagement_Resolver.py`
   -> **nessuna riga**.

**Verifica dell'esecutore**: `py_compile`; `<python> -m unittest Code.Dynamic_War_Manager.Source.Test.Test_Engagement_Resolver`
-> **`Ran 386`, `OK`** [M sulla copia]. Nessun confronto (nessuna classe della fotografia).

### 4.4 Blocco C — risolutore, fire control e registri (Appendice A.3)

`Logic/Engagement_Resolver.py`:
1. Docstring del modulo (`:64-67`): "Regola BI (Proposta_Bersagli_Intercettabili_Difesa_Aerea.md, accesa il 2026-12-01;
   l'interruttore e' stato eliminato con Proposta_BI_Pulizia_Interruttore.md): un intercettore ferma ...".
2. **Tolte** le righe `:626-633` (commento `:626-631`, `BI_AD_TARGET_RULE = True` a `:632` e la riga vuota `:633`): fra
   `D5_DWELL_TIME = True` e il commento di `VA_ENGAGEMENT_ALTITUDE_BAND` resta una sola riga vuota.
3. Docstring di `ShotSpec.intercept_domains` (`:729-731`): "(regola BI dell'utente del 2026-11-07, v.
   `_EngagementRun._admissible`); None = non dichiarato, nessun vincolo. Lo decide chi conosce l'arma (la fire control),
   come `interceptable`."
4. `_EngagementRun.__init__` (`:2062-2064`): tolta `self.ad_target_rule = BI_AD_TARGET_RULE`; commento "BI (regola
   dell'utente del 2026-11-07): dominio AD ('land' | 'naval') di ogni intercettore (memoizzato per id)." sopra
   `self.ad_domain_cache` (invariato).
5. `_admissible` (`:3719-3725`):
   ```python
    def _admissible(self, shadow: "_Shadow", salvo: Salvo) -> bool:
        """Regola BI: True se la ShotSpec non dichiara i domini (None); altrimenti solo se il dominio dell'intercettore e'
        fra gli `intercept_domains` del colpo. Nessuna estrazione."""
        if salvo.spec.intercept_domains is None:
            return True

        return self._ad_domain(shadow) in salvo.spec.intercept_domains
   ```
6. Conteggio dei colpi intercettabili di `_on_resolve` (`:3913-3917`):
   ```python
        # BI: non contano i colpi che nessun dominio AD puo' considerare un bersaglio (domini dichiarati e vuoti).
        interceptable = sum(s.rounds for s in ordered
                            if s.spec.interceptable
                            and (s.spec.intercept_domains is None or s.spec.intercept_domains))
   ```
   **Equivalenza** [V, lettura]: con `self.ad_target_rule` sempre `True` il termine `not self.ad_target_rule` e' falso
   in entrambe le espressioni; toglierlo non cambia ne' il valore ne' le chiamate (`_ad_domain` e' chiamato negli stessi
   casi di oggi: domini dichiarati). La riga `:3974` (`free <= 0 or not self._admissible(...) or not
   self._may_intercept(...) or not self._in_time(...)`) **non** si tocca.
7. Nient'altro: `_ad_domain`, `ad_domain_cache`, `AD_DOMAINS`, la validazione di `ShotSpec` invariati.

`Logic/Fire_Control.py:141`: "...); lo legge il risolutore (regola BI, `Engagement_Resolver`)."

`Asset/Aircraft_Weapon_Data.py:2115` e `Asset/Ship_Weapon_Data.py:1239` (solo commento): "(regola BI, interruttore
acceso di default dal 2026-12-01)" -> "(regola BI, sempre applicata)".

8. Controllo finale del blocco (dalla root del repo):

        grep -rn "BI_AD_TARGET_RULE\|ad_target_rule" Code/ --include=*.py

   -> **esattamente due righe, entrambe storiche nei docstring**: `Test/Scenario_Baseline.py` ("A interruttore
   (`BI_AD_TARGET_RULE`) spento non cambiava ...") e `Test/Test_Session_Scenarios_S35.py:4` ("interruttore
   `Engagement_Resolver.BI_AD_TARGET_RULE` eliminato ..."). Nessuna riga di codice.

**Vincoli**:
- **RNG**: nessuna estrazione nuova, tolta o spostata. Nessuna riga toccata chiama `_draw`, `rng`, `pass_rng` o
  `breakpoint_rng` [V]. Le sessioni nuove della classe di §4.2 punto 15 usano il `detection_factor` gia' esistente: la
  `_detect_direction` estrae comunque (`draw = self._draw()` prima del confronto con la Pd), quindi un fattore 0 non
  cambia numero ne' ordine delle estrazioni rispetto a un fattore 1 [V, `:2410-2413`].
- **Nessuna costante di modello nuova**, nessun interruttore nuovo. **Core indifferente al simulatore**: nessun import
  nuovo; l'adapter DCS non si tocca. Import con percorso completo; logger come oggi (`F.LoggerSilencer`, `patch(_ER_LOGGER)`).
- `Session_Simulator`, `Air_Route_Manager`, i pianificatori **non** si toccano.

**Verifica dell'esecutore**: `py_compile` dei quattro file; poi, uno per volta:

    <python> -m unittest Code.Dynamic_War_Manager.Source.Test.Test_Engagement_Resolver          # Ran 386, OK
    <python> -m unittest Code.Dynamic_War_Manager.Source.Test.Test_Fire_Control                 # Ran 111, OK
    <python> -m unittest Code.Dynamic_War_Manager.Source.Test.Test_Session_Scenarios_S19_Air_Defence   # Ran 10, OK
    <python> -m unittest Code.Dynamic_War_Manager.Source.Test.Test_Session_Scenarios_S35       # Ran 12, OK

**Verifica parziale** (unita' con intercettori):

    <python> -m Code.Dynamic_War_Manager.Source.Test.Scenario_Baseline \
        --compare Code/Dynamic_War_Manager/Source/Test/baseline/scenario_baseline.json \
        --only '^(S2|S6|S11|S16|S19AD|S35-ADTGT)/' --quiet

Atteso: le stesse 16 righe `MISSING` del blocco A e nessun'altra; `compared 78 runs: 16 difference lines` [V: 94 chiavi
della fotografia corrispondono all'espressione, 16 sono le `_off`]. Una riga `DIFF` qui e' un errore nei punti 5-6:
fermarsi.

### 4.5 Verifica finale (esecutore con `tools/ai/verifica.sh`, mai in parallelo)

    bash tools/ai/verifica.sh suite start        # poi: bash tools/ai/verifica.sh suite wait  (ripetere fino a ESITO)
    bash tools/ai/verifica.sh confronto start    # SOLO dopo l'ESITO della suite; poi: confronto wait

Attesi:
- Suite: **`Ran 4981`**, **`OK (skipped=7)`**.
- Confronto (riepilogo `--summary`): **`UNCHANGED (1203)`**, **nessuna riga `CHANGED`**, **`compared 1203 runs: 16
  difference lines`**, exit code **1** (atteso: le differenze sono le 16 `MISSING`, che `--summary` non stampa).

Sessione principale (secondi, nessuna esecuzione):

    <python> -m Code.Dynamic_War_Manager.Source.Test.Scenario_Baseline \
        --compare Code/Dynamic_War_Manager/Source/Test/baseline/scenario_baseline.json \
        --against .ai-run/confronto_capture.json | grep -E '^(MISSING|NEW|DIFF|ERROR)'

Atteso: **esattamente 16 righe**, tutte `MISSING S35-ADTGT/S35-ADTGT-k/{land_tactical_off,land_cruise_off,naval_off,
naval_maverick_off}` (k = 0..3); nessuna `NEW`, `DIFF`, `ERROR`. Poi l'utente decide l'installazione della fotografia
nuova (1203 esecuzioni).

Rapporto dell'esecutore: `Analysis/Document/Rapporti/Rapporto_BI_Pulizia_<agente>.md` secondo `Rapporti/TEMPLATE.md`,
con i numeri letti dagli ESITI, l'elenco di §4.6 e le scelte minori di §4.7.

### 4.6 Conteggio dei test (da `Ran 4991`) [M: caricatore di `unittest` a `1b1d8251` e moduli eseguiti sulla copia]

| Modulo | Prima | Dopo | Differenza | Dettaglio |
|---|---|---|---|---|
| `Test_Engagement_Resolver` | 388 | 386 | -2 | `TestAirDefenceTargetRule` 11 -> 9 |
| `Test_Session_Scenarios_S19_Air_Defence` | 14 | 10 | -4 | `TestS19AdTargetRule` tolta (4); `TestS19AirDefenceAllocation` 7, `TestS19MissionRulesReplaceTheTestFilters` 3 invariate |
| `Test_Session_Scenarios_S35` | 16 | 12 | -4 | `TestS35AirDefenceTargets` 16 -> 10; `TestS35L1UnseenLauncher` nuova, 2 |
| **Suite** | **4991** | **4981** | **-10** | 12 tolti, 2 nuovi |

**Test tolti (12)**:

| Test | Motivo |
|---|---|
| `TestAirDefenceTargetRule.test_switch_is_on_by_default` | non si prova l'assenza di una costante |
| `TestAirDefenceTargetRule.test_switch_off_empty_domains_are_stopped_as_before` | stato eliminato |
| `TestS19AdTargetRule.test_switch_off_the_tor_intercepts_mavericks` | stato eliminato |
| `TestS19AdTargetRule.test_switch_on_the_tor_never_intercepts_mavericks` | coperto per 6 semi da `test_rear_tor_does_not_intercept_mavericks` (con l'asserzione migrata) e da `test_mavericks_are_launched` (premessa) |
| `TestS19AdTargetRule.test_premise_in_s19_4_the_launcher_fires_before_the_tor_sees_it` | stato eliminato; il caso torna con armi ammesse in `TestS35L1UnseenLauncher` (premessa) |
| `TestS19AdTargetRule.test_in_s19_4_the_tor_intercepts_the_launcher_it_had_not_seen` | idem (test sulle intercettazioni) |
| `TestS35AirDefenceTargets.test_land_tactical_on_launches_fewer_mavericks` (2) | confronto con lo stato eliminato |
| `...test_land_tactical_off_the_tor_intercepts` (3) | stato eliminato |
| `...test_land_cruise_switch_changes_nothing` (5) | confronto fra stati, senza oggetto |
| `...test_naval_switch_changes_nothing` (7) | idem |
| `...test_naval_maverick_off_the_ship_intercepts` (10) | stato eliminato |
| `...test_naval_maverick_off_the_ship_intercepts_and_holds_in_every_seed` (13) | stato eliminato; il ramo L1 "lancio fuori zona" con un'arma ammessa resta nel test 6 (`naval_on`) |

**Test nuovi (2)**: `TestS35L1UnseenLauncher.test_premise_launches_from_inside_the_zone_by_unseen_launchers`,
`TestS35L1UnseenLauncher.test_the_interceptor_stops_rounds_of_launchers_it_had_not_seen`.

**Test riscritti o rinominati (9, stesso numero)**: in `TestAirDefenceTargetRule` 6 rinominati, 1 riscritto
(`test_filter_draws_nothing_from_the_rng`), 1 ridotto (`test_interceptable_rounds_excludes_rounds_with_empty_domains`);
`TestL1ImmediateTarget.test_bi_admitted_round_then_the_revised_l1_applies` (senza `patch`). In piu', fuori dal conteggio:
`test_rear_tor_does_not_intercept_mavericks` (+1 asserzione), le tre premesse di S35 ridotte, docstring.

Asserzioni attese dei test nuovi [M sulla copia, §1.5]: premessa: per ogni seed, `naval_area_blind` 2 salve AGM-84A a
49 910 e 23 295 m dalla nave (seed 3: 49 479, 22 864) `< 70 000`, `land_layered_blind` 2 salve Kh-59 a 69 800 e
63 142 m (seed 1-3: 69 800 e 69 800) `< 75 000`; nessun rilevamento dell'intercettore sugli attaccanti. Intercettazioni:
4 per seed in entrambe le geometrie (Type-730 della nave; 5V55R dell'S-300), ogni evento con una salva di un attaccante.

### 4.7 Scelte minori lasciate all'esecutore (da elencare nel rapporto)

Nessuna sostanziale: il testo e' fissato dall'Appendice A. Se applica a mano, eventuali differenze di spaziatura o di
a-capo nei docstring (senza cambiare parole) vanno dichiarate.

### 4.8 Regole di fermata (l'esecutore si ferma e riferisce, senza correggere da solo)

- una precondizione di §4.1 non vale, o il diff di un blocco non si applica;
- un test fallisce prima delle modifiche (oltre al test di tempo S17), o un test qualsiasi fallisce dopo un blocco;
- un conteggio diverso da quelli di §4.2-§4.6 (`Ran 10`, `12`, `386`, `111`; suite `4981`, `skipped=7`);
- una verifica parziale con una riga diversa dalle 16 `MISSING` attese;
- il confronto finale con `UNCHANGED` diverso da 1203, una riga `CHANGED`, o un numero di righe di differenza diverso
  da 16; nel controllo della sessione principale una riga `NEW`, `DIFF`, `ERROR` o una `MISSING` diversa dalle 16;
- il `grep` finale di §4.4 punto 8 con una riga di codice.

### 4.9 Dopo l'esecutore (sessione principale, utente, `des-manual-writer`)

1. **Verifica** del rapporto secondo `CLAUDE.md` (diff, suite e confronto rieseguiti, controllo `--against` di §4.5),
   merge nel branch di lavoro.
2. **Fotografia nuova** da 1203 esecuzioni: la installa **solo l'utente**, dopo aver visto il confronto (16 `MISSING`,
   0 cambiate). Poi il confronto deve dare `IDENTICAL` (1203).
3. **Documenti** (sessione principale; righe da riverificare: i file sono in modifica in questa sessione):
   - `Stato_Progetto_DES.md`: riga di `BI_AD_TARGET_RULE` nella tabella degli interruttori -> "ELIMINATO il <data>
     (Proposta_BI_Pulizia_Interruttore.md)"; decisione sulla BI chiusa; restano D-5, VA, PB come interruttori.
   - `F4_Differenze_Scenari.md`: nella sezione "BI accesa (2026-12-01)" un punto "Pulizia": 0 esecuzioni cambiate, S35-ADTGT
     da 32 a 16 (16 `MISSING`), classe nuova fuori dalla fotografia, fotografia nuova da 1203 (commit dell'utente).
   - `Piano_Implementazione_Missione.md` §5, riga BI: "ACCESA il 2026-12-01 e SENZA INTERRUTTORE dal <data>", commit,
     numeri (suite 4981, confronto 1203 + 16 `MISSING`).
   - `Proposta_BI_Accensione.md` §7 e `Proposta_Bersagli_Intercettabili_Difesa_Aerea.md`: nota "eseguito con
     Proposta_BI_Pulizia_Interruttore.md" (file dei pianificatori: su richiesta, da `des-planner`).
   - `Rapporti/Sonde_BI_Accensione/LEGGIMI.md` (testo proposto): "Dopo l'eliminazione dell'interruttore
     (Proposta_BI_Pulizia_Interruttore.md, <data>, <commit>) `suite_bi_on_par.py` gira ma l'assegnazione in memoria non
     ha effetto; `probe_bi_par.py` fallisce con `AttributeError` (`self.ad_target_rule`) alla prima coppia esclusa.
     Documenti storici; per rieseguirli serve il codice di un commit fino a `1b1d8251` nel checkout principale (mai in un
     git worktree)." Una riga simile in `Rapporti/BI_Esecuzioni_Cambiate.md` e, per `Sonde_Bersagli_Intercettabili/
     probe_switch_on.py` (esce con "BI_AD_TARGET_RULE assente"), nella cartella di quelle sonde.
   - Memoria (solo la sessione principale con modello Claude).
4. **Manuale DES** (`des-manual-writer`, blocco separato, dopo la fotografia nuova). Scrivere lo **stato finale**: regola
   BI senza interruttore; lo stato spento solo come storia (7 esecuzioni cambiate all'accensione). Punti trovati con
   `grep "BI_AD_TARGET_RULE|TestS19AdTargetRule|_off"` a `38e18805`, dopo l'allineamento del manuale all'accensione
   `eb3af82b` [V; righe indicative, da riverificare dopo il blocco C]:
   - `05_Strato2_Risolutore_Ingaggio.md`: riquadro di testa (`:7`), tabella delle regole (`:31`), aggiornamento BI
     (`:133`, "dietro un interruttore"), `:337`, diagramma di sequenza (`:857`), `:1762`, sottosezione L1 (`:1895`,
     `:1906`, `:1913`: casi di scenario ora `TestS35L1UnseenLauncher`), sottosezione "Regola BI" (`:1960-1962`: costante
     e "impostazione ancora possibile"), `:2068-2070` (varianti `naval_maverick_off`, test 13), "S19AD con la BI accesa"
     (`:2094-2115`: `TestS19AdTargetRule`), diagramma D24 (`:2122`, "attivo con ..."), R-INT (`:2307`);
   - `07_Orchestratore_Session_Simulator.md`: riquadro (`:3`), §6.21 tabella degli interruttori (`:1494`: riga
     **tolta**, capoverso "non esiste piu'" come per FP e L1; il conteggio degli interruttori scende di uno);
   - `09_Validazione.md`: riquadro (`:43`), tabella delle unita' (S35-ADTGT `:286`: 4 varianti x 4 semi = 16
     esecuzioni), S19AD (`:320`, `:328`: `TestS19AdTargetRule` tolta, test di S19 = 10), storia (`:452`), S35 (`:1058`:
     "Otto varianti x 4 semi, 16 test" -> 4 varianti, 10 test in `TestS35AirDefenceTargets` + 2 in
     `TestS35L1UnseenLauncher`), conteggio della suite (4981);
   - `10_Limiti_Estensioni_Divergenze.md`: riquadri (`:3`, `:15`), §9.1 "Bersagli intercettabili" (`:320-329`: "La regola
     e' accesa di default ...; l'interruttore esiste ancora" -> senza interruttore), `:389`, `:423`, `:438`, tabella di
     stato (`:979`), aggiornamenti (`:1085-1092`); nuova voce di stato "pulizia BI" con commit e numeri;
   - `11a_Atlante_Risolutore.md`: riquadro (`:630`), costanti del modulo (`:645-646`: "i quattro interruttori" -> tre),
     lettura del grafo (`:926`: "filtra solo con `BI_AD_TARGET_RULE` ..."), tabella dei simboli (`:1515`, `_admissible`;
     campo `ad_target_rule` di `__init__` `:1451`);
   - `02_Scopo_e_Motivazioni.md:7`, `Manuale_Motore_DES.md` (indice, riquadri `:8`, `:19`);
   - `Guida_Concettuale_DES.md` e `Guida_Concettuale_DES_Scaletta.md` (dove nominano la BI come regola "facoltativa" o
     "spenta").

### 4.10 Dimensione e stima

8 file, +242/-299 righe (Appendice A: blocco A 3 file, ~600 righe di diff; B 1 file, ~160; C 4 file, ~115); nel motore
2 righe eseguibili semplificate e una costante tolta. Lavoro dell'esecutore: applicare tre diff e le verifiche (~45
minuti di verifiche sulla VM osboxes, ~25 sul ProArt) [S]. Costo [S]: con `des-developer` nessun costo marginale; con
`oc-developer` dell'ordine di pochi decimi di dollaro.

---

## 5. Esito atteso del confronto con la fotografia (installata: 1219 esecuzioni, `1b1d8251`)

| Gruppo | Esecuzioni | Esito | Perche' |
|---|---|---|---|
| S35-ADTGT `_on` (4 varianti x 4 seed) | 16 | identiche | stessa configurazione (le varianti fissavano gia' `True`), stesse chiavi (`_by_occurrence` con i 4 nomi, occorrenze 0..3 per seed); nessuno stato condiviso fra sessioni [M: 16 identiche sulla copia] |
| S35-ADTGT `_off` | 16 | **`MISSING`** (ammesse) | varianti tolte (Q-BP-2 (a)) |
| S19AD | 24 | identiche | `setUpClass` invariato; la fotografia era gia' a BI accesa [M] |
| tutte le altre unita' | 1163 | identiche | la fotografia e' stata catturata con `BI_AD_TARGET_RULE = True`; dopo la pulizia `_admissible` e il conteggio danno lo stesso valore in ogni caso (§4.4 punti 5-6), nessuna estrazione cambiata [M: cattura completa sulla copia, §1.6] |
| Nuove | 0 | — | `TestS35L1UnseenLauncher` non e' in `UNITS`; nessuna unita', variante o chiave nuova |
| **Totale** | 1219 nella fotografia, 1203 nella cattura | **`UNCHANGED (1203)`, 16 `MISSING`, 0 `CHANGED`, 0 `NEW`** | `compared 1203 runs: 16 difference lines` |

Con Q-BP-2 (b): 32 `MISSING` + 16 `NEW`; con Q-BP-2 (c): 16 `CHANGED`; con Q-BP-3 (b): in piu' 8 `NEW`
(`S35-ADTGT/S35-ADTGT-k/{naval_area_blind,land_layered_blind}`). In quei casi §4.2 va riscritto prima dell'esecuzione
(§7).

---

## 6. Rischi e limiti

- **R-1 — Equivalenza dei punti 5-6 (§4.4).** E' il solo cambiamento di codice eseguito. Un errore di ramo (es. `return
  self._ad_domain(...) in ...` anche con domini `None`) cambierebbe esiti solo dove i domini sono `None` o vuoti:
  armi `test:*` (S2, S6, S11, S16: `None`) e armi escluse (Maverick in S19AD e S35): la verifica parziale del blocco C
  copre tutte queste unita' (78 esecuzioni), e i test unitari ne coprono i rami (`test_undeclared_domains_are_not_filtered`,
  `test_empty_domains_nobody_intercepts`, `test_interceptable_rounds_excludes_rounds_with_empty_domains`).
- **R-2 — Fattore di rilevamento 0 nei test nuovi.** E' un artificio di test (dichiarato [S]): l'intercettore non vede
  mai gli aerei ma ne scopre i colpi col proprio raggio aereo (R-INT). E' lo stesso punto di aggancio degli scenari S3 e
  S16. Non e' un dato di jamming ne' di bassa osservabilita'.
- **R-3 — Ramo "lanciatore rilevato dentro la zona: colpi non intercettati" ancora senza scenario con armi dei registri**
  (R-3 della revisione L1, invariato): con il rilevamento normale le geometrie trovate non arrivano alla valutazione
  della L1 (la nave abbatte gli attaccanti prima del lancio; l'S-300 esaurisce la scorta). Resta ai test unitari
  (`TestL1ImmediateTarget`, `TestCoordinationDomainSalvoDefence.test_launch_inside_the_escort_zone_is_not_intercepted`).
  Uno scenario dedicato resta proponibile separatamente.
- **R-4 — Geometrie di test non realistiche nei dettagli.** L'S-300PS 20 km davanti al deposito e il CIWS Type-730 che
  "intercetta" AGM-84A lanciati a 23-50 km sono conseguenze del modello (posizione dell'intercettazione e tempo di volo
  dell'intercettore non modellati, limite noto del risolutore): i test asseriscono la regola L1, non l'efficacia.
- **R-5 — Esiti di sessione nei test nuovi** (4 intercettazioni per seed): qualitativi (`> 0`), ma una ricalibrazione
  futura non legata alla BI (Pd, dottrina, registri: es. la scorta di 4 5V55R dell'S-300PS) potrebbe renderli falsi; in
  quel caso vanno riletti, non adattati a mano.
- **R-6 — Stato spento non piu' riproducibile** se non dalla storia git (conseguenza accettata con Q-BP-1 = A); le
  sonde dell'accensione diventano documenti storici (§4.9 punto 3).
- **R-7 — `_on` senza `_off`**: i nomi delle varianti S35 conservano un suffisso che non distingue piu' nulla (scelta
  per non cambiare 16 chiavi della fotografia, SP-2).
- **R-8 — Classificazione delle armi stimata** [S] (R-4 dell'accensione, invariato): senza interruttore la stima entra
  in ogni sessione con armi dei registri; uno studio di sensibilita' si fa sui dati (`munition_class`, `ad_detectable`).
- **R-9 — Test di tempo S17** su macchine cariche: puo' fallire per rumore, indipendente da questo lavoro.

---

## 7. Varianti del piano se l'utente sceglie diversamente

- **Q-BP-1 = B** (tenere l'interruttore): questo piano non si esegue; restano da decidere solo le varianti `_off` e i
  test a BI spenta (nessuna modifica necessaria: oggi la suite e il confronto sono verdi).
- **Q-BP-2 = (b)**: in Appendice A.1 anche `VARIANT_SPEC` e `_by_occurrence` con i nomi senza `_on`, e i test di S35
  con i nomi nuovi; atteso 32 `MISSING` + 16 `NEW`. Da ripianificare (chi pianifica aggiorna §4.2 e §5).
- **Q-BP-2 = (c)**: sconsigliata; i test che confrontano le coppie diventerebbero veri a vuoto. Da ripianificare.
- **Q-BP-3 = (b)**: in Appendice A.1 la classe nuova non si aggiunge; si aggiungono a `VARIANT_SPEC` due geometrie
  (`naval_area_blind`, `land_layered_blind`) e a `_by_occurrence` i due nomi in coda; i due test vanno nella classe della
  fotografia e ricavano "mai rilevato" solo dall'esito (o dalla voce `detections`, aggiungendo S35 a `DETECTION_UNITS`:
  altra decisione); atteso 16 `MISSING` + 8 `NEW`. Da ripianificare.
- **Q-BP-3 = (c)**: dall'Appendice A.1 si tolgono la classe `TestS35L1UnseenLauncher`, `_blind`, `run_with_results`, le
  costanti nuove e i parametri opzionali dei costruttori; suite `Ran 4979`; confronto invariato.
- **Fattore parziale** (sotto-domanda di Q-BP-3): `BLIND_FACTOR` diverso da 0 rende l'esito dipendente dal seed; i test
  andrebbero ridotti a "almeno un seed" (con 0,3: misurato su 2 seed, intercettazioni 4 e 2). Da ripianificare.

---

## Appendice A — Diff completo

Generato sulla copia (§1.6) e verificato con `git apply --check` sul checkout principale a `1b1d8251`: ogni blocco da
solo e i tre insieme si applicano senza conflitti [M]. Le righe `index` sono state tolte (non servono a `git apply`).

### A.1 Blocco A — `Test_Session_Scenarios_S19_Air_Defence.py`, `Test_Session_Scenarios_S35.py`, `Scenario_Baseline.py`

```diff
diff --git a/Code/Dynamic_War_Manager/Source/Test/Scenario_Baseline.py b/Code/Dynamic_War_Manager/Source/Test/Scenario_Baseline.py
--- a/Code/Dynamic_War_Manager/Source/Test/Scenario_Baseline.py
+++ b/Code/Dynamic_War_Manager/Source/Test/Scenario_Baseline.py
@@ -185,13 +185,14 @@ della DW-9 rivista (SAM, AAA, TVD, vista, navi, AWACS; 10 EWR riallineati, DW9-1
 
 ## Bersagli intercettabili dopo la BI
 
-La BI (`Engagement_Resolver.BI_AD_TARGET_RULE`, ora ACCESO di default, prima spento; `ShotSpec.intercept_domains`
-dichiarati dalla fire control dei registri, `Proposta_Bersagli_Intercettabili_Difesa_Aerea.md`) aggiunge in coda
-l'unita' S35-ADTGT (8 varianti, 4 seed; ogni variante fissa da se' l'interruttore): 32 esecuzioni nuove; nessuna voce
-nuova nel riassunto. A interruttore spento non cambiava le esecuzioni esistenti; l'accensione del 2026-12-01
-(`Proposta_BI_Accensione.md`, sonda in `Rapporti/BI_Esecuzioni_Cambiate.md`) cambia 7 esecuzioni, tutte S19AD: le 6
-`tor_rear` (il Tor non ferma piu' i Maverick e spara agli A-10C) e `S19-4/tor_forward_ifv_only` (i 2 Maverick che il
-Tor fermava arrivano al danno).
+La BI (`ShotSpec.intercept_domains` dichiarati dalla fire control dei registri,
+`Proposta_Bersagli_Intercettabili_Difesa_Aerea.md`) aggiunge in coda l'unita' S35-ADTGT (allora 8 varianti, 4 seed):
+32 esecuzioni nuove; nessuna voce nuova nel riassunto. A interruttore (`BI_AD_TARGET_RULE`) spento non cambiava le
+esecuzioni esistenti; l'accensione del 2026-12-01 (`Proposta_BI_Accensione.md`, sonda in
+`Rapporti/BI_Esecuzioni_Cambiate.md`) cambia 7 esecuzioni, tutte S19AD: le 6 `tor_rear` (il Tor non ferma piu' i
+Maverick e spara agli A-10C) e `S19-4/tor_forward_ifv_only` (i 2 Maverick che il Tor fermava arrivano al danno).
+L'eliminazione dell'interruttore (`Proposta_BI_Pulizia_Interruttore.md`) toglie le 4 varianti `_off` di S35-ADTGT
+(16 esecuzioni mancanti rispetto alla fotografia di 1219); le altre restano identiche.
 
 ## Quota nel volume d'ingaggio (VA)
 
@@ -431,10 +432,10 @@ UNITS: Sequence[Tuple[str, str, str, Optional[Tuple[str, ...]], Callable]] = (
     # ── S32 (D-5: Pd dipendente dalla permanenza nel volume, dwell_time_s) — in coda, nomi stabili ──
     ('S32-DWELL', 'Test_Session_Scenarios_S32', 'TestS32DwellTime', None,
      _by_occurrence('off', 'long', 'short', 'ewr_off', 'ewr_on')),
-    # ── S35 (BI: bersagli intercettabili dalle difese aeree, BI_AD_TARGET_RULE) — in coda, nomi stabili ──
+    # ── S35 (BI: bersagli intercettabili dalle difese aeree; dalla pulizia dell'interruttore solo le varianti `_on`)
+    # — in coda, nomi stabili ──
     ('S35-ADTGT', 'Test_Session_Scenarios_S35', 'TestS35AirDefenceTargets', None,
-     _by_occurrence('land_tactical_off', 'land_tactical_on', 'land_cruise_off', 'land_cruise_on',
-                    'naval_off', 'naval_on', 'naval_maverick_off', 'naval_maverick_on')),
+     _by_occurrence('land_tactical_on', 'land_cruise_on', 'naval_on', 'naval_maverick_on')),
     # ── S34 (VA: quota nel volume d'ingaggio, Proposta_Allineamento_Volumi_DES_Pianificatore.md) — in coda ──
     ('S34-BAND', 'Test_Session_Scenarios_S34', 'TestS34AltitudeBand', None,
      _by_occurrence('level_off', 'level_on', 'climb_off', 'climb_on', 'descend_off', 'descend_on',
diff --git a/Code/Dynamic_War_Manager/Source/Test/Test_Session_Scenarios_S19_Air_Defence.py b/Code/Dynamic_War_Manager/Source/Test/Test_Session_Scenarios_S19_Air_Defence.py
--- a/Code/Dynamic_War_Manager/Source/Test/Test_Session_Scenarios_S19_Air_Defence.py
+++ b/Code/Dynamic_War_Manager/Source/Test/Test_Session_Scenarios_S19_Air_Defence.py
@@ -11,23 +11,20 @@ Regole verificate (esito QUALITATIVO, non numerico, come chiede il §6 della pro
     regola precedente eliminati con Proposta_L1_Pulizia_Interruttore.md): se il lanciatore spara da dentro la zona
     dell'arma e l'intercettore puo' gia' colpirlo, e' un bersaglio: le sue salve non si intercettano. Un lanciatore
     dentro la zona ma non ancora rilevato non e' un bersaglio: i suoi colpi si intercettano.
-    A BI spenta il Tor arretrato (lancio a ~15-19 km, fuori dai suoi 12 km) intercetta; col Tor avanzato e
-    gli A-10C che attaccano solo i BMP-2, i lanci partono a ~9,5 km dal Tor (dentro): il Tor spara
-    ai lanciatori e intercetta solo i colpi di quelli che non aveva ancora rilevato al lancio.
-  * **BI** (Proposta_Bersagli_Intercettabili_Difesa_Aerea.md; `Engagement_Resolver.BI_AD_TARGET_RULE` acceso di
-    default dal 2026-12-01, Proposta_BI_Accensione.md): un Maverick (classe 'tactical', `ad_detectable` False) non e'
-    un bersaglio di una difesa terrestre. Nelle sessioni della fotografia (`TestS19AirDefenceAllocation`, stato di
-    default) il Tor non ferma nessun Maverick e spende i missili sugli A-10C (regole L2/L3). I casi in cui il Tor
-    intercetta i Maverick (Tor arretrato; seme S19-4 della regola L) sono verificati a BI spenta, con l'interruttore
-    fissato da `patch.object`, in `TestS19AdTargetRule` (fuori dalla fotografia), finche' l'interruttore esiste.
+    Col Tor arretrato i lanci partono a ~15-19 km, fuori dai suoi 12 km; col Tor avanzato e gli A-10C che attaccano
+    solo i BMP-2, a ~9,5 km dal Tor (dentro): il Tor spara ai lanciatori.
+  * **BI** (Proposta_Bersagli_Intercettabili_Difesa_Aerea.md; accesa il 2026-12-01, interruttore eliminato con
+    Proposta_BI_Pulizia_Interruttore.md): un Maverick (classe 'tactical', `ad_detectable` False) non e' un bersaglio
+    di una difesa terrestre. Il Tor non ferma nessun Maverick e spende i missili sugli A-10C (regole L2/L3), sia
+    arretrato sia avanzato; la regola L non decide piu' nulla sui Maverick di questo scenario.
 
 Misura del 2026-09-28 (passo 3): nel secondo caso il motore rispettava GIA' la regola per
 tempistica, non per costruzione: il lanciatore entra nei 12 km prima che i suoi Maverick
-arrivino, e il Tor spende gli 8 missili su di lui. Con la regola rivista l'unico seme in cui cambia l'esito
-e' `S19-4` (`cas1` lancia prima di essere rilevato: a BI spenta il Tor intercetta 2 colpi), verificato a BI spenta
-in `TestS19AdTargetRule` (test sul seme S19-4). Il caso a geometria controllata (intercettore con scorta
-in avanzo e lancio da dentro la zona) e' nei test unitari del risolutore:
-Test_Engagement_Resolver.TestL1ImmediateTarget.
+arrivino, e il Tor spende gli 8 missili su di lui. Prima della BI, con la regola L rivista, nel seme `S19-4` il Tor
+intercettava 2 Maverick di `cas1`, che lanciava da dentro la zona prima di essere rilevato. Lo stesso caso con armi
+che la BI ammette (missile antinave contro una nave con SAM d'area, cruise contro un S-300) e' in
+Test_Session_Scenarios_S35.TestS35L1UnseenLauncher; il caso a geometria controllata (intercettore con scorta in
+avanzo e lancio da dentro la zona) e' nei test unitari del risolutore: Test_Engagement_Resolver.TestL1ImmediateTarget.
 
 Fire control: i registri veri (`Fire_Control.make_registry_fire_control`), senza filtri di test. Con il
 criterio Pk/costo (A5) l'A-10C sceglierebbe la Mk-82AIR del loadout 'Maverick/Gun CAS', che non e'
@@ -106,28 +103,6 @@ def run_variant(session_id: str, defence_model: str, defence_x: float, defence_y
     return red, cas, outcome
 
 
-def run_variant_with_results(session_id: str, defence_model: str, defence_x: float, defence_y: float,
-                             attackers: int, points, targets_ifv_only: bool = False):
-    """`run_variant` con i risultati del risolutore (salve, rilevamenti, intercettazioni) catturati senza alterarli,
-    come in `TestS19AirDefenceAllocation.setUpClass`: `((red, cas, outcome), [EngagementResult, ...])`."""
-    captured = []
-    original = ER.resolve_engagement
-
-    def spy(*args, **kwargs):
-        result = original(*args, **kwargs)
-
-        if result is not None:
-            captured.append(result)
-
-        return result
-
-    with patch.object(ER, 'resolve_engagement', side_effect=spy):
-        run = run_variant(session_id, defence_model, defence_x, defence_y, attackers, points,
-                          targets_ifv_only=targets_ifv_only)
-
-    return run, captured
-
-
 def launch_distances(cas, outcome, defence_x: float, defence_y: float):
     """Distanza orizzontale [m] fra ogni lancio di Maverick e la difesa: sulla rotta rettilinea
     di sorvolo l'A-10C e' a x = x0 + v t (velocita' nominale del registro, y costante)."""
@@ -236,21 +211,22 @@ class TestS19AirDefenceAllocation(F.LoggerSilencer, unittest.TestCase):
                 self.assertTrue(red.assets[self.AD].is_destroyed())
 
     def test_rear_tor_does_not_intercept_mavericks(self):
-        """Tor arretrato, BI accesa (default dal 2026-12-01): i Maverick partono fuori dai suoi 12 km (la regola L1 non
-        li escluderebbe) ma non sono bersagli di una difesa terrestre (classe 'tactical', `ad_detectable` False): in
-        ogni seme il Tor non ne ferma nessuno e spara agli A-10C (regole L2/L3). A BI spenta li intercetta:
-        TestS19AdTargetRule.test_switch_off_the_tor_intercepts_mavericks."""
+        """Tor arretrato, regola BI: i Maverick partono fuori dai suoi 12 km (la regola L1 non li escluderebbe) ma non
+        sono bersagli di una difesa terrestre (classe 'tactical', `ad_detectable` False): in ogni seme nessuna
+        intercettazione e il Tor spara agli A-10C (regole L2/L3). Prima della BI (fino al 2026-12-01) ne fermava 6 a
+        seme (Rapporti/BI_Esecuzioni_Cambiate.md)."""
         for _, cas, outcome in self.tor_rear:
             with self.subTest(session=outcome.session_id if hasattr(outcome, 'session_id') else None):
                 self.assertTrue(all(d > TOR_ZONE_M for d in launch_distances(cas, outcome, TOR_REAR_X, 300.0)))
                 self.assertEqual(_interceptions(outcome, self.AD), 0)
+                self.assertEqual(outcome.interception_events, ())
                 self.assertGreater(_rounds_fired(outcome, self.AD), 0)
 
     def test_forward_tor_engages_launchers_and_intercepts_only_unseen_ones(self):
         """Regola L (rivista il 2026-11-24): lanci da DENTRO i 12 km del Tor; il Tor spara ai lanciatori in ogni
         seme e intercetta solo colpi di lanciatori che non aveva rilevato al lancio (bersaglio immediato = rilevato
-        e a portata). Con la BI accesa (default dal 2026-12-01) il Tor non ferma nessun Maverick: la parte sulle
-        intercettazioni e' vera a vuoto; il caso non vuoto (seme S19-4, BI spenta) e' in TestS19AdTargetRule."""
+        e a portata). Con la regola BI il Tor non ferma nessun Maverick: la parte sulle intercettazioni e' vera a
+        vuoto; il caso non vuoto con armi ammesse dalla BI e' in Test_Session_Scenarios_S35.TestS35L1UnseenLauncher."""
         inside = 0
 
         for (red, cas, outcome), results in zip(self.tor_forward, self.tor_forward_results):
@@ -316,80 +292,5 @@ class TestS19MissionRulesReplaceTheTestFilters(F.LoggerSilencer, unittest.TestCa
         self.assertIn(self.AD, {salvo.target_id for salvo in salvos if salvo.shooter_id in cas.assets})
 
 
-class TestS19AdTargetRule(F.LoggerSilencer, unittest.TestCase):
-    """BI (blocco 2, Proposta_Bersagli_Intercettabili_Difesa_Aerea.md; acceso di default dal 2026-12-01,
-    Proposta_BI_Accensione.md): con la fire control dei registri e `BI_AD_TARGET_RULE` acceso il Tor non ferma piu' i
-    Maverick (classe 'tactical', `ad_detectable` False: non sono bersagli di una difesa terrestre); spento li ferma come
-    prima. Entrambi gli stati sono fissati con `patch.object` attorno alle sessioni (il run legge l'interruttore alla
-    costruzione, `_EngagementRun.__init__`). Sessioni: il Tor arretrato di S19AD (`S19-0`, spento e acceso) e il Tor
-    avanzato nel seme della regola L1 rivista (`S19-4`, spento): a BI spenta sono gli unici casi di scenario con armi
-    dei registri in cui la L1 rivista lascia intercettare un Maverick. NON in `Scenario_Baseline` (la classe non e' in
-    `UNITS`; i metodi di test non sono eseguiti dalla fotografia)."""
-
-    AD = 'Red-Line/ad0'
-    # Regola L1 (rivista il 2026-11-24): il seme in cui il lanciatore spara da dentro la zona del Tor prima di essere
-    # rilevato (misure della Proposta di revisione: lanci a ~163 e ~164 s, rilevamento a ~184 s).
-    L1_SEED = 'S19-4'
-    L1_LAUNCHER = 'Blue-CAS/cas1'
-
-    @classmethod
-    def setUpClass(cls):
-        super().setUpClass()
-
-        with patch.object(ER, 'BI_AD_TARGET_RULE', False):
-            cls.off = run_variant('S19-0', '9K331-Tor', TOR_REAR_X, 300.0, 4, OVERFLIGHT)
-            (_, _, cls.forward_off), cls.forward_off_results = run_variant_with_results(
-                cls.L1_SEED, '9K331-Tor', TOR_FORWARD_X, 300.0, 4, OVERFLIGHT, targets_ifv_only=True)
-
-        with patch.object(ER, 'BI_AD_TARGET_RULE', True):
-            cls.on = run_variant('S19-0', '9K331-Tor', TOR_REAR_X, 300.0, 4, OVERFLIGHT)
-
-    def test_switch_off_the_tor_intercepts_mavericks(self):
-        """Spento: il Tor arretrato ferma i Maverick, lanciati fuori dai suoi 12 km (la regola L1 non li esclude); ogni
-        intercettazione e' del Tor con il 9M331. Le stesse asserzioni erano su 6 semi in
-        `TestS19AirDefenceAllocation.test_rear_tor_intercepts_standoff_launches` (BI spenta di default fino al
-        2026-12-01); a BI spenta lo stesso Tor in altri 4 semi: S35 `land_tactical_off` (test 3 di S35)."""
-        _, cas, outcome = self.off
-        self.assertGreater(_interceptions(outcome, self.AD), 0)
-        self.assertTrue(all(d > TOR_ZONE_M for d in launch_distances(cas, outcome, TOR_REAR_X, 300.0)))
-
-        for event in outcome.interception_events:
-            with self.subTest(time=event.time):
-                self.assertEqual((event.asset_id, event.weapon), (self.AD, '9M331-SAM'))
-
-    def test_switch_on_the_tor_never_intercepts_mavericks(self):
-        _, cas, outcome = self.on
-        self.assertGreater(sum(e.rounds for e in outcome.ammunition_events if e.weapon == MAVERICK), 0)  # premessa
-        self.assertEqual(_interceptions(outcome, self.AD), 0)
-        self.assertEqual(outcome.interception_events, ())
-
-    def test_premise_in_s19_4_the_launcher_fires_before_the_tor_sees_it(self):
-        """Premessa del test seguente (BI spenta, Tor avanzato): nel seme S19-4 `cas1` lancia AGM-65D prima che il Tor
-        lo rilevi."""
-        launches = [s.t_launch for r in self.forward_off_results for s in r.salvos
-                    if s.shooter_id == self.L1_LAUNCHER and s.spec.weapon == MAVERICK]
-        seen = [d.time for r in self.forward_off_results for d in r.detections
-                if d.observer_id == self.AD and d.target_id == self.L1_LAUNCHER and d.detected]
-        self.assertTrue(launches)
-        self.assertTrue(not seen or min(seen) > min(launches))
-
-    def test_in_s19_4_the_tor_intercepts_the_launcher_it_had_not_seen(self):
-        """Regola L1 (rivista il 2026-11-24), a BI spenta: `cas1` lancia da dentro i 12 km del Tor ma non e' un suo
-        bersaglio immediato (non ancora rilevato al lancio): il Tor ne intercetta i colpi. Con la regola del 2026-09-28,
-        eliminata (Proposta_L1_Pulizia_Interruttore.md), non li intercettava; con la BI accesa (default) i Maverick non
-        sono bersagli del Tor e non ne ferma nessuno (fotografia, `S19AD/S19-4/tor_forward_ifv_only`). Caso migrato da
-        TestS19AirDefenceAllocation (Proposta_BI_Accensione.md)."""
-        self.assertGreater(_interceptions(self.forward_off, self.AD), 0)
-
-        for result in self.forward_off_results:
-            shooter_of = {s.salvo_id: s.shooter_id for s in result.salvos}
-
-            for event in result.interception_events:
-                if event.asset_id == self.AD:
-                    with self.subTest(time=event.time):
-                        self.assertTrue(any(shooter_of.get(salvo_id) == self.L1_LAUNCHER
-                                            for salvo_id in event.salvo_ids))
-
-
 if __name__ == '__main__':
     unittest.main()
diff --git a/Code/Dynamic_War_Manager/Source/Test/Test_Session_Scenarios_S35.py b/Code/Dynamic_War_Manager/Source/Test/Test_Session_Scenarios_S35.py
--- a/Code/Dynamic_War_Manager/Source/Test/Test_Session_Scenarios_S35.py
+++ b/Code/Dynamic_War_Manager/Source/Test/Test_Session_Scenarios_S35.py
@@ -1,32 +1,45 @@
 """Scenario S35 del motore di sessioni virtuali: quali colpi una difesa aerea puo' considerare bersagli (BI).
 
 Riproduzione di `Analysis/Document/Proposta_Bersagli_Intercettabili_Difesa_Aerea.md` (blocco 3, decisioni BI-1..BI-12
-del 2026-11-07 e P-1..P-7 del 2026-11-08). Con l'interruttore `Engagement_Resolver.BI_AD_TARGET_RULE` acceso (di
-default dal 2026-12-01, prima spento: Proposta_BI_Accensione.md) un intercettore ferma un colpo solo se il suo dominio
-('land' | 'naval') e' fra gli `intercept_domains` della ShotSpec (dichiarati dalla fire control dei registri); spento,
-nessun filtro, come prima. Ogni variante fissa l'interruttore da se' (`run_variant`): il default non cambia S35. Esito
-QUALITATIVO (relazioni fra varianti), mai un numero calibrato.
+del 2026-11-07 e P-1..P-7 del 2026-11-08; accesa il 2026-12-01, interruttore `Engagement_Resolver.BI_AD_TARGET_RULE`
+eliminato con Proposta_BI_Pulizia_Interruttore.md): un intercettore ferma un colpo solo se il suo dominio ('land' |
+'naval') e' fra gli `intercept_domains` della ShotSpec (dichiarati dalla fire control dei registri). Esito QUALITATIVO
+(relazioni fra varianti), mai un numero calibrato.
 
 ## S35-ADTGT (`TestS35AirDefenceTargets`)
 
-Quattro geometrie, ciascuna con l'interruttore spento (`_off`) e acceso (`_on`), 4 seed (nomi stabili nella fotografia,
-nell'ordine; stesso `session_id` per le 8 varianti di un seed). Fire control dei registri, `BOTH_HOLD`, 1800 s.
+Quattro geometrie, 4 seed (nomi stabili nella fotografia, nell'ordine; stesso `session_id` per le 4 varianti di un
+seed). Fire control dei registri, `BOTH_HOLD`, 1800 s. I nomi finiscono in `_on` (la regola accesa): le varianti
+`_off` (interruttore spento) sono state tolte con l'interruttore e i nomi rimasti sono quelli della fotografia.
 
-  * `land_tactical`: 4 A-10C con AGM-65D contro 3 BMP-2 e un Tor arretrato (V_I 12 km), la variante `tor_rear` di
-    S19AD. Acceso: il Tor non ferma piu' i Maverick (classe 'tactical').
-  * `land_cruise`: 2 Su-34 'Anti-Ship' con Kh-59 designato (missione Strike) contro un deposito `Oil_Tank` e un Buk a
-    1 km (V_I 35 km). Il cruise resta bersaglio delle difese terrestri: acceso = spento.
-  * `naval`: 2 F/A-18C 'Anti-Ship' con AGM-84A (missione Anti_Ship) contro una FF 1135M Rezky (V_I 12 km, AK-630 con
-    task 'Anti_Missile'). L'antinave resta bersaglio delle difese navali: acceso = spento.
-  * `naval_maverick`: 2 A-10C con AGM-65D designato (missione CAS, sensore `sea` dichiarato di test) contro la stessa
-    Rezky. Acceso: la nave non ferma piu' i Maverick (`ad_detectable` fisso False).
+  * `land_tactical_on`: 4 A-10C con AGM-65D contro 3 BMP-2 e un Tor arretrato (V_I 12 km), la variante `tor_rear`
+    di S19AD. Il Tor non ferma i Maverick (classe 'tactical').
+  * `land_cruise_on`: 2 Su-34 'Anti-Ship' con Kh-59 designato (missione Strike) contro un deposito `Oil_Tank` e un
+    Buk a 1 km (V_I 35 km). Il cruise e' bersaglio delle difese terrestri: il Buk lo ferma.
+  * `naval_on`: 2 F/A-18C 'Anti-Ship' con AGM-84A (missione Anti_Ship) contro una FF 1135M Rezky (V_I 12 km, AK-630
+    con task 'Anti_Missile'). L'antinave e' bersaglio delle difese navali: la nave lo ferma.
+  * `naval_maverick_on`: 2 A-10C con AGM-65D designato (missione CAS, sensore `sea` dichiarato di test) contro la
+    stessa Rezky. La nave non ferma i Maverick (`ad_detectable` fisso False).
 
 La Rezky e non l'Arleigh Burke (decisione P-1 del 2026-11-08): con il V_I di 240 km del Burke la regola L1 del
 2026-09-28 (eliminata con Proposta_L1_Pulizia_Interruttore.md) vietava ogni intercettazione dei lanci da aereo. Con la
-regola L1 rivista (dal 2026-11-25) la zona della Rezky e' quella dell'AK-630 (4 km) e la nave ferma i Maverick in ogni
-seed (test 13); il Burke resterebbe escluso solo per i lanciatori che vede e puo' colpire.
+regola L1 rivista (dal 2026-11-25) la zona della Rezky e' quella dell'AK-630 (4 km): gli AGM-84A partono fuori zona
+e la nave li ferma (test 6); il Burke resterebbe escluso solo per i lanciatori che vede e puo' colpire.
 Il sensore `sea` di 20 km dell'A-10C e' un VALORE DI TEST [S] (P-2), non un dato:
 senza, l'A-10C non rileva la nave e non lancia.
+
+## Regola L1 con armi ammesse dalla BI (`TestS35L1UnseenLauncher`, NON in `Scenario_Baseline`)
+
+Il caso "il lanciatore spara da dentro la zona dell'arma intercettrice ma non e' ancora stato rilevato: i suoi colpi si
+intercettano" (regola L1 rivista), che prima della BI era esercitato dai Maverick del seme S19-4 di S19AD, con armi
+che la BI ammette. Due geometrie, 4 seed, con l'intercettore che non rileva mai gli attaccanti
+(`detection_factor` = BLIND_FACTOR sulle coppie intercettore -> attaccante, VALORE DI TEST [S]):
+  * `naval_area_blind`: i 2 F/A-18C di `naval` con AGM-84A contro una Type 054A (HHQ-16 con task 'Anti_Missile', zona
+    L1 di 70 km; Type-730, 3 km): lanci a ~23-50 km dalla nave, dentro la zona dell'HHQ-16.
+  * `land_layered_blind`: i 2 Su-34 di `land_cruise` con Kh-59 contro il deposito, difeso da un S-300PS (5V55R con
+    task 'Anti_Missile', zona L1 di 75 km) 20 km davanti al deposito: lanci a ~63-70 km dall'S-300, dentro la zona.
+Senza il fattore la nave abbatte gli F/A-18C prima del lancio e l'S-300 spende i suoi 4 missili sui Su-34
+(misura della Proposta, nessuna valutazione della regola L1): il fattore isola la condizione "non rilevato".
 """
 
 import unittest
@@ -42,16 +55,12 @@ from Code.Dynamic_War_Manager.Source.Test.Test_Session_Scenarios_S19_Air_Defence
 
 SEEDS_PER_SCENARIO = 4
 SEEDS = [f'S35-ADTGT-{index}' for index in range(SEEDS_PER_SCENARIO)]
-# variante -> (geometria, interruttore BI_AD_TARGET_RULE); l'ordine e' quello dei nomi nella riga di Scenario_Baseline.
+# variante -> geometria; l'ordine e' quello dei nomi nella riga di Scenario_Baseline.
 VARIANT_SPEC = {
-    'land_tactical_off': ('land_tactical', False),
-    'land_tactical_on': ('land_tactical', True),
-    'land_cruise_off': ('land_cruise', False),
-    'land_cruise_on': ('land_cruise', True),
-    'naval_off': ('naval', False),
-    'naval_on': ('naval', True),
-    'naval_maverick_off': ('naval_maverick', False),
-    'naval_maverick_on': ('naval_maverick', True),
+    'land_tactical_on': 'land_tactical',
+    'land_cruise_on': 'land_cruise',
+    'naval_on': 'naval',
+    'naval_maverick_on': 'naval_maverick',
 }
 VARIANTS = tuple(VARIANT_SPEC)
 
@@ -76,17 +85,35 @@ CRUISE_POINTS = [(-60_000.0, 0.0), (-150_000.0, 0.0)]
 NAVAL_ORIGIN = (-40_000.0, 0.0, 3_000.0)
 NAVAL_POINTS = [(SHIP_X + 20_000.0, 0.0)]
 
+# TestS35L1UnseenLauncher (regola L1 con armi ammesse dalla BI).
+AREA_SHIP_MODEL = 'Type 054A'   # HHQ-16 (task 'Anti_Missile', zona L1 di 70 km) e Type-730 (3 km); id = SHIP
+AREA_ZONE_M = 70_000.0          # portata dell'HHQ-16 nel registro (Ship_Weapon_Data, 70 km)
+LAYERED_SAM_MODEL = 'S-300PS'   # 5V55R (task 'Anti_Missile', zona L1 di 75 km); id = BUK ('Red-Depot/sam0')
+LAYERED_SAM_X = -20_000.0       # 20 km davanti al deposito, verso gli attaccanti (geometria di test)
+LAYERED_ZONE_M = 75_000.0       # portata del 5V55R nel registro (Ground_Weapon_Data, range['direct'])
+# Fattore di rilevamento dell'intercettore verso gli attaccanti: VALORE DI TEST [S], non un dato (0 = non li rileva
+# mai; il colpo lo scopre comunque col proprio raggio aereo, regola R-INT). Isola la condizione "lanciatore non
+# rilevato" della regola L1, che con i registri e la Pd attuale capita solo in semi particolari (S19-4).
+BLIND_FACTOR = 0.0
+
+
+def _blind(interceptor_id: str, attackers):
+    """`detection_factor` di `run_session`: BLIND_FACTOR per l'intercettore verso gli attaccanti, 1 altrove."""
+    ids = frozenset(attackers.assets)
+    return lambda observer, target: BLIND_FACTOR if observer.id == interceptor_id and target.id in ids else 1.0
 
-def build_land_cruise(session_id: str):
-    """`land_cruise`: Su-34 con Kh-59 contro un deposito difeso da un Buk della stessa forza.
 
-    Bersaglio ristretto al deposito (`Target.asset_ids`) con ROE `only_designated`: i Su-34 non attaccano il Buk.
+def build_land_cruise(session_id: str, sam_model: str = '9K37-Buk', sam_x: float = 1_000.0, blind: bool = False):
+    """`land_cruise`: Su-34 con Kh-59 contro un deposito difeso da un SAM della stessa forza (id BUK): il Buk a 1 km
+    (default, variante della fotografia) o, per `land_layered_blind`, l'S-300PS a LAYERED_SAM_X con `blind`.
+
+    Bersaglio ristretto al deposito (`Target.asset_ids`) con ROE `only_designated`: i Su-34 non attaccano il SAM.
     Restituisce `(deposito, attaccanti, outcome)`.
     """
     depot = F.make_force('Red-Depot', 'Red')
     F.add_assets(depot, [
         F.make_structure(depot, DEPOT_TANK, (0.0, 0.0), category='Farp', asset_type='Oil_Tank'),
-        F.make_vehicle(depot, BUK, '9K37-Buk', (1_000.0, 0.0))])
+        F.make_vehicle(depot, BUK, sam_model, (sam_x, 0.0))])
     strike = F.build_force('Blue-STR', 'Blue', [
         F.Unit('aircraft', 'Su-34', 2, origin=CRUISE_ORIGIN, step=(0.0, 500.0), prefix='str',
                loadout='Anti-Ship')], mil_category=F.AIR_UNIT)
@@ -94,17 +121,18 @@ def build_land_cruise(session_id: str):
                     provenance=TargetProvenance.OBSERVED, observed_at=0.0)
     missions = F.missions_for(strike, CRUISE_POINTS, mission_type='Strike', target=target, weapons=(KH59,),
                               rules=MissionRules(roe='only_designated'))
+    extra = {'detection_factor': _blind(BUK, strike)} if blind else {}
     outcome = F.run(session_id, [strike], [depot], make_registry_fire_control(), duration=DURATION,
-                    missions=missions, thresholds=BOTH_HOLD)
+                    missions=missions, thresholds=BOTH_HOLD, **extra)
     return depot, strike, outcome
 
 
-def build_naval(session_id: str, weapon: str):
+def build_naval(session_id: str, weapon: str, ship_model: str = SHIP_MODEL, blind: bool = False):
     """`naval` (`weapon` = AGM-84A: 2 F/A-18C, missione Anti_Ship) o `naval_maverick` (`weapon` = AGM-65D: 2 A-10C
-    con sensore `sea` dichiarato di test, missione CAS, arma designata) contro la Rezky. Restituisce
-    `(nave, attaccanti, outcome)`."""
+    con sensore `sea` dichiarato di test, missione CAS, arma designata) contro la Rezky (default) o, per
+    `naval_area_blind`, contro `ship_model` con `blind`. Restituisce `(nave, attaccanti, outcome)`."""
     navy = F.build_force('Red-Navy', 'Red', [
-        F.Unit('ship', SHIP_MODEL, 1, origin=(SHIP_X, 0.0), prefix='ff')], mil_category=F.NAVAL_UNIT)
+        F.Unit('ship', ship_model, 1, origin=(SHIP_X, 0.0), prefix='ff')], mil_category=F.NAVAL_UNIT)
 
     if weapon == HARPOON:
         attackers = F.build_force('Blue-AS', 'Blue', [
@@ -119,24 +147,43 @@ def build_naval(session_id: str, weapon: str):
         missions = F.missions_for(attackers, NAVAL_POINTS, mission_type='CAS', target=F.group_target('Red-Navy'),
                                   weapons=(MAVERICK,))
 
+    extra = {'detection_factor': _blind(SHIP, attackers)} if blind else {}
     outcome = F.run(session_id, [attackers], [navy], make_registry_fire_control(), duration=DURATION,
-                    missions=missions, thresholds=BOTH_HOLD)
+                    missions=missions, thresholds=BOTH_HOLD, **extra)
     return navy, attackers, outcome
 
 
 def run_variant(session_id: str, variant: str):
-    """Una sessione della variante: `(blocco difeso, attaccanti, outcome)`. L'interruttore e' sostituito attorno
-    all'intera esecuzione (il run lo copia alla costruzione, `_EngagementRun.__init__`)."""
-    geometry, switch = VARIANT_SPEC[variant]
+    """Una sessione della variante: `(blocco difeso, attaccanti, outcome)`."""
+    geometry = VARIANT_SPEC[variant]
+
+    if geometry == 'land_tactical':
+        return s19_run_variant(session_id, '9K331-Tor', TOR_REAR_X, 300.0, 4, OVERFLIGHT)
+
+    if geometry == 'land_cruise':
+        return build_land_cruise(session_id)
+
+    return build_naval(session_id, HARPOON if geometry == 'naval' else MAVERICK)
+
+
+def run_with_results(build, *args, **kwargs):
+    """`build(*args, **kwargs)` con i risultati del risolutore (salve, rilevamenti, intercettazioni) catturati senza
+    alterarli, come in S19AD: `((blocco difeso, attaccanti, outcome), [EngagementResult, ...])`."""
+    captured = []
+    original = ER.resolve_engagement
 
-    with patch.object(ER, 'BI_AD_TARGET_RULE', switch):
-        if geometry == 'land_tactical':
-            return s19_run_variant(session_id, '9K331-Tor', TOR_REAR_X, 300.0, 4, OVERFLIGHT)
+    def spy(*spy_args, **spy_kwargs):
+        result = original(*spy_args, **spy_kwargs)
 
-        if geometry == 'land_cruise':
-            return build_land_cruise(session_id)
+        if result is not None:
+            captured.append(result)
 
-        return build_naval(session_id, HARPOON if geometry == 'naval' else MAVERICK)
+        return result
+
+    with patch.object(ER, 'resolve_engagement', side_effect=spy):
+        run = build(*args, **kwargs)
+
+    return run, captured
 
 
 def _interceptions(outcome, asset_id: str) -> int:
@@ -178,87 +225,54 @@ class TestS35AirDefenceTargets(F.LoggerSilencer, unittest.TestCase):
 
     def test_premise_mavericks_are_launched(self):
         """Premessa: gli AGM-65D sono lanciati in ogni variante che li usa (totale sui seed)."""
-        for variant in ('land_tactical_off', 'land_tactical_on', 'naval_maverick_off', 'naval_maverick_on'):
+        for variant in ('land_tactical_on', 'naval_maverick_on'):
             with self.subTest(variant=variant):
                 self.assertGreater(sum(_launched(o, MAVERICK) for o in self._outcomes(variant)), 0)
 
     def test_premise_kh59_are_launched(self):
-        """Premessa: i Kh-59 sono lanciati in `land_cruise_off/_on` (totale sui seed)."""
-        for variant in ('land_cruise_off', 'land_cruise_on'):
-            with self.subTest(variant=variant):
-                self.assertGreater(sum(_launched(o, KH59) for o in self._outcomes(variant)), 0)
+        """Premessa: i Kh-59 sono lanciati in `land_cruise_on` (totale sui seed)."""
+        self.assertGreater(sum(_launched(o, KH59) for o in self._outcomes('land_cruise_on')), 0)
 
     def test_premise_harpoons_are_launched(self):
-        """Premessa: gli AGM-84A sono lanciati in `naval_off/_on` (totale sui seed)."""
-        for variant in ('naval_off', 'naval_on'):
-            with self.subTest(variant=variant):
-                self.assertGreater(sum(_launched(o, HARPOON) for o in self._outcomes(variant)), 0)
+        """Premessa: gli AGM-84A sono lanciati in `naval_on` (totale sui seed)."""
+        self.assertGreater(sum(_launched(o, HARPOON) for o in self._outcomes('naval_on')), 0)
 
-    # ── asserzioni 1-12 ──
+    # ── asserzioni (numerazione di prima; tolte la 2, 3, 5, 7, 10 e 13, che confrontavano o leggevano le varianti
+    # `_off`: Proposta_BI_Pulizia_Interruttore.md) ──
 
     def test_land_tactical_on_the_tor_never_intercepts(self):
-        """1. Acceso: il Tor (difesa terrestre) non ferma gli AGM-65D (classe 'tactical'), in ogni seed."""
+        """1. Il Tor (difesa terrestre) non ferma gli AGM-65D (classe 'tactical'), in ogni seed."""
         for seed, outcome in zip(self.SEEDS, self._outcomes('land_tactical_on')):
             with self.subTest(session=seed):
                 self.assertEqual(_interceptions(outcome, TOR), 0)
 
-    def test_land_tactical_on_launches_fewer_mavericks(self):
-        """2. Acceso si lanciano MENO AGM-65D che spento, per seed (nessuno e' piu' fermato: ne servono meno)."""
-        for seed, off, on in zip(self.SEEDS, self._outcomes('land_tactical_off'), self._outcomes('land_tactical_on')):
-            with self.subTest(session=seed):
-                self.assertLess(_launched(on, MAVERICK), _launched(off, MAVERICK))
-
-    def test_land_tactical_off_the_tor_intercepts(self):
-        """3. Spento: il Tor ferma AGM-65D (comportamento precedente, come S19AD `tor_rear`), in ogni seed."""
-        for seed, outcome in zip(self.SEEDS, self._outcomes('land_tactical_off')):
-            with self.subTest(session=seed):
-                self.assertGreater(_interceptions(outcome, TOR), 0)
-
     def test_land_cruise_on_the_buk_intercepts_the_kh59(self):
-        """4. Acceso: il Buk ferma i Kh-59 (classe 'cruise', bersaglio di ogni difesa), in ogni seed."""
+        """4. Il Buk ferma i Kh-59 (classe 'cruise', bersaglio di ogni difesa), in ogni seed."""
         for seed, outcome in zip(self.SEEDS, self._outcomes('land_cruise_on')):
             with self.subTest(session=seed):
                 self.assertGreater(_interceptions(outcome, BUK), 0)
 
-    def test_land_cruise_switch_changes_nothing(self):
-        """5. Il cruise e' ammesso in entrambi gli stati: stessa storia (munizioni, danni, intercettazioni),
-        per seed."""
-        for seed, off, on in zip(self.SEEDS, self._outcomes('land_cruise_off'), self._outcomes('land_cruise_on')):
-            with self.subTest(session=seed):
-                self.assertEqual(_events(on), _events(off))
-
     def test_naval_on_the_ship_intercepts_the_harpoons(self):
-        """6. Acceso: la Rezky ferma gli AGM-84A (classe 'anti_ship', bersaglio navale), in ogni seed."""
+        """6. La Rezky ferma gli AGM-84A (classe 'anti_ship', bersaglio navale), in ogni seed."""
         for seed, outcome in zip(self.SEEDS, self._outcomes('naval_on')):
             with self.subTest(session=seed):
                 self.assertGreater(_interceptions(outcome, SHIP), 0)
 
-    def test_naval_switch_changes_nothing(self):
-        """7. L'antinave e' ammesso in entrambi gli stati: stessa storia, per seed."""
-        for seed, off, on in zip(self.SEEDS, self._outcomes('naval_off'), self._outcomes('naval_on')):
-            with self.subTest(session=seed):
-                self.assertEqual(_events(on), _events(off))
-
     def test_naval_maverick_on_the_ship_never_intercepts(self):
-        """8. Acceso: la nave non ferma gli AGM-65D (Maverick fisso `ad_detectable` False, BI-6), in ogni seed."""
+        """8. La nave non ferma gli AGM-65D (Maverick fisso `ad_detectable` False, BI-6), in ogni seed."""
         for seed, outcome in zip(self.SEEDS, self._outcomes('naval_maverick_on')):
             with self.subTest(session=seed):
                 self.assertEqual(_interceptions(outcome, SHIP), 0)
 
     def test_naval_maverick_on_hits_reach_the_ship(self):
-        """9. Acceso: almeno un AGM-65D arriva al danno sulla nave (totale sui seed)."""
+        """9. Almeno un AGM-65D arriva al danno sulla nave (totale sui seed)."""
         hits = sum(1 for outcome in self._outcomes('naval_maverick_on') for e in outcome.damage_events
                    if e.target_id == SHIP and e.weapon == MAVERICK)
         self.assertGreater(hits, 0)
 
-    def test_naval_maverick_off_the_ship_intercepts(self):
-        """10. Spento: la nave ferma AGM-65D (comportamento precedente: e' la differenza che la variante mostra),
-        totale sui seed."""
-        self.assertGreater(sum(_interceptions(o, SHIP) for o in self._outcomes('naval_maverick_off')), 0)
-
     def test_on_variants_with_excluded_shots_have_no_interception_event(self):
-        """11. Nelle varianti accese in cui tutte le salve offensive hanno domini vuoti nessun InterceptionEvent
-        (come TestS19AdTargetRule), per seed."""
+        """11. Nelle varianti in cui tutte le salve offensive hanno domini vuoti nessun InterceptionEvent (come S19AD
+        `tor_rear`), per seed."""
         for variant in ('land_tactical_on', 'naval_maverick_on'):
             for seed, outcome in zip(self.SEEDS, self._outcomes(variant)):
                 with self.subTest(variant=variant, session=seed):
@@ -273,16 +287,64 @@ class TestS35AirDefenceTargets(F.LoggerSilencer, unittest.TestCase):
                     _, _, replica = run_variant(seed, variant)
                     self.assertEqual(_events(replica), _events(self.runs[variant][index][2]))
 
-    def test_naval_maverick_off_the_ship_intercepts_and_holds_in_every_seed(self):
-        """13. Regola L1 (rivista il 2026-11-24): la zona della Rezky e' quella dell'AK-630 (4 km, unica arma
-        'Anti_Missile'), non il V_I della SA-N-4 (12 km); i Maverick partono a 7,1-14,7 km (misura della Proposta di
-        revisione), fuori zona: con BI spento la nave ne ferma in ogni seed e non e' mai distrutta (con la regola del
-        2026-09-28, eliminata, era distrutta in tutti e 4: misura, Rapporti/L1_Esecuzioni_Cambiate.md). Caso migrato
-        da TestS35L1Revised (Proposta_L1_Pulizia_Interruttore.md)."""
-        for seed, outcome in zip(self.SEEDS, self._outcomes('naval_maverick_off')):
-            with self.subTest(session=seed):
-                self.assertGreater(_interceptions(outcome, SHIP), 0)
-                self.assertNotEqual(F.force_outcome(outcome, 'Red-Navy').outcome, 'destroyed')
+class TestS35L1UnseenLauncher(F.LoggerSilencer, unittest.TestCase):
+    """Regola L1 rivista con armi ammesse dalla BI (Proposta_BI_Pulizia_Interruttore.md): il lanciatore spara da
+    dentro la zona dell'arma intercettrice, l'intercettore non lo ha rilevato (BLIND_FACTOR), quindi non e' un suo
+    bersaglio immediato e i suoi colpi si intercettano. NON in `Scenario_Baseline` (la classe non e' in `UNITS`)."""
+
+    SEEDS = SEEDS
+    # geometria -> (intercettore, arma ammessa, zona L1 [m], x dell'intercettore)
+    GEOMETRIES = {
+        'naval_area_blind': (SHIP, HARPOON, AREA_ZONE_M, SHIP_X),
+        'land_layered_blind': (BUK, KH59, LAYERED_ZONE_M, LAYERED_SAM_X),
+    }
+
+    @classmethod
+    def setUpClass(cls):
+        super().setUpClass()
+        cls.runs = {geometry: [] for geometry in cls.GEOMETRIES}
+
+        for session_id in cls.SEEDS:
+            cls.runs['naval_area_blind'].append(run_with_results(
+                build_naval, session_id, HARPOON, ship_model=AREA_SHIP_MODEL, blind=True))
+            cls.runs['land_layered_blind'].append(run_with_results(
+                build_land_cruise, session_id, sam_model=LAYERED_SAM_MODEL, sam_x=LAYERED_SAM_X, blind=True))
+
+    def test_premise_launches_from_inside_the_zone_by_unseen_launchers(self):
+        """Premessa, per seed: gli attaccanti lanciano l'arma ammessa, ogni lancio parte da dentro la zona L1
+        dell'intercettore (distanza orizzontale all'istante del lancio), e l'intercettore non rileva mai i lanciatori."""
+        for geometry, (interceptor, weapon, zone, x) in self.GEOMETRIES.items():
+            for seed, ((_, attackers, _), results) in zip(self.SEEDS, self.runs[geometry]):
+                with self.subTest(geometry=geometry, session=seed):
+                    salvos = [s for r in results for s in r.salvos
+                              if s.shooter_id in attackers.assets and s.spec.weapon == weapon]
+                    self.assertTrue(salvos)
+
+                    for salvo in salvos:
+                        aircraft = attackers.assets[salvo.shooter_id]
+                        launch_x = float(aircraft.position.x) + aircraft.speed['nominal'] * salvo.t_launch
+                        distance = ((launch_x - x) ** 2 + float(aircraft.position.y) ** 2) ** 0.5
+                        self.assertLess(distance, zone)
+
+                    self.assertFalse(any(d.detected for r in results for d in r.detections
+                                         if d.observer_id == interceptor and d.target_id in attackers.assets))
+
+    def test_the_interceptor_stops_rounds_of_launchers_it_had_not_seen(self):
+        """Per seed: l'intercettore ferma colpi, e ogni sua intercettazione contiene una salva dell'arma ammessa di un
+        attaccante (lanciatore dentro la zona, non rilevato: non e' un bersaglio immediato)."""
+        for geometry, (interceptor, weapon, _, _) in self.GEOMETRIES.items():
+            for seed, ((_, attackers, outcome), results) in zip(self.SEEDS, self.runs[geometry]):
+                with self.subTest(geometry=geometry, session=seed):
+                    self.assertGreater(_interceptions(outcome, interceptor), 0)
+
+                    for result in results:
+                        salvo_of = {s.salvo_id: s for s in result.salvos}
+
+                        for event in result.interception_events:
+                            if event.asset_id == interceptor:
+                                self.assertTrue(any(salvo_of[i].shooter_id in attackers.assets
+                                                    and salvo_of[i].spec.weapon == weapon
+                                                    for i in event.salvo_ids if i in salvo_of))
 
 
 if __name__ == '__main__':
```

### A.2 Blocco B — `Test_Engagement_Resolver.py`

```diff
diff --git a/Code/Dynamic_War_Manager/Source/Test/Test_Engagement_Resolver.py b/Code/Dynamic_War_Manager/Source/Test/Test_Engagement_Resolver.py
--- a/Code/Dynamic_War_Manager/Source/Test/Test_Engagement_Resolver.py
+++ b/Code/Dynamic_War_Manager/Source/Test/Test_Engagement_Resolver.py
@@ -1983,18 +1983,17 @@ class TestL1ImmediateTarget(unittest.TestCase):
         self.assertEqual(result.interception_events, ())
 
     def test_bi_admitted_round_then_the_revised_l1_applies(self):
-        """BI acceso e colpo ammesso (intercettore terrestre, dominio 'land'): il filtro BI passa e poi vale la L1 rivista
-        (lanciatore rilevato e a portata, dentro la zona: non fermato; non rilevato: fermato)."""
+        """Colpo ammesso dalla regola BI (intercettore terrestre, dominio 'land'): il filtro BI passa e poi vale la L1
+        rivista (lanciatore rilevato e a portata, dentro la zona: non fermato; non rilevato: fermato)."""
         spec = _miss(rounds=5, interceptable=True, time_of_flight=REACTION_TOF, intercept_domains=frozenset({'land'}))
 
-        with patch.object(ER, 'BI_AD_TARGET_RULE', True):
-            for label, observers, expected in (('seen', ('r2',), 0), ('unseen', (), 3)):
-                with self.subTest(case=label):
-                    result = self._run(x=8_000.0, observers=observers, spec=spec)
-                    self.assertEqual(self._salvo_resolution(result).intercepted, expected)
+        for label, observers, expected in (('seen', ('r2',), 0), ('unseen', (), 3)):
+            with self.subTest(case=label):
+                result = self._run(x=8_000.0, observers=observers, spec=spec)
+                self.assertEqual(self._salvo_resolution(result).intercepted, expected)
 
-                    if expected:
-                        self.assertEqual(result.interceptions_consumed(), {'r2': 3})
+                if expected:
+                    self.assertEqual(result.interceptions_consumed(), {'r2': 3})
 
 
 class _TrackingInterceptor(_ZonedInterceptor):
@@ -2315,7 +2314,7 @@ class TestEngagementAltitude(unittest.TestCase):
     100 m/s nella finestra [0, 100] s (dist orizzontale = 10000 - 100 t), rilevato a t = 0
     (estrazione 0.0 -> raggio = portata del sensore, 20 km), latenza 2 s: primo istante utile
     t = 2. L'interruttore e' sostituito con `patch.object(ER, 'VA_ENGAGEMENT_ALTITUDE_BAND', ...)`
-    attorno alla chiamata, come S35 per `BI_AD_TARGET_RULE`.
+    attorno alla chiamata, come S34.
     """
 
     LEGS = {'b1': [Leg(0.0, 100.0, (0.0, 0.0, 0.0), (0.0, 0.0, 0.0))],
@@ -4912,17 +4911,17 @@ class TestDwellTimeInTheResolver(unittest.TestCase):
         self.assertIsNone(detection.pass_index)
 
 
-# ── BERSAGLI INTERCETTABILI DALLA DIFESA AEREA (BI_AD_TARGET_RULE, 2026-11-07) ─────────────────────────────────────────
+# ── BERSAGLI INTERCETTABILI DALLA DIFESA AEREA (regola BI, 2026-11-07; senza interruttore) ──────────────────────────────
 
 class Ship(_ZonedInterceptor):
     """Stub di nave: il risolutore riconosce le navi per nome di classe (validate_class), come per `Aircraft`."""
 
 
 class TestAirDefenceTargetRule(unittest.TestCase):
-    """Regola dell'utente sui bersagli intercettabili (Proposta_Bersagli_Intercettabili_Difesa_Aerea.md, blocco 2):
-    con `BI_AD_TARGET_RULE` acceso un intercettore ferma un colpo solo se il suo dominio ('land' | 'naval', BI-5) e' fra
-    gli `intercept_domains` della ShotSpec; None = non dichiarato (BI-8). Il filtro e' PRIMA di L1 e R-INT, che non
-    cambiano, e non estrae nulla.
+    """Regola dell'utente sui bersagli intercettabili (Proposta_Bersagli_Intercettabili_Difesa_Aerea.md, blocco 2;
+    interruttore eliminato con Proposta_BI_Pulizia_Interruttore.md): un intercettore ferma un colpo solo se il suo
+    dominio ('land' | 'naval', BI-5) e' fra gli `intercept_domains` della ShotSpec; None = non dichiarato (BI-8). Il
+    filtro e' PRIMA di L1 e R-INT, che non cambiano, e non estrae nulla.
 
     Geometria: bersaglio r1 nell'origine, tiratore b1 fermo a (x, 0, 0), una salva di 5 colpi intercettabili a t = 2 s;
     intercettori nell'origine, 3 canali ciascuno, senza zone per arma (`_ZonedInterceptor`/`Ship`: la regola L1 non li
@@ -4931,7 +4930,7 @@ class TestAirDefenceTargetRule(unittest.TestCase):
 
     ALL = frozenset({'land', 'naval'})
 
-    def _run(self, domains, interceptors=None, rule=True, x=15_000.0, tof=REACTION_TOF, rng=None):
+    def _run(self, domains, interceptors=None, x=15_000.0, tof=REACTION_TOF, rng=None):
         spec = _miss(rounds=5, interceptable=True, time_of_flight=tof, intercept_domains=domains)
         blue = _Force('blue', 'Blue', [_Asset('b1')])
         interceptors = interceptors or [_ZonedInterceptor('r2', (0.0, 0.0, 0.0), 12_000.0)]
@@ -4944,27 +4943,18 @@ class TestAirDefenceTargetRule(unittest.TestCase):
         windows = [ContactWindow('b1', 'r1', t_start=0.0, t_end=2.9, t_cpa=2.9, distance_cpa=x,
                                  range_a=50_000.0, range_b=None)]
         self.rng = rng or _ScriptedRng([0.0] * 20)
-        with patch(_ER_LOGGER), patch.object(ER, 'BI_AD_TARGET_RULE', rule):
+        with patch(_ER_LOGGER):
             return ER.resolve_engagement(blue, red, windows, _always(spec), self.rng,
                                          legs=legs, reaction_profile_for=_profiles({}, default=(2.0, 1.0)))
 
-    def test_switch_is_on_by_default(self):
-        """Acceso di default dal 2026-12-01 (Proposta_BI_Accensione.md); gli altri test fissano lo stato con `rule`."""
-        self.assertIs(ER.BI_AD_TARGET_RULE, True)
-
-    def test_switch_off_empty_domains_are_stopped_as_before(self):
-        result = self._run(frozenset(), rule=False)
-        self.assertEqual(result.resolutions[0].intercepted, 3)
-        self.assertEqual(result.interceptions_consumed(), {'r2': 3})
-
-    def test_switch_on_empty_domains_nobody_intercepts(self):
+    def test_empty_domains_nobody_intercepts(self):
         result = self._run(frozenset())
         resolution, = result.resolutions
         self.assertEqual(resolution.intercepted, 0)
         self.assertEqual(result.interception_events, ())
         self.assertEqual(len(result.damage_events), 5)
 
-    def test_switch_on_naval_only_stops_the_ship_not_the_land_interceptor(self):
+    def test_naval_only_stops_the_ship_not_the_land_interceptor(self):
         land = self._run(frozenset({'naval'}), [_ZonedInterceptor('r2', (0.0, 0.0, 0.0), 12_000.0)])
         self.assertEqual(land.resolutions[0].intercepted, 0)
         self.assertEqual(land.interception_events, ())
@@ -4972,12 +4962,12 @@ class TestAirDefenceTargetRule(unittest.TestCase):
         self.assertEqual(ship.resolutions[0].intercepted, 3)
         self.assertEqual(ship.interceptions_consumed(), {'r2': 3})
 
-    def test_switch_on_land_only_stops_the_land_interceptor_not_the_ship(self):
+    def test_land_only_stops_the_land_interceptor_not_the_ship(self):
         self.assertEqual(self._run(frozenset({'land'}), [Ship('r2', (0.0, 0.0, 0.0), 12_000.0)])
                          .resolutions[0].intercepted, 0)
         self.assertEqual(self._run(frozenset({'land'})).resolutions[0].intercepted, 3)
 
-    def test_switch_on_both_domains_are_stopped_by_both(self):
+    def test_both_domains_are_stopped_by_both(self):
         land = _ZonedInterceptor('r2', (0.0, 0.0, 0.0), 12_000.0)
         ship = Ship('r3', (0.0, 300.0, 0.0), 12_000.0)
         for interceptors in ([land], [ship]):
@@ -4988,31 +4978,31 @@ class TestAirDefenceTargetRule(unittest.TestCase):
         self.assertEqual(result.resolutions[0].intercepted, 5)
         self.assertEqual(sum(result.interceptions_consumed().values()), 5)
 
-    def test_switch_on_undeclared_domains_behave_as_before(self):
+    def test_undeclared_domains_are_not_filtered(self):
         """BI-8: None = fire control che non dichiara i domini (es. arma `test:*`): vale solo `interceptable`."""
         for interceptor in (_ZonedInterceptor('r2', (0.0, 0.0, 0.0), 12_000.0), Ship('r2', (0.0, 0.0, 0.0), 12_000.0)):
             with self.subTest(interceptor=type(interceptor).__name__):
                 self.assertEqual(self._run(None, [interceptor]).resolutions[0].intercepted, 3)
 
-    def test_switch_on_filter_is_applied_before_not_instead_of_r_int(self):
+    def test_filter_is_applied_before_not_instead_of_r_int(self):
         """R-INT si applica ancora ai colpi ammessi: tempo di volo nullo -> mai fermato."""
         self.assertEqual(self._run(self.ALL, tof=0.0).resolutions[0].intercepted, 0)
 
-    def test_switch_on_draws_the_same_rng_when_the_admitted_rounds_do_not_change(self):
-        """Il filtro non estrae nulla: con tutti i colpi ammessi le estrazioni sono quelle dell'interruttore spento."""
-        off = self._run(self.ALL, rule=False)
-        off_calls = self.rng.calls
-        on = self._run(self.ALL, rule=True)
-        self.assertEqual(self.rng.calls, off_calls)
-        self.assertEqual(on.resolutions[0].intercepted, off.resolutions[0].intercepted)
-        self.assertEqual([(d.observer_id, d.target_id, d.draw) for d in on.detections],
-                         [(d.observer_id, d.target_id, d.draw) for d in off.detections])
+    def test_filter_draws_nothing_from_the_rng(self):
+        """Il filtro non estrae nulla: domini dichiarati che ammettono l'intercettore (il filtro e' valutato) contro
+        domini non dichiarati (None: il filtro non e' valutato, BI-8). Stessi colpi fermati, stesse estrazioni."""
+        undeclared = self._run(None)
+        undeclared_calls = self.rng.calls
+        admitted = self._run(self.ALL)
+        self.assertEqual(self.rng.calls, undeclared_calls)
+        self.assertEqual(admitted.resolutions[0].intercepted, undeclared.resolutions[0].intercepted)
+        self.assertEqual([(d.observer_id, d.target_id, d.draw) for d in admitted.detections],
+                         [(d.observer_id, d.target_id, d.draw) for d in undeclared.detections])
 
     def test_interceptable_rounds_excludes_rounds_with_empty_domains(self):
-        self.assertEqual(self._run(frozenset(), rule=True).resolutions[0].interceptable_rounds, 0)
-        self.assertEqual(self._run(frozenset(), rule=False).resolutions[0].interceptable_rounds, 5)
-        self.assertEqual(self._run(None, rule=True).resolutions[0].interceptable_rounds, 5)
-        self.assertEqual(self._run(frozenset({'naval'}), rule=True).resolutions[0].interceptable_rounds, 5)
+        self.assertEqual(self._run(frozenset()).resolutions[0].interceptable_rounds, 0)
+        self.assertEqual(self._run(None).resolutions[0].interceptable_rounds, 5)
+        self.assertEqual(self._run(frozenset({'naval'})).resolutions[0].interceptable_rounds, 5)
 
     def test_intercept_domains_validation(self):
         self.assertIsNone(ER.ShotSpec(accuracy=0.5, destroy_capacity=0.5).intercept_domains)
```

### A.3 Blocco C — `Engagement_Resolver.py`, `Fire_Control.py`, `Aircraft_Weapon_Data.py`, `Ship_Weapon_Data.py`

```diff
diff --git a/Code/Dynamic_War_Manager/Source/Asset/Aircraft_Weapon_Data.py b/Code/Dynamic_War_Manager/Source/Asset/Aircraft_Weapon_Data.py
--- a/Code/Dynamic_War_Manager/Source/Asset/Aircraft_Weapon_Data.py
+++ b/Code/Dynamic_War_Manager/Source/Asset/Aircraft_Weapon_Data.py
@@ -2112,7 +2112,7 @@ AIR_WEAPONS = {
         },
     },
     # Campi per la regola dei bersagli intercettabili dalla difesa aerea (BI, blocco 1):
-    # 'munition_class', 'ad_detectable', 'diameter_mm', 'mass_kg'. Letti dal motore: 'munition_class' e 'ad_detectable' da `Fire_Control` (regola BI, interruttore acceso di default dal 2026-12-01); 'diameter_mm' e 'mass_kg' non ancora.
+    # 'munition_class', 'ad_detectable', 'diameter_mm', 'mass_kg'. Letti dal motore: 'munition_class' e 'ad_detectable' da `Fire_Control` (regola BI, sempre applicata); 'diameter_mm' e 'mass_kg' non ancora.
     # Piano: Analysis/Document/Proposta_Bersagli_Intercettabili_Difesa_Aerea.md (§5.2);
     # valori e fonti: Analysis/Document/Proposta_Dati_Bersagli_Intercettabili.md (§10.2).
     # Sono stime di progetto [S] su dati di fonti aperte, non dati tarati: lunghezza esclusa dal metro.
diff --git a/Code/Dynamic_War_Manager/Source/Asset/Ship_Weapon_Data.py b/Code/Dynamic_War_Manager/Source/Asset/Ship_Weapon_Data.py
--- a/Code/Dynamic_War_Manager/Source/Asset/Ship_Weapon_Data.py
+++ b/Code/Dynamic_War_Manager/Source/Asset/Ship_Weapon_Data.py
@@ -1236,7 +1236,7 @@ SHIP_WEAPONS: Dict[str, Dict[str, Any]] = {
 
     # ─────────────────────────────────────────────────────────────────────────
     # Campi per la regola dei bersagli intercettabili dalla difesa aerea (BI, blocco 1):
-    # 'munition_class', 'ad_detectable', 'diameter_mm', 'mass_kg'. Letti dal motore: 'munition_class' e 'ad_detectable' da `Fire_Control` (regola BI, interruttore acceso di default dal 2026-12-01); 'diameter_mm' e 'mass_kg' non ancora.
+    # 'munition_class', 'ad_detectable', 'diameter_mm', 'mass_kg'. Letti dal motore: 'munition_class' e 'ad_detectable' da `Fire_Control` (regola BI, sempre applicata); 'diameter_mm' e 'mass_kg' non ancora.
     # Piano: Analysis/Document/Proposta_Bersagli_Intercettabili_Difesa_Aerea.md (§5.2);
     # valori e fonti: Analysis/Document/Proposta_Dati_Bersagli_Intercettabili.md (§10.2).
     # Sono stime di progetto [S] su dati di fonti aperte, non dati tarati: lunghezza esclusa dal metro.
diff --git a/Code/Dynamic_War_Manager/Source/Logic/Engagement_Resolver.py b/Code/Dynamic_War_Manager/Source/Logic/Engagement_Resolver.py
--- a/Code/Dynamic_War_Manager/Source/Logic/Engagement_Resolver.py
+++ b/Code/Dynamic_War_Manager/Source/Logic/Engagement_Resolver.py
@@ -61,8 +61,8 @@ attraverso l'RNG di sessione passato dal chiamante.
    gia' rilevato il lanciatore' vale solo per un rilevamento nel passaggio che contiene il lancio. Rilevamento per asset; tempo di volo
    dell'intercettore e RCS del colpo non modellati. Un colpo con tempo di volo nullo non si
    intercetta mai.
-   Con `BI_AD_TARGET_RULE` acceso (di default dal 2026-12-01, prima spento;
-   Proposta_Bersagli_Intercettabili_Difesa_Aerea.md) un intercettore ferma un colpo solo se il suo
+   Regola BI (Proposta_Bersagli_Intercettabili_Difesa_Aerea.md, accesa il 2026-12-01; l'interruttore e' stato
+   eliminato con Proposta_BI_Pulizia_Interruttore.md): un intercettore ferma un colpo solo se il suo
    dominio ('land' | 'naval') e' fra gli `intercept_domains` della ShotSpec (None = non dichiarato:
    nessun vincolo); il filtro e' prima di L1 e R-INT, che non cambiano, e non estrae nulla.
 5. **Danno per singolo colpo.** Ogni colpo superstite passa da
@@ -623,14 +623,6 @@ RECON_EFFICIENCY_FOG_RELIEF = 0.5
 #     dwell reali nessuna Pd cambia nelle esecuzioni fotografate; v. Rapporti/Sonde_Dwell_D5/LEGGIMI.md).
 D5_DWELL_TIME = True
 
-# Bersagli intercettabili (Proposta_Bersagli_Intercettabili_Difesa_Aerea.md), interruttore dedicato:
-#   * `BI_AD_TARGET_RULE` (ACCESO dalla decisione dell'utente del 2026-12-01; prima spento): un intercettore ferma
-#     un colpo solo se il suo dominio ('land' | 'naval') e' fra gli `intercept_domains` della ShotSpec (None = non
-#     dichiarato: nessun vincolo). Letto all'inizio di ogni run. Spento: nessun filtro, come prima. Nessuna
-#     estrazione in piu' ne' in ordine diverso in nessuno dei due stati. Acceso di default dopo la sonda di
-#     accensione (7 esecuzioni cambiate su 1219, tutte S19AD: v. Rapporti/BI_Esecuzioni_Cambiate.md).
-BI_AD_TARGET_RULE = True
-
 # Quota nel volume d'ingaggio (Proposta_Allineamento_Volumi_DES_Pianificatore.md, VA), interruttore dedicato:
 #   * `VA_ENGAGEMENT_ALTITUDE_BAND` (SPENTO). Acceso: (1) la fire control che dichiara la keyword `altitudes`
 #     (introspezione, come `target_grounded`) riceve le quote di tiratore e bersaglio ALL'ISTANTE della decisione,
@@ -727,9 +719,9 @@ class ShotSpec:
             (>= 1, decisione A3 2026-09-26): 1 per missili, bombe e proietti singoli; i
             colpi di una raffica per le armi a tiro rapido, il cui "colpo" e' una raffica.
         intercept_domains: domini di difesa aerea ('land' | 'naval') che possono considerare il
-            colpo un bersaglio (regola dell'utente del 2026-11-07, v. `BI_AD_TARGET_RULE`); None
-            = non dichiarato, nessun vincolo. Lo legge il risolutore solo con l'interruttore
-            acceso; lo decide chi conosce l'arma (la fire control), come `interceptable`.
+            colpo un bersaglio (regola BI dell'utente del 2026-11-07, v. `_EngagementRun._admissible`);
+            None = non dichiarato, nessun vincolo. Lo decide chi conosce l'arma (la fire control),
+            come `interceptable`.
         min_altitude/max_altitude: fascia di quota del bersaglio RELATIVA al tiratore [m]
             (armi di superficie: registro 'm AGL' = sopra il sito, senza terreno); max_target_z:
             quota ASSOLUTA massima del bersaglio [m] (armi d'aereo: `max_height` del registro).
@@ -2059,9 +2051,7 @@ class _EngagementRun:
         self.detected_at: Optional[Dict[Tuple[str, str], float]] = None
         self.air_range_cache: Dict[str, Optional[float]] = {}
         self.in_time_cache: Dict[Tuple[str, int], bool] = {}
-        # BI (regola dell'utente del 2026-11-07): interruttore letto una volta per run, e dominio AD ('land' | 'naval')
-        # di ogni intercettore (memoizzato per id).
-        self.ad_target_rule = BI_AD_TARGET_RULE
+        # BI (regola dell'utente del 2026-11-07): dominio AD ('land' | 'naval') di ogni intercettore (memoizzato per id).
         self.ad_domain_cache: Dict[str, str] = {}
         # Regola L1 (rivista il 2026-11-24): zone delle armi intercettrici per intercettore ((raggio, quota min, quota
         # max) relativi; None = non modellate), memoizzate per id.
@@ -3717,9 +3707,9 @@ class _EngagementRun:
         return self.ad_domain_cache[shadow.id]
 
     def _admissible(self, shadow: "_Shadow", salvo: Salvo) -> bool:
-        """Regola BI: True se `BI_AD_TARGET_RULE` e' spento o la ShotSpec non dichiara i domini (None); altrimenti
-        solo se il dominio dell'intercettore e' fra gli `intercept_domains` del colpo. Nessuna estrazione."""
-        if not self.ad_target_rule or salvo.spec.intercept_domains is None:
+        """Regola BI: True se la ShotSpec non dichiara i domini (None); altrimenti solo se il dominio dell'intercettore e'
+        fra gli `intercept_domains` del colpo. Nessuna estrazione."""
+        if salvo.spec.intercept_domains is None:
             return True
 
         return self._ad_domain(shadow) in salvo.spec.intercept_domains
@@ -3910,11 +3900,10 @@ class _EngagementRun:
             self.in_flight.pop(salvo.salvo_id, None)
 
         rounds = sum(s.rounds for s in ordered)
-        # BI: con la regola accesa non contano i colpi che nessun dominio AD puo' considerare un bersaglio.
+        # BI: non contano i colpi che nessun dominio AD puo' considerare un bersaglio (domini dichiarati e vuoti).
         interceptable = sum(s.rounds for s in ordered
                             if s.spec.interceptable
-                            and (not self.ad_target_rule or s.spec.intercept_domains is None
-                                 or s.spec.intercept_domains))
+                            and (s.spec.intercept_domains is None or s.spec.intercept_domains))
 
         # Difesa di salva per DOMINIO (F4b++, 2026-10-11, deviazione 8c del piano della Missione):
         # intercettano gli asset di TUTTE le forze del dominio della forza colpita (senza
diff --git a/Code/Dynamic_War_Manager/Source/Logic/Fire_Control.py b/Code/Dynamic_War_Manager/Source/Logic/Fire_Control.py
--- a/Code/Dynamic_War_Manager/Source/Logic/Fire_Control.py
+++ b/Code/Dynamic_War_Manager/Source/Logic/Fire_Control.py
@@ -138,7 +138,7 @@ costante nuove). Conseguenze, tutte dalla catena esistente:
   2026-11-07): i domini di difesa aerea ('land' | 'naval') che possono considerare il colpo un
   BERSAGLIO, dalla classe di munizione dell'arma e dal flag `ad_detectable` del registro (v.
   `munition_class`, `intercept_domains_for`, `AD_TARGET_DOMAINS`). Sempre valorizzato (e' un dato
-  dell'arma, come `interceptable`); lo legge il risolutore solo con `BI_AD_TARGET_RULE` acceso.
+  dell'arma, come `interceptable`); lo legge il risolutore (regola BI, `Engagement_Resolver`).
 * `time_of_flight`: ENGAGEMENT_RANGE_FRACTION x max_range / velocita' dell'arma quando il
   registro da' entrambe, altrimenti DEFAULT_TIME_OF_FLIGHT_S per categoria. La distanza
   vera di tiro non e' nota alla fire control (la calcola il risolutore, dopo).
```
