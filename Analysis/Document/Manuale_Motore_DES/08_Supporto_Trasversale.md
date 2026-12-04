# Capitolo 7 — Moduli di supporto trasversali

> **Aggiornamento 2026-12-04 (regola VA accesa di default; codice `5140d5e8`).** Tocca questo capitolo un solo punto di §7.7: l'estensione `altitudes` della `fire_control` è ora passata dal risolutore **di default** (`VA_ENGAGEMENT_ALTITUDE_BAND = True`, `Logic/Engagement_Resolver.py:638`, `Proposta_VA_Accensione.md`). Nessun modulo di questo capitolo cambia codice (l'accensione aggiunge solo una riga al docstring di `Logic/Fire_Control.py`, `:95`); la fire control di riferimento degli scenari continua a non dichiarare `altitudes` e quindi non è toccata dalla regola.

> **Aggiornamento 2026-11-25 (pulizia L1; codice `bbaa61c1`).** Toccano questo capitolo due punti di §7.5/§7.6: l'esclusione per salva degli intercettori (`salvo_interception_capacity`) descrive ora la sola regola L1 rivista, senza interruttore (`L1_IMMEDIATE_TARGET_RULE` e la regola del 2026-09-28 sono eliminati: capitolo 4 §4.24), e `Mobile.interceptor_envelopes` è consumata dal risolutore sempre; `Mobile.air_defense_volume` **non è più letto dal risolutore** e resta per pianificatore di rotta, blocchi e riepiloghi. I `:riga` verificati sono quelli di `Engagement_Resolver.py` citati in questi due punti.
>
> **Aggiornamento 2026-11-18 (DW-9 rivista e D-5 accesa di default; codice `a99bb3d4`).** Toccano questo capitolo due punti. (1) **§7.12, dati**: `dwell_time_s` e la chiave documentale `search_model` non sono più nei soli 10 EWR ma in **53 modelli** dei tre registri (`Vehicle_Data`, `Ship_Data`, `Aircraft_Data`: SAM/AAA, TVD e vista, EWR, navi, AWACS; 3 record senza valore, aerei non AWACS esclusi), e i 10 EWR sono riallineati a una regola sola (P-37 e 1L13 14,1; AMES Type 7 30; P-14 17,3; P-12 resta 6 s): elenco e regole in capitolo 4 §4.36. (2) **§7.8, metrica del pianificatore**: poiché `Engagement_Resolver.D5_DWELL_TIME` è **`True` di default dal 2026-11-18**, `compute_detection_metrics` applica la permanenza D-5 **per ogni minaccia il cui sensore dichiara un dwell** (non più solo per gli EWR e solo con l'interruttore acceso a mano); a interruttore spento le metriche sono quelle di prima. `Air_Route_Manager.py` **non è cambiato** (`:1098-1212`, `:1132` invariati). I `:riga` a `Asset/Vehicle_Data.py` e agli altri registri di §7.12 sono sfasati dalle aggiunte della DW-9 (`git diff --numstat a389cadb a99bb3d4`: `Vehicle_Data` +159/−26 righe, `Ship_Data` +97, `Aircraft_Data` +12): quelli nuovi sono verificati a `a99bb3d4`.
> **Aggiornamento 2026-11-13 (D-5, BI, VA, FP; codice `a389cadb`).** Toccano questo capitolo solo tre punti, tutti **dati o metriche** (le regole sono nel capitolo 4 §4.35-§4.37): (1) **§7.8**, le metriche di rilevamento del pianificatore replicano la legge di permanenza D-5 quando `Engagement_Resolver.D5_DWELL_TIME` è acceso (blocco B della D-5, `effb0dcf`: `Logic/Air_Route_Manager.py`, 71 righe toccate
> rispetto a `f33902ba`; i riferimenti `:riga` della §7.8 a `Air_Route_Manager.py`, che erano a `efa8f353`, **sono stati ricalcolati il 2026-11-13**: `compute_detection_metrics` da `:1081-1150` a `:1098-1211`); il paragrafo «Fuori perimetro» che dava la D-5 opzione 2 come non fatta è corretto. (2) **§7.12**, voci nuove di dati: `dwell_time_s` dei 10 radar EWR (D-5) con i due lettori di `Mobile`,
> i quattro campi dei 52 `MISSILES_ASM` per la BI, e il fatto che la VA non ha dati nuovi (usa campi già presenti nei registri). (3) La `fire_control` e la `ShotSpec` (§7.7) guadagnano l'estensione `altitudes` e i tre campi di quota (capitolo 4 §4.4). **Nessun interruttore nuovo in questo capitolo.** Il pianificatore **non** cambia per la FP (decisione FP-9 (a); limite nel capitolo 9).
>
> **Ricalcolo dei `:riga` del 2026-11-13.** Rispetto al codice di `efa8f353` (base dei riferimenti scritti il 2026-11-04/05) sono stati ricalcolati: `Asset/Mobile.py` (+1 da `:10`, `import math` della D-5; +22 oltre `:1569`), `Asset/Vehicle_Data.py` (aggiunte della BI e della D-5 oltre `:4658`), `Asset/Aircraft_Weapon_Data.py` (+174 righe, BI), `Logic/Air_Route_Manager.py` (D-5 blocco B), e, a `f009eb43`, `Logic/Engagement_Resolver.py` e `Logic/Fire_Control.py` (D-5, BI, VA, FP). Per ogni riferimento si è controllato che il testo della riga prima e dopo sia identico. Due riferimenti della §7.4 a `weather_detection_factor_fn` e `meteo_detection_factor` (`:842-856`, `:859-868`) erano già sbagliati a `f009eb43` (ER non ha mai avuto quelle funzioni a quelle righe) e sono stati portati a `Logic/Engagement_Resolver.py:1415-1429` e `:1432-1441`. **Non riletto per intero contro il codice**: verificati i riferimenti di riga, i punti toccati dalla D-5/BI/VA/FP e due conteggi (10 voci `dwell_time_s` in `Vehicle_Data.py`; 44 + 8 voci `munition_class` nei registri aerei e navali, per conta delle occorrenze); **non ricontrollati** i 32 `True`/20 `False` di `ad_detectable` e i 15 EWR.
>
> **Aggiornamento 2026-11-05 (codice `efa8f353`, blocco C della D-4b: siti EWR fissi; manuale riverificato a `f33902ba`).** Sette radar di installazione fissa nel registro `Vehicle_Data` come `Vehicle` **immobile**, con il marcatore `fixed_site` (§7.12, voce «Siti EWR fissi»): gli EWR del registro sono ora **15** e il registro **79 record**. Dati e un marcatore che nessuna regola legge,
> **nessuna regola nuova e nessun interruttore**; fotografia invariata (1009 identiche). Cambiano in questo capitolo: §7.4 e §7.12 (riferimenti `Vehicle_Data.py` ricalcolati: +7 dopo la riga 109, +27 per i record EWR del nucleo) e §7.8 (testo sull'altezza d'antenna; **riferimenti a `Logic/Air_Route_Manager.py` aumentati di 4 dalla riga 657**: +3 per il commit `ed8d0fa3`, solo commenti
> e docstring, del 2026-11-05 mattina, **che il manuale del 2026-11-04 non registrava**, e +1 per `efa8f353`, solo commento). Nessun codice del motore o del pianificatore cambia. **Suite e confronto non rieseguiti per questo aggiornamento** (`Ran 4757`, `OK (skipped=7)`, 1009 identiche: numeri verificati dalla sessione principale).
>
> **Aggiornamento 2026-11-04 (codice `37816355` D-4c e `cbc75634` D-4b; manuale riverificato a `b171f6a5`).** Due modifiche toccano moduli di questo capitolo e i registri che esso cita:
> (1) **D-4c, sensore visivo di ripiego**: `Asset/Mobile.py` (terzo sensore `visual` in `DETECTION_SENSORS`, interruttore `D4C_VISUAL_SENSOR`, v. capitolo 3 §3.5), `Logic/Air_Route_Manager.py`
> (fattore di raggio terrestre `visual` e ciclo `('radar', 'TVD', 'visual')`, §7.8) e `Asset/Vehicle_Data.py` (campo `visual` di ZSU-57-2 e M163-VADS); (2) **D-4b, radar EWR del nucleo**: otto record
> nuovi in `Asset/Vehicle_Data.py` e un'esclusione della categoria EWR dalla normalizzazione **globale** del combat score (§7.12). **Dati e un interruttore, nessuna regola nuova del DES**: la
> fotografia non cambia per le 989 esecuzioni preesistenti (D-4c aggiunge 20 esecuzioni nuove, S31-VISUAL; D-4b nessuna: 1009 identiche, capitolo 8 §8.13). Cambiano i riferimenti `:riga` a
> `Logic/Air_Route_Manager.py` di questo capitolo (+2 dalla riga 647, +4 dalla 758; ricalcolati nella §7.8) e quelli a `Asset/Mobile.py` (+11 fra le righe 98 e 1580). Nella §7.6 sono stati ricalcolati solo i riferimenti **con percorso
> esplicito** (`Mobile.py:194`, `:358`, `:1059-1129`, `:230-269`, e `:1131-1143` in §7.5); i riferimenti **brevi** della stessa sezione a `Mobile.py` (per esempio `:860-904`, `:751-758`, `:962-971`, `:973-988`) **non sono stati ricalcolati**:
> vanno letti con +11. Ricalcolati con lo stesso criterio i riferimenti espliciti a `Mobile.py` nei capitoli 3, 4 e 5 (file `04`-`06`) e nell'atlante (`11b`, una riga). Non toccati dai due commit: `Block/Military.py`, `Context/*`, `Asset/Aircraft*`.
>
> **Aggiornato a `fa5fbf1e` (2026-10-23, fase F8).** I moduli di supporto elencati sotto **non cambiano** (`git diff dcedc541..HEAD -- Code` non
> li tocca: `Utility/Session_Rng.py`, `Context/Doctrine.py`, `Context/Reaction_Profile.py`, `Block/Military.py`, `Asset/Mobile.py`,
> `Asset/Aircraft.py`, ...). Cambiano due moduli di *dati e persistenza* che questo capitolo non descriveva e che qui trovano la nuova **§7.13**:
> `Context/Context.py` (le cinque tabelle dei tempi di turnaround e riparazione, dalla ricerca F8-R, `:1013-1038`) e `Context/Campaign_State.py`
> (`restore_position`, `add_ledger`/`get_ledger`). Nessun punto di iniezione nuovo per `run_session` (§7.7): il registro di campagna non è un ingresso del
> motore, che non lo legge mai. I riferimenti `:riga` ai moduli citati sono ricalcolati su `fa5fbf1e`.
>
> **Verificato a `dcedc541` (2026-10-20).** Dei moduli di questo capitolo (elenco sotto) **nessuno è cambiato da `a784a9e7`**
> (`git diff a784a9e7 HEAD` non li tocca); cambiano soltanto i moduli *citati* da questo capitolo, di cui i riferimenti
> `:riga` sono ricalcolati: `Logic/Engagement_Resolver.py`, `Logic/Session_Simulator.py`, `Logic/Fire_Control.py`,
> `Logic/Mission_Adapter.py`. Novità della fase F7 che toccano questo capitolo: la `fire_control` può essere avvolta da un
> involucro che applica la politica d'armi per tipo di missione (§7.7), un ingresso in più del risolutore ricavato dalle
> missioni (`target_rules`, §7.7) e un dato di registro corretto (`self_escort_capability` dei loadout A-10C, §7.12).
>
> *Verifica a `a784a9e7` (2026-10-18).* Dei moduli di questo capitolo (`Utility/Session_Rng.py`,
> `Context/Doctrine.py`, `Context/Reaction_Profile.py`, `Block/Military.py`, `Asset/Mobile.py`,
> `Asset/Weapon_Stores.py`, `Context/Air_Defense_Efficacy.py`, `Asset/Aircraft_Rwr_Data.py`,
> `Logic/Air_Route_Manager.py`, `Logic/Weapon_Delivery.py`) **nessuno è cambiato** da `84a47670` (`git diff` non li
> tocca): i loro riferimenti `:riga` sono quelli di prima. **Cambia `Asset/Aircraft.py`**, ma solo con un metodo nuovo
> (`emergency_fuel_flow`, 31 righe inserite alla riga 391, G1): i riferimenti `:riga` a questo file in §7.6 sono
> precedenti all'inserzione e restano validi. Cambiano i riferimenti a `Logic/Engagement_Resolver.py` e a
> `Logic/Session_Simulator.py` (ricalcolati) e i paragrafi sul carburante (§7.6, dati per la riserva di disimpegno) e
> sui punti di iniezione (§7.7: gli ingressi che la sessione ricava dalle missioni sono ora tre).
> (Aggiornamento precedente, a `84a47670`: la F4 aveva aggiunto un'estensione facoltativa al protocollo di
> `fire_control` — `target_grounded` — e due ingressi del risolutore ricavati dalle missioni, `coordination_of` e
> `grounded`.)

## 7.1 `Utility/Session_Rng.py` — l'unica sorgente di casualità

Disciplina trasversale a tutto il motore (`Utility/Session_Rng.py:1-9`): "RNG di sessione
seedato da (session_id, mission_id, event_id, contatore). Ogni estrazione stocastica passa da
lì. L'ordine di risoluzione degli eventi fa parte del contratto — salvare solo il seed non
basta, perché un PRNG riproduce la stessa sequenza solo a parità di ordine delle chiamate."

### Contratto (`:14-30`)

1. **Seed = funzione pura della chiave** `(session_id, mission_id, event_id, counter)`, tutti
   valori di dominio (mai un id del simulatore).
2. **Stabile fra processi, macchine e versioni di Python**: niente `hash()` (randomizzato per
   processo via `PYTHONHASHSEED`, non garantito fra versioni). Si usa **SHA-256** su una codifica
   canonica JSON (con i tipi preservati: `"1"` e `1` sono chiavi diverse, `None` è distinto da
   `"None"`), troncato a `SEED_BITS = 64` bit (`session_seed`, `:70-102`). `random.Random(int)` è
   a sua volta stabile: il seeding da intero e il Mersenne Twister di `random()` non dipendono da
   hash di processo.
3. **Una chiave, uno stream**: ogni valore di `counter` apre uno stream diverso — un evento che
   deve fare più estrazioni indipendenti da un altro evento usa un `counter` diverso. Dentro uno
   stream, l'ordine delle estrazioni resta parte del contratto (es. quello di
   `Engagement_Resolver`, capitolo 4 §4.11).
4. **Mai `random` di modulo**: ogni funzione restituisce un'istanza esplicita.

`SEED_SCHEME = 'warfare-model/session-rng/v1'` (`:48-51`) entra nell'hash: un cambio futuro della
codifica canonica produce seed diversi **in modo dichiarato**, invece di riprodurre in silenzio
sequenze diverse sotto la stessa etichetta.

`session_rng(session_id, mission_id=None, event_id=None, counter=0) -> random.Random`
(`:105-113`) è la funzione consumata direttamente da `SessionOrder.rng(...)` (capitolo 2, §2.2) e
da `Session_Simulator.run_session` (capitolo 6, §6.4). Ogni chiamata restituisce un'istanza
**nuova** posizionata all'inizio dello stream.

## 7.2 `Context/Doctrine.py` — soglie di disingaggio (P1 + R2), soglia di rottura stocastica, dottrina di tiro

`Context/Doctrine.py` (397 righe a `533cd1f5`, 271 modificate dal 2026-09-29) custodisce la **dottrina di
lato**: parametri di bilanciamento, non una costante del risolutore, non un parametro di sessione, non una
proprietà del singolo asset, valutati **per forza intera** (`Context/Doctrine.py:60-68`). Due blocchi,
oltre ai pesi di priorità di targeting (`:13-57`, usati da `Tactical_Evaluation`, fuori dal motore).

### Soglie di disingaggio: erosion e shock (`:60-85`)

- `'erosion'` — frazione **cumulata** dell'organico impegnato non più operativo: la forza si logora
  lentamente;
- `'shock'` — frazione persa in **un singolo impulso** (una sola salva risolta): la forza si rompe per un
  colpo improvviso anche se le perdite cumulate sono ancora sotto `erosion`.

Entrambe sono frazioni dell'**organico impegnato all'inizio dell'ingaggio** (non della forza superstite):
con lo stesso denominatore la perdita di una salva non può mai superare la perdita cumulata, quindi
`shock <= erosion` è un vincolo di coerenza verificato (`validate_disengagement_thresholds`,
`:231-278`) — altrimenti la soglia di shock non scatterebbe mai per prima e sarebbe un parametro morto.

**Dal 2026-09-29 queste due chiavi non sono più soglie fisse ma la mediana** della soglia di rottura
stocastica B(t) (decisioni D1-D9, `Analysis/Document/Proposta_Soglia_Rottura_Stocastica.md`; uso nel
risolutore: capitolo 4 §4.7 e §4.21). I parametri aggiuntivi (`:87-131`, **tutti facoltativi**;
`DISENGAGEMENT_OPTIONAL_KEYS`, `:158`):

| Chiave | Default di lato (`_DEFAULT_SIDE_DOCTRINE`, `:160-172`) | Valore neutro (`DISENGAGEMENT_NEUTRAL`, `:147-157`) | Vincolo (`_validate_optional`, `:197-228`) |
|---|---|---|---|
| `erosion` (mediana) | 0.30 | — (obbligatoria) | (0, 1]; 1 = ad oltranza |
| `shock` | 0.20 | — (obbligatoria) | (0, 1], `shock <= erosion` |
| `dispersion` (σ logit-normale) | 0.5 | 0.0 | ≥ 0 |
| `morale_weight` | 0.3 | 0.0 | [0, 1) |
| `force_ratio_exponent` | 0.5 | 0.0 | ≥ 0 |
| `force_ratio_bounds` | (0.6, 1.5) | (0.6, 1.5) | 0 < low ≤ 1 ≤ high |
| `air_force_ratio_scale` | 2.0 | 2.0 | > 0 |
| `unanswered_fire_weight` | 0.3 | 0.0 | [0, 1) |
| `defensive_posture_factor` | 1.2 | 1.0 | > 0 |
| `shock_min_losses` | 2 | 1 | intero ≥ 1 |
| `median_bounds` | (0.05, 0.95) | (0.05, 0.95) | 0 < low ≤ high < 1 |

Una tabella con le **sole** `erosion`/`shock` si comporta esattamente come le soglie fisse precedenti al
2026-09-29 (modalità deterministica: test e scenari "ad oltranza", `:110-113`); la tabella di default
(`DEFAULT_DISENGAGEMENT_THRESHOLDS`, `:174-178`) dichiara tutti i parametri, con **gli stessi valori per i
tre lati** — l'asimmetria dottrinale, se voluta, va dichiarata esplicitamente dal chiamante (v. wiki
`decisions/c2-hierarchy-design`), mai introdotta di nascosto da un default (`:128-131`).

### Valori di default — **STIMA DI PARTENZA DICHIARATA, non dati validati** (`:115-127`)

- `erosion = 0.30` — regola empirica diffusa nella letteratura militare per cui un'unità scesa sotto
  ~70% dell'organico non è più pienamente efficace in combattimento: un ordine di grandezza, non una
  misura;
- `shock = 0.20` — nessuna fonte: scelto solo per essere strettamente minore di `erosion`;
- `dispersion = 0.5` — deviazione standard ~0.10 attorno a 0.30, 90% delle soglie fra 0.16 e 0.49: le
  soglie di rottura storiche sono una distribuzione, non un valore (`:123-124`);
- gli altri sono stime dichiarate della proposta, senza fonte.

Da ricalibrare con il processo **ATCAL interno** (risolutore fine fatto girare offline), mai con numeri
da fonti non validate — in particolare **nessun coefficiente dei documenti Lanchester ingeriti**
(coerente con l'avvertimento metodologico permanente della wiki `decisions/virtual-session-engine-des`).

`get_disengagement_thresholds(side, thresholds=None) -> Optional[Dict]` (`:281-301`) restituisce una
**copia** della voce del lato (le chiavi facoltative assenti restano assenti), o `None` se il lato non ne
dichiara — è `Engagement_Resolver` a decidere la propria politica su `None` (combatte fino
all'annientamento, con un warning — tranne per i blocchi non-Military, v. capitolo 4 §4.7);
`disengagement_parameter(entry, key)` (`:304-312`) restituisce il valore dichiarato o quello neutro.

### Dottrina di tiro: saturazione e "due missili, poi guarda" (`:315-397`, 2026-09-29)

`DEFAULT_FIRE_DOCTRINE` (`:341-345`): per lato `kill_probability_threshold = 0.9` (decisione O3 dell'utente)
e `max_rounds_in_flight = 2` (la dottrina reale dei SAM *shoot-shoot-look*, decisione dell'utente); uso nel
risolutore: capitolo 4 §4.25. Un lato assente dalla tabella, o una chiave `None`, non ha la regola;
`validate_fire_doctrine` (`:348-383`) ammette soglia in (0, 1] e tetto intero ≥ 1; `get_fire_doctrine`
(`:386-397`) restituisce una copia con entrambe le chiavi (un lato sconosciuto dà `{chiave: None}`: dato
mancante, non errore).

## 7.3 `Context/Reaction_Profile.py` — RIV/VAL/COM/ATT

Salva la decomposizione a quattro fasi della "Strategia 1" bocciata come motore a tick
(capitolo 1, §1.1), qui come **parametri per tipo di sistema** che il risolutore usa per
schedulare eventi futuri, non per contare iterazioni
(`Context/Reaction_Profile.py:1-16`).

### Statuto dei numeri (`:18-37`) — leggere prima di usarli

**Sono documentati solo i totali** rilevazione → lancio (tabella §4.2 del documento di
architettura, con fonti in bibliografia): 9K33 Osa ~26 s, S-300P ~28 s, Tor da fermo 5-8 s,
Tor-M2 "short stop" 2-3 s, pilota umano 1-2 s, equipaggio carro ~31 s per bersaglio, IADS:
valutazione minaccia ~1 s, assegnazione arma-bersaglio poche centinaia di ms. Dove la fonte dà un
intervallo si usa il punto medio.

**La scomposizione nelle quattro fasi è una STIMA DICHIARATA**: VAL, COM e ATT prendono gli
ordini di grandezza citati nel testo della Strategia 1 (100 ms di valutazione macchina, 10 s per
un umano; 1 ms di comando automatico, 1 s per un equipaggio manuale; 0,1 s di brandeggio, 0,5 s
di sgancio missile), e **RIV è il residuo** fino al totale documentato. Il totale resta quindi
esattamente quello della fonte; la ripartizione no. Serve comunque, perché le degradazioni future
colpiscono una fase sola (meteo/notte/disturbo sulla RIV, addestramento sulla VAL).

Il risolutore consuma solo due grandezze derivate (`ReactionProfile`, `:81-140`):

- `total` = `detection + evaluation + command + actuation` — latenza del primo ingaggio;
- `refire_interval` = `evaluation + command + actuation` — fra una salva e la successiva contro
  un bersaglio già in traccia (la RIV non si ripete: la traccia è già stabilita).

Un `evaluation + command + actuation` non positivo è rifiutato (`__post_init__`, `:108-112`): un
intervallo di tiro nullo farebbe sparare un asset infinite volte nello stesso istante, e il
risolutore a eventi non terminerebbe.

### Tabella dei profili documentati (`REACTION_PROFILES`, `:165-199`)

| Chiave | Totale documentato | VAL | COM | ATT |
|---|---|---|---|---|
| `9A33-Osa` | 26.0 s | macchina (0.1s) | automatico (0.001s) | sgancio missile (0.5s) |
| `9K331-Tor` | 6.5 s (punto medio di 5-8 s) | macchina | automatico | sgancio missile |
| `9K331-Tor/short_stop` | 2.5 s (punto medio di 2-3 s) | macchina | automatico | sgancio missile |
| `S-300PS` | 28.0 s | IADS (1.0+0.3s) | automatico | sgancio missile |
| `pilot` | — (reazione umana 1-2s, punto medio 1.5s; RIV esclusa) | residuo | automatico | sgancio missile |
| `tank_crew` | 31.0 s (M1 gunnery, DTIC ADA217416) | umana (10s) | manuale (1s) | brandeggio (0.1s) |
| `default` (ripiego) | 31.0 s (il **più lento** dei totali documentati) | umana | manuale | brandeggio |

Il ripiego `default` è deliberatamente il più lento: "la mancanza di un dato non deve regalare
l'iniziativa" (`:193-196`, stessa logica della memoria
`feedback_no_visibility_low_priority` applicata alla latenza).

### `profile_for_asset(asset, skill=None) -> ReactionProfile` (`:260-306`)

Precedenza: (1) modello con profilo documentato (`REACTION_PROFILES[asset._model]`); (2)
`Aircraft` → `pilot`; (3) `Vehicle` SAM/AAA → fabbrica `_air_defense_profile` (riusa
`Air_Route_Manager.threat_reaction_times`, la stessa stima usata dalla pianificazione di rotta
per la stessa minaccia — evita due verità diverse sulla reattività dello stesso sito, `:238-257`);
(4) `Vehicle` con equipaggio (carri, corazzati, motorizzati, artiglieria) → `tank_crew`; (5) tutto
il resto (navi, EWR, classi non riconosciute) → `default`, con un log: nessuna fonte del progetto
documenta latenze navali.

`SKILL` (i livelli DCS Average/Good/High/Excellent) è previsto dalla roadmap come modulatore, ma
`SKILL_LATENCY_FACTOR` è **tutto a 1.0**: nessuna fonte del progetto dà un fattore per livello
(`:39-44`, `:201-203`).

## 7.4 Degradazione ambientale della Pd (meteo/notte)

Vive in `Logic/Engagement_Resolver.py` (non in `Reaction_Profile`), perché è un parametro della
legge di Pd (`Logic/Engagement_Resolver.py:563-575`, costanti; `:1375-1422`, `weather_detection_factor`):

```
factor = (NIGHT_DETECTION_FACTOR se notte) * (ADVERSE_WEATHER_DETECTION_FACTOR se avverso)
```

`NIGHT_DETECTION_FACTOR = 0.7`, `ADVERSE_WEATHER_DETECTION_FACTOR = 0.8` (notte + meteo avverso =
0.56). **STIMA DICHIARATA**, nessuna fonte del progetto la fornisce; da ricalibrare via ATCAL
interno.

`weather_detection_factor(conditions)` legge `conditions` nella forma di
`Meteo_Analysis.get_meteo_conditions` (`{'day', 'night', 'adverse_weather'}`).
`weather_detection_factor_fn(conditions)` (`Logic/Engagement_Resolver.py:1415-1429`) produce la callable `(observer, target) -> float`
richiesta da `resolve_engagement(detection_factor=...)`. `meteo_detection_factor(region_name,
date, time)` (`:1432-1441`) collega le due funzioni a `Logic/Meteo_Analysis.get_meteo_conditions` (oggi un
placeholder deterministico: nessuna casualità entra da qui). **Nessun codice di produzione passa questo fattore a `run_session`** (verificato sul codice a `fd2af921`: solo test e scenari lo fanno; capitolo 9 §9.1 «Fog-of-war reale»): di default il meteo **non** degrada la Pd.

**Limite noto, dichiarato** (`Logic/Engagement_Resolver.py:558-565`): il fattore è **unico per ogni sensore**. La finestra di
contatto porta solo la portata migliore fra radar, TVD e (dal 2026-11-04, D-4c) visivo (`Mobile.detection_range`, default =
massimo dei tre), e il risolutore non sa quale l'ha prodotta: non può quindi risparmiare
al radar la degradazione notturna che fisicamente non subisce. Il valore notturno è un
compromesso fra i sensori, **pesato verso il radar** (`Logic/Engagement_Resolver.py:555-567`). **Conseguenza della D-4c**: per ZSU-57-2 e M163-VADS, che hanno **solo** il sensore
visivo, di notte la portata di 6 km resta al fattore unico 0,7, mentre le fonti del dato dicono «tiro notturno impraticabile» (ZSU) e «solo tempo sereno» (entrambi): il visivo di notte è con ogni probabilità **sovrastimato** (per il M163 la capacità notturna è «limitata» e incerta, per la ZSU «impraticabile»: `Ricerca_Sensore_Visivo_ZSU57_M163_2026_10_29.md`, righe 36-37, 94-95; non rilette alla fonte primaria); i commenti dei record
dichiarano «notte/meteo NON modellati per sensore» (`Asset/Vehicle_Data.py:3728`). La correzione per sensore richiede che la finestra di contatto porti il sensore (capitolo 9, «La Pd non distingue radar da ottico»).

## 7.5 Le dimensioni militari di `Block/Military.py`

### `air_defense_power() -> float` (`Block/Military.py:613-650`)

È la dimensione che manca alla combat power: SAM, AAA e EWR valgono 0 nelle tabelle di efficacia
(`Context.GROUND_COMBAT_EFFICACY`) **per definizione**, perché quella misura fuoco e manovra
terra-terra, che loro non hanno — decisione Q3 della wiki
`decisions/virtual-session-engine-des`, confermata intenzionale. La loro potenza esiste, è di
natura diversa: `1 - Π(1 - danger_level_i)` sui `ThreatAA` costruiti dai volumi di difesa aerea
degli asset operativi ("almeno una delle difese è efficace"), saturante in [0,1], monotona nel
numero di siti. **Non è una combat power** e non è confrontabile con quella.

### `salvo_interceptors() -> List[Tuple[asset, canali]]` (`:652-715`)

Elenco degli asset del blocco che possono intercettare colpi in arrivo, ciascuno con i propri canali
(`engagement_channels('air')`, o `DEFAULT_INTERCEPTION_CHANNELS` se non dichiarato). È la base consumata dal
risolutore d'ingaggio (capitolo 4, §4.5) per popolare `_ForceState.interceptors`.

**Dal 2026-09-28 (regole D e F della proposta SAM, capitolo 4 §4.24)**:

- **Selezione**: `Vehicle` o `Ship` operativi con almeno un'arma **intercettrice** — il registro dichiara il
  task `Anti_Missile` (`Mobile.interceptor_capability()`, `Asset/Mobile.py:1131-1143`). Uno Strela-10 o uno
  Shilka pesano nella difesa aerea (`air_defense_power`, fuoco contro aerei) ma **non** intercettano
  munizioni. Per un asset senza dato di registro (modello ignoto, stub, `capability() is None`) vale la
  regola precedente: ogni asset per cui esiste una `ThreatAA`. Prima, "chi pesa nella difesa aerea" e "chi
  intercetta" erano per costruzione lo stesso insieme; oggi il secondo è un sottoinsieme del primo.
- **Ordine**: per `(rango F, id)`: prima gli intercettori a **soli cannoni** (scorta dedicata, si consuma per
  prima), poi quelli con missili (`Weapon_Stores.interceptor_rank`, `Asset/Weapon_Stores.py:242-249`). L'ordine
  di consumo delle scorte fa parte del contratto di riproducibilità.

### `salvo_interception_capacity() -> int` (`:717-771`)

```
capacita = Σ_i min(canali_i, scorta_i)
```

sugli asset di `salvo_interceptors()`. **STIMA DI PARTENZA DICHIARATA**: ogni canale intercetta
**un** colpo per salva (Pk dell'intercettore = 1 per canale — ipotesi ottimistica per la difesa,
primo candidato alla ricalibrazione). La formula non è cambiata dal 2026-09-26: cambia solo
**cosa** legge `scorta_i` (`asset.interceptor_stock`), ora una vista sulla scorta per arma per
chi la ha modellata (v. §7.6 e capitolo 4 §4.19). **Dal 2026-09-28 è un TETTO**, non il numero di colpi
fermabili: il risolutore esclude, salva per salva, gli intercettori per cui il lanciatore è un **bersaglio immediato dentro
la zona di una loro arma** (regola L1, la rivista, senza interruttore dal 2026-11-25: il lancio parte dal cilindro di almeno una loro arma
`Anti_Missile` **e** loro hanno già rilevato il lanciatore e possono già colpirlo; fino al 2026-11-24 erano esclusi
gli intercettori dentro il cui V_I era partito il lancio, regola eliminata) e quelli senza traccia o tempo
di reagire (R-INT), capitolo 4 §4.5 e §4.24. Nota: il
risolutore d'ingaggio **non chiama direttamente** questo metodo per calcolare la capacità durante la run
(ricalcola con `_capacity`, capitolo 4, §4.5, che replica la stessa formula sullo stato **ombra**, non
sull'asset reale) — questo metodo resta la funzione di lettura pubblica per chi consulta lo stato reale
fuori da un ingaggio in corso.

## 7.6 Munizioni e carburante su `Asset/Mobile.py` e `Asset/Aircraft.py`

### Munizioni offensive vs intercettori — scorta per modello d'arma (decisione A1/A3, 2026-09-26)

**Aggiornamento rispetto alla stesura iniziale**: fino al 2026-09-26 la scorta era **un
contatore scalare aggregato per asset** (`Mobile.ammunition`, decisione R3 del 2026-09-23), che
sommava armi eterogenee — la fire control sceglieva un'arma per nome, ma il risolutore scalava
sempre lo stesso scalare, indipendentemente da quale arma avesse davvero sparato (un A-10 con 4
Maverick a bordo ne lanciava 642, pagati dai colpi del cannone, v. capitolo 4 §4.19 per il
dettaglio del difetto e della correzione).

Lo stato primario è ora `Mobile._stores: Optional[Dict[str, int]]` = `{modello_arma: quantità}`
(`Asset/Mobile.py:358`, valore iniziale dal registro del modello, `stores_from_registry`,
`:860-904`); `ammunition`/`interceptor_stock` sono **viste calcolate** su di esso, con le regole
di contabilità in un modulo a parte, `Asset/Weapon_Stores.py` (funzioni pure, senza stato: v.
capitolo 4 §4.19 per il dettaglio delle "quattro forme della scorta" e della vista sugli
intercettori), condiviso con lo stato ombra del risolutore (`_Shadow`, capitolo 4 §4.10) perché
le due contabilità non possano divergere.

Due contatori **distinti per scopo** dal 2026-09-23: `Mobile.ammunition` (munizioni offensive,
proprietà a `:751-758`, setter `:760-784` che imposta un pool anonimo per chi forza la scorta a
mano) e `Mobile.interceptor_stock` (intercettazioni ancora possibili, proprietà a `:962-971`, setter `:973-988`).
Per i cannoni AA, `ROUNDS_PER_GUN_INTERCEPT = 100` (**STIMA DICHIARATA**, da ricalibrare,
definita in `Weapon_Stores.py` e re-esportata da `Mobile.py:194`) converte colpi fisici in
intercettazioni (uno Shilka da 2000 colpi → 20 intercettazioni, non 2000). Dal 2026-09-26, per
qualunque asset con armi AD modellate per arma, `interceptor_stock` è una **vista sulle voci AD**
di `stores`: un missile antiaereo lanciato offensivamente e lo stesso missile usato per
intercettare scalano la stessa voce del dizionario, per costruzione. **La vecchia regola del "SAM
puro" (`Mobile.interceptor_shares_ammunition`, che condivideva un intero pool solo per gli asset
a solo missile) è stata eliminata**: non serve più, perché la condivisione per arma copre già
ogni caso (M6-Linebacker, Arleigh Burke, ecc. — v. capitolo 4 §4.19). Senza vista attiva (pool
anonimo, o scorta impostata a mano col setter `interceptor_stock`, `:973-988`) resta il pool
anonimo di intercettori, distinto dalle munizioni come prima del 2026-09-26.

`Mobile.consume_ammunition(rounds, weapon=None)` (`:790-815`) e
`Mobile.consume_interceptor_stock(amount, weapon=None)` (`:1013-1046`) sono i due punti di
applicazione consumati da `apply_engagement_result` (capitolo 4, §4.12): con `weapon` presente in
`stores` scalano quella voce e solo quella; senza arma, o con un nome estraneo, l'aggregato
(v. `drain_order`, capitolo 4 §4.19). Deterministico in entrambi i casi: nessuna estrazione
casuale, mai sotto zero.

**Regola D e CIWS navali (2026-09-28, commit `37ca477e`)**. Le armi "intercettrici" di un asset
(`Mobile.interceptor_weapons_from_registry`, `Asset/Mobile.py:1072-1137`) sono ora quelle AD di
`air_defense_volume` che dichiarano il task `Mobile.INTERCEPTOR_TASK = 'Anti_Missile'` (`:208`), e
`Mobile.interceptor_capability()` (`:1218-1230`) dice se un asset ne ha almeno una (`True`/`False`, o
`None` se il registro non descrive armi del modello). I **CIWS navali** (Phalanx, AK-630, Type-730) sono
inclusi come cannoni AD (`INTERCEPTOR_WEAPON_TYPES_SHIP = ('MISSILES_SAM', 'CIWS')`,
`INTERCEPTOR_GUN_WEAPON_TYPES = ('AA_CANNONS', 'CIWS')`, `:199-201`) e, se l'arma dichiara
`rounds_per_mount`, la loro scorta è `impianti × colpi per impianto` (`_mount_rounds`, `:229-241`;
`stores_from_registry`, `:884-928`) invece di restare "non modellati" contati a unità: Phalanx 1550, AK-630
2000, Type-730 1280 colpi per impianto (`Asset/Ship_Weapon_Data.py`). Un CIWS senza `rounds_per_mount`
resta fra le armi non modellate (`unmodelled_weapons_from_registry`, `:930-946`).

**Zona per arma degli intercettori (2026-11-24/25, regola L1 rivista, capitolo 4 §4.24).** `Mobile.interceptor_envelopes()`
(`Asset/Mobile.py:1139-1216`) restituisce, per ogni arma intercettrice del modello, `(modello d'arma, raggio [m], quota minima [m],
quota massima [m])`, relative all'asset, con la **stessa selezione** di `interceptor_weapons_from_registry` (funzione di modulo
`_is_interceptor_weapon`, `:211-221`: chi intercetta e scorta non possono divergere dalla zona). Raggio: per le navi `range` [km] × 1000,
per i veicoli `range['direct']` [m]; armi con raggio ≤ 0 escluse; modello ripetuto una volta sola; `None` (senza sollevare) se il
modello non è noto, non ha armi o non ha armi intercettrici con portata. Dati di registro, nessuna stima nuova, nessuna
dipendenza dall'adapter DCS; non dipende dalla posizione. Lo consuma solo il risolutore (`_interceptor_envelopes`,
`Logic/Engagement_Resolver.py:3691`), **sempre** (non c'è più un interruttore: eliminato il 2026-11-25, capitolo 4 §4.24).

**`Mobile.air_defense_volume` non è più letto dal risolutore** (dal 2026-11-25, pulizia L1: `grep` su `Engagement_Resolver.py` lo trova
solo in due commenti, `:3694` e `:3731`). Prima la regola L1 del 2026-09-28 lo usava come V_I d'intercettazione; resta nel
codice per chi lo leggeva già e non è cambiato: il pianificatore di rotta (`Air_Route_Manager.build_threat_aa`,
`Logic/Air_Route_Manager.py:596`, §7.8), `Military.air_defense_volume` (`Block/Military.py:530`) e i riepiloghi di `Block`
(`Block/Block.py:704`), con i loro test.

### Carburante (`Asset/Mobile.py:230-269`)

**Unità: frazione del carico pieno, [0,1] (`FUEL_FULL = 1.0`), per tutti gli asset** — scelta
motivata dai dati, non di comodo:

1. `Vehicle_Data`/`Ship_Data` non dichiarano una capacità di serbatoio, ma dichiarano
   l'**autonomia** (`range`: km per i veicoli, miglia nautiche per le navi) — il consumo per
   metro è `1/autonomia`, senza costanti inventate.
2. Per gli aerei i raggi dei loadout (`cruise/attack.range['fuel_100%']`) valgono per il carico
   **completo** (interno più serbatoi esterni se imbarcati), mentre `fuel_internal_max` è il solo
   carburante interno: un contatore in kg inizializzato a `fuel_internal_max` sovrastimerebbe
   l'autonomia di chi porta serbatoi esterni. La frazione del carico pieno è coerente con il dato
   di autonomia per costruzione.
3. Una sola unità per tutti gli asset rende sommabili/confrontabili i `FuelEvent` del
   `SessionOutcome`.

Regimi: `'nominal'`/`'max'` (`Mobile.FUEL_REGIMES`). Per gli aerei `'nominal'` legge il profilo
`cruise` del loadout e `'max'` il profilo `attack`; per veicoli e navi il registro ha un'unica
autonomia, usata per entrambi (limite dichiarato: sottostima il consumo al regime massimo — è il
dato a non distinguere, non una semplificazione introdotta dal motore). `None` = carburante **non
modellato**: nessun vincolo di movimento (stessa semantica delle munizioni) — casi: modello
ignoto, autonomia mancante, aereo senza loadout assegnato, propulsione nucleare
(`NUCLEAR_ENGINE_TYPES`, l'autonomia dichiarata "convenzionalmente 20.000 nm" dal registro è
trattata come segnaposto, non come dato, `:267-273`).

**Dati di carburante che servono alla riserva di disimpegno (G1, 2026-10-15)**, due metodi di `Aircraft` che
`Logic/Fuel_Model` interroga per duck typing (capitolo 5 §5.2.6); il primo esisteva già (fase 5 del motore), il secondo è
nuovo del G1:

- `Aircraft.fuel_capacity_kg()` (`Asset/Aircraft.py:334-390`): la **capacità in kg del loadout assegnato** = carburante
  interno (`stores['fuel_internal_max']`, verificato sul dato reale: 7348 kg per l'F-14A, pari alle 16 200 lb documentate)
  più i **serbatoi esterni** del loadout, riconosciuti come terzo elemento delle voci dei piloni `[nome, quantità, massa]`
  il cui nome non è un'arma di `AIR_WEAPONS` ed è un serbatoio (`_is_external_fuel_tank`). Lettura dichiarata **STIMA**: il
  campo non è documentato in `Aircraft_Loadouts`, ma i valori corrispondono alla massa in kg del volume nominale (370 gal ≈
  1120 kg, 600 gal ≈ 1820 kg, 800 L ≈ 640 kg) arrotondata per eccesso; i pod di rifornimento in volo sono esclusi (il terzo
  campo è carburante *cedibile*, non autonomia propria). `None` se nessun loadout è assegnato o `fuel_internal_max` manca.
  È ciò che trasforma i kg/h del consumo militare in **frazione del carico pieno**, l'unità del contatore.
- `Aircraft.emergency_fuel_flow()` (`Asset/Aircraft.py:392-421`): il consumo orario [kg/h] alla massima spinta **militare**,
  `speed_data['emergency']['consume']` del registro `Aircraft_Data`. **Unità dedotta, non documentata** (kg/h, per coerenza
  con il regime `sustained` e con dati reali noti), **STIMA non tarata**: per i caccia con postbruciatore il valore è
  circa la spinta militare o meno e sottostima il postbruciatore pieno di circa 1/6 (F-16A: 4200 contro circa
  25 000-27 000 kg/h). Indipendente dal loadout. `None` se il modello non è nel registro o il dato manca o non è valido.
  La correzione del registro (`emergency.consume` e `time` dei 66 aerei) è arretrato dichiarato (capitolo 9 §9.1).

### `Aircraft.assigned_loadout` (`Asset/Aircraft.py:170-214`)

La scorta di un aereo si ricava dal **loadout assegnato**, non dal modello (`Aircraft_Data` non
ha un campo `weapons`): prima di questa proprietà non esisteva alcuno stato "loadout di questo
volo" su un'istanza. Assegnare un loadout (`assigned_loadout = 'Strike'`) equivale ad armare il
velivolo per la missione: **riarma** l'aereo (ricalcola la scorta per arma via
`load_stores_from_registry()`, che chiama l'override di `stores_from_registry()` sotto, e il
carburante via `load_fuel_from_registry()`, sovrascrivendo l'eventuale consumo precedente) — è
quindi un'operazione del ciclo di campagna/assemblaggio missione, **non** un canale di
rifornimento durante l'ingaggio (il risolutore non la chiama mai). **Dalla F8c è il meccanismo del rifornimento fra sessioni**:
`Logic/Readiness._rearm_and_refuel` riassegna a un aereo il suo stesso loadout alla fine del turnaround, e il setter lo rifà pieno di scorta
e carburante (capitolo 6 §6.26); un aereo **senza** loadout assegnato non è rifornito.

`Aircraft.stores_from_registry()` (`:216-279`, override di `Mobile.stores_from_registry`, v.
capitolo 4 §4.19) costruisce `{modello_arma: quantità}` dal loadout assegnato
(`AIRCRAFT_LOADOUTS[model][loadout]['stores']['pylons']`): per ogni pilone la quantità, **solo**
se il nome è un'arma reale di `AIR_WEAPONS` (`get_weapon(...)` non `None`) — serbatoi esterni e
pod di rifornimento stanno anch'essi nei piloni e vanno esclusi; piloni con la stessa arma si
sommano. **Dal 2026-09-26 (decisione A2, commit `8bd69727`, v. capitolo 4 §4.16bis)** il **cannone
di bordo** ottiene la propria voce di scorta, `{modello_cannone: colpi}` da
`get_aircraft_gun_rounds(model, stores['gun_rounds'])` (`Asset/Aircraft_Data.py:3745-3773`), MAI
sommata a quella di un'arma dei piloni diversa: fino a questa data i colpi del cannone
(`stores['gun_rounds']`) non entravano affatto nella scorta per arma e finivano nel contatore
scalare aggregato (v. capitolo 4 §4.19), pagando i missili dello stesso asset — è il difetto
descritto in dettaglio al capitolo 4, §4.16bis. Il cannone è candidato della fire control
(`Logic/Fire_Control._candidate_weapons`, capitolo 4 §4.16bis) esattamente come le armi dei
piloni. Senza loadout assegnato, delega a `Mobile.stores_from_registry()`, che per un aereo
restituisce `None` (non modellata).

## 7.7 I punti di iniezione del motore

Sono parametri **iniettati** in `resolve_engagement`/`run_session`, mai implementati dal motore stesso —
il punto di estensione esplicito verso ciò che il motore non fa (v. capitolo 9):

- `fire_control: (shooter, target) -> ShotSpec | Sequence[ShotSpec] | None` — interrogata al
  momento dello scheduling del lancio (capitolo 4, §4.4). Dal 2026-09-26 può restituire una
  **sequenza** ordinata di opzioni, e il risolutore spara con la prima che ha ancora scorta per
  quel modello d'arma (capitolo 4, §4.19); una `ShotSpec` singola resta un valore valido.
  `Session_Simulator.run_session` ne passa **una sola** a ogni ingaggio della sessione, non una
  per lato: la callable riceve gli asset reali e può distinguere lato/blocco/modello da sé
  (`Logic/Session_Simulator.py:439-450`, capitolo 6; il docstring è stato esteso alla F7a con la frase sull'involucro). Una fabbrica che seleziona davvero l'arma
  dai registri, invece di una tabella di ruoli, esiste in
  `Logic/Fire_Control.make_registry_fire_control` (capitolo 4, §4.16). **Dalla F7a (2026-10-18)**, per gli asset delle missioni
  aeree, `run_session` la avvolge con `Fire_Control.restrict_by_policy` (politica d'armi per tipo di missione, capitolo 4 §4.33,
  capitolo 6 §6.22): l'involucro ha la stessa firma, dichiara `target_grounded` solo se la base lo dichiara, e restituisce lo
  *stesso oggetto* della base quando non toglie nulla, quindi memoizzazione e introspezione del risolutore restano quelle di
  prima. **Dal 2026-10-11 (F4c)** il protocollo ha
  un'estensione **facoltativa**: se la callable dichiara il parametro keyword `target_grounded` (o `**kwargs`) il
  risolutore lo passa a `True` quando il bersaglio è un aereo a terra (capitolo 4 §4.4, §4.30); una fire control
  che non lo dichiara riceve la chiamata di sempre, con un warning per run se il bersaglio è a terra. La fire
  control di registro e quella di riferimento degli scenari lo dichiarano. **Dal 2026-11-10 (VA)** c'è una seconda estensione facoltativa, il parametro keyword `altitudes=(z_tiratore, z_bersaglio)` (o `**kwargs`): il risolutore la passa solo con `VA_ENGAGEMENT_ALTITUDE_BAND` acceso (**default dal 2026-12-03**, `Engagement_Resolver.py:638`) e i tratti delle rotte (capitolo 4 §4.4, §4.37); la fire control di registro la dichiara, quella di riferimento degli scenari **no** (per questo la regola non la tocca, accesa o spenta: `Proposta_VA_Accensione.md` §1.5); l'involucro `restrict_by_policy` la dichiara solo se la base la dichiara (quattro varianti secondo `target_grounded` e `altitudes`).
- `detection_factor: (observer, target) -> float in [0,1]` — degradazione della Pd (§7.4);
  default nessuna degradazione (`factor=1.0`). Oltre al meteo (`weather_detection_factor_fn`/
  `meteo_detection_factor`, §7.4), esistono fabbriche dello stesso fattore per la nebbia di guerra
  da ricognizione (`region_recon_detection_factor`, capitolo 4, §4.18) e per comporre più
  degradazioni insieme (`combine_detection_factors`).
- **Dal 2026-09-29/30**, quattro punti di iniezione della soglia di rottura e della percezione:
  `morale_for(force) -> [0, 1] | None` (morale della forza, default `None` = neutro),
  `enemy_estimate_for(force) -> float ≥ 0 | None` (stima a priori della forza nemica nella stessa misura del
  rapporto percepito), `fire_doctrine` (tabella al posto di `Doctrine.DEFAULT_FIRE_DOCTRINE`, `{}` = nessuna
  regola) e `rwr_catalogue` (emettitori per il peso di classe della RWR); più il flusso `breakpoint_rng`
  della tempra. Dettaglio in capitolo 4 §4.12, §4.21, §4.23, §4.25; `run_session` inoltra i primi tre,
  `fire_doctrine` e costruisce `breakpoint_rng` (capitolo 6 §6.1, §6.4), ma **non** inoltra
  `rwr_catalogue`. A `84a47670` nessun chiamante di produzione fornisce `morale_for` né
  `enemy_estimate_for` (capitolo 9 §9.1, §9.6).
- **Dal 2026-11-06 e dal 2026-11-11, due punti di iniezione in più** (firma di `resolve_engagement`, `Logic/Engagement_Resolver.py:4312-4313`): `dwell_time_for(observer, target, mode) -> float | None` (D-5: la permanenza nel volume, con lettore di default `registry_dwell_time` che chiama `observer.detection_dwell_time(mode)`; `run_session` lo passa **solo con `D5_DWELL_TIME` acceso** — dal 2026-11-18 il default —, `Logic/Session_Simulator.py:2791-2793` a `a389cadb`, `:2792-2794` a `a99bb3d4`) e **`pass_rng`** (FP: il flusso separato dei passaggi dal secondo in poi; `run_session` lo passa **sempre**, `:2798`, con `pass_event_id` e lo stesso `counter` dell'episodio; chi chiama il risolutore direttamente deve passarlo se una direzione ha due o più passaggi, altrimenti `ValueError`). Dettaglio in capitolo 4 §4.35-§4.36.
- **Non sono punti di iniezione del chiamante finale, ma ingressi di `resolve_engagement` che `run_session`
  ricava dalle missioni**: `coordination_of` (dominio di coordinamento, calcolato da
  `Mission_Adapter.coordination_domains`, capitolo 4 §4.28, capitolo 6 §6.13), `grounded` (aerei a terra: dalla F5 il
  programma nel tempo `Mission_Adapter.grounded_schedule`, un `GroundedSchedule`, capitolo 4 §4.30, capitolo 6 §6.14-6.15) e,
  dalla F6-B1, `activity_criteria` (`{asset_id: ActivityCriteria}`, i criteri di fine di attività costruiti da
  `EndCriteria`, capitolo 4 §4.31, capitolo 6 §6.18) e, dalla F7a, `target_rules` (`{asset_id: TargetRules}`, le regole di
  bersaglio di missione ricavate da `Mission_Adapter.target_rules`, capitolo 4 §4.32, capitolo 6 §6.22). Chi chiama il
  risolutore direttamente può passarli a mano; senza, il comportamento è quello precedente alla F4b+/F4c/F6-B1/F7a. Il
  fuoco su posizione (F7b) non è un ingresso del risolutore: ha un evento di sessione proprio (capitolo 6 §6.23).
- **Carburante e bingo: nessun punto di iniezione.** Tutte le costanti del modello (`DISENGAGE_TIME`,
  `ALTERNATE_BASE_MAX_OFFSET`, `GLIDE_RATIO`, `BINGO_RESERVE`, `BINGO_RETURN_FACTOR`) sono costanti di `Logic/Fuel_Model`
  e i dati vengono dai registri (`Aircraft_Data`, `Aircraft_Loadouts`); `run_session` non ha parametri per il carburante.
  Il comportamento si modifica solo con gli **interruttori** del modulo (capitolo 6 §6.21), pensati per la controprova negli
  scenari e non come API di un chiamante finale.

## 7.8 Il pianificatore di rotta aerea: volumi di rilevamento e intercettazione distinti (`Logic/Air_Route_Manager.py`, decisioni D-1..D-7, 2026-09-26, commit `815dc35f`)

**Fuori dal motore DES in senso stretto** (non è uno dei quattro strati dei capitoli 2-6): è il
pianificatore di rotta che precede una missione, consumato più a monte. Entra in questo manuale
perché condivide con il motore la stessa legge di rilevamento (`Engagement_Resolver.
detection_probability`, v. §4.2) e perché `Block/Military.py` lo espone come una delle dimensioni
militari del capitolo 7. Documento di riferimento:
`Analysis/Document/Proposta_Volumi_Rilevamento_Intercettazione.md`.

### Il problema che ha motivato l'estensione

`Mobile.air_defense_volume()` costruisce da sempre un solo `Cylinder` per asset di difesa aerea:
il volume di **intercettazione**, cioè la portata dell'arma. I registri dichiarano però anche una
portata di **scoperta** del sensore, quasi sempre maggiore (un SA-6/2K12-Kub scopre a 75 km e
intercetta a 24 km), mai letta dal pianificatore prima di questa data: un aereo che aggirava
"la minaccia" aggirava in realtà solo la sua arma, non il suo sensore.

### Due tipi, una base comune (`AirThreat`, `:83-137`)

`AirThreat` è la base comune (`danger_level`, `volume`/`cylinder` — alias finché l'unica forma è
il cilindro —, `min_altitude`/`max_altitude` dal cilindro, `source_id`, `edgeIntersect`/
`innerPoint` usati dalla ricerca di percorso): due specializzazioni con parametri disgiunti.

- **`ThreatAA(AirThreat)`** (`:140-283`) — la classe storica del pianificatore, ora sottoclasse:
  stesso costruttore posizionale `(danger_level, interception_speed, min_fire_time,
  acquisition_time, cylinder)`, quindi compatibile con ogni chiamata preesistente.
  `acquisition_time` (**rinominato** da `min_detection_time`, decisione D-6: `min_detection_time`
  resta accettato come parola chiave e come attributo alias) è la **latenza di acquisizione** —
  dal contatto a una traccia utile al tiro, lo stesso RIV del profilo di reazione del DES
  (capitolo 7, §7.3) — non un volume né un tempo di rilevamento: il nome precedente confondeva le
  due nozioni. `calcMaxLenghtCrossSegmentInterception` (rinominata da
  `calcMaxLenghtCrossSegment`, alias mantenuto) modella **solo** il volume d'intercettazione:
  moto radiale dell'aereo a velocità `v_a`, sito pronto a lanciare dopo `ready_delay_s` (0 nel
  pianificatore odierno) + `min_fire_time`, intercettore a velocità `v_i` — equazione di secondo
  grado nella distanza percorsa dall'intercettore, `float('inf')` se non esiste soluzione positiva
  (nessun intercettore può raggiungere l'aereo: qualunque corda è sicura).
- **`DetectionThreat(AirThreat)`** (`:286-338`, nuova) — il volume di **rilevamento**:
  `danger_level` è sempre `0.0` per costruzione (decisione D-3), così `total_danger` dei percorsi
  e `Military.air_defense_power()` (capitolo 7, §7.5) restano misure della sola potenza di fuoco.
  Il cilindro è costruito **alla quota di rotta** `route_altitude` (un vero volume di rilevamento
  è un solido il cui raggio cresce con la quota; il cilindro ne è la sola sezione a quella quota,
  per cui il pianificatore non ammette cambi di quota per aggirarlo, v. sotto), con raggio
  `min(acquisition_range, orizzonte_radar)`.

### Orizzonte radar (`radar_horizon_range`, `:680-692`)

```
d = sqrt(2*k*R_terra*h_antenna) + sqrt(2*k*R_terra*h_bersaglio)      k = 4/3 (radar standard)
```

Il fattore `k` dipende dal sensore: `EFFECTIVE_EARTH_RADIUS_FACTOR = {'radar': 4/3, 'TVD': 1.0, 'visual': 1.0}` (`Logic/Air_Route_Manager.py:656`); per `TVD` e `visual` si usa la sola linea di vista
geometrica (`k = 1`), una **STIMA dichiarata** nel commento (`:645-655`). Con i 6 km del visivo l'orizzonte non limita mai (antenna di default 5 m: 7,98 km già con bersaglio a quota del sito; 27,5 km con bersaglio a 30 m).

`build_detection_threat(asset, route_altitude)` (`:741-803`) prova in ordine i sensori `('radar', 'TVD', 'visual')` (`:775`) — la stessa sequenza di `Mobile.DETECTION_SENSORS`, scritta
**letteralmente** perché `Air_Route_Manager` non importa `Mobile` a livello di modulo (ciclo d'import noto; la coerenza fra le due sequenze è verificata da un test, `Test_Threat_AA_Factory.test_sensor_tables_are_consistent`) —
chiamando `Mobile.detection_range('air', sensor=...)` per ciascuno; per ognuno calcola `min(acquisition_range, orizzonte)` con l'altezza d'antenna di `sensor_antenna_height` (`:714`: chiave opzionale
`antenna_height` del dizionario sensore, poi la stima per classe `SENSOR_HEIGHT_*`: veicolo 5 m, EWR 20 m, nave 30 m, `:669-671`), tiene quello col raggio **effettivo** maggiore (confronto stretto, `:785`: **a parità vince il primo sensore del ciclo**,
quindi l'ordine `radar, TVD, visual` fa parte del contratto) e restituisce `None` senza sollevare se l'asset non ha posizione o nessun `acquisition_range` aria utilizzabile (un carro senza sensori aria; ZSU-57-2 e M163-VADS
**solo** con `Mobile.D4C_VISUAL_SENSOR` spento). Dal 2026-11-04 ZSU-57-2 e M163-VADS producono quindi un volume di rilevamento di **6 km** col sensore `'visual'` (prima: `None`, nessun vincolo di rotta; la verifica del test
è `Test_Threat_AA_Factory.test_visual_fallback_systems_detect_by_sight`, `:448`, con la prova opposta a interruttore spento, `:462`). Il volume visivo è un volume di **rilevamento**: nessun volume d'intercettazione nuovo.
Un sensore puro (EWR) produce la sua `DetectionThreat` senza bisogno di armi; dal 2026-11-04 il registro ha otto EWR mobili o semimobili e dal 2026-11-05 altri sette **siti fissi**, quindi **15** (v. §7.12). L'altezza d'antenna è di 20 m (`SENSOR_HEIGHT_EWR_M`) salvo i **quattro** record che dichiarano `antenna_height`: SCR-270 16,8 m (dedotta da 55 ft,
`Asset/Vehicle_Data.py:4685`), Chain-Home 73 m (`:4924`), AMES-Type-80 11,4 m (`:4977`) e Wassermann 37 m (`:5006`), tutti **dedotti** e da leggere come limiti superiori (§7.12). Gli altri **11** record EWR usano i 20 m. `build_air_defense_threats(asset, route_altitude)` (`:790-810`) restituisce
la coppia `(DetectionThreat, ThreatAA)` dello stesso sito, con lo **stesso `source_id`**: è il
legame che il pianificatore d'attacco userà per sapere quando un sito ha già acquisito l'aereo
(v. §7.9). **Limite noto**: il raggio d'intercettazione resta la sola portata dell'arma, senza il
minimo con l'`engagement_range` della guida — verificato che con i dati attuali la guida è sempre
≥ la portata dell'arma (nessuna differenza pratica oggi).

### `ThreatMode`: tre modalità di trattamento (`:41-80`)

`resolve_threat_mode(mode=None, intersecate_threat=False)` decide la modalità effettiva: `mode`
prevale, altrimenti l'alias storico `intersecate_threat` (`False` → `AVOID`, `True` →
`CROSS_UNINTERCEPTED`) — nessuna chiamata preesistente cambia comportamento.

| Modalità | Comportamento |
|---|---|
| `AVOID` | Aggira i volumi d'**intercettazione** (comportamento storico, `intersecate_threat=False`). |
| `CROSS_UNINTERCEPTED` | Attraversa i volumi d'intercettazione con la corda di sicurezza (`intersecate_threat=True`). |
| `AVOID_DETECTION` | Aggira i volumi di **rilevamento** e attraversa con la stessa corda limitata ogni volume d'intercettazione toccato comunque. |

In `AVOID_DETECTION` (`calcRoute`, `:1464-1488`) il motore di ricerca dell'aggiramento (invariato)
lavora sui volumi di rilevamento (`detections`); i volumi d'intercettazione (`threats`) diventano
`cross_threats`, attraversati a corda limitata da `_cross_interception_while_avoiding`
(`:1861-1968`) quando un arco già scelto per evitare il rilevamento li tocca comunque — **mai per
costruzione**: ogni intersezione è verificata sui volumi dichiarati (intersezione completa
richiesta, corda massima da `calcMaxLenghtCrossSegmentInterception`, come in
`CROSS_UNINTERCEPTED`), non assunta nulla dal solo fatto che il rilevamento sia stato evitato — per
i SAM tipici (sensore e arma co-locati) i due volumi sono annidati, ma a bassa quota l'orizzonte
radar può rendere il volume di rilevamento **più piccolo** di quello d'intercettazione. Nessun
cambio di quota è ammesso per un volume di rilevamento (`_handle_threat_avoidance`, `:2395-2401`):
è costruito a una sola quota, e cambiarla richiederebbe ricostruirlo, non ancora fatto
(proposta §3.6, Attività D, fuori scope di questo commit).

### Metriche di rilevamento del percorso (decisione D-3/D-5, `Path.compute_detection_metrics`, `:1098-1211`)

Separate da `total_danger` (che resta la sola intercettazione): `detection_exposure_s` (somma
delle durate nei volumi di rilevamento, volumi sovrapposti contati ciascuno), `first_detection_
time_s` (primo ingresso, `None` se mai), `warning_time_s` (arrivo − primo rilevamento),
`max_detection_probability` (replica **esatta** la legge di Pd del DES,
`Engagement_Resolver.detection_probability`, come metrica di pianificazione — nessuna modifica al
risolutore). `PathCollection.best_path_key(mode)` (`:1300-1311`) cambia il criterio di scelta del
percorso migliore solo in `AVOID_DETECTION`: prima il minimo tempo sotto sensore, poi il pericolo
residuo d'intercettazione, poi la lunghezza (altre modalità: la chiave storica pericolo→lunghezza).

**Permanenza D-5 nelle metriche (blocco B, `effb0dcf`).** `Path.compute_detection_metrics` (`Logic/Air_Route_Manager.py:1098-1211`) legge `Engagement_Resolver.D5_DWELL_TIME` a ogni chiamata (`dwell_enabled`, `:1132`). `DetectionThreat` ha un campo `dwell_time_s` (`:306-316`, `None` = non dichiarato), preso dal sensore col raggio effettivo (`:750`).
I tratti **contigui** dello stesso volume (`CROSSING_JOIN_TOLERANCE_S`) sono **un solo attraversamento**, come una finestra del DES, anche su più edge: `exposure` = ultima uscita − primo ingresso, `d_min` = minima delle distanze minime; ogni tratto porta `crossing_exposure_s` (sempre) e `dwell_time_s`. **Solo con l'interruttore acceso (default dal 2026-11-18) e `dwell_time_s` non `None`**
la `detection_probability` di ogni tratto dell'attraversamento diventa `detection_probability(d_min, R, dwell_factor(exposure, dwell))`; altrimenti resta quella per tratto di prima (metriche identiche a interruttore spento). È una **metrica**, non un vincolo, e **non** replica il rilevamento per passaggio (FP, decisione FP-9 (a)): `max_detection_probability` è il **peggiore** degli attraversamenti, non la probabilità di essere rilevati
almeno una volta, che il DES dà con più passaggi (due attraversamenti a 0,4: metrica 0,4, DES 0,64: esempio della Proposta FP §5.2, **non riverificato qui**).

### `Block/Military.py`: le due liste per blocco

`Military.air_defense_threats()` (`Block/Military.py:552-582`, preesistente, ora con
`source_id` impostato — v. §7.9) e la nuova `Military.air_detection_threats(route_altitude)`
(`:593-620`) restituiscono rispettivamente i `ThreatAA` e le `DetectionThreat` di tutti gli asset
Vehicle/Ship operativi del blocco con dati utilizzabili — la stessa selezione di asset, due volumi
per sito. Nessuna delle due entra in `air_defense_power()` per la parte di rilevamento
(`DetectionThreat.danger_level == 0.0` per costruzione).

### Fuori perimetro, dichiarato

Reti di sensori/cueing EWR→SAM (D-7); la **curva portata-quota** dei radar
(`acquisition_profile`, dato conservato ma non letto da nessun codice: v. §7.12 e capitolo 9; i **siti fissi** EWR del blocco C sono **fatti** dal 2026-11-05, §7.12); attraversamento a corda limitata del **solo** rilevamento nel pianificatore (blocco C della D-5, **rimandato**, decisione DW-7: richiederebbe l'orizzonte radar nel DES, che non c'è; la legge di permanenza D-5 è invece **fatta**, dietro l'interruttore `D5_DWELL_TIME`, spento fino al 2026-11-17 e **acceso di default dal 2026-11-18**, capitolo 4 §4.36); la firma a due liste minacce di `plan_attack_profile` (D-8) — implementata insieme al
pianificatore d'attacco, v. §7.9.

### Diagramma D14 — tipi e modalità

```mermaid
classDiagram
    class AirThreat {
        +float danger_level
        +Cylinder volume
        +float min_altitude
        +float max_altitude
        +str source_id
        +edgeIntersect(edge) tuple
        +innerPoint(point) bool
    }

    class ThreatAA {
        +float interception_speed
        +float min_fire_time
        +float acquisition_time
        +calcMaxLenghtCrossSegmentInterception(speed, altitude, t_inv) float
    }

    class DetectionThreat {
        +str sensor
        +float acquisition_range
        +float reference_altitude
    }

    class ThreatMode {
        <<enumeration>>
        AVOID
        CROSS_UNINTERCEPTED
        AVOID_DETECTION
    }

    AirThreat <|-- ThreatAA
    AirThreat <|-- DetectionThreat
```

## 7.9 Il pianificatore d'attacco: quota di sgancio e profilo (`Logic/Weapon_Delivery.py`, `Command/Attack_Types.py`, decisioni B1-B6, 2026-09-27, commit `6754bf1c`)

**Anche questo fuori dal motore DES in senso stretto**: è il pianificatore che, prima di una
missione, decide da che quota, velocità, profilo e direzione un aereo sgancia una bomba — ma è
**l'input** che il capitolo 4 consuma (§4.20, decisione B6): "una fisica, un pianificatore, due
esecutori" (`Logic/Weapon_Delivery.py:1-14`, decisione B2). Documento di riferimento:
`Analysis/Document/Proposta_Munizioni_Compatibili_e_Rotte_Attacco.md` (Proposta B).

Due livelli, entrambi stateless, senza RNG:

### Livello 1 — fisica pura (`release_windows`, `fall_time`, `release_solution`, `bomb_engagement_estimate`)

Moto parabolico nel vuoto con velocità iniziale `v` inclinata di `pitch` (negativo in picchiata,
positivo in cabrata a `LOFT_PITCH_DEG = 30°`, zero livellato), da quota `h` **AGL sopra il
bersaglio** (`fall_time`, `:254-259`):

```
v_z = v * sin(pitch);   t_vuoto = (v_z + sqrt(v_z^2 + 2*g*h)) / g;   R_vuoto = v * cos(pitch) * t_vuoto
```

poi i fattori di resistenza per classe `drag` — **STIME DICHIARATE**, non tarate
(`DRAG_FACTORS`, `:123-126`): bassa resistenza (`low`) −10% di gittata/+5% di caduta rispetto al
vuoto, frenata (`high`, Snakeye/ballute/paracadute) circa −50% di gittata/+30% di caduta.
Due casi sostituiscono la balistica (`_solve`, `:262-285`): `glide_ratio` (bombe plananti guidate,
es. GBU-24: `R = max(balistica, glide_ratio * h)`, planata a velocità costante se vince) e
`standoff_range_km` (dispenser plananti BK-90: `R` interpolata linearmente nella finestra di quota
del registro fra `(min, max)` — fisicamente non è planata, è la distanza di sgancio dichiarata).

`release_windows(weapon)` (`:227-251`) legge il campo `release` del registro (v. capitolo 9, §9.1,
per le 29/32 bombe che lo hanno) e lo normalizza in una o due `ReleaseWindow` (`low_drag`/
`high_drag` per il drag selezionabile, Mk-82AIR/M-71/SAMP-250HD); `select_window` (`:333-340`)
sceglie la finestra `low_drag` se la quota ci sta, altrimenti `high_drag` (decisione utente).
`bomb_engagement_estimate(weapon, altitude_agl, speed_kmh)` (`:343-382`, v. capitolo 4, §4.20) è
l'ingresso usato dal DES: rilascio **livellato** (picchiata a metà fascia se il livellato non è
ammesso), quota e velocità **portate al valore ammesso più vicino** se fuori finestra — lo stesso
comportamento dichiarato dell'IA di DCS. Restituisce `None` solo se l'arma non ha dati di rilascio.

### Livello 2 — pianificazione (`plan_attack_profile`, `:657-813`)

Euristica deterministica (nessun RNG), a ricerca su griglia:

1. **Fascia ammessa** = inviluppo `attack` del loadout ∩ finestra `release` dell'arma (quota AGL,
   velocità); vuota → `feasible=False` con il motivo (evita che DCS corregga la quota in silenzio,
   `Controller.md:157`, citato nel modulo).
2. **Velocità**: quella `attack` del loadout, ridotta al massimo della finestra se la supera (un
   aereo rallenta, non accelera oltre il proprio inviluppo).
3. **Quote candidate** (`_candidate_altitudes`, `:526-548`): griglia di `ALTITUDE_GRID_STEPS = 6`
   quote sulla fascia, più i bordi di ogni volume d'**intercettazione** (con gli stessi margini
   ±5% di `Air_Route_Manager`) che cadono nella fascia — gli stessi punti "critici" che il
   pianificatore di rotta userebbe. Profili candidati: quelli ammessi dalla finestra; angoli di
   picchiata `DIVE_ANGLES_DEG = (15°, 30°, 45°, 60°)` dentro `dive_angle`; cabrata a
   `LOFT_PITCH_DEG`.
4. **Azimut**: `AZIMUTH_COUNT = 12` direzioni equispaziate (o quelle imposte dal chiamante).
5. **Esposizione per candidato** (`_evaluate_exposure`, `:433-493`): per il tratto IP → sgancio →
   uscita a quota/velocità costanti, le finestre di permanenza in **ogni** volume (intercettazione
   e rilevamento) via l'intervallo analitico `_segment_cylinder_interval` (lo stesso di
   `Air_Route_Manager`, non `Contact_Scheduler.route_threat_windows`: quest'ultimo usa geometria
   sympy, troppo lenta per le centinaia di candidati valutati — sui segmenti rettilinei dà lo
   stesso intervallo, quindi nessuna perdita di correttezza, solo di generalità geometrica).
   L'esposizione **effettiva** a un volume d'intercettazione segue la regola B3/D-8:

   ```
   t_lancio  = max(t_ingresso_V_I, t_contatto_V_R + acquisition_time) + min_fire_time
   effettivo = max(0, t_uscita_V_I - t_lancio)
   ```

   dove `V_R` è il volume di **rilevamento** con lo **stesso `source_id`** del volume
   d'intercettazione `V_I` (il legame impostato da `build_air_defense_threats`/
   `Military.air_defense_threats`, v. §7.8). Senza `V_R` associato: `t_contatto = -inf` (sito
   già in traccia, ipotesi conservativa); con `V_R` associato ma mai toccato: il sito non vede
   l'aereo, esposizione effettiva 0; IP già dentro `V_R`: rilevato prima dell'IP.
6. **Scelta**: minimo di `Σ(effettivo × danger_level)` (esposizione pesata; 0 = nessuna possibilità
   di lancio nemico nel tratto), poi quota più bassa (precisione di sgancio), poi azimut più vicino
   alla direzione della base se data, poi azimut/profilo/angolo/drag per determinismo. **Le
   minacce non rendono mai il profilo non fattibile** (decisione utente): una minaccia non
   evitabile vicino al bersaglio si accetta, decide solo quale profilo scegliere fra quelli
   fattibili.
7. **Transito opzionale** (`home_point` dato): rotte base→IP e uscita→base con
   `RoutePlanner.calcCanonicalRoute`, concatenate nella `full_route`.

`detection_threats_factory(assets)` (`:816-829`) costruisce, per un elenco di asset, la funzione
`quota_assoluta -> DetectionThreat` che `plan_attack_profile` usa per ricalcolare il volume di
rilevamento a **ogni** quota candidata (il raggio dipende dall'orizzonte radar, v. §7.8): senza
questa fabbrica, un `Sequence` fisso di `DetectionThreat` costruito a una sola quota sottostimerebbe
o sovrastimerebbe il raggio alle altre quote valutate.

### `Command/Attack_Types.py`: `AttackProfile` e `ThreatExposure`

Tipi immutabili (`@dataclass(frozen=True)`), senza logica di calcolo, senza dipendenze da `Logic/`
(evita cicli con `Weapon_Delivery`): `AttackProfile` è ciò che **due esecutori** consumano allo
stesso modo (vincolo simulator-agnostic, v. capitolo 1) — **nelle intenzioni del progetto** il motore DES legge `release_slant_range_m`
(→ `ShotSpec.max_range`) e `fall_time_s` (→ `ShotSpec.time_of_flight`), come dicono i commenti dei campi (`Attack_Types.py:101-102`) e il docstring del modulo (`:9`). **Nel codice di `fd2af921` il DES non legge né l'uno né l'altro** (*divergenza verificata il 2026-11-20*): nessun modulo di produzione legge un campo di `AttackProfile` se non `weapon`, per l'arma designata (`MissionAsset.designated_weapons`, `Command/Mission_Types.py:784-789`; capitolo 6 §6.22), e la `ShotSpec` di una bomba è calcolata da `Fire_Control.shot_spec_for` (`:823`, ramo a `:839-851`) con `Weapon_Delivery.bomb_engagement_estimate` (`:343`, «senza profilo pianificato»), sulla quota **corrente** tiratore−bersaglio (`shooter_z - target_z`, `:974`) e sulla velocità `attack` **del loadout** (`_attack_speed_kmh`, `:885`), con rilascio livellato. Il DES **ricalcola** quindi sgancio e tempo di caduta con la **stessa balistica** del pianificatore (livello 1), non con il **risultato** del suo livello 2 (quota, profilo e azimut scelti). Un
futuro adapter DCS leggerebbe `release_altitude_m` (`altitude`), `run_in_azimuth_deg`
(`direction`), `weapon` (`weaponType`) e `quantity`/`passes` (`expend`/`attackQty`) dei task DCS
`AttackGroup`/`Bombing` — il punto di sgancio esatto lo calcola comunque l'IA di DCS, il core le
fornisce solo il profilo, validato contro la finestra di rilascio dell'arma. `ThreatExposure`
porta, per ogni minaccia d'intercettazione toccata, `seconds`/`effective_seconds`/`danger_level` e
i tempi di rilevamento/preavviso (`detected_at_s`/`warning_time_s`/`detected`) descritti sopra.
Con `feasible=False` il profilo porta solo arma, bersaglio e motivo: nessun campo geometrico.

### Limiti dichiarati (dal docstring del modulo, `Logic/Weapon_Delivery.py:76-84`)

- La geometria della picchiata/cabrata **non è nel tratto**: IP → sgancio è a quota costante, il
  profilo entra solo nella balistica (gittata e caduta) — non nella traiettoria valutata per
  l'esposizione alle minacce.
- Il cilindro d'intercettazione è l'unione degli inviluppi dell'asset: nessuna zona morta interna;
  il vantaggio del volo basso viene dall'orizzonte radar del volume di **rilevamento**, quando è
  fornito.
- Terreno non modellato: AGL = quota assoluta − quota del bersaglio.
- Solo armi a caduta (`AIR_WEAPONS['BOMBS']`); i missili aria-superficie sono fuori scope.
- Nessun componente LLM, nessun uso del modulo `random`.
- `route_threat_windows` di `Contact_Scheduler` (capitolo 3) resta **senza consumatori di
  produzione**: sia il pianificatore di rotta (§7.8) sia questo pianificatore d'attacco usano
  l'intervallo analitico `_segment_cylinder_interval`, più veloce sui segmenti rettilinei — la
  funzione sympy resta disponibile ma non è la via effettivamente percorsa oggi.

### Diagramma D15 — dal pianificatore all'`AttackProfile`, verso DES e DCS

```mermaid
flowchart TD
    A["plan_attack_profile(aircraft, loadout, weapon, target,<br/>threats: ThreatAA[], detection_threats: DetectionThreat[]/factory)"] --> B["griglia quota x velocita' x profilo x azimut"]
    B --> C["release_solution: balistica (livello 1)"]
    C --> D["_evaluate_exposure: finestre nei volumi V_I/V_R,<br/>regola B3/D-8"]
    D --> E["scelta: min esposizione pesata,<br/>poi quota, poi azimut verso base"]
    E --> F["AttackProfile (Command/Attack_Types.py)"]
    C -.->|"stessa balistica (livello 1),<br/>ricalcolata alla quota corrente del tiratore"| G["DES: Logic/Fire_Control.shot_spec_for (B6, cap.4 §4.20)<br/>max_range/time_of_flight da bomb_engagement_estimate,<br/>NON letti dall'AttackProfile"]
    F --> H["futuro adapter DCS: altitude/direction/weaponType/expend<br/>dei task AttackGroup/Bombing"]
```

## 7.10 `Asset/Aircraft_Rwr_Data.py` — che cosa riconosce l'RWR di ogni aereo, e quando (2026-09-29, commit `4d225ffb`, `d261062c`)

Dato di registro nuovo (191 righe), richiesto dall'utente per valutare il "fuoco senza risposta" di una forza
aerea con l'RWR di ogni aereo illuminato (`Proposta_Soglia_Rottura_Stocastica.md` §5). Il registro
`Aircraft_Data` nomina l'RWR solo per alcuni aerei (campo `avionics`); qui il dato è **completo**:
`AIRCRAFT_RWR` (`Asset/Aircraft_Rwr_Data.py:90-162`) ha una voce per **ciascuno dei 65 modelli** del
registro (verificato: l'insieme dei modelli coincide con `Aircraft_Data._registry`). Fonti: campo
`avionics` del registro, decisioni dell'utente del 2026-09-29 e la ricerca
`Analysis/Document/Ricerca_RWR_2026_09_29.md` (`:1-8`).

### Schema di una voce (`:9-21`)

| Campo | Significato |
|---|---|
| `rwr` | nome del sistema (`None` = nessun RWR) |
| `classes` | le **classi** di minaccia SAM che il sistema distingue, ciascuna un insieme di categorie (`VSHORAD`, `SHORAD`, `MRSAM`, `LRSAM`); una classe con più categorie = il sistema non le separa; l'unione delle classi è l'insieme di categorie riconosciute come minaccia SAM; vuota = nessun riconoscimento |
| `modes` | modalità del radar nemico che il sistema rileva: `search` (ricerca/acquisizione), `track` (tracciamento), `guidance` (guida del missile): decide **quando** la minaccia è percepita (capitolo 4 §4.23) |
| `sectors` | settori di direzione (4, 8), `None` = direzione precisa |
| `ewr` | se riconosce i radar di scoperta come classe a parte |
| `confidence` | `alta` / `media` / `bassa` |

### Le famiglie (decisioni dell'utente, 2026-09-29; costruttori `:54-81`)

- **Sistemi digitali** (`_digital`: AN/ALR-46/56/67/69, ALQ-161, SERVAL/SPIRALE, L-150 Pastel/SPO-32, BKO-1
  Baykal, ESM di bordo): ogni categoria separata, tutte le modalità, direzione precisa.
- **SPO-15 Beryoza** (`_spo15`, anche L, LE, LM): direzione su 8 settori; **tre** classi SAM
  (VSHORAD-SHORAD insieme, MRSAM, LRSAM); distingue ricerca, tracciamento e guida; rileva il radar dello Shilka
  (verificato dall'utente in DCS con il Su-25).
- **SPO-10 Sirena-3** (`_spo10`): direzione su 4 quadranti; **una sola** classe ("SAM" generico: riconoscimento a
  due soli livelli, SAM o EWR); rileva solo il tracciamento.
- **AN/ALR-45** (`_alr45`, F-14A, A-4E): riconosce la classe AAA ma non distingue i SAM fra loro: due classi,
  VSHORAD e "SAM" generico.
- **Solo allarme** (`_warning_only`: Sirena-2, radarvarnare del Viggen) e **nessun RWR** (`_none`):
  nessun riconoscimento.

Funzioni di lettura: `rwr_entry` (`:165-167`; un modello assente dalla tabella è trattato come senza RWR),
`rwr_categories` (`:170-177`, unione delle classi), `rwr_modes` (`:180-184`), `rwr_classes` (`:187-191`).
Uso: solo `Context/Air_Defense_Efficacy` (§7.11) e, per suo tramite, il risolutore (capitolo 4 §4.23).
**Settori, `ewr` e `confidence` non sono consumati da nessun codice di produzione** (decisione dell'utente,
2026-09-30: rimandati al modulo rotte/evasione e a un futuro SEAD, `Proposta_Uso_Classi_Settori_RWR.md` §3).
Il campo `avionics` di Tu-95MS in `Aircraft_Data` è stato allineato a L-150 Pastel (commit `1c087a37`: il registro
indicava SPO-15 Beryoza, in contrasto con la tabella RWR); cambia solo il nome del modello.

## 7.11 `Context/Air_Defense_Efficacy.py` — struttura del modulo

Descritto nel suo uso al capitolo 4 §4.22 (E(N)) e §4.23 (categorie SAM, RWR, regola R-CLS). Qui la mappa
dei tipi e delle funzioni, per chi dovrà estenderlo:

| Gruppo | Contenuto | Riga |
|---|---|---|
| Stime dichiarate | classe di riferimento `Aircraft_Attacker`/`med`, velocità 200 m/s, velocità di ripiego del proiettile 1000 m/s, `EFFICACY_CORRECTIONS` (vuota), `AD_TASKS`, tipi d'arma AD per veicoli e navi | `:64-90` |
| Profilo statico | `ADWeaponProfile` (`weapon`, `p`, `director`, `channels`, `cycles`, `rounds_per_engagement`, `full_stock`), `ADProfile`, cache `_PROFILE_CACHE`, `clear_cache` | `:93-139` |
| Costruzione | `_is_ad_weapon`, `_single_shot_p`, `_cycles`, `_channels`, `_director`, `_build_profile`, `air_defense_profile` | `:164-353` |
| E(N) | `expected_kills`, `air_defense_efficacy` | `:356-413` |
| Pesi di minaccia | `surface_threat_weight`, `air_threat_weight` | `:445-476` |
| RWR e categorie | `SAM_WEAPON_CATEGORY`, `sam_category`, `emits_radar`, `rwr_identifies`, `rwr_perception` (`PERCEIVED_AT_DETECTION`/`PERCEIVED_AT_LAUNCH`) | `:479-619` |
| Classe RWR (R-CLS) | `emitter_domain`, `rwr_class_of`, `default_rwr_catalogue`, `class_threat_weight` | `:622-725` |

**Mai eccezioni per dato mancante**: modello ignoto o senza armi AD → `None` o peso di ripiego, con un log di
debug (docstring `:48-50`). Gli import dei registri e dei moduli `Logic` sono locali alle funzioni; il dato RWR
è importato a livello di modulo, a metà file (`:491-492`).

*Diagramma D28 — `Air_Defense_Efficacy`: profili, dati RWR e funzioni pubbliche.*

```mermaid
classDiagram
    class ADWeaponProfile {
        +str weapon
        +float p
        +str director
        +int channels
        +int cycles
        +int rounds_per_engagement
        +int full_stock
        +time_limited_engagements() int
    }
    class ADProfile {
        +str model
        +tuple weapons
    }
    class AircraftRwrEntry {
        <<dato di registro>>
        +str rwr
        +tuple classes
        +frozenset modes
        +int sectors
        +bool ewr
        +str confidence
    }
    class Air_Defense_Efficacy {
        <<modulo>>
        +air_defense_efficacy(asset, n) float
        +air_threat_weight(asset, n) float
        +surface_threat_weight(asset) float
        +rwr_perception(aircraft, emitter) str
        +class_threat_weight(classe, dominio, n) float
    }

    ADProfile "1" *-- "1..*" ADWeaponProfile
    Air_Defense_Efficacy ..> ADProfile : air_defense_profile
    Air_Defense_Efficacy ..> AircraftRwrEntry : rwr_categories, rwr_modes, rwr_classes
```

## 7.12 Dati di registro aggiunti dopo `6754bf1c`

Modifiche ai registri d'arma e d'aereo, senza codice consumatore nuovo ma con effetti sul motore:

- **Armi DCS mancanti** (`0df5ddf9`, 2026-09-28): 4 AAM, 12 ASM e 23 bombe aggiunte a `AIR_WEAPONS`
  (`Asset/Aircraft_Weapon_Data.py`), dall'elenco `Analysis/Document/bombe_missili_russi.pdf` (schermate del menu
  armi DCS) con una ricerca a tre gruppi (fonte e confidenza per campo, in
  `Analysis/Document/Ricerca_Armi_DCS_2026_09_28/`) poi **revisionata**: Kh-22 e Kh-58U non inseriti (alias di
  Kh-22N e Kh-58), Kh-41 con testata 320 kg, KD-20 ricostruito (stima), classi `efficiency` mancanti
  ereditate dalla voce del modello, LS-6 planante (standoff 10-60 km), Mk-84 AIR con drag selezionabile; le
  varianti RBK sono voci separate (decisione dell'utente). A `533cd1f5` il registro conta 42 AAM, 44 ASM,
  **54 bombe, tutte con il campo `release`**, 12 razzi, 15 cannoni, 2 mitragliatrici (verificato). Le 54
  bombe con finestra di rilascio superano le 29 su 32 dell'aggiornamento precedente (capitolo 4 §4.20).
- **KMGU-2** (`89f1aa34`, decisione D4, 2026-09-28): le tre voci KGBU-* si sono rivelate un dispenser mal
  identificato; ora `KMGU-2AO` e `KMGU-2PTAB` (nomi DCS KMG-2F/2B; 525 kg; `'dispenser': True`: il dispenser
  **resta sul pilone** ed espelle i blocchi BKF; rilascio solo livellato a 30-1000 m, 500-1100 km/h, drag
  `high`, `Aircraft_Weapon_Data.py:7936-7945`, `:8004-8013`); la voce duplicata KGBU-96r è stata eliminata.
  La decisione D4, sospesa il 2026-09-27, è chiusa: oggi **nessuna** bomba è senza dati di rilascio.
- **Task `Anti_Missile`** su 6 armi terrestri e `rounds_per_mount` sui 3 CIWS navali (`37ca477e`, §7.6).
- **Rename `Retrait` → `Retreat`** (`1d5dc863`) e nuovi task aerei di supporto (`4e18d7d8`): capitolo 2 §2.7.
- **Tu-95MS**: campo `avionics` allineato a L-150 Pastel (`1c087a37`, §7.10).
- **Correzione dati A-10C** (`3cbb4226`, decisione 8 della F7, 2026-10-18; `Asset/Aircraft_Loadouts.py`): `self_escort_capability`
  portata da `False` a `True` sui **cinque loadout dell'A-10C con AIM-9M** — tre del modello `'A-10C Thunderbolt II'` (`Maverick/Gun CAS`,
  `GBU Precision Strike`, `Heavy CAS`, righe 1679, 1713, 1746) e due di `'A-10C II Thunderbolt II'` (`Maverick/Gun CAS`, `Precision Strike`,
  righe 1784, 1818); il dato era incoerente (portano un AIM-9M), e la politica d'armi della F7a lo legge per l'autodifesa
  aria-aria (capitolo 4 §4.33). Nessun cambio di codice; 4 esecuzioni della fotografia cambiate (`S28-CLASS/*/self_defence`).
  I documenti di progetto (`F4_Differenze_Scenari.md`, `Piano_Implementazione_Missione.md`) dicono «5 loadout A-10C II» e
  citano `Low Level Bomb Run` come l'eccezione rimasta `False`: nel registro i cinque loadout sono ripartiti in **due
  modelli** e `Low Level Bomb Run` è un loadout dell'**A-20G Havoc**, non dell'A-10C (capitolo 9 §9.6, voce 22).
- **Sensore visivo di ZSU-57-2 e M163-VADS (D-4c, `37816355`, 2026-11-04)**: campo nuovo `visual` nei due record (`Asset/Vehicle_Data.py:3722`, `:3843`) e, nel codice consumatore, un terzo sensore di `Mobile.detection_range`
  dietro `Mobile.D4C_VISUAL_SENSOR` (capitolo 3 §3.5), un fattore di raggio terrestre e una voce nel ciclo del pianificatore (§7.8). `acquisition_range` aria **6 km = STIMA, confidenza bassa** (nessuna fonte dà la portata di scoperta dei due
  mezzi: Howell/DC-3 riportato a un caccia, intervallo 3-8 km); solo il modo `air`. Dati di fonte a confidenza media: `tracking_range` 5,5 (ZSU) e 5 (M163), `engagement_range` 4 e 1,2. Non è nel `TVD` **di proposito**: un `TVD` entra in `_TVD_eval`
  e in `_reliability_eval` e sposterebbe la normalizzazione globale di tutti i modelli (la ZSU-57-2 è il minimo globale del combat score, 0,2714 secondo la sonda della Proposta §1.4, non rieseguita); `visual` non entra in nessuno score del registro, quindi il combat score
  dei due mezzi **non riflette** la loro capacità di vedere. Effetto sul DES: da «mai un colpo a un aereo» a «ingaggiano entro la portata dell'arma» (scenario S31-VISUAL, capitolo 8 §8.13). Non cambia nessuna esecuzione preesistente (nessuno scenario usava i due modelli).
- **Radar EWR del nucleo (D-4b, `cbc75634`, 2026-11-04)**: otto record nuovi in `Asset/Vehicle_Data.py`, `category` e `roles` `'EWR'`, registrati in coda dopo `S300PS_data` (`:5145-5152`; riferimenti ricalcolati al 2026-11-05, dopo il blocco C): `SCR-270` (`:4663`), `FuMG-80-Freya` (`:4692`), `P-12-Yenisei` (`:4715`),
  `P-18-Terek` (`:4741`), `P-37-Mech` (`:4768`), `1L13-Nebo-SV` (`:4792`), `55Zh6-Nebo` (`:4818`), `AN-TPS-43` (`:4845`). I nomi DCS («1L13 EWR», «55G6 EWR») sono solo commenti, non chiavi. Il sensore è di **sola scoperta aria**:
  `radar['capabilities']['air'] = (True, {tracking_range: 0, acquisition_range: X, engagement_range: 0, multi_target_capacity: 0})` (solo il P-18 ha `multi_target_capacity` 10, di fonte, confidenza media), `ground` e `sea` `False`; nessuna arma (`weapons: {}`),
  `TVD` `False`, nessun `visual`. `acquisition_range` [km]: SCR-270 160, Freya 120, P-12 200, P-18 180, P-37 280, 1L13 250, 55Zh6 400, AN/TPS-43 440; **sono dati di fonte a confidenza da media-alta (P-18, SCR-270) a bassa-media (AN/TPS-43), non uniformi nella quota di riferimento**: il commento di
  ogni record dichiara a quale bersaglio e quota si riferisce (SCR-270: un singolo bombardiere a 6100 m, quindi sovrastima contro un caccia; P-18 e 1L13: caccia a 10 000 m; 55Zh6: caccia a 20 000 m, confidenza media-bassa, da una fonte di seconda mano; Freya, P-12, P-37, AN/TPS-43: quota non qualificata;
  Freya con contraddizione 120/160/200 km fra le fonti). La **scelta di progetto** (decisione 7, «opzione (a)») è un solo `acquisition_range` per record, dalla portata alla quota di crociera, **senza orizzonte nel DES** (limite, capitolo 9).
  **`acquisition_profile`** (coppie `(quota m, portata km)` di fonte) è conservato come dato **solo nei quattro record del nucleo che ne hanno uno** (SCR-270, P-18, 1L13, 55Zh6; i siti fissi ne aggiungono due, AMES-Type-7 e Wassermann, quindi sei su quindici) e **non è letto da nessun codice** (verificato con `grep`: compare solo in `Vehicle_Data.py` e nei test): serve a una Proposta futura sulla curva portata-quota.
  `reliability` dei radar: `{'mtbf': 45, 'mttr': 4}`, **STIMA generica del registro** (decisione 12 dell'utente: i valori di fonte, per esempio MTBF 140 h del P-18, stanno solo nel commento); `antenna_height` dichiarata, **fra gli otto del nucleo, solo** per lo SCR-270 (16,8 m, dedotta da 55 ft), gli altri sette
  usano i 20 m di `SENSOR_HEIGHT_EWR_M` (i siti fissi ne dichiarano tre in più, v. la voce seguente). I **campi non-sensore** (dimensioni, costo, autonomia, velocità, comunicazioni) sono **tutti stime di schema**, prodotte in un solo punto da `_ewr_support_fields(mobility)` (`:4586`; `'mobile'` per SCR-270, P-12, P-18, 1L13, AN/TPS-43;
  `'semi_mobile'` per Freya, P-37, 55Zh6; dal blocco C anche `'fixed'`, v. sotto) e dichiarate tali: servono a soddisfare lo schema di `Vehicle_Data`, non sono dati.
- **Siti EWR fissi (D-4b, blocco C, `efa8f353`, 2026-11-05; Proposta `Proposta_Dati_Sensori_EWR_Siti_Fissi.md`, decisioni C-0..C-4 dell'utente)**: sette radar di installazione fissa nel registro `Vehicle_Data`, che con gli otto del nucleo portano gli **EWR a 15** e il registro a **79 record**
  (conteggio delle righe `Vehicle_Data(**...)` di registrazione, `grep -c`). Il modello è **A**: un `Vehicle` **immobile** con un marcatore esplicito nel record; **niente `Structure` con sensore e nessun registro `Structure_Data`** (oggi `Asset/Structure.py` non ha `detection_range`: verificato con `grep`, nessuna occorrenza di `detection_range`, `def speed` e `fuel`).
  - **Chiavi stabili e ordine di registrazione** (`Asset/Vehicle_Data.py:5155-5161`, record `:4876-5060`): `AN-FPS-117` (`AN_FPS117_data`, `:4876`), `Chain-Home` (`:4901`), `AMES-Type-7` (`:4929`), `AMES-Type-80` (`:4956`), `Wassermann` (`:4984`), `Mammut` (`:5011`), `P-14-Lena` (`:5035`), subito dopo `AN_TPS43_data`.
    **L'AN/FPS-20 è escluso** (decisione C-0): la fonte è contraddittoria (322 o 407 km, entrambe non qualificate, confidenza bassa), quindi non c'è un record con un numero da dichiarare stima. Il nome DCS «FPS-117» resta un commento, non una chiave.
  - **Il marcatore `fixed_site`** (`fixed_site: bool = False`, **ultimo argomento** del costruttore, `Asset/Vehicle_Data.py:71`; assegnato a `self.fixed_site`, `:109`). Il costruttore ne **valida il tipo prima di registrare** il record (`:84-85`, `ValueError` se non è un `bool`), così un record invalido non entra nel registro (test `test_constructor_rejects_a_non_bool_marker`).
    È `True` solo nei sette record (lo imposta il ramo `'fixed'` di `_ewr_support_fields`, `:4647-4648`), `False` per tutti gli altri 72. **Nessuna regola del motore lo legge** (né il DES né il pianificatore: `grep -rn fixed_site` sul codice non di test lo trova solo in `Asset/Vehicle_Data.py`, nel costruttore, in `_ewr_support_fields` e nei commenti): serve a dichiarare l'eccezione nei dati (per esempio il test sulla velocità, v. sotto) e a rendere **meccanica** una futura migrazione a `Structure`
    (`[r for r in registro.values() if r.fixed_site]`), che però richiederà **codice**, non solo dati: `Structure` non ha né `detection_range` né i metodi di `Mobile` (velocità, carburante, sensori). **Nessun interruttore**: sono dati nuovi e un marcatore inerte, non una regola (la stessa ragione del blocco B); se il marcatore diventasse una regola (immobilità imposta, v. limiti), quella avrebbe il suo interruttore.
  - **Il ramo `'fixed'` di `_ewr_support_fields`** (`:4617-4624`, più l'aggiunta del marcatore a `:4647-4648`). Velocità **0** nei tre regimi (`sustained`, `max`, `off_road`, con `consume` 0): è un **dato vero**, il sito non si muove. `range` **1 km**: è un **SEGNAPOSTO di schema, non un'autonomia**, il primo intero positivo, richiesto da `test_range_is_positive_number`
    (`Test/Test_Vehicle_Data.py:320`, che chiede `range > 0` per ogni record e **non è stato toccato**). Con velocità 0 `Fuel_Model.cruise_speed` e `max_speed` danno `None` e un sito fermo non consuma; `Mobile.fuel_autonomy` dà 1000 m (`range` 1 km, `Asset/Mobile.py:1261`; per `range <= 0` darebbe `None`, `:1312-1316`), ma nessuna regola legge l'autonomia di un asset fermo.
    Dimensioni **30 x 10 x 20 m, 50 t** (classe `'big'`, le torri del Chain Home non sono rappresentate), costo **10 M$** (non consumato dal motore) e `consume` 0 sono **stime di schema**, dichiarate nel codice (`:4618-4624`). I rami `'mobile'` e `'semi_mobile'` non cambiano nei valori (controllato dall'esecutore sul diff, rapporto `Rapporti/Rapporto_sensori_C_des-developer.md` §3).
  - **Portate** (`acquisition_range` aria, km; sensore di sola scoperta aria come per il nucleo: `tracking_range` e `engagement_range` 0, `multi_target_capacity` 0 = «non trovato»): `AN-FPS-117` **330** (scheda Lockheed via riassunto di ricerca, Pd 80 % contro 1 m², quota non specificata, confidenza media-alta; la portata strumentale 10-470 km **non** è usata), `Chain-Home` **160** (bombardieri ad alta quota,
    confidenza media; contraddizione 160/190 km), `AMES-Type-7` **140** (contro un bombardiere a 6100 m, confidenza media), `AMES-Type-80` **390** (caccia grande o bombardiere piccolo, confidenza media; 440 km dell'infobox non usato), `Wassermann` **190** (a **6000 m** di quota, non 10 000, confidenza media; i 300 km sono una portata massima strumentale non usata),
    `Mammut` **300** e `P-14-Lena` **400**. Questi ultimi due sono **fonti deboli trattate come STIMA** (bersaglio non qualificato; confidenza media-bassa per il Mammut, bassa-media per il P-14): il commento del record lo dichiara. Due record conservano un `acquisition_profile` di fonte, **non letto da nessun codice**
    (come per il nucleo): `AMES-Type-7` `((150, 16), (6100, 140))` e `Wassermann` `((50, 35), (6000, 190))`; gli altri cinque non ne hanno.
  - **Affidabilità**: `reliability` `{'mtbf': 45, 'mttr': 4}` = la **STIMA generica** del registro (decisione 12) per sei siti. **Eccezione**: `AN-FPS-117` ha `{'mtbf': 2000, 'mttr': 0.75}` **da fonte** (Lockheed: MTBF critico «oltre 2000 h», quindi un limite inferiore; MTTR «meno di 45 min» = 0,75 h per conversione, quindi un limite superiore; confidenza media-alta, decisione C-2): è l'unico EWR del registro con entrambi di fonte.
    Le due grandezze non entrano in nessuna regola del DES; entrano solo negli score del registro, che nessun consumatore legge (v. sotto).
  - **Altezza d'antenna** (`antenna_height` nel dizionario `radar`, letta dal solo pianificatore, §7.8): `Chain-Home` **73 m** (`:4924`, altezza delle torri riceventi), `Wassermann` **37 m** (`:5006`, minimo dell'intervallo 37-57 m del traliccio), `AMES-Type-80` **11,4 m** (`:4977`, torre piramidale di 7,6 m più metà del riflettore, 3,8 m): tutte **DEDOTTE** (decisione C-3) e da leggere come
    **limiti superiori**. Gli altri **quattro** (`AN-FPS-117`, `AMES-Type-7`, `Mammut`, `P-14-Lena`) usano i 20 m di `SENSOR_HEIGHT_EWR_M` (**stima**; per il Type 7 l'antenna è in un pozzo a terra e l'altezza non è data). Il commento di `Logic/Air_Route_Manager.py:658-668` elenca ora i quattro record che dichiarano il dato e gli undici che usano la stima. Nel DES l'altezza non conta (non c'è orizzonte).
  - **Effetti sul resto del registro** (Proposta §1.4, sonda S-2 della Proposta; **non rieseguita** per questo aggiornamento). Il combat score **globale** dei record preesistenti è invariato **per costruzione** (G2: la categoria EWR è fuori dalla popolazione globale, `GLOBAL_COMBAT_SCORE_EXCLUDED_CATEGORIES`, `:64`); il globale dei siti satura in [0, 1] (test dedicato). Si **spostano** invece: gli score di **categoria** EWR degli otto mobili (la popolazione EWR passa da 8 a 15)
    e altri score globali (velocità, portata, radar, affidabilità, disponibilità: il minimo di velocità diventa 0 e l'AN-FPS-117 è il nuovo massimo di MTBF). **Nessun consumatore oggi** (ricerca della Proposta, non rifatta qui): `category_score` non è letto fuori dai moduli dati e dai test, e `Vehicle.set_combat_power` legge il globale. Un consumatore futuro dovrà tenerne conto.
  - **Come si comporta un sito nel motore.** Come gli EWR del nucleo, e senza regole nuove: `isEWR` vero e combat power di terra 0; `build_threat_aa` dà `None`; `Military.air_detection_threats()` include il suo volume di rilevamento; **rileva e non spara mai**, **non consuma** e **è un bersaglio** (`Fire_Control.target_class` lo classifica `air_defence`, `Logic/Fire_Control.py:629-630`);
    `emits_radar` vero ma `sam_category` e profilo AD `None`, quindi è **fuori dal catalogo RWR**; gli inventari di campagna EWR restano vuoti (decisione 17, non ricontrollato nei file). **Nessun cueing EWR→SAM** (D-7, fuori perimetro). Nello scenario di prova della Proposta (sonda S-2, non riverificata) un A-10C lo colpisce.
  - **Limiti** (capitolo 9 §9.1): immobilità **non imposta** dal motore, DES senza orizzonte radar (portate di 300-400 km anche per bersagli radenti, costo di calcolo delle finestre non misurato), copertura angolare non modellata (Mammut circa 100 gradi, Chain-Home 150, trattati come omnidirezionali), torri non rappresentate, siti WWII a lettura manuale senza latenza di plotting.
- **Combat score globale senza EWR (D-4b, G2)**: un EWR non combatte (combat power 0 per definizione, `Context/Context.py:775-777`) e, senza armi né corazza, avrebbe il combat score più basso del registro, abbassando il minimo e **riscalando la combat power di ogni `Vehicle`**.
  `GLOBAL_COMBAT_SCORE_EXCLUDED_CATEGORIES = frozenset({EWR})` (`Asset/Vehicle_Data.py:64`) toglie la categoria dalla popolazione di `get_normalized_combat_score()` **nel solo caso globale** (`category` non passato, `:966-988`; la costante è la stessa per tutti i **15** EWR, siti fissi compresi), e il risultato globale è
  **saturato in [0, 1]** (un EWR normalizzato su una popolazione che non lo contiene resta nell'intervallo). Nessun interruttore (decisione 9). Si **spostano** invece gli score globali `radar`, `weapon`, `reliability` e `availability` dei record preesistenti (per esempio il P-18 è il nuovo massimo
  radar): la Proposta (§1.4) non trova consumatori di questi score fuori dai moduli dati; **non rifatta la ricerca**, ma va tenuta presente da chi ne introdurrà uno.
- **Come si comporta un EWR nel motore** (vale per gli otto del nucleo e per i sette siti fissi; tutto verificato sul codice, nessuna regola nuova): `Vehicle.isEWR` (`Asset/Vehicle.py:298-299`); `build_threat_aa` dà `None` (nessuna arma AD) e `Military.air_detection_threats()` include il suo volume di rilevamento (§7.8); in sessione, secondo la Proposta (§1.3, sonda E-4: dichiarata dalla Proposta, non riverificata qui), **rileva** (percezione condivisa del dominio) e
  **non spara mai** (nessun `AmmunitionEvent` dell'EWR, asserito da `Test_EWR_Data`; come bersaglio è classificato `air_defence`, `Logic/Fire_Control.py:617-629`). **Non emette per gli RWR**: `emits_radar` è `True` (ha un radar aria), ma `sam_category` è `None` perché `roles` contiene solo `'EWR'` e non c'è nessuna arma SAM (`Context/Air_Defense_Efficacy.py:523-552`, `_ROLE_CATEGORY` `:518`),
  quindi un EWR resta **fuori da `default_rwr_catalogue`** (`:697-698`) e il flag `ewr` di `Aircraft_Rwr_Data` resta senza effetto (§7.10). I test sono `Test_EWR_Data.py` (capitolo 8 §8.13; 30 test, di cui 15 dei siti fissi). Gli inventari di campagna (`Initial_Context`/`Actual_Context`) restano a `ag.EWR.value: {}`: la Proposta li lascia vuoti (decisione 17), **non ricontrollato** nei file.

- **Dati per la D-5, la BI e la VA (2026-11-06/10; solo dati, nessun interruttore proprio: quelli del risolutore sono nel capitolo 6 §6.21).**
  - **`dwell_time_s`** [s] nel dizionario del sensore (`radar`, `TVD` o `visual`) di **53 modelli** (dal 2026-11-18; prima solo 10 dei 15 radar EWR): **EWR** 13 con valore su 15 (`Asset/Vehicle_Data.py:4765-5200` circa; SCR-270 60; P-12 e P-18 6; P-37 e 1L13 14,1; 55Zh6 e AN/TPS-43 10; AMES Type 7 30; AMES Type 80 15; P-14 17,3; stime [S]: Freya e Wassermann 60, AN/FPS-117 10), **SAM/AAA** 15 (9 con radar da 1,0 a 12,0 s; 6 con TVD o vista a 3,2 s, approssimazione), **navi** 22 (`Asset/Ship_Data.py`, da 2,0 a 10,0 s), **AWACS** 3 (10 s, `Asset/Aircraft_Data.py`). Periodo di rivisita = 60 / giri al minuto della fonte, della sola funzione di **ricerca**; regola di progetto [S] sugli intervalli (DW9-10, che sostituisce DW-2): regime normale se citato, altrimenti media geometrica degli estremi del periodo; Type 80 poggia su un'interpretazione [S]. Accanto al valore la chiave **`search_model`** (stringa documentale, nessun codice la legge). 24 dei 43 valori nuovi sono stime [S] elencate, con banda di incertezza, in `Analysis/Document/Registro_Dwell_Stimati.md`.
    **Non lo dichiarano** Chain Home (antenna fissa a illuminazione continua), Mammut (schiera fissa senza cadenza né analogo) e il sottomarino Type 093 (sonar passivo); **gli aerei diversi dagli AWACS sono esclusi per decisione dell'utente**. Valore **fisso** per sensore: nessuna dipendenza da distanza, modo o carico del radar (rinvio dichiarato, capitolo 4 §4.36 e capitolo 9). Chiave **opzionale**: assente = legge di Pd invariata. Lettori in `Asset/Mobile.py`: `detection_dwell_time(mode, range_type)` (`:1692`,
    il dwell del sensore con la portata massima, stessa esclusione del visivo di `detection_range`) e l'helper `_sensor_dwell_s` (`:1572`: `None` se manca, non è un numero finito `> 0`, mai un'eccezione); il pianificatore legge lo stesso valore (`DetectionThreat.dwell_time_s`, §7.8). Test dei valori: `Test/Test_EWR_Data.py:472-495` (13 EWR) e `Test/Test_Dwell_Data.py` (nuovo, 10 test: SAM/AAA, TVD/vista, navi, AWACS, completezza del perimetro, `search_model`; **12 dal 2026-11-18, serie S36**, con `TestDwellOfTwoSensorRecord`: il sensore vincente di un record a due sensori e il limite `range_type`, capitolo 8 §8.14 «S36»); dei lettori: `Test/Test_Mobile.py`.
  - **Campi BI nei registri d'arma** (blocco 1, `61df9437`; decisioni D1-D6 della Proposta dati): `munition_class`, `ad_detectable`, `diameter_mm`, `mass_kg` nei **52 `MISSILES_ASM`** (44 aerei in `Asset/Aircraft_Weapon_Data.py`, 8 navali in `Asset/Ship_Weapon_Data.py`), **stime di progetto [S]** su fonti aperte, non dati tarati. Il motore legge `munition_class` e `ad_detectable` (`Logic/Fire_Control.py:766`, `:804`), **non**
    `diameter_mm` né `mass_kg` (dati di supporto). **I commenti di testa dei due registri (`Aircraft_Weapon_Data.py:2115`, `Ship_Weapon_Data.py:1239`) dicevano «Nessuno è ancora letto dal motore», superato dal blocco 2: corretti da `dad7c66f` (2026-11-14), verificato il 2026-11-19** (capitolo 9 §9.6, voce 30). Regola e conteggi (32 `True`, 20 `False`): capitolo 4 §4.24.
  - **VA: nessun dato nuovo.** Usa i campi già nei registri: `min_altitude`/`max_altitude` (m, relativi al tiratore) di `Ground_Weapon_Data` e `Ship_Weapon_Data`, e `max_height` (km, assoluta) di `Aircraft_Weapon_Data`, copiati nella `ShotSpec` da `Fire_Control.shot_spec_for` (capitolo 4 §4.16, §4.37).

## 7.13 Dati di campagna: i tempi di turnaround e riparazione e `Campaign_State` (F8c, F8-R)

Due moduli già esistenti, `Context/Context.py` e `Context/Campaign_State.py`, hanno ricevuto nella F8 i dati e le funzioni che servono al ciclo di
campagna (capitolo 6 §6.26-6.27). Nessuno dei due è letto da `run_session`.

### I tempi: `Context/Context.py:1013-1038` (decisione 19, D6.b-d; ricerca F8-R)

Cinque costanti, dopo `AIR_MILITARY_CRAFT_ASSET`, in **secondi**. Le ha scritte l'esecutore della F8c (blocco 1, `fea7f512`) come **STIME DI PROGETTO** (ordini di
grandezza scelti perché abbiano il rapporto giusto con sessioni di 2 h: un caccia atterrato a metà sessione salta la successiva, un bombardiere pesante ne
salta quattro), e il commit `dc53af99` (F8-R, 2026-10-23, valori **approvati dall'utente**) ne ha sostituiti **sette** (i sei della §6 della ricerca più `SEA_TURNAROUND_S`, dopo la ricerca mirata D4) con valori ricavati da una ricerca web
(`Analysis/Document/Ricerca_Turnaround_Riparazione.md`). **Nessun valore è un dato tarato.** Livello di verifica della ricerca (§1 e §5 del documento): **una
sola fonte è stata verificata sulla pagina originale** (Hadley, *Air & Space Forces Magazine*, 12/02/2025, F-35: «circa 3 h per preparare una sortie»); le altre
sono riportate dal motore di ricerca e **non riverificate** (pagine che hanno risposto 402, 403 o errori di rete) oppure di forum o siti secondari.

| Costante | Chiave | Valore | Provenienza (commento del codice e ricerca) |
|---|---|---|---|
| `AIR_TURNAROUND_S` (`:1018-1028`) | `Fighter` | 10 800 s (3 h) | F-35 ~3 h (**verificata**, ma di un solo velivolo); una formula attribuita a RAND (3,4 h + 0,68 × ore di volo) è solo in un forum, **non verificata**; confidenza media-bassa. Era 7 200 |
| | `Fighter_Bomber`, `Attacker` | 10 800 s | **per analogia con `Fighter`**, nessuna fonte specifica (era 9 000) |
| | `Bomber` | 16 200 s (4,5 h) | «4-5 h» di un colonnello PACAF (2003), **riportata e non riverificata**; la ricerca di conferma non ha ritrovato la frase; confidenza media-bassa. Era 14 400 |
| | `Heavy_Bomber` | 28 800 s (8 h) | **STIMA DI PROGETTO** invariata: nessuna fonte affidabile su B-52/B-1 |
| | `Awacs` | 43 200 s (12 h) | 1-2 sortite al giorno e ~8 h di autonomia (fonti riportate, non riverificate); confidenza bassa. Era 14 400 |
| | `Recon` | 7 200 s (2 h) | **STIMA DI PROGETTO** invariata: nessun turnaround trovato (solo tassi di sortita) |
| | `Transport` | 10 800 s (3 h) | C-17 da 2 h (turn ottimizzato) a 4-8 h (fonti riportate); stima **confermata**, invariata |
| | `Helicopter` | 5 400 s (1,5 h) | **STIMA DI PROGETTO** invariata (il FARP di 45-60 min è documentato ma senza le ispezioni a terra) |
| `AIR_TURNAROUND_DEFAULT_S` (`:1029`) | classe aerea ignota | 10 800 s | segue le classi tattiche (era 9 000) |
| `GROUND_TURNAROUND_S` (`:1030`) | reparto terrestre | 21 600 s (6 h) | **STIMA DI PROGETTO**, **nessuna fonte** con tempi in ore per un reparto meccanizzato |
| `SEA_TURNAROUND_S` (`:1031-1032`) | nave | 172 800 s (48 h) | **STIMA INFORMATA, solo indicativa e senza fonte numerica**: nessuna durata pubblica per ricaricare i VLS in banchina; le fonti sono qualitative (giorni per la ricarica, settimane contando il rientro). Era 43 200 (12 h), giudicata «probabilmente troppo bassa». Per navi senza missili in VLS il tempo reale è minore |
| `REPAIR_TIME_FULL_S` (`:1034-1038`) | `'air'` | 86 400 s (24 h) | riparazione rapida *temporanea* (ABDR): 72% in 24 h (aviazione israeliana, 1973), livello «eccellente» NATO STO 50% a 24 h e 80% a 48 h (fonti riportate, non riverificate); confidenza media per quel significato. Invariato |
| | `'ground'` | 86 400 s (24 h) | un esercito rimise in battaglia l'80% dei carri danneggiati in 24 h (DTIC, esercito non nominato); confidenza bassa. Invariato |
| | `'sea'` | 259 200 s (72 h) | riparazione **temporanea in porto** (decisione D3 dell'utente): il danno grave di una nave (mesi in cantiere) **non è modellato** ed è lavoro della logistica (F8d, non fatta). Invariato |

Sono valori per **classe e per dominio**, uguali per chi ha volato 10 minuti e per chi ne ha volati 120; la riparazione è per un danno da 100 a 0, **lineare** nel
danno (`Readiness.repair_s`, capitolo 6 §6.26). `Asset.repair_time`/`t2r` (il segnaposto `(1, 7)` di unità ignota, ancora nelle tabelle di `Context`) **non è
usato**. Un'avvertenza di lettura: i test della F8 sono scritti sulle **costanti e sul registro**, non sui numeri (S30 ne calcola gli istanti), quindi un
nuovo commit di soli dati non rompe i test; lo ha dimostrato la F8-R, che ha cambiato sette valori lasciando il confronto a 986 identiche (dichiarato
dalla sessione principale, non rieseguito per questo aggiornamento).

### `Context/Campaign_State.py`: posizione e registro (F8c, `6d3497bc`)

`CampaignState` (764 righe, 725 a `dcedc541`; 760 a `dc53af99`, prima della pulizia del docstring) salva istantanee di campagna per «missione di campagna» (`mission_id` qui è una sessione di campagna, **non** la `Mission`
di una sessione). Tre modifiche, tutte con un default che riproduce il comportamento di prima (`Campaign_State.py:245-263`, `:337-374`, `:650-671`):

- **`restore(mission_id, regions, restore_position=False)`** (`:337`). L'istantanea salvava già la posizione degli asset (`_serialize_asset`, campo
  `position` con `x`, `y`, `z`, `:482-508`), ma il ripristino non la riportava. Con `restore_position=True` il flag è inoltrato a `_restore_region` (`:547`),
  `_restore_block` (`:602`) e `_restore_asset` (`:650`), che per ogni asset vivo con `position` non `None` nell'istantanea assegna
  `asset.position = Point3D(x, y, z)` (`:663-671`; un errore è un warning, come per gli altri campi). Con il default `False` la posizione degli asset
  vivi **non** è toccata. Nuovo import: `sympy.Point3D` (`:8`).
- **`add_ledger(mission_id, ledger)`** (`:245-258`): salva il dizionario del registro (`CampaignLedger.to_dict()`) in `_state[mission_id]["ledger"]`;
  `KeyError` se la missione di campagna non è registrata (cioè se non c'è almeno un'istantanea con quell'id). **`get_ledger(mission_id)`** (`:260-263`):
  il dizionario salvato, oppure `None` (anche per un id non registrato). Nessun import di `Command`: è il chiamante a convertire con `CampaignLedger.from_dict`. Le
  istantanee di regione/blocco (`add_region_snapshot`, `add_block_snapshot`) scrivono solo sotto `regions` e **non** cancellano il registro; `save`/`load`
  lo portano su JSON con il resto (`:380-401`).
- Il docstring della classe (`:18-132`, struttura interna e «Write/Read/Restore API») descrive ora anche il registro: la chiave `"ledger": dict` (facoltativa, `CampaignLedger.to_dict()`) sotto `mission_id`,
  `add_ledger(mission_id, ledger)`, `get_ledger(mission_id) → Optional[Dict]` e `restore(mission_id, regions, restore_position=False)` con la nota sulla posizione. La lacuna è stata chiusa
  da una pulizia di soli docstring (`f009eb43`, punti P7-P10 della Proposta del difetto 26; capitolo 9 §9.6 voce 27, **CHIUSA**); nessuna riga di codice eseguibile è cambiata.

`CampaignState` **non ha chiamanti di produzione** (solo `Test_Campaign_State` e lo scenario S30): né il conduttore di campagna né `run_session` lo usano; lo scenario
S30 prova il giro registro → istantanea → registro identico e posizione ripristinata su forze ricostruite (capitolo 8 §8.12).
