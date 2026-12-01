# Proposta: accensione della regola BI (`Engagement_Resolver.BI_AD_TARGET_RULE` di default `True`)

**Stato: PIANO ESEGUIBILE dopo le risposte a Q-BA-1 e Q-BA-2 (§3).** Scritta il 2026-12-01 da `des-planner` sul
checkout principale, branch `analysis/dce-dcs-persistence`, HEAD `85101083` (working tree senza modifiche ai file di
codice). E' il passo di **accensione** della regola BI (bersagli intercettabili dalle difese aeree,
`Proposta_Bersagli_Intercettabili_Difesa_Aerea.md`, §3.3 e §6), decisa dall'utente il 2026-12-01 dopo la lettura di
`Rapporti/BI_Esecuzioni_Cambiate.md`. Come per L1 i passi sono due: **questo piano accende soltanto** (default `True`,
test, docstring, poi fotografia nuova a cura dell'utente); l'**eliminazione dell'interruttore** sara' una Proposta
separata (§7 elenca cosa dovra' decidere).

**Convenzioni**: **[V]** = verificato leggendo il codice a `85101083` (`file:riga`) o con `grep`; **[M]** = misurato
con una sonda di sola lettura su una **copia** del codice fuori dal repo (scratchpad della sessione), con le modifiche di
questo piano applicate (§1.6); **[I]** = deduzione non eseguita; **[S]** = scelta di chi pianifica (non di modello, non
un dato). Percorsi di codice relativi a `Code/Dynamic_War_Manager/Source/`. **Nessuna costante nuova**, ne' stimata ne'
di registro.

**Sigle**: BI = filtro dei bersagli intercettabili (`_admissible`: un intercettore ferma un colpo solo se il suo dominio
'land'/'naval' e' fra gli `intercept_domains` della `ShotSpec`); L1 = regola "lanciatore bersaglio immediato dentro la
zona dell'arma" (`_may_intercept`, rivista e senza interruttore dal 2026-11-25); R-INT = vincolo del tempo di reazione
(`_in_time`); L2/L3 = priorita' e prelazione della difesa aerea sul lanciatore; S19AD = unita' di fotografia
`TestS19AirDefenceAllocation` (Tor e Strela contro A-10C con AGM-65D Maverick); S35 = unita' `TestS35AirDefenceTargets`
(S35-ADTGT); "fotografia" = `Test/baseline/scenario_baseline.json` (1219 esecuzioni, `79e500e9`); SP-n = scelte di chi
pianifica (§2.3); Q-BA-n = decisioni aperte per l'utente (§3).

---

## 0. Sintesi

| Cosa | Esito |
|---|---|
| Interruttore | `BI_AD_TARGET_RULE = True` (oggi `False`, `Logic/Engagement_Resolver.py:630`); commento nella forma di `D5_DWELL_TIME` ("ACCESO dalla decisione dell'utente del 2026-12-01; prima spento") |
| Codice di motore | nessuna riga eseguibile cambia oltre al default; nessuna estrazione RNG nuova o spostata |
| Test | 4 che falliscono a regola accesa, adeguati (§4.2); 2 test di scenario **spostati** in una classe fuori dalla fotografia, a BI spenta esplicita (raccomandazione di Q-BA-1); conteggio invariato: `Ran 4991` |
| Docstring e commenti | 7 file, solo testo (§4.2) |
| Confronto con la fotografia | **7 CHANGED** (6 `S19AD/S19-<0..5>/tor_rear` + `S19AD/S19-4/tor_forward_ifv_only`), **1212 UNCHANGED**, 0 NEW, 0 MISSING, `compared 1219 runs: 154 difference lines`: identico alla sonda della sessione principale |
| Fotografia nuova | la installa **solo l'utente**, dopo il merge |
| Dimensione | piccola: 7 file, +111/-67 righe (diff completo in Appendice A), di cui una sola riga eseguibile nel motore |
| Esecutore raccomandato | `oc-developer` (DeepSeek V4 Pro) o `des-developer` (Claude Sonnet, high): Q-BA-2 |

---

## 1. Problema e comportamento attuale

### 1.1 Interruttore e letture [V]

- `Logic/Engagement_Resolver.py:626-630`: commento "`BI_AD_TARGET_RULE` (SPENTO)" e `BI_AD_TARGET_RULE = False`.
- Letto **una sola volta per run**: `_EngagementRun.__init__`, `self.ad_target_rule = BI_AD_TARGET_RULE` (`:2062`).
- Usato in due punti, entrambi deterministici e senza estrazioni: `_admissible` (`:3717-3723`, filtro nell'`if` di
  allocazione `:3974`, **prima** di `_may_intercept` e `_in_time`) e il conteggio di
  `SalvoResolution.interceptable_rounds` (`:3911-3915`).
- Docstring che dicono "spento di default": docstring del modulo `:64` ("SPENTO di default"); commento `:627`;
  commenti di testa dei campi BI nei registri, `Asset/Aircraft_Weapon_Data.py:2115` e `Asset/Ship_Weapon_Data.py:1239`
  ("interruttore spento di default"); `Test/Scenario_Baseline.py:186-191` ("SPENTO", "interruttore spento");
  `Test/Test_Session_Scenarios_S35.py:3-7` (stato non dichiarato, va precisato); `Test/Test_Session_Scenarios_S19_Air_Defence.py`
  docstring del modulo `:10-24` e della classe `TestS19AdTargetRule` `:325-328`.
- Restano veri e **non si toccano**: `ShotSpec` docstring `:727-730` ("Lo legge il risolutore solo con l'interruttore
  acceso"), `_admissible` docstring `:3718-3719`, `Logic/Fire_Control.py:137-141` ("lo legge il risolutore solo con
  `BI_AD_TARGET_RULE` acceso"), `Test/Test_Engagement_Resolver.py:2318` e `:4915-4930`.
- Nessun codice di produzione fuori da `Engagement_Resolver` nomina l'interruttore (`grep -rn BI_AD_TARGET_RULE Code/`:
  `Engagement_Resolver.py`, `Fire_Control.py` solo docstring, e i test). Fuori da `Code/` lo nominano solo gli script di
  sonda storici (`Rapporti/Sonde_Bersagli_Intercettabili/probe_switch_on.py`, `Rapporti/Sonde_BI_Accensione/*.py`), che
  lo impostano in memoria: dopo l'accensione `probe_bi_par.py off` resta utile come controllo, `on` non cambia nulla.
  Nessun riferimento nell'adapter DCS: il core resta indifferente al simulatore.

### 1.2 Esito della sonda della sessione principale (`Rapporti/BI_Esecuzioni_Cambiate.md`, 2026-12-01)

Cattura completa con la regola accesa in memoria sul codice `740bd668` (= codice di motore di `85101083`):

| Verifica | Misurato dalla sonda |
|---|---|
| Confronto con la fotografia | **7 CHANGED**, **1212 UNCHANGED**, 0 NEW, 0 MISSING, `compared 1219 runs: 154 difference lines` |
| Coppie (intercettore, salva) escluse dal filtro | 40: S19AD 23, S35-ADTGT 17 (solo varianti `_on`, che accendono la regola da sole) |
| Suite con la regola accesa in memoria | `Ran 4991`, skipped 7, **4 falliti** (§1.3) |

Le 7 esecuzioni cambiate (prima = fotografia, dopo = regola accesa):

| Esecuzione | Cosa cambia |
|---|---|
| `S19AD/S19-0/tor_rear` | intercettazioni del Tor 6 -> 0; colpi Red-Line 2 -> 8; colpi Blue-CAS 14 -> 8; Blue-CAS distrutti 1 -> 3 |
| `S19AD/S19-1/tor_rear` | 6 -> 0; 2 -> 8; 14 -> 8; Blue-CAS distrutti 1 -> 2, esito `held` -> `destroyed` |
| `S19AD/S19-2/tor_rear` | 6 -> 0; 2 -> 6; 14 -> 8 |
| `S19AD/S19-3/tor_rear` | 6 -> 0; 2 -> 8; 14 -> 8; Blue-CAS distrutti 1 -> 2, esito `held` -> `destroyed` |
| `S19AD/S19-4/tor_rear` | 6 -> 0; 2 -> 6; 14 -> 8; Blue-CAS distrutti 1 -> 2 |
| `S19AD/S19-5/tor_rear` | 6 -> 0; 2 -> 6; 14 -> 8; Blue-CAS distrutti 0 -> 2 |
| `S19AD/S19-4/tor_forward_ifv_only` | intercettazioni 2 -> 0; colpi Red-Line 6 -> 8; Red-Line distrutti 1 -> 2 |

Effetto voluto dalla regola dell'utente del 2026-11-07 (Proposta BI §3.4): un Maverick (classe `tactical`,
`ad_detectable` fisso `False`, decisione BI-6) non e' un bersaglio di nessuna difesa aerea; il Tor non spende piu'
missili sui Maverick e li usa sugli A-10C che li lanciano (L2/L3 diventano la sola risposta AD contro un attacco A2G).
S35 non cambia (ogni variante imposta da se' l'interruttore); S2, S6, S11, S16 usano armi `test:*` (BI-8 (a): nessun
vincolo) e non cambiano.

### 1.3 Test che falliscono a regola accesa [V lettura, M sonda]

| # | Test (riga a `85101083`) | Che cosa asserisce | Perche' fallisce |
|---|---|---|---|
| T1 | `Test_Engagement_Resolver.TestAirDefenceTargetRule.test_switch_is_off_by_default` (`:4951-4952`) | `BI_AD_TARGET_RULE is False` | per costruzione: il default cambia |
| T2 | `Test_Session_Scenarios_S19_Air_Defence.TestS19AdTargetRule.test_switch_off_the_tor_intercepts_mavericks` (`:339-340`) | a regola spenta il Tor ferma i Maverick | la sessione `cls.off` (`:335`) usa il default **senza** `patch`: diventa accesa |
| T3 | `...TestS19AirDefenceAllocation.test_rear_tor_intercepts_standoff_launches` (`:214-222`) | il Tor arretrato intercetta i Maverick lanciati fuori dai 12 km (L1) | i Maverick non sono piu' bersagli |
| T4 | `...TestS19AirDefenceAllocation.test_in_s19_4_the_tor_intercepts_the_launcher_it_had_not_seen` (`:269-283`) | L1 rivista: il Tor intercetta i colpi di `cas1`, lanciatore non ancora rilevato | come T3 |

La premessa di T4, `test_premise_in_s19_4_the_launcher_fires_before_the_tor_sees_it` (`:259-267`), **non** fallisce
(i lanci di `cas1` precedono gli effetti della BI) ma e' la premessa di T4 e lo segue (§2.1).

### 1.4 Come la fotografia cattura S19AD: il vincolo che decide la soluzione [V]

- `Test/Scenario_Baseline.py:332-333`: unita' `S19AD` = `TestS19AirDefenceAllocation`, metodi `None` (si esegue solo
  `setUpClass`), nomi per occorrenza del `session_id`: `strela_overflight_ifv_only`, `strela_standoff`, `tor_rear`,
  `tor_forward_ifv_only`.
- `capture` (`:749-800`) sostituisce `Session_Simulator.run_session` con un registratore (`_Recorder`, `:680-715`) per
  **tutta** la durata di `setUpClass` (`_run_unit`, `:718-746`): **ogni** sessione eseguita in
  `TestS19AirDefenceAllocation.setUpClass` entra nella fotografia.
- Conseguenze: (a) un `patch.object(ER, 'BI_AD_TARGET_RULE', False)` in quel `setUpClass` fotograferebbe S19AD a regola
  spenta (0 CHANGED: la fotografia non documenterebbe il default); (b) una sessione in piu' in quel `setUpClass` con un
  `session_id` gia' usato diventerebbe l'occorrenza n. 4 (`S19AD/S19-4/#4`, esecuzione **NEW**) o richiederebbe un nome
  nuovo in `UNITS`. Le classi **non** in `UNITS` (`TestS19AdTargetRule`, `TestS19MissionRulesReplaceTheTestFilters`)
  non sono fotografate.

### 1.5 Copertura della L1 rivista con armi dei registri, a BI accesa [V lettura, rapporto §4]

T3 e T4 sono gli **unici casi di scenario con armi dei registri** (non `test:*`) in cui la L1 rivista lascia
intercettare un colpo a regola di default (T4: lanciatore dentro la zona ma non rilevato; T3: lancio fuori zona). Con la
BI accesa ogni Maverick e' escluso **prima** di L1 (`:3974`), quindi nello stato di default L1 non e' piu' valutata sui
Maverick di S19AD. Restano a esercitare L1: S16 (armi `test:*`, nessun vincolo BI), le varianti `naval_maverick_off` di
S35 (test 10 e 13, interruttore fissato a `False` da `run_variant`, `Test_Session_Scenarios_S35.py:126-138`), S35
`land_tactical_off` (test 3: Tor arretrato a BI spenta, 4 semi) e i test unitari `TestL1ImmediateTarget`. Finche'
l'interruttore esiste, la copertura di T3/T4 si conserva fissando la BI spenta **fuori dalla fotografia** (§2).

### 1.6 Sonde di questa Proposta (2026-12-01, VM osboxes, Python 3.10.12) [M]

Copia di `Code/` nello scratchpad della sessione (fuori dal repo), con il diff dell'Appendice A applicato
(`git apply --check` sul checkout principale: **applicabile** senza conflitti [M]). Eseguiti sulla copia:

| Sonda | Esito |
|---|---|
| `python3 -m unittest ...Test_Session_Scenarios_S19_Air_Defence` | `Ran 14 tests`, `OK` (14 anche a `85101083`: conteggio invariato) |
| Le 3 sessioni del nuovo `TestS19AdTargetRule.setUpClass`, registrate con `Scenario_Baseline._Recorder` e confrontate | `off` (S19-0 `tor_rear`, BI spenta) **identica** a `S19AD/S19-0/tor_rear` della fotografia; `forward_off` (S19-4 `tor_forward_ifv_only`, BI spenta) **identica** a `S19AD/S19-4/tor_forward_ifv_only` della fotografia (2 intercettazioni del Tor); `on` (S19-0 `tor_rear`, BI accesa) **identica** alla stessa chiave della cattura accesa della sonda (`.ai-run/bi_capture_on.json`) |
| T3 riscritto (6 semi a default acceso) | in ogni seme: lanci tutti oltre 12 km, 0 intercettazioni del Tor, colpi del Tor > 0 (passa) |
| Suite completa sulla copia (4 processi, `Sonde_BI_Accensione/suite_bi_on_par.py`, che sulla copia non cambia nulla: il default e' gia' `True`) | **`Ran 4991 tests`, skipped=7, falliti=0** (641 s); senza le modifiche ai test la stessa suite a regola accesa dava 4 falliti (§1.3) |
| Cattura `--only S19AD` sulla copia, confrontata con la fotografia | `CHANGED` esattamente le 7 della sonda, `UNCHANGED (17)`, `compared 24 runs: 154 difference lines`; le righe di differenza sono **identiche, riga per riga**, a quelle di `.ai-run/bi_compare_on.log` della sonda |

Non eseguiti: la suite e il confronto **completi** con `tools/ai/verifica.sh` sul codice modificato nel repo (li esegue
l'esecutore, §4.6); la cattura completa delle altre 1195 esecuzioni sulla copia (le modifiche non toccano il loro
codice: [I], confermato dalla sonda della sessione principale, 1212 UNCHANGED a regola accesa).

---

## 2. Alternative e raccomandazione

### 2.1 Che cosa fare dei test T2-T4 (Q-BA-1)

T1 non ha alternative: si rinomina in `test_switch_is_on_by_default` con `assertIs(..., True)` (come L1 §4.5 punto 2 e
`PD_EDGE_RECALIBRATION`). T2 non ha alternative: il test documenta lo stato spento, quindi la sessione `cls.off` si fissa
spenta con `patch.object(ER, 'BI_AD_TARGET_RULE', False)` (come gia' fa `cls.on` con `True`). Per T3 e T4 (e la premessa
di T4) le alternative sono quattro:

| Opzione | Cosa si fa | Pro | Contro |
|---|---|---|---|
| **A** (raccomandata) | T3 **riscritto per lo stato acceso** sulle 6 sessioni fotografate (lanci fuori dai 12 km, 0 intercettazioni, il Tor spara agli A-10C); il contenuto L1 di T3 (intercetta, solo il Tor col 9M331, lanci fuori zona) passa in T2, sulla sessione `S19-0` a BI spenta; T4 e la sua premessa **spostati** in `TestS19AdTargetRule` (non in `UNITS`) su una sessione nuova `S19-4` Tor avanzato **a BI spenta esplicita** | confronto = esattamente le 7 CHANGED della sonda, 0 NEW; `TestS19AirDefenceAllocation.setUpClass` (fotografato) **non si tocca**; la copertura L1 con armi dei registri resta finche' l'interruttore esiste; la classe a BI spenta raccoglie tutti i casi da decidere alla pulizia; `Ran` invariato | una sessione in piu' nella suite (~3 s); T3 passa da 6 semi a 1 seme per la parte "a BI spenta" (gli altri 4 semi dello stesso Tor a BI spenta li copre S35 `land_tactical_off`, test 3) |
| B | `patch.object(..., False)` attorno alle sessioni del Tor in `TestS19AirDefenceAllocation.setUpClass` | modifica minima; T3/T4 invariati | la fotografia di S19AD resta **a regola spenta** (confronto 1219 IDENTICAL, 0 CHANGED): l'unita' che mostra l'effetto della BI non documenterebbe il default deciso dall'utente; contraddice lo scopo dell'accensione |
| C | sessioni a BI spenta aggiunte a `TestS19AirDefenceAllocation.setUpClass` con nomi nuovi in `UNITS` (es. `tor_rear_bi_off`, `tor_forward_ifv_only_bi_off`) | la fotografia conserva anche il caso L1 con armi dei registri | 7 CHANGED **piu'** da 6 a 12 NEW; nomi di fotografia destinati a sparire alla pulizia (MISSING allora): due fotografie in piu' da rivedere per una copertura che i test gia' danno |
| D | T3 e T4 riscritti per lo stato acceso, nessuna sessione a BI spenta | nessuna sessione in piu'; nulla da decidere alla pulizia per S19AD | perde l'**unico** caso di scenario terrestre con armi dei registri in cui la L1 rivista lascia intercettare (T4); resta solo il caso navale di S35 |

**Raccomandazione: A.** E' l'unica che (1) lascia nella fotografia il comportamento di default, (2) produce esattamente
l'esito della sonda (7 CHANGED, 0 NEW), (3) conserva la copertura L1 di T3/T4 finche' l'interruttore esiste, (4) non
tocca il `setUpClass` fotografato. Verificata sulla copia (§1.6).

### 2.2 Test nuovi?

Nessun test nuovo [S, SP-4]. Il default acceso e' gia' coperto da T1 rinominato (costante) e, nel percorso di sessione
senza `patch`, da T3 riscritto (6 semi a default: 0 intercettazioni) e dalla fotografia (7 CHANGED). Un test unitario
"senza `patch` il filtro agisce" sarebbe ridondante: tutti i test unitari della classe sostituiscono la stessa costante
di modulo che `__init__` legge.

### 2.3 Scelte di chi pianifica (dichiarate, confermabili) [S]

- **SP-1** Data nei commenti e docstring: quella della **decisione** dell'utente, "2026-12-01" (come "ACCESO dalla DW-9,
  2026-11-18" per `D5_DWELL_TIME`), anche se il commit cade un altro giorno.
- **SP-2** `TestS19AirDefenceAllocation.setUpClass` **non si modifica** (nemmeno per riusare la nuova funzione con la
  spia): la parte fotografata resta byte per byte quella di oggi. La spia e' duplicata in una funzione di modulo nuova,
  `run_variant_with_results`, usata solo da `TestS19AdTargetRule`.
- **SP-3** Il contenuto L1 di T3 entra in T2 (stesso test, asserzioni in piu') invece che in un test nuovo: conteggio
  invariato, e T2 e' gia' "il Tor arretrato a BI spenta". T4 e la premessa mantengono i **nomi** attuali nella classe
  nuova (rintracciabilita' nel manuale e nei rapporti).
- **SP-4** Nessun test nuovo (§2.2).
- **SP-5** `test_forward_tor_engages_launchers_and_intercepts_only_unseen_ones` (`:224-252`) resta com'e' salvo il
  docstring: a default acceso la parte sulle intercettazioni e' vera a vuoto in tutti i semi, e lo si dichiara; il caso
  non vuoto e' T4 a BI spenta. Non si aggiunge un'asserzione "0 intercettazioni" (sarebbe un secondo T3 sul Tor avanzato;
  la fotografia lo copre).
- **SP-6** Le costanti `L1_SEED`/`L1_LAUNCHER` e il loro commento passano da `TestS19AirDefenceAllocation` (`:131-134`)
  a `TestS19AdTargetRule` (unico utente); `_tor_forward_of` (`:254-257`) si elimina (non piu' usato).
- **SP-7** `Logic/Fire_Control.py:137-141` e i docstring di `ShotSpec`/`_admissible` non si toccano (restano veri).

---

## 3. Decisioni aperte per l'utente

**Q-BA-1 — Come trattare i due test di scenario che documentano la L1 rivista con i Maverick (T3, T4).**
Con la BI accesa il Tor non ferma piu' nessun Maverick, quindi i due test che oggi mostrano "il Tor intercetta i
Maverick quando la regola L1 lo consente" (Tor arretrato; seme S19-4 col Tor avanzato) non possono piu' girare sulle
sessioni della fotografia. Opzioni (dettaglio in §2.1):
- **A (raccomandata)**: le sessioni della fotografia documentano lo stato acceso (T3 riscritto: il Tor non intercetta e
  spara agli aerei); i casi L1 si spostano in una classe di test fuori dalla fotografia con la BI spenta fissata a mano.
  Esito del confronto: esattamente le 7 cambiate della sonda.
- B: la fotografia di S19AD resta a regola spenta (0 cambiate) — sconsigliata: nasconde l'effetto deciso.
- C: si aggiungono alla fotografia varianti "BI spenta" (da 6 a 12 esecuzioni NEW, da togliere alla pulizia).
- D: si rinuncia al caso terrestre L1 con armi reali.
Esempio dell'effetto di A: `S19AD/S19-1/tor_rear` nella fotografia nuova ha 0 intercettazioni e la forza Blue-CAS
`destroyed`; il test di T4 continua a provare, a BI spenta, che nel seme S19-4 il Tor ferma 2 Maverick di `cas1`.

**Q-BA-2 — Esecutore.** `oc-developer` (DeepSeek V4 Pro high, OpenCode) oppure `des-developer` (Claude Sonnet high).
Raccomandazione: **`oc-developer`**: il piano e' meccanico (diff completo in Appendice A, verificato applicabile), con
regole di fermata esplicite; non richiede giudizio di design; costo atteso basso. `des-developer` e' l'alternativa se si
preferisce non spendere crediti OpenRouter o se l'utente vuole la stessa catena della pulizia L1. La scelta e'
dell'utente; il piano vale per entrambi.

---

## 4. Piano di intervento (opzione A di Q-BA-1)

### 4.1 Precondizioni (la sessione principale le verifica; l'esecutore si ferma se mancano)

1. Branch creato dalla sessione principale: `ai/oc-bi-accensione` (se `oc-developer`) o `ai/des-bi-accensione` (se
   `des-developer`), da `85101083` o da un discendente che non tocchi i file di §4.2. Mai un git worktree.
2. Fotografia installata = quella da 1219 esecuzioni `79e500e9` (L1 rivista); suite di partenza `Ran 4991`,
   `OK (skipped=7)` (ultima verifica: pulizia L1 `bbaa61c1`; la sonda BI a regola accesa ha dato `Ran 4991`).
3. Righe da **riverificare** prima di modificare (l'esecutore si ferma se non corrispondono):
   `Logic/Engagement_Resolver.py:64-67` (docstring BI), `:626-630` (commento e `BI_AD_TARGET_RULE = False`);
   `Asset/Aircraft_Weapon_Data.py:2115`; `Asset/Ship_Weapon_Data.py:1239`;
   `Test/Test_Engagement_Resolver.py:4951-4952`;
   `Test/Test_Session_Scenarios_S19_Air_Defence.py:14-16`, `:21-22`, `:82-100` (`run_variant`), `:131-134`,
   `:214-222`, `:224-227`, `:254-283`, `:324-346`;
   `Test/Test_Session_Scenarios_S35.py:3-7`; `Test/Scenario_Baseline.py:186-191`.
   Il modo piu' rapido: il diff dell'Appendice A deve applicarsi senza conflitti (`git apply --check`, se il comando e'
   consentito all'agente; altrimenti confronto a vista delle righe di contesto).

### 4.2 Modifiche (un solo blocco; testo esatto nell'Appendice A)

L'esecutore applica il diff dell'Appendice A **cosi' com'e'** (a mano o con `git apply`, se consentito). Riepilogo per
file:

1. **`Logic/Engagement_Resolver.py`** (unica riga eseguibile: il default).
   - `:630` `BI_AD_TARGET_RULE = False` -> `BI_AD_TARGET_RULE = True`.
   - `:627-629` commento riscritto: "(ACCESO dalla decisione dell'utente del 2026-12-01; prima spento)", stesso
     contenuto, piu' la frase "Acceso di default dopo la sonda di accensione (7 esecuzioni cambiate su 1219, tutte
     S19AD: v. Rapporti/BI_Esecuzioni_Cambiate.md)".
   - `:64-67` docstring del modulo: "(SPENTO di default, ...)" -> "(di default dal 2026-12-01, prima spento; ...)".
   - Nient'altro: `__init__` (`:2062`), `_admissible`, `_ad_domain`, il conteggio `:3911-3915` invariati.
2. **`Asset/Aircraft_Weapon_Data.py:2115`** e **`Asset/Ship_Weapon_Data.py:1239`** (solo commento): "(regola BI,
   interruttore spento di default)" -> "(regola BI, interruttore acceso di default dal 2026-12-01)".
3. **`Test/Test_Engagement_Resolver.py:4951-4952`** (T1): `test_switch_is_off_by_default` ->
   `test_switch_is_on_by_default`, docstring "Acceso di default dal 2026-12-01 (Proposta_BI_Accensione.md); gli altri
   test fissano lo stato con `rule`.", `self.assertIs(ER.BI_AD_TARGET_RULE, True)`. Gli altri 12 test della classe
   passano lo stato esplicitamente (`_run(..., rule=...)`, `patch.object` a `:4947`) e non cambiano; idem
   `TestL1ImmediateTarget.test_bi_admitted_round_then_the_revised_l1_applies` (`:1985-1995`, `patch.object(..., True)`).
4. **`Test/Test_Session_Scenarios_S19_Air_Defence.py`**:
   - docstring del modulo: `:14` "Il Tor arretrato ..." -> "A BI spenta il Tor arretrato ..."; nuovo punto **BI** dopo
     `:16` (stato di default, dove sono i casi a BI spenta); `:21-22` "verificato qui (`TestS19AirDefenceAllocation`...)"
     -> "verificato a BI spenta in `TestS19AdTargetRule` (test sul seme S19-4)";
   - funzione di modulo **nuova** dopo `run_variant` (`:100`):
     `run_variant_with_results(session_id, defence_model, defence_x, defence_y, attackers, points, targets_ifv_only=False)
     -> ((red, cas, outcome), [EngagementResult, ...])`: chiama `run_variant` con `ER.resolve_engagement` sostituito da
     una spia identica a quella di `setUpClass` (`:151-170`: chiama l'originale, accumula i risultati non `None`, non
     altera nulla);
   - `TestS19AirDefenceAllocation`: tolte le righe `:131-134` (commento, `L1_SEED`, `L1_LAUNCHER`); `setUpClass`
     **invariato**; T3 (`:214-222`) sostituito da `test_rear_tor_does_not_intercept_mavericks` (per seme, in
     `subTest`: tutti i lanci oltre `TOR_ZONE_M`; `_interceptions(outcome, AD) == 0`; `_rounds_fired(outcome, AD) > 0`);
     docstring di `test_forward_tor_engages_launchers_and_intercepts_only_unseen_ones` (`:225-227`) completato (SP-5);
     tolti `_tor_forward_of`, la premessa e T4 (`:254-283`);
   - `TestS19AdTargetRule` (`:324-346`): docstring nuovo; costanti `L1_SEED`, `L1_LAUNCHER` (con il commento di
     `:131-132`); `setUpClass` con **due** blocchi `patch.object`: `False` per `cls.off` (S19-0 Tor arretrato, era senza
     patch) e per `cls.forward_off, cls.forward_off_results` (S19-4 Tor avanzato, `targets_ifv_only=True`, con
     `run_variant_with_results`), poi `True` per `cls.on` (invariato); T2 completato con le asserzioni di T3 sul seme
     S19-0 (intercettazioni > 0, lanci oltre `TOR_ZONE_M`, ogni intercettazione `(AD, '9M331-SAM')`); `cls.on` e
     `test_switch_on_the_tor_never_intercepts_mavericks` invariati; aggiunti in coda, con gli stessi nomi, la premessa e
     T4 riscritti su `cls.forward_off_results` / `cls.forward_off` (asserzioni identiche a quelle di oggi).
5. **`Test/Test_Session_Scenarios_S35.py:3-7`** (solo docstring): stato di default dichiarato e "Ogni variante fissa
   l'interruttore da se' (`run_variant`): il default non cambia S35".
6. **`Test/Scenario_Baseline.py:186-191`** (solo docstring, sezione "Bersagli intercettabili dopo la BI"): "ora ACCESO
   di default, prima spento"; le 7 esecuzioni cambiate dall'accensione. `UNITS`, `DETECTION_UNITS`, `DETECTION_FIELDS`
   **invariati**.

### 4.3 Effetti sugli altri moduli e sui chiamanti [V grep]

- `resolve_engagement` e tutti i chiamanti (`Session_Simulator`, test): stessa firma; il default letto in `__init__`
  vale anche per le chiamate dirette dei test unitari che non fissano lo stato. Nessuno, oltre ai 4 test di §1.3, dipende
  dal default spento (misura della sonda: 4 falliti su 4991).
- `Fire_Control`: invariato (valorizza `intercept_domains` sempre, BI-9).
- Pianificatori, `Air_Route_Manager`, adapter DCS: non leggono l'interruttore; nessun effetto. Core indifferente al
  simulatore: nessun import nuovo.
- S35 (`Test_Session_Scenarios_S35.py:126-138`) e i test unitari BI: fissano lo stato con `patch.object`, invariati.
- Script di sonda in `Rapporti/Sonde_BI_Accensione/` e `Rapporti/Sonde_Bersagli_Intercettabili/`: diventano storici
  (con `on` non cambiano piu' nulla); non si modificano in questo piano.

### 4.4 Vincoli per l'esecutore

- **RNG**: nessuna estrazione nuova, nessuno spostamento; nessuna riga del risolutore oltre al default e ai commenti.
  Dove la BI esclude colpi cambia solo chi arriva al danno e quindi le estrazioni di danno successive dello stesso
  ingaggio (Proposta BI §3.3): e' l'effetto delle 7 CHANGED, non un cambio d'ordine.
- **Interruttore**: nome invariato `BI_AD_TARGET_RULE`, default `True`; nessuna eliminazione di `BI_AD_TARGET_RULE`,
  `self.ad_target_rule`, `_admissible`, `_ad_domain`, delle varianti `_off` di S35 o dei test a regola spenta (pulizia
  separata, §7).
- **Nomi stabili** in `Test/Scenario_Baseline.py`: nessuna unita', variante o chiave nuova; `UNITS` invariato;
  `TestS19AirDefenceAllocation.setUpClass` **invariato** (§1.4: ogni sessione li' dentro e' fotografata).
- **Costanti**: nessuna nuova (le distanze e le armi dei test sono quelle gia' usate: `TOR_ZONE_M`, `TOR_REAR_X`,
  `TOR_FORWARD_X`, `'9M331-SAM'`).
- **Core indifferente al simulatore**: nessun import dall'adapter DCS. **Import** con il percorso completo; logger come
  negli altri test (le classi di scenario usano gia' `F.LoggerSilencer`).
- **Fotografia**: mai installata dall'esecutore. Mai lavorare in un git worktree.

### 4.5 Test: conteggio atteso [M sulla copia]

| Modulo | Prima | Dopo | Differenza |
|---|---|---|---|
| `Test_Engagement_Resolver` | invariato | invariato | T1 rinominato |
| `Test_Session_Scenarios_S19_Air_Defence` | 14 | 14 | `TestS19AirDefenceAllocation` 9 -> 7 (premessa e T4 spostati); `TestS19AdTargetRule` 2 -> 4; `TestS19MissionRulesReplaceTheTestFilters` 3, invariata |
| suite completa | `Ran 4991` | **`Ran 4991`** | 0 |

Asserzioni attese (tutte verificate sulla copia, §1.6):
- T1 `test_switch_is_on_by_default`: `ER.BI_AD_TARGET_RULE is True`.
- T2 `test_switch_off_the_tor_intercepts_mavericks` (S19-0, BI spenta): intercettazioni del Tor > 0 (6 [M]); lanci oltre
  12 km; ogni `InterceptionEvent` e' `('Red-Line/ad0', '9M331-SAM')`.
- T3 `test_rear_tor_does_not_intercept_mavericks` (6 semi, default): per seme, lanci oltre 12 km, 0 intercettazioni del
  Tor, colpi del Tor > 0.
- premessa (S19-4 Tor avanzato, BI spenta): `cas1` lancia AGM-65D prima del primo rilevamento del Tor su `cas1`.
- T4 `test_in_s19_4_the_tor_intercepts_the_launcher_it_had_not_seen` (S19-4, BI spenta): intercettazioni del Tor > 0
  (2 [M]); ogni intercettazione del Tor contiene una salva di `Blue-CAS/cas1`.

### 4.6 Verifiche, esito atteso e regole di fermata

Ordine (mai in parallelo; ogni chiamata ~2 minuti, ripetere `wait` finche' compare `ESITO`):
1. Un modulo alla volta, dalla root: `<python> -m unittest Code.Dynamic_War_Manager.Source.Test.Test_Session_Scenarios_S19_Air_Defence`
   -> atteso `Ran 14`, `OK`; poi `...Test_Engagement_Resolver` -> `OK` (il numero e' quello di partenza: annotarlo).
2. `bash tools/ai/verifica.sh suite start` / `wait` -> atteso **`Ran 4991`**, **`OK (skipped=7)`**.
3. `bash tools/ai/verifica.sh confronto start` / `wait` -> atteso, nel riepilogo e in `.ai-run/confronto.log`:
   - `CHANGED (7)`: esattamente `S19AD/S19-0/tor_rear`, `S19AD/S19-1/tor_rear`, `S19AD/S19-2/tor_rear`,
     `S19AD/S19-3/tor_rear`, `S19AD/S19-4/tor_rear`, `S19AD/S19-5/tor_rear`, `S19AD/S19-4/tor_forward_ifv_only`
     (`grep -E '^(CHANGED|NEW|MISSING)' .ai-run/confronto.log`), con le righe di differenza della tabella di §1.2;
   - `UNCHANGED (1212)`; nessuna riga `NEW` ne' `MISSING`;
   - `compared 1219 runs: 154 difference lines`.
   Riferimento per i valori: `.ai-run/bi_compare_on.log` della sonda (se presente sulla macchina; e' fuori da git).

**Regole di fermata** (l'esecutore si ferma e riferisce, senza correggere da solo):
- una riga di §4.1 punto 3 non corrisponde, o il diff dell'Appendice A non si applica;
- un test fallisce oltre a quelli di §1.3 prima della modifica, o un test qualsiasi fallisce dopo;
- `Ran` diverso da 4991 o `skipped` diverso da 7;
- il confronto ha un elenco di CHANGED diverso dalle 7, una NEW o una MISSING, o un numero di righe di differenza
  diverso da 154 (le differenze delle 7 devono essere quelle della sonda: intercettazioni del Tor a 0, ecc.).

### 4.7 Scelte minori lasciate all'esecutore (da elencare nel rapporto)

Nessuna sostanziale: il testo e' fissato dall'Appendice A. Se applica a mano, eventuali differenze di spaziatura o di
a-capo nei docstring (senza cambiare parole) vanno dichiarate.

### 4.8 Dopo l'esecutore (sessione principale, utente, `des-manual-writer`)

1. **Verifica** del rapporto secondo `CLAUDE.md` (diff, suite e confronto rieseguiti, confronto con §4.6), merge nel branch
   di lavoro.
2. **Fotografia nuova**: la installa **solo l'utente**, dopo aver visto il confronto (1219 esecuzioni, 7 cambiate).
3. **Documenti** (sessione principale), righe a `85101083` [V]:
   - `Stato_Progetto_DES.md` §2, riga `BI_AD_TARGET_RULE` (`:37`): stato "ACCESO dal 2026-12-01", nota "7 esecuzioni
     cambiate su 1219 (S19AD); eliminazione dell'interruttore da decidere"; **la descrizione della regola va corretta**
     (oggi: "un missile antiaereo non spara a cio' che non puo' intercettare"; la regola e': "una difesa aerea ferma solo
     i colpi che il suo dominio, terrestre o navale, puo' considerare bersagli; Maverick, ARM, ATGM e bombe guidate non
     sono bersagli delle difese terrestri"); §3 decisione n. 1 (`:49`, anche qui la motivazione "un SAM puo' sparare a un
     bersaglio che non puo' intercettare (es. missile balistico)" non descrive la regola) chiusa con rimando a questa
     Proposta; §1 (`:25-26`, "accendere o no due regole spente") aggiornata.
   - `F4_Differenze_Scenari.md`: sezione nuova in coda "BI accesa (2026-12-01)" con la stessa forma di "L1 rivista"
     (`:2882-2897`): accensione, 7 cambiate con la tabella di §1.2, 0 NEW/MISSING, rimando a
     `Rapporti/BI_Esecuzioni_Cambiate.md`, fotografia nuova installata dall'utente (commit); nella sezione BI esistente
     le voci dei "Limiti noti" (`:2732-2738`) "L'interruttore ... e' spento di default ..." va annotata come superata,
     e "S35 (come S19AD) dipende da L1 ..." e' gia' superata dalla L1 rivista.
   - `Piano_Implementazione_Missione.md` §5, riga BI (`:311`): "ACCESA il 2026-12-01 (commit), fotografia nuova da 1219
     (commit dell'utente); interruttore ancora presente, pulizia da pianificare".
   - Memoria del progetto (solo la sessione principale con modello Claude).
4. **Manuale DES** (`des-manual-writer`, blocco separato, dopo la fotografia nuova). Punti trovati con
   `grep BI_AD_TARGET_RULE|spent` [V a `85101083`; righe indicative, da riverificare]:
   - `05_Strato2_Risolutore_Ingaggio.md`: `:22` ("BI e VA spente di default"), `:29` (tabella iniziale,
     `BI_AD_TARGET_RULE = False`), `:130-136` (aggiornamento BI: "a interruttore spento gli esiti sono quelli di
     prima"), `:333-334` ("spento di default"), `:854` (sequenza), `:1757-1759` (regola (2) del 2026-09-28 ristretta
     "solo con l'interruttore acceso; con il default (`False`)"), `:1941-2060` sottosezione "Regola BI" (in particolare
     `:1955` "`BI_AD_TARGET_RULE = False`" e `:2053` sulle varianti `naval_maverick_off`), `:2082-2091` (D24),
     `:2267` (R-INT), riferimenti ai test di S19AD `:1909`, `:2074-2076` (T4 e premessa ora in `TestS19AdTargetRule`);
   - `07_Orchestratore_Session_Simulator.md:1492` (tabella degli interruttori: default `True`);
   - `09_Validazione.md`: aggiornamento in testa (forma di `:43`), `:266`/`:314-318` (S19AD: il Tor arretrato non
     intercetta piu' a default; i casi L1 a BI spenta), `:326` (`TestS19AdTargetRule`: ora 4 test, BI spenta e accesa,
     sessioni S19-0 e S19-4), `:450` (riga di storia), `:1054` (S35, invariato nella sostanza);
   - `10_Limiti_Estensioni_Divergenze.md`: aggiornamento in testa; §9.1 "Bersagli intercettabili" `:318-323` ("La regola
     e' spenta di default e nessun codice di produzione la accende" -> accesa dal 2026-12-01, 7 cambiate); `:13`
     (interruttori `False` a `a389cadb`: annotare); tabella di stato `:965`; `:424` (test di scenario della L1: ora a BI
     spenta in `TestS19AdTargetRule`);
   - `11a_Atlante_Risolutore.md`: `:643-644` ("BI e VA `False`"), `:924`, `:1276`, `:1513` (descrizioni corrette, solo
     lo stato di default);
   - `02_Scopo_e_Motivazioni.md:5`, `Manuale_Motore_DES.md:17` (indice: nota di stato);
   - `Guida_Concettuale_DES.md:2976` ("la regola facoltativa, **spenta**") e `Guida_Concettuale_DES_Scaletta.md:865`
     ("Regole opzionali spente (BI, VA)").

### 4.9 Dimensione e stima

7 file, +111/-67 righe (diff dell'Appendice A), una sola riga eseguibile nel motore. Lavoro dell'esecutore: applicare il
diff e le verifiche (~40 minuti di verifiche sulla VM osboxes, ~20 sul ProArt). Costo [S]: con `oc-developer` dell'ordine
di pochi decimi di dollaro (blocco unico, piccolo); con `des-developer` nessun costo marginale.

---

## 5. Esito atteso del confronto con la fotografia (installata: 1219 esecuzioni, `79e500e9`)

| Gruppo | Esecuzioni | Esito | Perche' |
|---|---|---|---|
| S19AD `tor_rear` | 6 (`S19-0`..`S19-5`) | **CHANGED** | il Tor non ferma piu' i Maverick (6 intercettazioni per seme -> 0) e spara agli A-10C: piu' colpi Red, meno Maverick lanciati, piu' A-10C abbattuti; in `S19-1` e `S19-3` Blue-CAS `destroyed` |
| S19AD `S19-4/tor_forward_ifv_only` | 1 | **CHANGED** | i 2 Maverick di `cas1` che il Tor fermava per la L1 rivista arrivano al danno (Red-Line distrutti 1 -> 2) |
| S19AD restanti | 17 (12 Strela: non e' un intercettore, regola D; 5 `tor_forward` degli altri semi) | identiche | il Tor avanzato degli altri semi non intercettava gia' nulla (la sonda non vi trova differenze) |
| S35-ADTGT | 32 | identiche | ogni variante fissa l'interruttore da se' |
| S2, S6, S11, S16 | — | identiche | armi `test:*`: `intercept_domains` None (BI-8 (a)) |
| tutte le altre | — | identiche | nessun intercettore `Anti_Missile` contro armi dei registri escluse |
| **Totale** | 1219 | **7 CHANGED, 1212 UNCHANGED, 0 NEW, 0 MISSING** | `compared 1219 runs: 154 difference lines` |

Nessuna esecuzione nuova: `TestS19AdTargetRule` (con la nuova sessione `S19-4` a BI spenta) non e' in `UNITS`. Le 7
esecuzioni sono **identiche** a quelle della cattura accesa della sonda (`bi_capture_on.json`): il codice eseguito per
le unita' fotografate e' lo stesso (stesso default in memoria, `setUpClass` di S19AD invariato).

---

## 6. Rischi e limiti

- **R-1 — La L1 rivista esce dalla fotografia per i Maverick terrestri.** A default acceso, nella fotografia la L1 non
  e' piu' valutata su nessun Maverick di S19AD (il filtro BI viene prima, `:3974`). La L1 con armi dei registri resta in
  fotografia solo nelle 4 varianti `naval_maverick_off` di S35 (a BI spenta); il caso terrestre resta solo nei test (T2,
  T4 a BI spenta) e la regola nei test unitari `TestL1ImmediateTarget`. E' gia' cosi' per il ramo di esclusione della
  L1 rivista (R-3 della Proposta di revisione L1).
- **R-2 — Copertura a BI spenta ridotta da 6 semi a 1 nel file di S19AD** (T3 -> T2 sul seme S19-0); gli altri 4 semi
  dello stesso Tor a BI spenta sono in S35 `land_tactical_off` (test 3, con session_id diversi). Nessuna perdita di
  regola, solo di repliche.
- **R-3 — Parte vuota di `test_forward_tor_engages_launchers_and_intercepts_only_unseen_ones`**: a default acceso
  l'asserzione sulle intercettazioni del Tor avanzato e' vera a vuoto (dichiarato nel docstring, SP-5).
- **R-4 — Effetto qualitativo, non tarato.** La classificazione delle armi e il flag `ad_detectable` sono stime di
  progetto [S] (Proposta BI §7, BI-12 (a): Kh-29/Kh-58 mai bersagli delle difese terrestri, il Kh-59 si'); accesa di
  default, la stima entra in ogni sessione con armi dei registri.
- **R-5 — Script di sonda storici**: `Sonde_BI_Accensione/*.py` e `Sonde_Bersagli_Intercettabili/probe_switch_on.py`
  impostano l'interruttore in memoria; dopo l'accensione `on` non cambia nulla (aggiornare il LEGGIMI alla pulizia, non
  ora).
- **R-6 — Sessione in piu' nella suite** (S19-4 Tor avanzato a BI spenta, ~3 s): trascurabile.
- **R-7 — Righe dei documenti** di §4.8 lette a `85101083`: da riverificare al momento dell'aggiornamento.

---

## 7. Per la pulizia (Proposta separata, dopo la fotografia nuova; qui NON si esegue)

La Proposta di eliminazione di `BI_AD_TARGET_RULE` dovra' decidere (criterio dell'utente del 2026-11-08: un
interruttore si tiene solo se lo stato precedente e' un'alternativa valida):
1. **Se lo stato spento e' un'alternativa valida** (tenere l'interruttore) o va eliminato con `self.ad_target_rule`; in
   quel caso `_admissible` perde il ramo `not self.ad_target_rule` e il conteggio `:3911-3915` il suo.
2. **Varianti `_off` di S35** (`land_tactical_off`, `land_cruise_off`, `naval_off`, `naval_maverick_off`, 16 esecuzioni
   in fotografia): eliminarle (MISSING, fotografia nuova) o riscriverle. Le `naval_maverick_off` sono oggi l'**unico**
   caso di fotografia con armi dei registri in cui la L1 rivista lascia intercettare (test 10 e 13 di S35).
3. **Test a regola spenta**: in `TestAirDefenceTargetRule` (`test_switch_off_*`, `test_interceptable_rounds_*` con
   `rule=False`, `test_switch_on_draws_the_same_rng_*`), in `TestS19AdTargetRule` (T2, premessa e T4: tutte le sessioni
   a BI spenta di questo piano), in S35 (test 3, 5, 7, 10, 13 che leggono le varianti `_off`).
4. **Copertura di scenario della L1 rivista con armi dei registri** (rapporto `BI_Esecuzioni_Cambiate.md` §4): eliminata
   la BI spenta, T4 e i test 10/13 di S35 vanno riscritti con un'arma che la BI ammette (cruise o antinave: es. Kh-59 su
   una difesa terrestre, AGM-84 su una nave) e una geometria in cui il lanciatore spara da dentro la zona senza essere
   ancora rilevato, oppure abbandonati (resterebbero S16 con armi `test:*` e i test unitari). Serve una sonda per trovare
   una geometria che eserciti davvero quel ramo.
5. `run_variant_with_results` e le costanti `L1_SEED`/`L1_LAUNCHER`: restano o spariscono con T4.
6. Script di sonda storici e loro LEGGIMI (R-5).

---

## Appendice A — Diff completo (verificato applicabile a `85101083` con `git apply --check`; provato sulla copia, §1.6)

```diff
--- a/Code/Dynamic_War_Manager/Source/Logic/Engagement_Resolver.py
+++ b/Code/Dynamic_War_Manager/Source/Logic/Engagement_Resolver.py
@@ -61,10 +61,10 @@
    gia' rilevato il lanciatore' vale solo per un rilevamento nel passaggio che contiene il lancio. Rilevamento per asset; tempo di volo
    dell'intercettore e RCS del colpo non modellati. Un colpo con tempo di volo nullo non si
    intercetta mai.
-   Con `BI_AD_TARGET_RULE` acceso (SPENTO di default, Proposta_Bersagli_Intercettabili_Difesa_Aerea.md)
-   un intercettore ferma un colpo solo se il suo dominio ('land' | 'naval') e' fra gli
-   `intercept_domains` della ShotSpec (None = non dichiarato: nessun vincolo); il filtro e' prima di
-   L1 e R-INT, che non cambiano, e non estrae nulla.
+   Con `BI_AD_TARGET_RULE` acceso (di default dal 2026-12-01, prima spento;
+   Proposta_Bersagli_Intercettabili_Difesa_Aerea.md) un intercettore ferma un colpo solo se il suo
+   dominio ('land' | 'naval') e' fra gli `intercept_domains` della ShotSpec (None = non dichiarato:
+   nessun vincolo); il filtro e' prima di L1 e R-INT, che non cambiano, e non estrae nulla.
 5. **Danno per singolo colpo.** Ogni colpo superstite passa da
    `Damage_Model.build_damage_event` (che chiama `resolve_hit`), con un `draw` estratto
    qui dall'RNG iniettato. Nessuna reimplementazione del contratto del danno.
@@ -624,10 +624,12 @@
 D5_DWELL_TIME = True
 
 # Bersagli intercettabili (Proposta_Bersagli_Intercettabili_Difesa_Aerea.md), interruttore dedicato:
-#   * `BI_AD_TARGET_RULE` (SPENTO): un intercettore ferma un colpo solo se il suo dominio ('land' | 'naval') e' fra
-#     gli `intercept_domains` della ShotSpec (None = non dichiarato: nessun vincolo). Letto all'inizio di ogni run.
-#     Spento: nessun filtro, come prima. Nessuna estrazione in piu' ne' in ordine diverso in nessuno dei due stati.
-BI_AD_TARGET_RULE = False
+#   * `BI_AD_TARGET_RULE` (ACCESO dalla decisione dell'utente del 2026-12-01; prima spento): un intercettore ferma
+#     un colpo solo se il suo dominio ('land' | 'naval') e' fra gli `intercept_domains` della ShotSpec (None = non
+#     dichiarato: nessun vincolo). Letto all'inizio di ogni run. Spento: nessun filtro, come prima. Nessuna
+#     estrazione in piu' ne' in ordine diverso in nessuno dei due stati. Acceso di default dopo la sonda di
+#     accensione (7 esecuzioni cambiate su 1219, tutte S19AD: v. Rapporti/BI_Esecuzioni_Cambiate.md).
+BI_AD_TARGET_RULE = True
 
 # Quota nel volume d'ingaggio (Proposta_Allineamento_Volumi_DES_Pianificatore.md, VA), interruttore dedicato:
 #   * `VA_ENGAGEMENT_ALTITUDE_BAND` (SPENTO). Acceso: (1) la fire control che dichiara la keyword `altitudes`
--- a/Code/Dynamic_War_Manager/Source/Asset/Aircraft_Weapon_Data.py
+++ b/Code/Dynamic_War_Manager/Source/Asset/Aircraft_Weapon_Data.py
@@ -2112,7 +2112,7 @@
         },
     },
     # Campi per la regola dei bersagli intercettabili dalla difesa aerea (BI, blocco 1):
-    # 'munition_class', 'ad_detectable', 'diameter_mm', 'mass_kg'. Letti dal motore: 'munition_class' e 'ad_detectable' da `Fire_Control` (regola BI, interruttore spento di default); 'diameter_mm' e 'mass_kg' non ancora.
+    # 'munition_class', 'ad_detectable', 'diameter_mm', 'mass_kg'. Letti dal motore: 'munition_class' e 'ad_detectable' da `Fire_Control` (regola BI, interruttore acceso di default dal 2026-12-01); 'diameter_mm' e 'mass_kg' non ancora.
     # Piano: Analysis/Document/Proposta_Bersagli_Intercettabili_Difesa_Aerea.md (§5.2);
     # valori e fonti: Analysis/Document/Proposta_Dati_Bersagli_Intercettabili.md (§10.2).
     # Sono stime di progetto [S] su dati di fonti aperte, non dati tarati: lunghezza esclusa dal metro.
--- a/Code/Dynamic_War_Manager/Source/Asset/Ship_Weapon_Data.py
+++ b/Code/Dynamic_War_Manager/Source/Asset/Ship_Weapon_Data.py
@@ -1236,7 +1236,7 @@
 
     # ─────────────────────────────────────────────────────────────────────────
     # Campi per la regola dei bersagli intercettabili dalla difesa aerea (BI, blocco 1):
-    # 'munition_class', 'ad_detectable', 'diameter_mm', 'mass_kg'. Letti dal motore: 'munition_class' e 'ad_detectable' da `Fire_Control` (regola BI, interruttore spento di default); 'diameter_mm' e 'mass_kg' non ancora.
+    # 'munition_class', 'ad_detectable', 'diameter_mm', 'mass_kg'. Letti dal motore: 'munition_class' e 'ad_detectable' da `Fire_Control` (regola BI, interruttore acceso di default dal 2026-12-01); 'diameter_mm' e 'mass_kg' non ancora.
     # Piano: Analysis/Document/Proposta_Bersagli_Intercettabili_Difesa_Aerea.md (§5.2);
     # valori e fonti: Analysis/Document/Proposta_Dati_Bersagli_Intercettabili.md (§10.2).
     # Sono stime di progetto [S] su dati di fonti aperte, non dati tarati: lunghezza esclusa dal metro.
--- a/Code/Dynamic_War_Manager/Source/Test/Test_Engagement_Resolver.py
+++ b/Code/Dynamic_War_Manager/Source/Test/Test_Engagement_Resolver.py
@@ -4948,8 +4948,9 @@
             return ER.resolve_engagement(blue, red, windows, _always(spec), self.rng,
                                          legs=legs, reaction_profile_for=_profiles({}, default=(2.0, 1.0)))
 
-    def test_switch_is_off_by_default(self):
-        self.assertIs(ER.BI_AD_TARGET_RULE, False)
+    def test_switch_is_on_by_default(self):
+        """Acceso di default dal 2026-12-01 (Proposta_BI_Accensione.md); gli altri test fissano lo stato con `rule`."""
+        self.assertIs(ER.BI_AD_TARGET_RULE, True)
 
     def test_switch_off_empty_domains_are_stopped_as_before(self):
         result = self._run(frozenset(), rule=False)
--- a/Code/Dynamic_War_Manager/Source/Test/Test_Session_Scenarios_S19_Air_Defence.py
+++ b/Code/Dynamic_War_Manager/Source/Test/Test_Session_Scenarios_S19_Air_Defence.py
@@ -11,15 +11,21 @@
     regola precedente eliminati con Proposta_L1_Pulizia_Interruttore.md): se il lanciatore spara da dentro la zona
     dell'arma e l'intercettore puo' gia' colpirlo, e' un bersaglio: le sue salve non si intercettano. Un lanciatore
     dentro la zona ma non ancora rilevato non e' un bersaglio: i suoi colpi si intercettano.
-    Il Tor arretrato (lancio a ~15-19 km, fuori dai suoi 12 km) intercetta; col Tor avanzato e
+    A BI spenta il Tor arretrato (lancio a ~15-19 km, fuori dai suoi 12 km) intercetta; col Tor avanzato e
     gli A-10C che attaccano solo i BMP-2, i lanci partono a ~9,5 km dal Tor (dentro): il Tor spara
     ai lanciatori e intercetta solo i colpi di quelli che non aveva ancora rilevato al lancio.
+  * **BI** (Proposta_Bersagli_Intercettabili_Difesa_Aerea.md; `Engagement_Resolver.BI_AD_TARGET_RULE` acceso di
+    default dal 2026-12-01, Proposta_BI_Accensione.md): un Maverick (classe 'tactical', `ad_detectable` False) non e'
+    un bersaglio di una difesa terrestre. Nelle sessioni della fotografia (`TestS19AirDefenceAllocation`, stato di
+    default) il Tor non ferma nessun Maverick e spende i missili sugli A-10C (regole L2/L3). I casi in cui il Tor
+    intercetta i Maverick (Tor arretrato; seme S19-4 della regola L) sono verificati a BI spenta, con l'interruttore
+    fissato da `patch.object`, in `TestS19AdTargetRule` (fuori dalla fotografia), finche' l'interruttore esiste.
 
 Misura del 2026-09-28 (passo 3): nel secondo caso il motore rispettava GIA' la regola per
 tempistica, non per costruzione: il lanciatore entra nei 12 km prima che i suoi Maverick
 arrivino, e il Tor spende gli 8 missili su di lui. Con la regola rivista l'unico seme in cui cambia l'esito
-e' `S19-4` (`cas1` lancia prima di essere rilevato: il Tor intercetta 2 colpi), verificato qui
-(`TestS19AirDefenceAllocation`, test sul seme S19-4). Il caso a geometria controllata (intercettore con scorta
+e' `S19-4` (`cas1` lancia prima di essere rilevato: a BI spenta il Tor intercetta 2 colpi), verificato a BI spenta
+in `TestS19AdTargetRule` (test sul seme S19-4). Il caso a geometria controllata (intercettore con scorta
 in avanzo e lancio da dentro la zona) e' nei test unitari del risolutore:
 Test_Engagement_Resolver.TestL1ImmediateTarget.
 
@@ -100,6 +106,28 @@
     return red, cas, outcome
 
 
+def run_variant_with_results(session_id: str, defence_model: str, defence_x: float, defence_y: float,
+                             attackers: int, points, targets_ifv_only: bool = False):
+    """`run_variant` con i risultati del risolutore (salve, rilevamenti, intercettazioni) catturati senza alterarli,
+    come in `TestS19AirDefenceAllocation.setUpClass`: `((red, cas, outcome), [EngagementResult, ...])`."""
+    captured = []
+    original = ER.resolve_engagement
+
+    def spy(*args, **kwargs):
+        result = original(*args, **kwargs)
+
+        if result is not None:
+            captured.append(result)
+
+        return result
+
+    with patch.object(ER, 'resolve_engagement', side_effect=spy):
+        run = run_variant(session_id, defence_model, defence_x, defence_y, attackers, points,
+                          targets_ifv_only=targets_ifv_only)
+
+    return run, captured
+
+
 def launch_distances(cas, outcome, defence_x: float, defence_y: float):
     """Distanza orizzontale [m] fra ogni lancio di Maverick e la difesa: sulla rotta rettilinea
     di sorvolo l'A-10C e' a x = x0 + v t (velocita' nominale del registro, y costante)."""
@@ -128,10 +156,6 @@
 
     SEEDS = _seeds('S19', 6)
     AD = 'Red-Line/ad0'
-    # Regola L1 (rivista il 2026-11-24): il seme in cui il lanciatore spara da dentro la zona del Tor prima di essere
-    # rilevato (misure della Proposta di revisione: lanci a ~163 e ~164 s, rilevamento a ~184 s).
-    L1_SEED = 'S19-4'
-    L1_LAUNCHER = 'Blue-CAS/cas1'
 
     @classmethod
     def setUpClass(cls):
@@ -211,20 +235,22 @@
                 self.assertEqual(F.force_outcome(outcome, 'Red-Line').outcome, 'destroyed')
                 self.assertTrue(red.assets[self.AD].is_destroyed())
 
-    def test_rear_tor_intercepts_standoff_launches(self):
-        """Tor arretrato: i Maverick partono fuori dai suoi 12 km, sono bersagli legittimi (L1)."""
-        self.assertGreater(sum(_interceptions(o, self.AD) for _, _, o in self.tor_rear), 0)
-
+    def test_rear_tor_does_not_intercept_mavericks(self):
+        """Tor arretrato, BI accesa (default dal 2026-12-01): i Maverick partono fuori dai suoi 12 km (la regola L1 non
+        li escluderebbe) ma non sono bersagli di una difesa terrestre (classe 'tactical', `ad_detectable` False): in
+        ogni seme il Tor non ne ferma nessuno e spara agli A-10C (regole L2/L3). A BI spenta li intercetta:
+        TestS19AdTargetRule.test_switch_off_the_tor_intercepts_mavericks."""
         for _, cas, outcome in self.tor_rear:
-            self.assertTrue(all(d > TOR_ZONE_M for d in launch_distances(cas, outcome, TOR_REAR_X, 300.0)))
-            for event in outcome.interception_events:
-                with self.subTest(asset=event.asset_id):
-                    self.assertEqual((event.asset_id, event.weapon), (self.AD, '9M331-SAM'))
+            with self.subTest(session=outcome.session_id if hasattr(outcome, 'session_id') else None):
+                self.assertTrue(all(d > TOR_ZONE_M for d in launch_distances(cas, outcome, TOR_REAR_X, 300.0)))
+                self.assertEqual(_interceptions(outcome, self.AD), 0)
+                self.assertGreater(_rounds_fired(outcome, self.AD), 0)
 
     def test_forward_tor_engages_launchers_and_intercepts_only_unseen_ones(self):
         """Regola L (rivista il 2026-11-24): lanci da DENTRO i 12 km del Tor; il Tor spara ai lanciatori in ogni
         seme e intercetta solo colpi di lanciatori che non aveva rilevato al lancio (bersaglio immediato = rilevato
-        e a portata)."""
+        e a portata). Con la BI accesa (default dal 2026-12-01) il Tor non ferma nessun Maverick: la parte sulle
+        intercettazioni e' vera a vuoto; il caso non vuoto (seme S19-4, BI spenta) e' in TestS19AdTargetRule."""
         inside = 0
 
         for (red, cas, outcome), results in zip(self.tor_forward, self.tor_forward_results):
@@ -251,37 +277,6 @@
 
         self.assertGreater(inside, 0)      # premessa: almeno un lancio da dentro la zona
 
-    def _tor_forward_of(self, seed):
-        """`(outcome, [EngagementResult, ...])` del Tor avanzato nel seme `seed` (le sessioni di `setUpClass`)."""
-        index = self.SEEDS.index(seed)
-        return self.tor_forward[index][2], self.tor_forward_results[index]
-
-    def test_premise_in_s19_4_the_launcher_fires_before_the_tor_sees_it(self):
-        """Premessa del test seguente: nel seme S19-4 `cas1` lancia AGM-65D prima che il Tor lo rilevi."""
-        _, results = self._tor_forward_of(self.L1_SEED)
-        launches = [s.t_launch for r in results for s in r.salvos
-                    if s.shooter_id == self.L1_LAUNCHER and s.spec.weapon == MAVERICK]
-        seen = [d.time for r in results for d in r.detections
-                if d.observer_id == self.AD and d.target_id == self.L1_LAUNCHER and d.detected]
-        self.assertTrue(launches)
-        self.assertTrue(not seen or min(seen) > min(launches))
-
-    def test_in_s19_4_the_tor_intercepts_the_launcher_it_had_not_seen(self):
-        """Regola L1 (rivista il 2026-11-24): `cas1` lancia da dentro i 12 km del Tor ma non e' un suo bersaglio
-        immediato (non ancora rilevato al lancio): il Tor ne intercetta i colpi. Con la regola del 2026-09-28, eliminata
-        (Proposta_L1_Pulizia_Interruttore.md), non li intercettava. Caso migrato da TestS19AdL1ImmediateTarget."""
-        outcome, results = self._tor_forward_of(self.L1_SEED)
-        self.assertGreater(_interceptions(outcome, self.AD), 0)
-
-        for result in results:
-            shooter_of = {s.salvo_id: s.shooter_id for s in result.salvos}
-
-            for event in result.interception_events:
-                if event.asset_id == self.AD:
-                    with self.subTest(time=event.time):
-                        self.assertTrue(any(shooter_of.get(salvo_id) == self.L1_LAUNCHER
-                                            for salvo_id in event.salvo_ids))
-
 
 class TestS19MissionRulesReplaceTheTestFilters(F.LoggerSilencer, unittest.TestCase):
     """F7a: le regole d'ingaggio di missione fanno cio' che facevano i filtri di test."""
@@ -322,22 +317,45 @@
 
 
 class TestS19AdTargetRule(F.LoggerSilencer, unittest.TestCase):
-    """BI (blocco 2, Proposta_Bersagli_Intercettabili_Difesa_Aerea.md): con la fire control dei registri e
-    `BI_AD_TARGET_RULE` acceso il Tor non ferma piu' i Maverick (classe 'tactical', `ad_detectable` False: non sono
-    bersagli di una difesa terrestre); spento li ferma come prima. Variante del Tor arretrato di S19AD, stessa sessione
-    della fotografia (`S19-0`); NON in `Scenario_Baseline` (i metodi di test non sono eseguiti dalla fotografia)."""
+    """BI (blocco 2, Proposta_Bersagli_Intercettabili_Difesa_Aerea.md; acceso di default dal 2026-12-01,
+    Proposta_BI_Accensione.md): con la fire control dei registri e `BI_AD_TARGET_RULE` acceso il Tor non ferma piu' i
+    Maverick (classe 'tactical', `ad_detectable` False: non sono bersagli di una difesa terrestre); spento li ferma come
+    prima. Entrambi gli stati sono fissati con `patch.object` attorno alle sessioni (il run legge l'interruttore alla
+    costruzione, `_EngagementRun.__init__`). Sessioni: il Tor arretrato di S19AD (`S19-0`, spento e acceso) e il Tor
+    avanzato nel seme della regola L1 rivista (`S19-4`, spento): a BI spenta sono gli unici casi di scenario con armi
+    dei registri in cui la L1 rivista lascia intercettare un Maverick. NON in `Scenario_Baseline` (la classe non e' in
+    `UNITS`; i metodi di test non sono eseguiti dalla fotografia)."""
 
     AD = 'Red-Line/ad0'
+    # Regola L1 (rivista il 2026-11-24): il seme in cui il lanciatore spara da dentro la zona del Tor prima di essere
+    # rilevato (misure della Proposta di revisione: lanci a ~163 e ~164 s, rilevamento a ~184 s).
+    L1_SEED = 'S19-4'
+    L1_LAUNCHER = 'Blue-CAS/cas1'
 
     @classmethod
     def setUpClass(cls):
         super().setUpClass()
-        cls.off = run_variant('S19-0', '9K331-Tor', TOR_REAR_X, 300.0, 4, OVERFLIGHT)
+
+        with patch.object(ER, 'BI_AD_TARGET_RULE', False):
+            cls.off = run_variant('S19-0', '9K331-Tor', TOR_REAR_X, 300.0, 4, OVERFLIGHT)
+            (_, _, cls.forward_off), cls.forward_off_results = run_variant_with_results(
+                cls.L1_SEED, '9K331-Tor', TOR_FORWARD_X, 300.0, 4, OVERFLIGHT, targets_ifv_only=True)
+
         with patch.object(ER, 'BI_AD_TARGET_RULE', True):
             cls.on = run_variant('S19-0', '9K331-Tor', TOR_REAR_X, 300.0, 4, OVERFLIGHT)
 
     def test_switch_off_the_tor_intercepts_mavericks(self):
-        self.assertGreater(_interceptions(self.off[2], self.AD), 0)
+        """Spento: il Tor arretrato ferma i Maverick, lanciati fuori dai suoi 12 km (la regola L1 non li esclude); ogni
+        intercettazione e' del Tor con il 9M331. Le stesse asserzioni erano su 6 semi in
+        `TestS19AirDefenceAllocation.test_rear_tor_intercepts_standoff_launches` (BI spenta di default fino al
+        2026-12-01); a BI spenta lo stesso Tor in altri 4 semi: S35 `land_tactical_off` (test 3 di S35)."""
+        _, cas, outcome = self.off
+        self.assertGreater(_interceptions(outcome, self.AD), 0)
+        self.assertTrue(all(d > TOR_ZONE_M for d in launch_distances(cas, outcome, TOR_REAR_X, 300.0)))
+
+        for event in outcome.interception_events:
+            with self.subTest(time=event.time):
+                self.assertEqual((event.asset_id, event.weapon), (self.AD, '9M331-SAM'))
 
     def test_switch_on_the_tor_never_intercepts_mavericks(self):
         _, cas, outcome = self.on
@@ -345,6 +363,33 @@
         self.assertEqual(_interceptions(outcome, self.AD), 0)
         self.assertEqual(outcome.interception_events, ())
 
+    def test_premise_in_s19_4_the_launcher_fires_before_the_tor_sees_it(self):
+        """Premessa del test seguente (BI spenta, Tor avanzato): nel seme S19-4 `cas1` lancia AGM-65D prima che il Tor
+        lo rilevi."""
+        launches = [s.t_launch for r in self.forward_off_results for s in r.salvos
+                    if s.shooter_id == self.L1_LAUNCHER and s.spec.weapon == MAVERICK]
+        seen = [d.time for r in self.forward_off_results for d in r.detections
+                if d.observer_id == self.AD and d.target_id == self.L1_LAUNCHER and d.detected]
+        self.assertTrue(launches)
+        self.assertTrue(not seen or min(seen) > min(launches))
+
+    def test_in_s19_4_the_tor_intercepts_the_launcher_it_had_not_seen(self):
+        """Regola L1 (rivista il 2026-11-24), a BI spenta: `cas1` lancia da dentro i 12 km del Tor ma non e' un suo
+        bersaglio immediato (non ancora rilevato al lancio): il Tor ne intercetta i colpi. Con la regola del 2026-09-28,
+        eliminata (Proposta_L1_Pulizia_Interruttore.md), non li intercettava; con la BI accesa (default) i Maverick non
+        sono bersagli del Tor e non ne ferma nessuno (fotografia, `S19AD/S19-4/tor_forward_ifv_only`). Caso migrato da
+        TestS19AirDefenceAllocation (Proposta_BI_Accensione.md)."""
+        self.assertGreater(_interceptions(self.forward_off, self.AD), 0)
+
+        for result in self.forward_off_results:
+            shooter_of = {s.salvo_id: s.shooter_id for s in result.salvos}
+
+            for event in result.interception_events:
+                if event.asset_id == self.AD:
+                    with self.subTest(time=event.time):
+                        self.assertTrue(any(shooter_of.get(salvo_id) == self.L1_LAUNCHER
+                                            for salvo_id in event.salvo_ids))
+
 
 if __name__ == '__main__':
     unittest.main()
--- a/Code/Dynamic_War_Manager/Source/Test/Test_Session_Scenarios_S35.py
+++ b/Code/Dynamic_War_Manager/Source/Test/Test_Session_Scenarios_S35.py
@@ -1,10 +1,11 @@
 """Scenario S35 del motore di sessioni virtuali: quali colpi una difesa aerea puo' considerare bersagli (BI).
 
 Riproduzione di `Analysis/Document/Proposta_Bersagli_Intercettabili_Difesa_Aerea.md` (blocco 3, decisioni BI-1..BI-12
-del 2026-11-07 e P-1..P-7 del 2026-11-08). Con l'interruttore `Engagement_Resolver.BI_AD_TARGET_RULE` acceso un
-intercettore ferma un colpo solo se il suo dominio ('land' | 'naval') e' fra gli `intercept_domains` della ShotSpec
-(dichiarati dalla fire control dei registri); spento, nessun filtro, come prima. Esito QUALITATIVO (relazioni fra
-varianti), mai un numero calibrato.
+del 2026-11-07 e P-1..P-7 del 2026-11-08). Con l'interruttore `Engagement_Resolver.BI_AD_TARGET_RULE` acceso (di
+default dal 2026-12-01, prima spento: Proposta_BI_Accensione.md) un intercettore ferma un colpo solo se il suo dominio
+('land' | 'naval') e' fra gli `intercept_domains` della ShotSpec (dichiarati dalla fire control dei registri); spento,
+nessun filtro, come prima. Ogni variante fissa l'interruttore da se' (`run_variant`): il default non cambia S35. Esito
+QUALITATIVO (relazioni fra varianti), mai un numero calibrato.
 
 ## S35-ADTGT (`TestS35AirDefenceTargets`)
 
--- a/Code/Dynamic_War_Manager/Source/Test/Scenario_Baseline.py
+++ b/Code/Dynamic_War_Manager/Source/Test/Scenario_Baseline.py
@@ -185,10 +185,13 @@
 
 ## Bersagli intercettabili dopo la BI
 
-La BI (`Engagement_Resolver.BI_AD_TARGET_RULE`, SPENTO; `ShotSpec.intercept_domains` dichiarati dalla fire control
-dei registri, `Proposta_Bersagli_Intercettabili_Difesa_Aerea.md`) non cambia le esecuzioni esistenti (interruttore
-spento). Aggiunge in coda l'unita' S35-ADTGT (8 varianti, 4 seed): 32 esecuzioni nuove; nessuna voce nuova nel
-riassunto.
+La BI (`Engagement_Resolver.BI_AD_TARGET_RULE`, ora ACCESO di default, prima spento; `ShotSpec.intercept_domains`
+dichiarati dalla fire control dei registri, `Proposta_Bersagli_Intercettabili_Difesa_Aerea.md`) aggiunge in coda
+l'unita' S35-ADTGT (8 varianti, 4 seed; ogni variante fissa da se' l'interruttore): 32 esecuzioni nuove; nessuna voce
+nuova nel riassunto. A interruttore spento non cambiava le esecuzioni esistenti; l'accensione del 2026-12-01
+(`Proposta_BI_Accensione.md`, sonda in `Rapporti/BI_Esecuzioni_Cambiate.md`) cambia 7 esecuzioni, tutte S19AD: le 6
+`tor_rear` (il Tor non ferma piu' i Maverick e spara agli A-10C) e `S19-4/tor_forward_ifv_only` (i 2 Maverick che il
+Tor fermava arrivano al danno).
 
 ## Quota nel volume d'ingaggio (VA)
 
```
