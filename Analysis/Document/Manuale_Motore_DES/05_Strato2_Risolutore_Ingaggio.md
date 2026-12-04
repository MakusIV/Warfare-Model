# Capitolo 4 — Lo strato 2: il risolutore d'ingaggio

Modulo: `Logic/Engagement_Resolver.py`. È il modulo più esteso del motore (**4617 righe a `fd2af921`**, 4574 a `a99bb3d4`, 4569 a `a389cadb`, 3872 a `dcedc541`, 3445 a
`a784a9e7`, 3160 a `84a47670`, 2858 a `533cd1f5`, 2063 a `6754bf1c`) e il primo punto in cui entra la casualità, sempre e
solo attraverso l'RNG di sessione passato dal chiamante (`Logic/Engagement_Resolver.py:9-10`).

> **Aggiornamento 2026-12-04 (regola VA ACCESA di default; codice `5140d5e8`, merge `08c87ff1`; nessuna fotografia nuova).** `Engagement_Resolver.VA_ENGAGEMENT_ALTITUDE_BAND` è **`True`** (`Logic/Engagement_Resolver.py:638`, commento a `:627-637`; era `False` a `:635` a `a9b0d30a`) per decisione dell'utente del 2026-12-03 (`Proposta_VA_Accensione.md`, Q-VA-1 = A, Q-VA-2 = (a), Q-VA-3 = (a)). Nel motore cambia **una sola riga eseguibile** (il default) più il docstring del modulo (`:153-154`) e quello di `Logic/Fire_Control.py` (`:94-96`); **nessuna estrazione RNG nuova né spostata**. L'interruttore è ancora letto una volta per run (`self.altitude_band`, `:2098`) e **resta nel codice**: spento riproduce il filtro di quota statico sulla posizione di partenza (la sua eliminazione sarà una Proposta separata, `Proposta_VA_Accensione.md` §7). **Effetto sulla fotografia da 1203 esecuzioni (`402da00b`): `IDENTICAL`, 0 cambiate, 0 nuove, 0 mancanti; nessuna fotografia nuova.** Il motivo (Proposta §1.2-§1.3): fuori da S34 gli aerei restano alla quota di partenza, quindi né le scelte d'arma con le quote dell'istante, né gli ingressi nel volume con fascia o tetto, né i tentativi di rinvio danno un esito diverso; le varianti di S34-BAND fissano da sé lo stato dell'interruttore (`Test/Test_Session_Scenarios_S34.py:68-73`, `patch.object` a `:105`), quindi le `_on` erano già accese. Le armi della tabella di test (`Test/Scenario_Fixtures.py`, `SHOTS` senza portata né fascia, fire control senza la keyword `altitudes`) **non erano un prerequisito** dell'accensione: la regola non le tocca, accesa o spenta (Proposta §1.5, decisione Q-VA-2 (a)). Test nuovo a guardia del default: `TestEngagementAltitude.test_switch_is_on_by_default` (`Test/Test_Engagement_Resolver.py:2343-2345`; la classe passa a **15 test**). Suite `Ran 4982`, `OK (skipped=7)`, e confronto: numeri **dichiarati** dalla Proposta e dal merge, **non rieseguiti** per questo aggiornamento. **Spostamento dei `:riga`** di `Logic/Engagement_Resolver.py` da `a9b0d30a` a `5140d5e8`: **+1** fra `:151` e `:626`, **+3** dopo `:635`; in questo capitolo sono ricalcolati solo quelli di §4.37 e quelli che questo aggiornamento scrive. **Interruttori del risolutore oggi: D-5, PB e VA, tutti `True`** (capitolo 6 §6.21). Le frasi «VA spenta (default)» delle note qui sotto sono lo **stato di allora**.

> **Aggiornamento 2026-12-03 (regola BI SENZA INTERRUTTORE; codice `a9b0d30a`, merge `93d0967b`, fotografia nuova da 1203 `402da00b`).** L'interruttore `BI_AD_TARGET_RULE` è **eliminato** (`Proposta_BI_Pulizia_Interruttore.md`, decisioni dell'utente Q-BP-1 = A, Q-BP-2 = (a), Q-BP-3 = (a)): la regola BI si applica **sempre**. Nel risolutore spariscono la costante e il campo `self.ad_target_rule` di `_EngagementRun` (`__init__` tiene solo `self.ad_domain_cache`, `Engagement_Resolver.py:2054-2055`); `_admissible` (`:3709-3715`) risponde «ammesso» solo se la `ShotSpec` non dichiara i domini (`intercept_domains is None`), altrimenti se il dominio dell'intercettore è fra quelli dichiarati; il conteggio dei colpi intercettabili di una salva (`:3903-3906`) esclude i colpi con domini dichiarati e vuoti. Con l'interruttore acceso, che era il default, entrambe le espressioni davano già lo stesso valore: **nessuna estrazione cambiata, nessuna esecuzione cambiata**. Nei test: tolte le 4 varianti `_off` di S35-ADTGT (ora 4 varianti `_on` × 4 semi = 16 esecuzioni; i nomi `_on` restano quelli della fotografia), tolte `TestS19AdTargetRule` e `run_variant_with_results` di S19AD; **nuova** `TestS35L1UnseenLauncher` (`Test/Test_Session_Scenarios_S35.py:290`, **fuori dalla fotografia**): il caso L1 «lanciatore dentro la zona ma non rilevato: i suoi colpi si intercettano» con armi che la BI ammette (§4.24, «Regola BI»). Suite `Ran 4981`, `OK (skipped=7)`; confronto 1203 identiche + 16 `MISSING` (le `_off`); fotografia nuova da 1203 installata dall'utente (`402da00b`): numeri **dichiarati** dal messaggio di `a9b0d30a` e dai commit della sessione principale, **non rieseguiti** qui. Il risolutore passa da 4664 a **4653 righe**: i `:riga` dopo `:624` scorrono di −8, dopo `__init__` (`:2054`) di −10; in questo capitolo sono **ricalcolati a `a9b0d30a` solo** quelli che questo aggiornamento scrive. **Interruttori del risolutore oggi: D-5 e PB `True`, VA `False`** (capitolo 6 §6.21). La nota del 2026-12-01 qui sotto è storia: lo stato «spento» non esiste più se non nella storia git.
>
> **Aggiornamento 2026-12-01 (regola BI ACCESA di default; codice `b7a76cb2`, fotografia nuova `1b1d8251`).** `Engagement_Resolver.BI_AD_TARGET_RULE` era **`True`** (`:632`; era `False` a `:630`): accensione `b03e611e`, merge `b7a76cb2` (`Proposta_BI_Accensione.md`, opzione A di Q-BA-1), per decisione dell'utente del 2026-12-01 dopo la lettura di `Rapporti/BI_Esecuzioni_Cambiate.md`. **L'interruttore esiste ancora** (la sua eliminazione sarà una Proposta separata): spento riproduce il comportamento di prima, cioè nessun filtro. Nel motore cambia **una sola riga eseguibile** (il default) più commenti e docstring; **nessuna estrazione RNG in più né in ordine diverso**. **La regola, per intero:** una difesa aerea ferma solo i colpi che il **suo dominio** (terrestre o navale) può considerare bersagli. **Maverick** (classe `tactical`, `ad_detectable` fisso `False`, decisione BI-6), **ARM**, **ATGM** e **bombe guidate** non sono bersagli delle difese **terrestri**; i **navali** fermano gli antinave e i missili `ad_detectable`; **cruise** e **balistici** sono bersagli di entrambi; le armi della tabella di test (`test:*`, `intercept_domains = None`) restano **fuori dal filtro** (BI-8 (a)). **Effetto sulla fotografia da 1219 esecuzioni** (sonda e confronto dell'esecutore coincidono): **7 cambiate, 1212 identiche, 0 nuove, 0 mancanti**, tutte `S19AD`: le 6 `tor_rear` (`S19-0..5`: il Tor non ferma più nessun Maverick, 6 intercettazioni per seme → 0, e spara agli A-10C; più colpi Red-Line, meno Maverick lanciati, più A-10C abbattuti; in `S19-1` e `S19-3` l'esito della forza Blue-CAS (gli A-10C) passa da `held` a `destroyed`: letto in `force_outcomes` sui due file della fotografia, `1b1d8251^` e `1b1d8251`) e `S19-4/tor_forward_ifv_only` (i 2 Maverick di `cas1` che il Tor fermava arrivano al danno). S2, S6, S11, S16 usano armi `test:*` (nessun vincolo); S35 non cambia (ogni variante fissa da sé l'interruttore). **Fotografia nuova installata dall'utente** (`1b1d8251`, stesse chiavi, cambiano solo quelle 7 esecuzioni). Suite `Ran 4991`, `OK (skipped=7)`: numero **dichiarato** da `Rapporti/Rapporto_BI_Accensione_des-developer.md` e dal messaggio del merge, **non rieseguito** per questo aggiornamento. **Interruttori del risolutore oggi: D-5, PB e BI `True`, VA `False`** (capitolo 6 §6.21). **Spostamento dei `:riga`:** in `Logic/Engagement_Resolver.py` tutto ciò che sta **dopo `:630` si sposta di +2** (il commento dell'interruttore passa da 3 a 5 righe); `Logic/Fire_Control.py` non cambia. Dove questo capitolo cita una riga del risolutore oltre `:630` per un dato che l'aggiornamento tocca (§4.4, §4.5, §4.24 sottosezioni BI e S19AD), il numero è stato **ricontrollato a `b7a76cb2`**; **gli altri `:riga` restano quelli indicati nelle note precedenti** (applicare il +2). Il testo storico (prima del 2026-12-01: «spento di default», «nessun codice di produzione la accende», la sonda B-1 del 2026-11-08) **resta** e dove serve è annotato come superato.

> **Stato del capitolo dopo l'aggiornamento 2026-11-13.** Il capitolo descrive il codice a `a389cadb` (ultimo commit che tocca un sorgente
> sotto `Code/`; `3b5edf49` tocca solo la fotografia). Le sezioni **nuove o riscritte** — **§4.35 (FP), §4.36 (D-5), §4.37 (VA)**, §4.2, §4.11, §4.12,
> §4.17, §4.24 (sottosezione BI e diagramma D130), §4.26 e le righe di `ShotSpec` e `Detection` in §4.4 e §4.13 — hanno i riferimenti `:riga` **verificati
> sul codice a `a389cadb`** (`Engagement_Resolver.py` 4569 righe, `Fire_Control.py` 1217, `Contact_Scheduler.py` 1662, `Session_Simulator.py` 3198).
> **Le sezioni rimaste identiche** (§4.3, §4.5-§4.10, §4.14, §4.15, §4.16bis, §4.18-§4.23, §4.25, §4.27-§4.34) avevano i `:riga` di `dcedc541` (file invariato a `fa5fbf1e`) o, per la BI, di `d7813251`; da allora il risolutore ha guadagnato la D-5 (`8943b292`),
> la BI (`0f275d55`), la VA (`585dbc65`) e la FP (da `c1f39787` alla pulizia `2c89ca88`), circa 700 righe sparse. **In queste sezioni i riferimenti a `Logic/Engagement_Resolver.py` sono stati ricalcolati il 2026-11-13** con la mappa delle righe `dcedc541` → `a389cadb` (confronto riga per riga dei due file con `difflib`: si sposta solo una riga rimasta identica, e solo se
> l'identificatore citato vicino al riferimento compare nella riga o nella funzione, sia prima sia dopo): **132 riferimenti rimappati automaticamente e 26 corretti a mano** (righe riscritte o riferimenti già errati a `dcedc541`: `STATIONARY_EPS`, le costanti dell'ingresso di ricognizione); i riferimenti di quelle sezioni ad altri moduli (`Doctrine`, `Air_Defense_Efficacy`, `Weapon_Stores`, `Weapon_Delivery`, `Context`),
> che non sono cambiati, restano quelli di prima; per `Fire_Control.py` ne sono stati rimappati 11 (§4.16bis, §4.20, §4.33, §4.34). **Restano quelli di `dcedc541` e sono sfasati** i riferimenti delle sezioni **parzialmente riscritte** non nominate sopra fra le «nuove o riscritte» (§4.1, §4.4, §4.13, §4.16: la tabella `ShotSpec` e i punti che ho toccato sono corretti, il resto no) e i pochi riferimenti per cui il controllo
> dell'identificatore non ha dato un esito univoco (circa 60 su 260, per lo più a moduli non cambiati; non ho potuto distinguerli tutti dagli errori a mano). Per ritrovare un simbolo si cerchi per nome, o si usi la tabella dei simboli dell'atlante (`11a_Atlante_Risolutore.md`, §10A.4, righe di `a389cadb`).

> **Aggiornamento 2026-11-20 (Pd sul bordo della portata ricalibrata e ACCESA; codice `fd2af921`, fotografia nuova `a910dc15`).** Dopo `a99bb3d4` cambia **una regola del risolutore**, sulla legge di Pd (§4.2), dietro un interruttore nuovo (`Proposta_Pd_Bordo_Portata.md`, sigla **PB**; blocco 1 `598af98e`, spento; blocco 3 `fd2af921`, **acceso per decisione dell'utente il 2026-11-20**). (1) **`PD_EDGE_RECALIBRATION = True`** (`Engagement_Resolver.py:567`) e **`PD_AT_ACQUISITION_RANGE_RECALIBRATED = 0.2`** (`:574`, **STIMA DICHIARATA senza fonte**, decisione PB-2: l'utente giudicava 0,5 alta, valori attesi 0,1-0,3, 0,2 è il centro dell'intervallo); la costante di prima, `PD_AT_ACQUISITION_RANGE = 0.5` (`:558`), resta nel file ed è la legge **con l'interruttore spento**. La funzione **`pd_at_acquisition_range()`** (`:1243-1255`) legge le due costanti a ogni chiamata e restituisce quella in vigore; la usano `detection_probability` (`:1258-1289`) e `detection_radius` (`:1291-1322`), e quindi anche la metrica del pianificatore di rotta (`Air_Route_Manager.Path.compute_detection_metrics` chiama `detection_probability`, `:1162` e `:1199`: decisione PB-3). (2) **Nessuna estrazione in più né in ordine diverso** in nessuno dei due stati (commento a `:560-566`): l'estrazione precede la Pd, cambiano l'esito e il raggio del rilevamento e, a valle, gli ingaggi e le estrazioni di tiro. (3) **La fotografia è stata sostituita** da una nuova da **1219** esecuzioni (`a910dc15`): rispetto alla precedente, anch'essa da 1219 e con la legge di prima, **716 esecuzioni cambiate, 503 identiche, 0 nuove, 0 mancanti** (conteggio sui due file, capitolo 8 §8.7); le 36 attese ma non cambiate (**15 `ORC-*` e 21 `S23-HOLD`**) hanno l'interruttore **fissato a spento nei loro test** (decisione PB-6 (A)). Suite a `fd2af921`: `Ran 4973`, `OK (skipped=7)` (numero **dichiarato** dal messaggio del commit, non verificabile da un file in questo aggiornamento: v. capitolo 8 §8.7). Rapporti di lettura: `Rapporti/PB_Esecuzioni_Cambiate.md` (R1) e `Rapporti/PB_R3_Campione_Esecuzioni.md` (R3). **Spostamento dei `:riga`** in `Logic/Engagement_Resolver.py` rispetto a `a389cadb` (confronto `git diff a389cadb HEAD -U0` del solo file; gli altri file del core non cambiano da `a99bb3d4`, salvo test): `:1-15` +0; `:16-545` da +1 a +8 (sparso nei docstring di modulo; **+8** dopo `:195`); `:546-585` da +9 a +25 (le costanti della PB); `:586-1213` **+28**; `:1214-1263` da +43 a +47 (funzione d'accesso e legge di Pd); da `:1264` in poi **+48**. **I `:riga` del resto del capitolo non sono ricalcolati**: per quelli a `a389cadb` si applica la tabella, per quelli a `a99bb3d4` (la tabella del 2026-11-18, che ha già il +5 dopo `:595`) la differenza fra le due colonne; **sono ricalcolati e verificati a `fd2af921` solo** quelli che questo aggiornamento scrive (§4.2) e quelli della tabella degli interruttori (capitolo 6 §6.21). Per ritrovare un simbolo si cerchi per nome.

> **Aggiornamento 2026-11-18 (DW-9 rivista e accensione di `D5_DWELL_TIME`; codice `a99bb3d4`).** Dopo `a389cadb` il codice di questo capitolo cambia in tre modi: (1) i **dati**: `dwell_time_s` e `search_model` entrano nel dizionario del sensore di altri **43 record** (SAM/AAA, TVD e vista, EWR rimasti, navi, AWACS) e 10 EWR sono riallineati, per un totale di **53 modelli con valore** (§4.36); (2) l'interruttore **`D5_DWELL_TIME` è ora `True`** (`Engagement_Resolver.py:596`, commit `ef8f657e`): la D-5 non è più «spenta di default» e la frase «nessun codice di produzione la accende» **non vale più**; (3) solo testo: docstring e commenti. **Nessun'altra regola del risolutore cambia.** Sono **riscritte e verificate sul codice a `a99bb3d4`** la tabella qui sotto, le righe che citano il default della D-5 (§4.2, §4.35, §4.36) e **§4.36 per intero**. **Spostamento dei `:riga`** rispetto a `a389cadb` (confronto `git diff a389cadb a99bb3d4` dei tre file): in `Logic/Engagement_Resolver.py` **+5 righe per tutto ciò che sta dopo `:595`** (sopra, +1..+4 sparse nei docstring di modulo), in `Logic/Session_Simulator.py` **+1 dopo circa `:421`**; `Logic/Air_Route_Manager.py` e `Asset/Mobile.py` (salvo il docstring di `detection_dwell_time`, `:1692`) non spostano nulla di rilevante. **I `:riga` del resto del capitolo sono ancora quelli di `a389cadb`** (non ricalcolati: applicare il +5 al risolutore e il +1 al simulatore, oppure cercare per nome o nella tabella dei simboli dell'atlante).

**Aggiornamento 2026-11-13 (D-5, BI, VA, FP: le quattro funzioni già nel codice e finora non descritte).** Il risolutore ha acquisito, in quest'ordine, quattro funzioni.
Tre sono **regole di modello** con un **interruttore proprio** letto da `Engagement_Resolver` (D-5, BI, VA; **a `a389cadb` BI e VA erano spente** di default e nessun codice di produzione le accendeva; **dal 2026-12-01 la BI è accesa di default e dal 2026-12-03 è senza interruttore (v. le note in testa): la VA, rimasta spenta fino ad allora, è accesa di default dal 2026-12-03 (nota del 2026-12-04)**; **la D-5 è accesa di default dal 2026-11-18**, v. la nota di aggiornamento sopra);
la quarta, la **FP**, è una regola **senza interruttore** (l'interruttore temporaneo `FP_PER_PASS_DETECTION`, acceso il 2026-11-12, è stato **eliminato il 2026-11-13** insieme ai rami
`pass_rng is None`, `Proposta_FP_Pulizia_Interruttore.md`: la costante non esiste più nel codice). In nessuno dei casi cambia il numero o l'ordine delle estrazioni dello stream `rng` dell'ingaggio.

| Funzione | Cosa cambia | Interruttore (riga a `a389cadb`; **a `fd2af921` fra parentesi quadre**) | Commit | Sezione |
|---|---|---|---|---|
| **D-5** permanenza nel volume | Pd moltiplicata per `min(1, permanenza / dwell_time_s)` per i sensori che dichiarano un periodo di rivisita (dalla DW-9: 53 modelli, v. §4.36) | `D5_DWELL_TIME = True` (`:596` a `a99bb3d4` [**`:619`**], **acceso di default dal 2026-11-18**; era `False` a `:591`) | `8943b292` (blocco A), DW-9 `dd93b8c7`-`c075aeef`, accensione `ef8f657e` | §4.36 |
| **BI** bersagli intercettabili | un intercettore ferma un colpo solo se il suo dominio (`land`/`naval`) è fra gli `intercept_domains` della `ShotSpec` | **nessuno dal 2026-12-03** (regola sempre attiva); fu `BI_AD_TARGET_RULE = False` (`:597` [**`:625`**]), `True` dal 2026-12-01 (`:632`, accensione `b03e611e`, merge `b7a76cb2`), eliminato con `a9b0d30a` (merge `93d0967b`) | `61df9437`, `0f275d55`, `8ac1b0f7` | §4.24 |
| **VA** quota nel volume d'ingaggio | volume d'ingaggio = sfera ∩ fascia di quota, valutato nel tempo; quote all'istante della decisione; rinvio della decisione | `VA_ENGAGEMENT_ALTITUDE_BAND = True` (`:638` a `5140d5e8`, **acceso di default dal 2026-12-03**; era `False` a `:608` [**`:636`**]) | `585dbc65` (blocco 1), `5d87f03d` (blocco 2), accensione `5140d5e8` (merge `08c87ff1`) | §4.37 |
| **PB** Pd al bordo della portata (**dal 2026-11-19; acceso il 2026-11-20**) | la Pd sul bordo della portata è `0.2` (stima senza fonte) invece di `0.5`; la metrica del pianificatore segue | `PD_EDGE_RECALIBRATION = True` (non esisteva a `a389cadb` [**`:567`**], **acceso dal 2026-11-20**; nata `False`) | `598af98e` (blocco 1), `fd2af921` (blocco 3, accensione) | §4.2 |
| **FP** rilevamento per passaggio | un'occasione di rilevamento per ogni passaggio nel volume **proprio** dell'osservatore, non una per finestra | **nessuno** (regola sempre attiva) | `c1f39787`, `fb1dc1f7`, `770cdb2b`, `a22b3930`; interruttore acceso `28df28b8`, eliminato `2c89ca88` | §4.35 |

Numeri di verifica (dichiarati da `Proposta_FP_Pulizia_Interruttore.md` e da `F4_Differenze_Scenari.md`, **non rieseguiti** per questo aggiornamento): suite `Ran 4914`, `OK (skipped=7)`;
fotografia di non regressione di **1103 esecuzioni** (installata il 2026-11-13, `3b5edf49`; conteggio fatto sul file: 1103 chiavi, `errors` vuoto); la pulizia dell'interruttore FP ha dato 0 esecuzioni cambiate
(`UNCHANGED (1103)`). Capitolo 8 §8.14 per gli scenari S32-DWELL, S33-PASSES, S34-BAND, S35-ADTGT.

**Aggiornamento 2026-11-18 (serie S36, nessuna riga del risolutore cambia).** Fotografia **installata il 2026-11-18: 1103 esecuzioni** (conteggio sul file di allora); **la cattura con la serie S36 ne ha 1219 (1103 + 116 `NEW`) e la fotografia da 1219 è stata INSTALLATA il 2026-11-19** (`fdb78b86`, su richiesta dell'utente; capitolo 8 §8.7). Al 2026-11-18, prima dell'installazione: suite `Ran 4961`, `OK (skipped=7)`, confronto completo 1103 identiche + 116 `NEW`, 0 `CHANGED`, 0 `MISSING`: numeri dichiarati da `F4_Differenze_Scenari.md` (sezione S36, verificati dalla sessione principale), **non rieseguiti** qui. Le cinque unità S36 provano la D-5 con i dwell reali sulle `Detection` (§4.36, capitolo 8 §8.14 «S36»); la voce `detections` della fotografia vale solo per quelle unità (capitolo 8 §8.7).

**Riferimenti.** Un riferimento `:riga` senza percorso vale per `Logic/Engagement_Resolver.py` salvo diversa indicazione nella sezione.

Il capitolo copre anche `Logic/Fire_Control.py` (§4.16-4.17, §4.16bis, §4.20), un modulo satellite
che **non modifica** il contratto del risolutore: fornisce una `fire_control` reale, dai registri
d'arma, da iniettare al posto di una tabella di test, con il cannone di bordo come arma candidata
(§4.16bis, decisione A2, commit `8bd69727`) e, per le bombe, gittata e tempo di caduta da una
balistica reale (§4.20, decisione B6, commit `6754bf1c`); la nebbia di guerra (§4.18), due
costruttori del fattore `detection_factor` già previsto dal contratto del §4.2; la **scorta per
modello d'arma** (§4.19, `Asset/Weapon_Stores.py`, commit `1d0c1127`).

**Aggiornamento a `533cd1f5`.** Dal 2026-09-28 al 2026-09-30 il risolutore ha acquisito sei
meccanismi, descritti nelle sezioni nuove §4.21-4.26 e integrati nelle sezioni preesistenti:

| Meccanismo | Commit | Sezione |
|---|---|---|
| Soglia di rottura stocastica (tempra per forza, morale, rapporto di forze percepito, fuoco senza risposta, postura) | `72c7f7c8` | §4.7, §4.21 |
| Efficacia antiaerea E(N), sistema di puntamento condiviso, minaccia su dotazione stimata | `72c7f7c8`, `4d225ffb` | §4.22 |
| RWR per classi e modalità, classificazione SAM per sistema | `4d225ffb`, `d261062c` | §4.23 |
| Minaccia percepita dalla sola RWR pesata sulla classe (regola R-CLS) | `440a8823` | §4.23 |
| Difesa dai missili (A6): capacità `Anti_Missile` (regola D), ordine F, regole L1/L2/L3 | `37ca477e`, `24a43d10`, `6f31333e`, `aedd7fa5` | §4.5, §4.24 |
| Dottrina di tiro contro l'overkill (saturazione, "due missili, poi guarda") | `22cbe91e` | §4.25 |
| Intercettazione con traccia del colpo e tempo di reazione (regola R-INT) | `a500fdf3` | §4.26 |

**Regola L1 rivista (2026-11-24/25; stato finale dopo la pulizia del 2026-11-25).** La riga «regole L1/L2/L3» di questa
tabella nacque con la regola L1 **del 2026-09-28** (colpo intercettabile solo da fuori dal volume d'intercettazione V_I),
che oggi **non esiste più** nel codice. Il motore applica **una sola regola L1**, la rivista, **senza interruttore**:
**«Se il lanciatore spara da dentro la zona dell'arma e l'intercettore può già colpirlo, è un bersaglio: le sue salve non
si intercettano.»** La storia: la regola rivista fu introdotta il 2026-11-24/25 dietro l'interruttore temporaneo
`L1_IMMEDIATE_TARGET_RULE` (blocchi 1-3 a `a1559ad9`, spento; accensione a `3bd4058b`, effetto: 6 esecuzioni cambiate sulle
1219 fotografate, fotografia nuova installata a `79e500e9`); l'interruttore e la regola del 2026-09-28 sono stati
**eliminati** con `Proposta_L1_Pulizia_Interruttore.md` (blocchi A `13046d5f`, B `b0e3f813`, C `436a0ef0`, verifica
`85c7b8cc`, merge `bbaa61c1`; suite 4991 test OK, confronto con la fotografia `IDENTICAL` su 1219 esecuzioni). Il testo
completo, con le righe di codice, è in §4.24 «Regola L1»; l'effetto sulla fotografia in §4.24 e nel capitolo 9 (§9.1,
«Regola L1 rivista»). I numeri di riga di questo capitolo che riguardano L1 sono riverificati su `Engagement_Resolver.py`
al `bbaa61c1` (4662 righe; prima della pulizia 4730).

**Aggiornamento a `84a47670` (fase F4 della Missione, 2026-10-05/11).** Il risolutore **non cambia
contratto di fondo** — resta un DES a stato ombra, con la stessa catena Pd → latenza → fire control → salva →
danno → disingaggio e lo stesso ordine delle estrazioni — ma cambia **che cosa è una "forza"** e acquisisce
due nozioni nuove che la sessione gli passa dall'esterno: il *dominio di coordinamento* e l'insieme degli
*aerei a terra*. Le sezioni nuove sono §4.27-4.30; quelle preesistenti sono state aggiornate dove il
comportamento è cambiato (§4.1, §4.4, §4.5, §4.7, §4.8, §4.10, §4.12-4.15, §4.24-4.26).

| Meccanismo | Commit | Sezione |
|---|---|---|
| La forza d'ingaggio è la **missione** (vista `MissionForce`): `can_disengage` dichiarato, `ForceOutcome.block_id`, `mission_id` negli id d'ingaggio e quindi nell'RNG | `a4d8acf0` | §4.27 |
| **Dominio di coordinamento**: ripartizione del fuoco, saturazione, lanciatori prioritari e percezione condivisi fra le missioni dello stesso blocco o della stessa Operazione (`coordination_of`) | `098671d7` | §4.28 |
| **Difesa di salva per dominio**: gli intercettori di qualunque forza del dominio del bersaglio, canali condivisi nello stesso istante | `e6f59d21` | §4.29 |
| **Aerei a terra** (postura continua): bersagli di superficie passivi, keyword `target_grounded` verso la fire control, peso di minaccia nullo, nessun disingaggio (`grounded`) | `af2efbe6` | §4.30 |

**Aggiornamento a `a784a9e7` (fasi F5 e F6 della Missione, 2026-10-11/18).** Il risolutore cambia in due punti,
entrambi **additivi** (senza i nuovi ingressi ogni percorso è quello di prima: stesse estrazioni, stessi esiti) e
nessuno dei due introduce estrazioni casuali. Da `84a47670` il modulo cresce da 3160 a 3445 righe.

| Meccanismo | Commit | Sezione |
|---|---|---|
| **Aerei a terra dipendenti dal tempo**: `grounded` diventa un `GroundedSchedule`, ogni regola legge lo stato all'istante in cui si applica | `e723e82a` (F5-A), cablato in sessione da F5-B | §4.30 |
| **Fine di attività** (winchester, danno oltre soglia, bersaglio distrutto, durata massima): `activity_criteria` in ingresso, `ActivityEnd`/`EngagementResult.activity_ends` in uscita; l'asset smette di lanciare e prosegue passivo | `15ac3d3d` (F6-B1) | §4.31 |
| `ActivityCriteria.reference_health`, `until` come fine nota a monte anche per il disingaggio e per i rientri (episodi, G4a/G4b) | `9de461e0` | §4.31 |

Il **resto della F6 e i passi G1-G5** (carburante per tratto, bingo, rientro, consumo in ingaggio, episodi,
ri-pianificazione) **non toccano il risolutore**: il risolutore non legge il carburante (nessun accesso a `fuel`
in `Engagement_Resolver`) né sa che l'ingaggio è un *episodio*; vive nell'orchestratore e in `Fuel_Model`
(capitolo 5 §5.2 e capitolo 6 §6.17-6.20). Per il risolutore un episodio è semplicemente un ingaggio fra le forze e
le finestre che gli vengono passate.

**Aggiornamento a `dcedc541` (fase F7 della Missione: F7a 2026-10-18, F7b 2026-10-20).** Il risolutore guadagna le
**regole di bersaglio di missione** (strato T): una struttura per asset, `TargetRules`, passata come nuovo ingresso
facoltativo `target_rules`, e un nuovo tipo di evento di coda, `_WAKE`. Il resto della F7 sta **fuori** dal
risolutore: la politica d'armi per tipo di missione (strato W) è un involucro della `fire_control` in
`Logic/Fire_Control.py`, e il fuoco su posizione (F7b) non passa dal risolutore (nessun rilevamento, nessuna finestra:
è un evento di sessione, capitolo 6 §6.23). Senza regole (default) ogni percorso è quello di prima: stesse chiamate,
stesse estrazioni, stessi esiti; **nessuna estrazione RNG nuova**. Da `a784a9e7` il modulo cresce da 3445 a 3872 righe
(ma `Logic/Fire_Control.py` da 810 a 1088).

| Meccanismo | Commit | Sezione |
|---|---|---|
| **Regole di bersaglio di missione** (strato T): bersaglio designato, ROE (`weapon_free`, `priority_designated`, `only_designated`, `return_fire`, `weapon_hold`), armi designate; `TargetRules`, `apply_target_rules`, `target_rules` in ingresso, evento `_WAKE` | `9f87a3ad` (F7a) | §4.32 |
| **Politica d'armi per tipo di missione** (strato W): involucro `Fire_Control.restrict_by_policy`, `WeaponPolicy`, `target_class`, `weapon_tasks`; tabella `Context.MISSION_WEAPON_POLICY` | `9f87a3ad` (F7a), dati A-10C `3cbb4226` | §4.33 |
| **Arma per il fuoco su posizione**: `Fire_Control.area_fire_weapon`, `area_fire_pk`, `AreaWeapon` (usate da `Logic/Area_Fire`, non dal risolutore) | `dcedc541` (F7b) | §4.34 |

I riferimenti delle sezioni nuove e di quelle aggiornate sono stati verificati sul codice a `dcedc541`. Quelli
delle sezioni preesistenti sono stati **ricalcolati** con un allineamento riga per riga fra `a784a9e7` e `dcedc541`
(le righe invariate seguono lo spostamento, con verifica che il testo della riga sia identico; i riferimenti a righe
riscritte dalla F7a o dalla pulizia documentale `d1686b28` sono stati rivisti a mano; lo stesso procedimento era stato
applicato fra `84a47670` e `a784a9e7` e prima fra `533cd1f5` e `84a47670`). Non è stato rifatto un controllo
indipendente dei riferimenti già scorretti prima dell'allineamento: ne è emerso uno, `_fire_control` a `:2058-2079`
(a `a784a9e7` il metodo stava a `:2293`), riscritto in §4.4. Dove un riferimento riguarda una funzione rimossa (la
vecchia `_capacity`, §4.5) il testo lo dice.

**Aggiornamento BI (2026-11-07/08: bersagli intercettabili dalle difese aeree).** Il risolutore acquisisce un
**filtro di ammissibilità** nell'allocazione delle intercettazioni. **Stato attuale: regola sempre attiva, senza
interruttore** (dal 2026-12-03, nota in testa al capitolo). *Storia:* nacque dietro un interruttore (`BI_AD_TARGET_RULE`), **spento
di default fino al 2026-12-01 e acceso di default dal 2026-12-01 al 2026-12-03**, poi eliminato: a interruttore spento gli esiti
sono quelli di prima (stesse estrazioni, stessi eventi: le 1009 esecuzioni della fotografia di allora restano identiche; il
filtro viene chiamato ma risponde sempre «ammesso»), e anche acceso il filtro **non estrae nulla**. *(«1009 esecuzioni identiche» è il conteggio del
periodo 2026-11-08 / 2026-12-01, a interruttore spento; con la BI accesa cambiano 7 esecuzioni su 1219.)*
Il campo nuovo `ShotSpec.intercept_domains` lo dichiara la fire control (§4.4, §4.16); la regola è in §4.24.
I riferimenti di riga della sottosezione BI di §4.24 e delle righe `intercept_domains` di §4.4 erano stati verificati il 2026-11-10 e **sono stati riverificati il 2026-11-13** sul codice a `a389cadb`
(dopo VA e FP le righe del risolutore si erano spostate di circa 470); quelli del resto del capitolo restano al riferimento indicato nella loro sezione (v. il blocco «Stato del capitolo» in testa).

| Meccanismo | Commit | Sezione |
|---|---|---|
| Dati dei 52 `MISSILES_ASM` (44 aerei, 8 navali): `munition_class`, `ad_detectable`, `diameter_mm`, `mass_kg` (stime [S], non tarate) | `61df9437` (blocco 1, merge `a74d7505`) | §4.24, capitolo 9 |
| Fire control e risolutore: `munition_class`, `intercept_domains_for`, `ShotSpec.intercept_domains`, `_admissible`, interruttore `BI_AD_TARGET_RULE` | `0f275d55` (blocco 2, merge `4803424b`) | §4.4, §4.5, §4.24 |
| Scenario S35-ADTGT (8 varianti x 4 semi, 15 test; dal 2026-12-03 4 varianti `_on` x 4 semi, 10 test) | `8ac1b0f7` (blocco 3, merge `fa6bc1d8`) | §4.24, `F4_Differenze_Scenari.md` |
| Pulizia: interruttore e campo `ad_target_rule` eliminati, varianti `_off` di S35 e `TestS19AdTargetRule` tolte, `TestS35L1UnseenLauncher` nuova (2 test, fuori dalla fotografia) | `a9b0d30a` (merge `93d0967b`), fotografia `402da00b` | §4.24, capitolo 6 §6.21 |

## 4.1 La catena, per ogni ingaggio

Per due o più forze in contatto, la catena è (`:12-75`, docstring del modulo):

1. **Pd — chi rileva davvero** (§4.2). Un'estrazione contro `detection_probability(d_cpa,
   portata)` decide sia *se* sia *a che distanza* avviene il rilevamento, e quindi *quando*. Dal 2026-11-11 l'estrazione
   è **una per ogni passaggio** del bersaglio nel volume di rilevamento *proprio* dell'osservatore dentro la finestra di contatto
   (non una per finestra e direzione): con i tratti delle rotte, `d_cpa` è la distanza minima **del passaggio** (§4.35); con
   la D-5 accesa la Pd è ridotta dalla permanenza del passaggio (§4.36).
2. **Latenza di reazione — chi spara per primo** (§4.3). Dal rilevamento al primo lancio passa
   `ReactionProfile.total`; le salve successive sono separate da `refire_interval`.
3. **Dottrina di fuoco / ROE — se e con cosa si spara** (§4.4). `fire_control(shooter, target)`,
   iniettata, restituisce una `ShotSpec` o `None` (non ingaggia). Dalla F7a la risposta è poi ristretta dalle **regole di
   bersaglio di missione** (bersaglio designato, ROE, armi designate: §4.32) e, a monte, la fire control può essere avvolta
   dalla **politica d'armi per tipo di missione** (§4.33).
4. **Salva e saturazione — modello di Hughes** (§4.5). I colpi che arrivano su una forza nello
   stesso evento-salva sono prima confrontati con `Military.salvo_interceptors`: i colpi
   intercettabili sono fermati **salva per salva** dagli intercettori che ne hanno titolo
   (arma `Anti_Missile`, regola D; lanciatore che non è un bersaglio immediato dentro la zona dell'arma,
   regola L1; traccia del colpo e tempo di reagire, regola R-INT; §4.24, §4.26), il surplus raggiunge
   integralmente il modello di danno.
5. **Danno per singolo colpo** (§4.6). Ogni colpo superstite passa da
   `Damage_Model.build_damage_event`, con un `draw` estratto qui dall'RNG iniettato.
6. **Disingaggio — P1 + R2 con soglia di rottura stocastica** (§4.7, §4.21). Dopo ogni
   evento-salva la forza colpita confronta le proprie perdite con la **soglia di rottura B(t)**
   propria della forza (mediana di dottrina, modulata da morale, rapporto di forze percepito,
   fuoco senza risposta, postura, e da una "tempra" estratta una volta): erosione cumulata
   *oppure* shock della singola salva.

Prima della scelta del bersaglio (punto 3) agisce inoltre la **dottrina di tiro** (§4.25): un
bersaglio già condannato dalle salve in volo, o su cui il tiratore ha già "due missili" in volo,
non riceve altre salve; e la scelta del bersaglio dà la precedenza ai lanciatori di armi
aria-superficie contro la forza del tiratore (regole L2/L3, §4.24).

**Che cosa è una "forza" (F4).** Il risolutore non conosce blocchi né missioni: una forza è qualunque oggetto
con `assets`, `side` e `name`. Dalla F4b `Session_Simulator` gli passa una forza **per missione** (§4.27), e
dalla F4b+ gli passa anche la mappa `coordination_of` che raggruppa le forze in **domini di coordinamento**
(§4.28): le catene dei punti 3-6 restano *per forza* (tempra, rapporto di forze, soglia di rottura,
disingaggio, `committed`), mentre la ripartizione del fuoco, la saturazione, i lanciatori prioritari, la
percezione del nemico (punto 1, per quel che entra nel rapporto di forze) e la difesa di salva (punto 4,
§4.29) si leggono sul *dominio*. Dalla F4c il risolutore riceve anche l'insieme `grounded` degli aerei a terra
(§4.30), che non rilevano, non sparano, non intercettano e non pesano nel rapporto di forze, ma restano
bersagli di superficie.

## 4.2 Percezione: la legge di Pd

`detection_probability(distance, sensor_range, factor=1.0)` (`:1258-1289`, righe a `fd2af921`):

```
Pd(d) = factor * (1 - (1 - p) * (d / R)^4)    per d <= R
Pd(d) = 0                                      per d > R
```

con **`p = pd_at_acquisition_range()`** (`:1243-1255`), la Pd sul bordo della portata **in vigore**. **Dal 2026-11-20** (decisione dell'utente, `fd2af921`) l'interruttore `PD_EDGE_RECALIBRATION` è **`True`** (`:567`) e `p` vale **`PD_AT_ACQUISITION_RANGE_RECALIBRATED = 0.2`** (`:574`); con l'interruttore spento `p` torna a `PD_AT_ACQUISITION_RANGE = 0.5` (`:558`, la legge di sempre fino al 2026-11-19). La funzione legge i due globali **a ogni chiamata** (così i test li sostituiscono con `patch.object`) e solleva `ValueError` se il valore in vigore non sta in [0, 1) (con 1 `detection_radius` dividerebbe per zero, `:1250-1253`).

**Entrambi i valori sono STIME DICHIARATE, nessuna fonte.** Il **0,5** è una convenzione: delle due con cui si dichiara la portata di un radar (Pd 0,5 o 0,9 a quella distanza) si era adottata «la più prudente», **senza una fonte verificata** (commento a `:554-557`; `Guida_Concettuale_DES_Bibliografia.md`, voci «non verificate»). Il **0,2** viene dall'utente: giudicava 0,5 **alta** (osservazione del 2026-11-19 su `S36-GRAZE-0/band_max`: ZSU-57-2, A-10C con CPA 5979 m, Pd 0,507 a interruttore spento) e si attendeva valori fra 0,1 e 0,3; 0,2 è **il centro dell'intervallo**, non un dato (commento a `:569-573`, decisione PB-2). **Una sola costante per ogni sensore** (radar, TVD, vista): una costante per sensore e la dipendenza dalla sezione radar del bersaglio sono **rinviate** (Proposta §2.2-§2.3, capitolo 9 §9.1 «Pd sul bordo della portata»). Il **taglio a R** del motore resta: la legge, prolungata oltre `R`, si annullerebbe a `R·(1/(1 − p))^(1/4)`, cioè a 1,057 R con 0,2 e a 1,189 R con 0,5 (commento a `:569-573`, **calcolo del commento, non rieseguito qui**), quindi il **salto al bordo** da `factor·p` a zero è **minore** con 0,2. La forma è decrescente con la quarta potenza della distanza (`PD_RANGE_EXPONENT = 4`, `:579`, la dipendenza R⁴ dell'equazione radar, SNR ∝ 1/R⁴; la curva Pd(SNR) reale di Swerling è sigmoide, questa legge ne è una semplificazione monotona). `factor` in [0, 1] è la degradazione (meteo, notte, disturbo) applicata dal chiamante, v. capitolo 7, §7.4; dalla D-5 (§4.36) il fattore passato alla legge è, per i sensori con periodo di rivisita dichiarato, il prodotto del fattore ambientale e del fattore di permanenza `dwell_factor`.

**Che cosa cambia con `p = 0,2` (e che cosa no).** Nessuna estrazione in più né in ordine diverso: la `draw` è presa **prima** della Pd (§4.35), quindi gli stessi numeri casuali producono rilevamenti diversi. La nuova Pd è **sempre ≤** della vecchia, a ogni distanza e per ogni `factor` (`1 − 0,8·x ≤ 1 − 0,5·x` per `x ∈ [0, 1]`): a parità di estrazione **si possono solo perdere rilevamenti, mai guadagnarne**, e un rilevamento che resta avviene **non prima** (`detection_radius` è l'inversa: con `p` minore il raggio estratto è minore). Con una soglia sotto `factor·p` il rilevamento avviene sul bordo della portata (`:1317-1318`): con `p = 0,2` è **un'estrazione su cinque** invece di una su due, per un bersaglio che entra nel volume (con `g = 1`, `factor = 1`). Numeri della sonda del blocco 2 (R1, **non rieseguita qui**, con la legge a 0,2 sul codice `598af98e` e contro la fotografia da 1219 di allora): 752 esecuzioni su 1219 cambiano; a parità di estrazione si perdono 1016 rilevamenti su 34 631 in portata (2,9 %) e nessuno si guadagna; **l'esito di forza** cambia in 84, **senza un segno sistematico** (R3, campione di 20 esecuzioni scelte a mano, non una stima di frequenze). Le 752 sono scese a **716** con la fotografia nuova perché le 36 esecuzioni `ORC-*` e `S23-HOLD` hanno l'interruttore fissato a spento nei test (capitolo 8 §8.7). **La metrica del pianificatore di rotta cambia con la stessa legge** (`test_pd_edge_switch_follows_the_des_law`, `Test/Test_Air_Route_Manager.py:2049`): la sua Pd massima per un tratto rilevato è la stessa funzione.

`detection_radius(draw, sensor_range, factor=1.0)` (`:1291-1322`) è l'**inversa**: il rilevamento
avviene quando `draw < Pd(d)`, cioè quando il bersaglio entra nel raggio restituito. Così **una
sola** estrazione decide sia se il sensore rileva sia quando, senza campionare la finestra nel
tempo (`:1294-1299`). Quell'«una sola» è **per occasione di rilevamento**: dal 2026-11-11 l'occasione è il
**passaggio** del bersaglio nel volume proprio dell'osservatore (§4.35), non più l'intera finestra di contatto
(la finestra usa la portata *maggiore* delle due parti, `Contact_Scheduler.ContactWindow`, `Logic/Contact_Scheduler.py:197-240`:
un osservatore con la portata minore può vedere il bersaglio uscire e rientrare dal proprio volume dentro la stessa finestra).

L'istante esatto del rilevamento usa i `Leg` di entrambe le rotte se disponibili (primo istante in cui la
distanza scende sotto il raggio estratto, via `Contact_Scheduler.range_intervals`, esatto): `_detection_time`
(`:2434-2459`) per l'estrazione unica di una finestra, `_pass_detection_time` (`:2540-2548`) dentro un
passaggio (§4.35). Senza tratti, ricade sull'istante geometrico della finestra (`t_start` se la propria portata è
la maggiore, `t_mutual_start` altrimenti, ultimo ripiego `t_cpa`).

**Dove si calcola la Pd, in una riga.** `_detect_direction` (`:2301-2384`) legge il fattore ambientale
(`detection_factor`, `:2314`), il periodo di rivisita del sensore (`_dwell_of`, `:2319`), calcola i passaggi
(`_own_passes`, `:2325`) e: con due o più passaggi delega a `_detect_passes` (`:2550-2604`), con zero o uno fa
**una** estrazione con la distanza minima della finestra (`:2354-2356`). Il percorso completo, con la FP, la D-5 e il
ripiego senza tratti, è in §4.35 (diagramma D131) e nell'atlante (D82, D133).

## 4.3 Latenze di reazione

Il risolutore consuma `ReactionProfile.total` (rilevamento → primo lancio) e
`ReactionProfile.refire_interval` (fra una salva e la successiva contro un bersaglio già in
traccia) da `Context/Reaction_Profile.py`, v. capitolo 7, §7.3, per il dettaglio dei valori e
della loro provenienza.

## 4.4 Dottrina di fuoco: `fire_control` e `ShotSpec`

`fire_control(shooter, target) -> ShotSpec | Sequence[ShotSpec] | None` è **iniettata dal
chiamante**, non implementata dal risolutore (`Logic/Engagement_Resolver.py:24-30`). Dal
2026-09-26 (decisione A1, v. §4.19) il contratto accetta anche una **sequenza** di `ShotSpec`, in
ordine di preferenza: il risolutore prova le opzioni nell'ordine dato e sceglie la prima la cui
arma ha ancora scorta (`_first_with_stock`, `:2822-2839`, v. §4.19); una `ShotSpec` singola resta
un valore valido (sequenza di un elemento), quindi una `fire_control` scritta prima di questa
data non cambia comportamento. `ShotSpec` (`:673-763`, riverificata il 2026-11-13 dopo la VA) trasporta:

| Campo | Significato |
|---|---|
| `accuracy` | Ph — probabilità di colpo a segno, [0,1], dal registro d'arma. |
| `destroy_capacity` | Pk\|h — probabilità di distruzione dato il colpo, [0,1]. |
| `rounds` | Colpi lanciati per salva (≥1). |
| `weapon` | Modello d'arma di dominio, per tracciabilità e per la scorta per arma (v. §4.19). |
| `time_of_flight` | Secondi fra lancio e impatto (≥0). |
| `interceptable` | `True` se i colpi possono essere intercettati (missili, bombe guidate); `False` per proiettili d'artiglieria/carro. |
| `cycle_time` | Intervallo fra due salve del tiratore; `None` = `refire_interval` del profilo di reazione. |
| `max_range` | Portata massima dell'arma [m] (distanza 3D tiratore-bersaglio); `None` = nessun vincolo di portata (comportamento precedente al 2026-09-24, v. §4.17). |
| `stock_per_round` | Unità di scorta consumate da UN colpo della salva (decisione A3, 2026-09-26, v. §4.19): 1 per missili/bombe/proietti singoli, i colpi di una raffica per le armi a tiro rapido (il cui "colpo" è una raffica, v. §4.16). |
| `intercept_domains` | Dalla BI (2026-11-08): i domini di difesa aerea (`'land'` \| `'naval'`) che possono considerare il colpo un **bersaglio** (regola BI, §4.24). `frozenset` (anche **vuoto** = nessun dominio) oppure `None` = non dichiarato, nessun vincolo. Campo con default `None` (`:713`; dopo la VA non è più l'ultimo): ogni `ShotSpec` costruita prima (la tabella `SHOTS` di `Scenario_Fixtures`, `:802-817`, con le armi `test:*`, non lo valorizza) resta valida e non cambia comportamento. `__post_init__` solleva `ValueError` se non è `None` o un `frozenset` incluso in `AD_DOMAINS` (`:611`, `:749-752`): un `set` semplice è rifiutato. Lo valorizza la fire control (`intercept_domains_for`, §4.16), come `interceptable`; il risolutore lo legge sempre (`_admissible` e conteggio dei colpi intercettabili: regola BI senza interruttore dal 2026-12-03; fino ad allora lo leggeva solo con `BI_AD_TARGET_RULE` acceso, default dal 2026-12-01). |
| `min_altitude`, `max_altitude` | Dalla VA (2026-11-10): fascia di quota del bersaglio **relativa al tiratore** [m] (armi di superficie: il registro dichiara `min_altitude`/`max_altitude` «m AGL», cioè sopra il sito, senza terreno). `None` = nessun limite da quel lato. Default `None` (`:714-715`); `ValueError` se non sono numeri (bool escluso) o se `min_altitude > max_altitude` (`:754-763`). Il risolutore li legge **solo** con `VA_ENGAGEMENT_ALTITUDE_BAND` acceso (§4.37). |
| `max_target_z` | Dalla VA: quota **assoluta** massima del bersaglio [m] (armi d'aereo: `max_height` del registro, in km, convertito in metri; nessuna quota minima nel registro). Default `None` (`:716`). Letto dal risolutore solo con `VA_ENGAGEMENT_ALTITUDE_BAND` acceso (§4.37). |

I tre campi di quota li copia nella `ShotSpec` la fire control (`shot_spec_for`, `Logic/Fire_Control.py:824-882`, §4.16) **sempre**, anche a VA spenta: è il risolutore a leggerli solo con l'interruttore acceso.

**Estensione facoltativa del protocollo: `target_grounded` (F4c).** La firma storica è
`fire_control(shooter, target)`. Se il bersaglio è un **aereo a terra** (§4.30) il risolutore chiama
`fire_control(shooter, target, target_grounded=True)`, **ma solo se** la fire control dichiara quel parametro
keyword (o `**kwargs`): lo decide per introspezione della firma (`accepts_target_grounded`,
`Logic/Engagement_Resolver.py:1861-1863`, costante `TARGET_GROUNDED_KEYWORD` a `:1832`), una volta per run
(`_call_fire_control`, `:3197-3247`; dalla F7a `_fire_control`, `:3182-3195`, la chiama e poi applica le regole di bersaglio di
missione, §4.32). Per ogni altro bersaglio la chiamata resta `(shooter, target)`: una fire control
scritta prima della F4c, o priva del parametro, non cambia comportamento. Se non lo dichiara e il bersaglio è a
terra, la chiamata è quella di sempre e il risolutore emette **un warning per run** (la fire control classificherà
l'aereo a terra come un aereo in volo). Una firma non leggibile (builtin, oggetti C) vale "non lo dichiara".
`Fire_Control.make_registry_fire_control` e la fire control di riferimento di `Scenario_Fixtures` lo dichiarano
(§4.30).

**Seconda estensione facoltativa: `altitudes` (VA, 2026-11-10).** Con `VA_ENGAGEMENT_ALTITUDE_BAND` acceso (default dal 2026-12-03, §4.37) e i tratti delle rotte di entrambi, il risolutore chiama
`fire_control(shooter, target, altitudes=(z_tiratore, z_bersaglio))` con le **quote all'istante della decisione** (interpolate sui tratti, `_altitudes_at`, `:3429-3457`), **ma solo se** la fire control
dichiara il parametro keyword `altitudes` (o `**kwargs`): introspezione della firma come per `target_grounded` (`accepts_altitudes`, `:1866`, costante `ALTITUDES_KEYWORD` a `:1836`, letto una volta per run in
`fire_control_knows_altitudes`). Una quota `None` nella coppia vuol dire «quota ignota: nessun filtro per quel confronto» (`Fire_Control` «Quota»). Se il bersaglio è anche a terra la chiamata porta entrambe le
keyword (`_call_fire_control`, `:3197-3247`). `Fire_Control.make_registry_fire_control` la dichiara (parametro `altitudes`, `Logic/Fire_Control.py:934-935`) e `restrict_by_policy` la inoltra
(quattro varianti dell'involucro secondo le keyword della fire control avvolta, `Logic/Fire_Control.py:1083-1108`); le fire control di test (`Scenario_Fixtures.SHOTS`) non la dichiarano e quindi non cambiano. Dettaglio in §4.37.

**Cosa il risolutore non fa da sé** (`:396-419`, docstring del modulo): non seleziona l'arma dai registri —
`fire_control` resta sempre **iniettata**, il contratto non è cambiato; una fire control che la
seleziona dai registri esiste come modulo satellite (`Logic/Fire_Control.py`, §4.16) e la
modulazione della Pk con la posizione nell'inviluppo resta da fare; non conta le munizioni da sé —
la scorta per arma la legge dallo stato ombra (`_Shadow`, §4.10/§4.19), non dalla `fire_control`,
il cui ordine di preferenza non dipende dalla scorta residua né dal tipo di missione. **Il filtro
delle armi per tipo di missione e bersaglio, che fino a `a784a9e7` mancava (decisione A4 rimandata), esiste
dalla F7a** (`9f87a3ad`) in due strati che il risolutore non fonde: lo **strato W**, la politica d'armi per tipo di
missione, è un *involucro* della `fire_control` (`Fire_Control.restrict_by_policy`, §4.33) che il risolutore non vede
(riceve semplicemente una `fire_control` che restituisce meno opzioni); lo **strato T**, le regole di bersaglio
(bersaglio designato, ROE, armi designate), è l'unica parte che il risolutore conosce e **non legge la `Mission`**:
riceve `target_rules` (`{asset_id: TargetRules}`), costruite dalla sessione (§4.32). Della vista di missione usa ancora
solo `id`/`name`, `side`, `assets`, `salvo_interceptors()`, `can_disengage` e `block_id` (§4.27). Non applica il
meteo né la nebbia di guerra da sé (`detection_factor` è iniettato, entrambi disponibili come fabbriche di quello stesso
fattore, §4.18); ripartisce il fuoco fra i tiratori di un dominio di coordinamento (§4.28) con una regola
greedy locale (round-robin, `_schedule_next`, `:2230-2419`) a cui si aggiungono, dal 2026-09-28/29, la
priorità ai lanciatori (§4.24) e la dottrina di tiro (§4.25) e, dalla F7a, la precedenza al bersaglio designato
(`_designated_first`, §4.32), non con un'assegnazione ottima. Dal
2026-09-29 non spreca più salve su bersagli già condannati: prima un tiratore poteva spendere
tutta la scorta di un'arma prima del primo impatto (§4.25).

## 4.5 Salva e saturazione — modello di Hughes

Ogni evento-salva (`SalvoResolution`, prodotto da `_on_resolve`, `:3803-3978`) confronta i colpi
**intercettabili** in arrivo con la capacità di intercettazione disponibile in quell'istante, con la stessa
formula di `Military.salvo_interception_capacity` (v. capitolo 7, §7.5) ma calcolata sullo stato **ombra**:

```
capacity = Σ_i min(canali_i − spesi_i, scorta_i)     sugli intercettori operativi del DOMINIO della forza colpita
```

**Cambio della F4b++ (2026-10-11): `_capacity` non esiste più.** Fino a `533cd1f5` un metodo
`_EngagementRun._capacity(state)` sommava `min(canali, scorta)` sugli intercettori *della forza colpita*
(`state.interceptors`). Dalla F4b++ il calcolo è in linea dentro `_on_resolve` (`:3998-4026`) e gli intercettori
sono quelli del **dominio di coordinamento** della forza colpita (`domain_interceptors`, §4.29); `spesi_i` sono
i canali già impegnati *nello stesso istante* per altre forze del dominio (§4.29). Senza `coordination_of` il
dominio è la forza stessa, `spesi_i` è sempre 0, e la formula coincide con la vecchia `_capacity`.

**Dal 2026-09-28 `capacity` è un tetto, non più il numero di colpi fermabili.** Fino a quella data
`intercepted = min(interceptable_rounds, capacity)`: tutti gli intercettori della forza potevano
fermare ogni colpo. Oggi l'allocazione è **per salva** (`:4005-4051`, regola L1 della proposta SAM,
`Analysis/Document/Proposta_Regole_Allocazione_SAM.md` §7.9): le salve dell'evento, nell'ordine
`(impatto, salva)`, scorrono gli intercettori del dominio nell'ordine della regola F (soli cannoni
prima, poi per id, v. §4.24); ogni intercettore può fermare i colpi di una salva solo se

1. la salva è intercettabile (`ShotSpec.interceptable`), e
2. ha ancora canali e scorta liberi nell'evento (`min(canali, scorta)` totale per evento, non per
   salva), e
3. il lanciatore **non** è un suo bersaglio immediato dentro la zona dell'arma (`_may_intercept`,
   `:3727-3755`, regola L1, §4.24): il colpo è escluso solo se il punto di lancio è nel cilindro di
   almeno una sua arma `Anti_Missile` **e** lui ha già rilevato il lanciatore e può già colpirlo; in ogni altro
   caso il colpo è intercettabile, e
4. ha una traccia del colpo e il tempo di reagire prima dell'impatto (`_in_time`, `:3871-3896`,
   regola R-INT, §4.26).

**Dalla BI (2026-11-08) c'è una condizione in più, valutata subito dopo (2) e prima di (3)**, **sempre attiva dal
2026-12-03** (l'interruttore `BI_AD_TARGET_RULE`, spento di default fino al 2026-12-01 e acceso di default fino alla sua
eliminazione, non esiste più; a interruttore spento la lista sopra era esattamente quella di prima): se la salva dichiara i domini, il dominio
dell'intercettore (`'land'` | `'naval'`) deve essere fra gli `intercept_domains` della salva (`_admissible`,
`Logic/Engagement_Resolver.py:3709-3715` a `a9b0d30a`, §4.24; domini non dichiarati, `None`: nessun vincolo). Nella condizione del ciclo di allocazione l'ordine è
`free <= 0 or not _admissible or not _may_intercept or not _in_time` (`:3965-3966` a `a9b0d30a`); anche il
conteggio di `SalvoResolution.interceptable_rounds` non include le salve a domini vuoti (`:3903-3906` a `a9b0d30a`), mentre
`capacity` resta la somma delle disponibilità di **tutti** gli intercettori del dominio, non filtrata per dominio.

I colpi fermati sono quindi `Σ_salve (colpi − residuo)`, mai più di `min(interceptable_rounds,
capacity)` — e **senza estrazione**: ogni canale disponibile ferma un colpo con certezza (Pk dell'intercettore = 1 per canale, capitolo 7 §7.5), l'allocazione non usa l'RNG e l'unica estrazione di `_on_resolve` è quella del danno (`self._draw()`, `:4022`) (*aggiunto il 2026-11-20, voce 38 di §9.6*). Coincide con quel minimo solo se nessun intercettore è escluso da (3) e (4) (v. il
commento a `:3939-3948`: senza vincoli geometrici il risultato coincide con l'allocazione sul totale
usata fino al 2026-09-28). Il *quale* intercettore ferma *quale* salva è ora tracciato internamente
(`used` per intercettore, `stopped` per salva), ma l'`InterceptionEvent` resta per intercettore e
arma, e la sua `salvo_ids` referenzia **tutte** le salve dell'evento (non quella specifica, v. §4.13). Dalla
F4b++ l'`InterceptionEvent` porta come `asset_id` l'intercettore (che può appartenere a un'altra forza del
dominio) e come `force_id` la forza **difesa**, cioè quella colpita (`:4073-4075`, §4.29).

Ogni intercettazione consuma la scorta di **intercettori** dell'asset che intercetta
(`Mobile.interceptor_stock`), un contatore **distinto per scopo** dalle munizioni offensive
(`Mobile.ammunition`) — due tipi di evento diversi, `InterceptionEvent` mai un `AmmunitionEvent`
(`:843-898`) — ma dal 2026-09-26 (decisione A1, v. §4.19) **la stessa voce di scorta per arma**
quando l'asset ha armi AD modellate per arma (`Mobile.stores`/`Asset/Weapon_Stores.py`): un
missile antiaereo che intercetta e uno sparato offensivamente sono lo stesso oggetto fisico, e
scalano la stessa voce del dizionario `{modello_arma: quantità}`. La vecchia regola del "SAM
puro" (`Mobile.interceptor_shares_ammunition`, che condivideva un intero pool solo per gli asset a
missile-solo) è stata **eliminata**: non serve più un caso speciale, la condivisione è per
costruzione su qualunque asset con scorta per arma (v. §4.19 per il dettaglio e per l'ordine di
consumo, regola F dentro l'asset: prima i cannoni, poi i missili).

Il consumo è applicato per intercettore, nell'ordine F, dopo l'allocazione (`:3894-3914`): un
`InterceptionEvent` per intercettore **e per arma** (un asset che ha esaurito i cannoni e prosegue
coi missili nello stesso evento ne produce due).

Il **raggruppamento in evento-salva** avviene in `_on_impact` (`:3611-3619`): impatti entro
`salvo_window` secondi da un impatto già in coda per la stessa forza finiscono nello stesso
`_PendingGroup`; default `salvo_window=0.0` (solo impatti simultanei — la scelta più
conservativa, un punto aperto di modello da decidere con la taratura, `:4301`, `:4351-4353`).

## 4.6 Danno per singolo colpo

Ogni colpo non intercettato passa da `Damage_Model.build_damage_event` con un `draw` estratto qui
(`:3252-3255`). Nessuna reimplementazione del contratto del danno — dettaglio in capitolo 5, §5.1.
Un colpo che arriva su un bersaglio già distrutto (payload congelato, salva già partita) non
genera un'estrazione: viene contato come `wasted` (`:3918-3925`). Dal 2026-09-29, quando un colpo
porta un bersaglio da operativo a non operativo, il risolutore registra **chi** l'ha messo fuori
combattimento (`state.loss_shooters[target_id] = (shooter_id, time)`, `:3937-3939`): serve al
"fuoco senza risposta" della soglia di rottura (§4.21).

## 4.7 Disingaggio: soglie P1 + R2, con soglia di rottura stocastica

`_check_doctrine(time, state, shock, erosion, operative_left, salvo_losses=0, withdrawable=True)`
(`:3305-3352`; il parametro `withdrawable` è della F4c, v. sotto) confronta le perdite della forza intera con la dottrina di lato
(`Context/Doctrine.get_disengagement_thresholds(side, thresholds)`, dettaglio dei valori in
capitolo 7, §7.2), dopo **ogni** evento-salva:

- `erosion` = frazione **cumulata** dell'organico impegnato non più operativo;
- `shock` = frazione persa nella **singola salva** appena risolta;
- se `operative_left == 0` l'esito è `DESTROYED` (annientamento, che prevale su un disingaggio già
  deciso nello stesso istante — la forza è stata distrutta mentre rompeva il contatto, da salve
  già in volo, `:3321-3329`);
- altrimenti, per una forza con dottrina e senza esito già deciso, si calcola la **soglia di
  rottura** B(t) della forza (`_breakpoint`, `:4191-4234`, §4.21) e l'esito è `DISENGAGED` se
  - `erosion >= B(t)` (trigger `TRIGGER_EROSION`), **oppure**
  - la salva ha tolto almeno `shock_min_losses` asset **e** `shock >= (shock_mediana /
    erosion_mediana) × B(t)` (trigger `TRIGGER_SHOCK`) — `:4009-4019`. I due trigger possono
    scattare insieme.

**Cambiamento rispetto a `6754bf1c`** (2026-09-29, `72c7f7c8`): prima la soglia di erosione era un
numero fisso (0.30) e quella di shock un altro (0.20), uguali per tutti. Con *n* mezzi la perdita
minima è 1/*n*, quindi per le forze piccole le soglie erano un interruttore: in S1 cinque carri si
ritiravano per un carro perso in 7 repliche su 8 (`Analysis/Document/Proposta_Soglia_Rottura_Stocastica.md`
§1). Ora `erosion` è la **mediana** di una distribuzione, propria di ogni forza e di ogni ingaggio
(§4.21). Una dottrina che dichiara le sole chiavi `erosion`/`shock` riproduce esattamente le soglie
fisse precedenti (`Context/Doctrine.py:110-113`, modalità deterministica usata da test e scenari
"ad oltranza"); `erosion = 1.0` resta "combatte fino all'annientamento", senza modulazione
(`_breakpoint`, `:4196-4199`).

**Solo le forze militari possono disingaggiarsi** (`_can_disengage`, `:1808-1828`, decisione di
progetto 2026-09-23): un `Block` non-`Military` (Transport, Storage, Urban, Production, o un
`Block` generico con `category` 'Logistic'/'Civilian') non può fisicamente rompere il contatto e
ripiegare — riceve `thresholds=None` incondizionatamente, senza il warning di dottrina mancante
(non manca nulla: è una scelta di modello, non un dato assente). Un oggetto che non è affatto un
`Block` (stub duck-typed nei test, adapter futuri) resta trattato come forza combattente. Il
controllo è sulla gerarchia di classe (`validate_class`), non su un campo testuale come
`category` (docstring `:71-81`).

**Una forza può dichiarare `can_disengage` (F4b).** `_can_disengage` (`:1808-1828`) legge prima un attributo
booleano `can_disengage` della forza: se c'è, è **preso in parola** (`:1820-1823`). È l'adattatore della vista di
missione `MissionForce`, che non è né una `Military` né un `Block` e quindi non supererebbe il controllo di
classe: la vista calcola `can_disengage` sul **suo blocco** con la stessa regola (`Military` sì, `Block` non
militare no; capitolo 6 §6.12). Così una missione di un blocco `Military` ha la propria politica di
disingaggio, e una missione di un `Block` non militare no. Un attributo non booleano non conta: si ricade sul
controllo di classe.

**Aerei a terra (F4c).** Il disingaggio guarda solo chi **può ritirarsi** (v. §4.30 per le ragioni):

- una forza i cui asset impegnati sono **tutti a terra** non ha dottrina (`thresholds=None`, come un blocco non
  militare, `_build_forces`, `:2138-2141`): subisce fino alla fine, `HELD` e poi `DESTROYED`;
- in una forza **mista** (la vista residua di una base con difese e aerei parcheggiati) `_on_resolve` passa a
  `_check_doctrine` l'erosione e lo shock calcolati **sui soli asset non a terra** (`:3961-3977`), mentre
  `operative_left` conta **tutti** gli asset impegnati: l'annientamento (`operative_left == 0`) prevale e conta
  anche gli aerei; senza combattenti ancora operativi (`withdrawable=False`) non c'è nessuno da ritirare e si
  verifica solo l'annientamento (`:3331`);
- se la forza disingaggia, gli aerei a terra **restano bersagli** (`_gone`, `:3003-3010`): non si ritirano con la
  forza;
- `ForceOutcome.committed`/`lost`/`erosion` e `SalvoResolution` contano comunque **tutti** gli asset.

## 4.8 Ingaggi a N forze (2+) e forze rotte

`resolve_engagement(force_a, force_b, ..., extra_forces=(...))` risolve, in **una** run con
**una** coda eventi condivisa, tutte le forze `(force_a, force_b, *extra_forces)`, trattate in
modo uniforme (`:163-170`). Chi combatte contro chi lo dicono solo le finestre di contatto
passate; il lato serve solo a leggere la dottrina, e più forze possono condividerlo.

Perché serve (`:218-225`): se la forza X è in contatto con A e con B in finestre sovrapposte,
risolvendo (X,A) e (X,B) con due chiamate separate l'ordine delle chiamate deciderebbe chi
"arriva prima" a salute e scorte di X. In una sola run la salute e le scorte ombra di X evolvono
in un'unica timeline, consumata da entrambi i fronti nell'ordine esatto degli eventi. Con
`extra_forces=()` il comportamento è identico all'ingaggio a due.

Una forza che raggiunge `DESTROYED` o `DISENGAGED` entra in `broken_forces: set`
(**per-forza, non un flag globale** della run, `:348-363`, campo a `:1741`): da quel momento
nessun suo tiratore riceve un nuovo lancio (i lanci schedulati e non ancora eseguiti sono
annullati); nessun tiratore di altre forze può più sceglierla come bersaglio (un bersaglio
disingaggiato è vivo ma "andato via" — un lancio già schedulato contro di essa è annullato e il
tiratore decide di nuovo); le salve **già partite**, da o verso di essa, arrivano comunque
(payload congelato, R4).

**Dalla F4b una "forza" è tipicamente una missione, e `broken_forces` resta per forza.** Due missioni dello
stesso blocco (o dello stesso dominio di coordinamento, §4.28) sono due forze distinte: quando una rompe il
contatto l'altra **continua a combattere**, e i suoi tiratori continuano a sparare anche contro i nemici che la
prima aveva in comune con loro. È ciò che lo scenario S20 verifica (capitolo 8 §8.4): in 4 seed su 6 gli asset
di una missione sparano dopo il disingaggio dell'altra, mentre con una sola missione dopo la rottura nessun
asset del blocco spara più. Il dominio condivide fuoco e percezione, **non** il destino di disingaggio.
Un'eccezione è dichiarata solo per gli aerei a terra, che non si ritirano con la forza (§4.30).

## 4.9 Congelamento del payload (R4, prima parte)

Il bersaglio, la `ShotSpec` e il numero di colpi sono fissati quando il lancio viene schedulato
e, una volta che la salva è partita, nessun evento successivo li modifica — nemmeno la
distruzione del lanciatore dopo il lancio: una salva in volo arriva comunque
(`:367-373`). Prima del lancio un evento programmato può solo essere **annullato** (lanciatore
fuori combattimento, bersaglio già fuori combattimento o uscito dalla finestra, scorte
insufficienti, contatto rotto), mai *riscritto*: la decisione successiva è un nuovo evento con un
nuovo payload.

**Re-scheduling delle finestre NON implementato *dentro il risolutore* (R4, seconda parte)**: una forza
che si disingaggia è solo *segnalata* nell'esito di quella run; il nuovo instradamento e il ricalcolo delle
finestre di contatto non sono mai fatti da `resolve_engagement` (`:461-464`: il docstring del modulo, ripulito il
2026-10-19 da `d1686b28`, dice «non li fa questo modulo: dal G4b li fa la sessione»; prima diceva «rimandato ... a un livello
superiore (C2/campagna)»). **Dal G4b li fa però l'orchestratore, *fra* un episodio e il successivo**: `Session_Simulator` risolve
ogni episodio d'ingaggio con una chiamata separata, ri-pianifica gli aerei interessati dall'esito e ricalcola con lo
scheduler i contatti non ancora risolti (capitolo 6 §6.20). Il risolutore resta quindi un oggetto a stato ombra che
non muta rotte, e la soluzione scelta rispetta il confine: il ri-scheduling è del livello che possiede le rotte.
V. la nota di divergenza col testo originale della decisione wiki nel capitolo 9 (§9.2, D1).

## 4.10 Stato ombra: `_Shadow`

Il risolutore **non muta gli asset**: lavora su una copia di lavoro (`_Shadow`, `:1669-1742`) —
salute e scorte evolvono lì, non sull'asset — e restituisce gli eventi in un `EngagementResult`
immutabile. Applicarli è un passo separato ed esplicito, `apply_engagement_result`
(capitolo 5, §5.3): è la stessa separazione calcolo/applicazione già scelta da `Damage_Model`.
`_Shadow` espone `id` e `health` perché `Damage_Model.build_damage_event` la tratti come un asset
per duck typing (`:1411-1413`).

Dal 2026-09-26 (decisione A1, v. §4.19) `_Shadow` porta anche una **copia** della scorta per
modello d'arma dell'asset reale (`stores: Optional[Dict[str, int]]`, `:1694-1699`), con lo stesso
schema di `Mobile`: il pool anonimo `anonymous` (usato solo quando `stores` è `None`, per gli
stub duck-typed senza scorta per arma), le armi non modellate `unmodelled` (mitragliatrici/CIWS
contate a unità nei registri, senza vincolo), le armi AD `interceptor_weapons` su cui
`interceptor_stock` è una **vista** (`:1718-1720`), e il pool anonimo di intercettori
`anonymous_interceptors`, usato solo quando la vista non è attiva. La contabilità è quella
**condivisa** con l'asset reale, `Asset/Weapon_Stores.py` (v. §4.19): così `apply_engagement_result`
ritrova sull'asset esattamente i consumi che l'ombra ha concesso, per costruzione, senza una
seconda implementazione che potrebbe divergere. Prima di questa data la condivisione fra scorta
offensiva e scorta di intercettori esisteva solo per il caso speciale del "SAM puro"
(`interceptor_stock` come *vista* diretta di `ammunition`, un solo pool per l'intero asset); ora è
per arma, per ogni asset che ha armi AD modellate.

### Le altre strutture interne, come cambiate dopo `6754bf1c`

- **`_Candidate`** (`:1745-1759`): un bersaglio rilevato da un tiratore, ingaggiabile in `[t_ready, t_end]`;
  porta `t_cpa`/`distance_cpa` (ripiego del controllo di portata senza tratti di rotta) e `not_before`
  (istante di ingresso in portata quando il tiro è rimandato, §4.17). Invariata nei campi.
- **`_ForceState`** (`:1762-1786`): oltre a `force_id`, `side`, `committed`, `thresholds`, `interceptors`,
  `outcome`, `time`, `triggers`, `max_shock`, porta dal 2026-09-29 lo stato della soglia di rottura
  (`force`, `air`, `temper`, `temper_z`, `morale`, `enemy_estimate`, `stationary`, `loss_shooters`,
  `breakpoint`, `force_ratio`, `unanswered_fraction`, §4.21), la dottrina di tiro di lato (`fire`, §4.25) e,
  dalla F4b, `block_id` (il blocco di una vista di missione, `:1787-1788`; riportato in `ForceOutcome.block_id`).
- **`_EngagementRun`** (`:1939-4291`, costruttore `:1942-2082`): nuovi ingressi `breakpoint_rng`,
  `morale_for`, `enemy_estimate_for`, `fire_doctrine`, `rwr_catalogue`; nuovo stato di percezione
  (`seen_by`, `identified_by`, `rwr_class`, `class_weights`, `surface_weights`: §4.21, §4.23), della prelazione
  (`launchers_against`, `launch_generation`, `pending_decide`, `may_intercept_cache`: §4.24) e dell'R-INT
  (`detected_at`, `air_range_cache`, `in_time_cache`: §4.26; la `zone_cache` della regola del 2026-09-28 è stata eliminata il 2026-11-25). **Dal 2026-11-25** (L1 rivista, §4.24) c'è `envelope_cache` (zone per arma degli intercettori, `:2066`), accanto a `may_intercept_cache` (`:2054`); non c'è alcun campo per un interruttore L1. **Dalla F4b+/F4b++/F4c** il
  costruttore riceve anche `coordination_of` e `grounded` (`:1437-1440`) e porta lo stato del dominio di
  coordinamento (`domain_of`, `domain_interceptors`, `instant_interceptions`, `:1677-1685`: §4.28-4.29) e degli
  aerei a terra (`grounded`, `fire_control_knows_grounded`, `:1964-1967`: §4.30); `seen_by`, `identified_by` e
  `rwr_class` sono chiavati **per dominio**, non per forza (§4.28). Subito dopo `_build_forces` il costruttore
  chiama `_build_domains(coordination_of)` (`:2068`); `_init_breakpoints()` è chiamato
  alla fine della costruzione se la run è utilizzabile (`:2070-2071`). Il ciclo `run()` (`:4238-4261`) esegue
  `_detect()`, poi `_schedule_next` per ogni tiratore con candidati, dalla F7a `_schedule_phase_wakes()` (§4.32), poi
  svuota la coda gestendo anche il quarto tipo `_DECIDE` e il quinto, `_WAKE` (F7a, `:4238-4261`).

## 4.11 Ordine delle estrazioni RNG (parte del contratto)

(docstring del modulo, «Vincoli di progetto»: l'ordine delle estrazioni «fa parte del contratto») Prima **tutte** le estrazioni di rilevamento, nell'ordine canonico delle finestre
`(t_start, id_a, id_b, t_end)` e per ognuna la direzione a→b poi b→a (e, dalla FP, dentro la direzione, per **passaggio**: §4.35); poi un'estrazione per colpo
non intercettato, nell'ordine degli eventi. La coda eventi ha tie-break deterministico
`(t, tipo, id, sequenza)`, con i tipi nell'ordine `LANCIO(0) < IMPATTO(1) < RISOLUZIONE(2) <
RIDECISIONE(3) < RIESAME(4)`: a parità di istante tutti i lanci leggono lo stato *prima* dei danni (risoluzione
simultanea) e una ridecisione dopo una prelazione o un'attesa vede tutti i lanci avvenuti in quell'istante
(`_LAUNCH`/`_IMPACT`/`_RESOLVE`/`_DECIDE`/`_WAKE`, `:536-544`). `_DECIDE` è nato con la prelazione L3 e
con l'attesa della dottrina di tiro (§4.24, §4.25); `_WAKE` (F7a, §4.32) è l'ultimo a parità d'istante, senza
generazione, e **non estrae numeri**: serve a riesaminare un tiratore i cui candidati sono stati *rimandati* da una
regola di bersaglio che dipende dal tempo.

Due precisazioni dal 2026-09-29/30, che **non** spostano le estrazioni di `rng`:

- la **tempra** delle forze (§4.21) è estratta da un flusso **separato**, `breakpoint_rng`, una
  sola volta per forza, in `_init_breakpoints` (`:4031-4065`) nell'ordine di ingresso delle forze e
  prima di ogni rilevamento: non consuma estrazioni di `rng`;
- le regole R-INT (§4.26) e L1 (§4.24), la saturazione e il tetto di tiro (§4.25) e la percezione
  RWR (§4.23) sono **deterministiche**: nessuna estrazione, quindi l'ordine di quelle esistenti
  non cambia per averle introdotte (ogni differenza di esito si deve alla regola, non a un
  flusso spostato).

Tre precisazioni dalla F4 (2026-10-05/11):

- il **dominio di coordinamento** (§4.28) e la **difesa di salva per dominio** (§4.29) sono deterministici:
  non aggiungono né tolgono estrazioni, cambiano solo *chi spara a chi* e *chi intercetta cosa* (verificato dai
  test `test_the_sharing_draws_no_extra_numbers` e `test_same_detection_draws`);
- un **aereo a terra come osservatore non estrae** (§4.30): `_detect_direction` esce prima della `_draw()`
  (`:2306-2309`), quindi con `grounded` non vuoto il numero di estrazioni di rilevamento è inferiore di una per
  ogni direzione "dal parcheggiato" (nei test: `test_grounded_observer_draws_nothing`). Con `grounded` vuoto
  l'ordine e il numero sono quelli di prima;
- le estrazioni dell'ingaggio non sono più chiavate per blocco ma per **missione**: l'`event_id` dello stream
  contiene gli id delle forze (missioni) della run (capitolo 6 §6.4). Cambia quindi lo *stream* a parità di
  composizione, non l'ordine delle estrazioni dentro lo stream.

Una precisazione dalla F7a (2026-10-18): le **regole di bersaglio di missione** (§4.32) sono deterministiche e
**non aggiungono estrazioni**: cambiano *contro chi* si spara e *con che arma* (e quindi, a valle, quali estrazioni di danno
seguono nello stesso stream), mai *quante* estrazioni l'ingaggio fa a parità di lanci. Un filtro che cambia una scelta sposta
le estrazioni successive dello stesso ingaggio (la regola delle estrazioni è per colpo non intercettato, nell'ordine degli
eventi), ma senza regole (`target_rules` vuoto) ogni percorso è quello di prima. Il fuoco su posizione (F7b) non passa
dal risolutore: ha un proprio stream (capitolo 6 §6.23).

Una precisazione dal 2026-11-11 (FP, §4.35): le estrazioni di rilevamento sono **per passaggio**, non per finestra, e i passaggi **dal secondo in poi** non estraggono dallo stream `rng`
ma da un flusso **separato**, `pass_rng` (decisione FP-2 = O3), nell'ordine canonico seguito dall'indice del passaggio (finestra canonica, direzione a→b poi b→a, passaggio). Il **primo** passaggio di una
direzione estrae da `rng` esattamente nella posizione dell'estrazione unica di prima (`_draw()` senza argomento, `:2354`; per il primo passaggio di una direzione a più passaggi, `:2575`), quindi: (1) lo stream `rng`
ha lo **stesso numero di estrazioni di rilevamento** di prima per ogni direzione, qualunque sia il numero di passaggi, e le estrazioni di danno che seguono restano nello stesso ordine; (2) l'unico stream
che cresce è `pass_rng`, e solo per le direzioni con almeno due passaggi; (3) con zero o un passaggio `pass_rng` non è mai estratto e **può mancare** (in sessione c'è sempre, ma non viene toccato); (4) con almeno due
passaggi e `pass_rng` mancante `_detect_passes` solleva `ValueError` **prima di ogni estrazione** (`:2560-2562`): è un errore di chiamata, non un ripiego. Per la sessione il flusso dei passaggi ha la sua chiave
(`pass_event_id`, tag `'detection_pass'`, stesso `counter` dell'episodio: capitolo 6 §6.4). La D-5 (§4.36), la BI (§4.24) e la VA (§4.37) **non estraggono nulla** e non spostano nessuna estrazione, in nessuno dei due stati
dei loro interruttori: cambiano una soglia (D-5), chi ferma un colpo (BI) o quando e con che arma si spara (VA).

## 4.12 `apply_engagement_result` e `resolve_engagement`: le due funzioni pubbliche

`resolve_engagement(force_a, force_b, contacts, fire_control, rng, *, extra_forces=(), legs=None,
committed=None, thresholds=None, reaction_profile_for=None, detection_factor=None,
salvo_window=0.0, provenance=DM.DERIVED, breakpoint_rng=None, morale_for=None,
enemy_estimate_for=None, fire_doctrine=None, rwr_catalogue=None, coordination_of=None,
grounded=None, activity_criteria=None, target_rules=None, dwell_time_for=None, pass_rng=None)` (`:4294-4473`) costruisce una
`_EngagementRun` e ne esegue `run()` (`:4238-4261`). Restituisce `None` (con un log) se meno di due
forze hanno asset impegnabili (`_build_forces`, `:2086`; `resolve_engagement`, `:4470-4471`).
I **undici** parametri dopo `provenance` sono tutti facoltativi, con default che
riproducono il comportamento precedente (gli ultimi due, `dwell_time_for` e `pass_rng`, sono del 2026-11-06 e del 2026-11-11: v. sotto). I primi cinque sono del 2026-09-29/30: `breakpoint_rng` (flusso separato per la tempra, §4.21),
`morale_for` e `enemy_estimate_for` (ingressi della soglia di rottura, §4.21), `fire_doctrine`
(dottrina di tiro, tabella al posto di `Doctrine.DEFAULT_FIRE_DOCTRINE`, `{}` = nessuna regola,
§4.25), `rwr_catalogue` (emettitori per il peso di classe della RWR, §4.23). Gli ultimi due sono del
2026-10-11 e **non** sono punti di iniezione del chiamante finale ma ingressi che la sessione ricava dalle
missioni: `coordination_of` (`{force_id: chiave di dominio}`, il dominio di coordinamento di ogni forza,
§4.28; `None` o forza assente = la forza è il proprio dominio) e `grounded` (gli aerei a terra, §4.30; dalla
F5 anche un `Contact_Scheduler.GroundedSchedule` o una mappa `{id: [(lo, hi)]}`, non solo un iterabile di id;
`None` o vuoto = nessuno). L'ottavo, `activity_criteria` (`{asset_id: ActivityCriteria}`, F6-B1, §4.31), è
anch'esso ricavato dalla sessione, dai criteri di fine dichiarati dalle missioni (`TypeError` se non è una mappa di
`ActivityCriteria`, `:4442-4450`). Il nono, `target_rules` (`{asset_id: TargetRules}`, F7a, §4.32), è ricavato dalla sessione
dalle regole e dal bersaglio delle missioni (`TypeError` se non è una mappa di `TargetRules`, `:4452-4459`); `None` o vuoto =
comportamento precedente. Il **decimo**, `dwell_time_for` (D-5, §4.36), è un lettore `(observer, target, mode) -> float | None` del periodo di rivisita [s] del sensore
(`TypeError` se non è chiamabile, `:4436-4437`); in sessione lo passa `Session_Simulator` (`registry_dwell_time`) **solo** con `D5_DWELL_TIME` acceso (**acceso di default dal 2026-11-18**, §4.36); `None` (il default di `resolve_engagement`, quindi anche ogni chiamata diretta che non lo passa) = legge di sola distanza. L'**undicesimo**,
`pass_rng` (FP, §4.35), è un flusso casuale **separato** per i passaggi di rilevamento dal secondo in poi (`TypeError` se non espone `.random()`, `:4439-4440`); necessario solo se una direzione ha almeno due passaggi
(altrimenti mai estratto); `None` con una direzione a più passaggi = `ValueError`; in sessione lo passa **sempre** `Session_Simulator` (`pass_event_id`). `run_session` (capitolo 6 §6.1) passa `breakpoint_rng` (costruito da
`order.rng(event_id=temper_event_id(...), counter=ordinale)`, `Session_Simulator.py:2809-2811`), `morale_for`, `enemy_estimate_for` e
`fire_doctrine`, più `coordination_of`, `grounded` e, quando ve ne sono (criteri dichiarati, fine nota a monte per un rientro,
passività derivata da un episodio precedente: capitolo 6 §6.20), `activity_criteria` (`Session_Simulator.py:2768-2769`) e,
quando qualche missione dichiara una ROE diversa da `weapon_free` o armi designate (capitolo 6 §6.22), `target_rules`
(`Session_Simulator.py:2771-2789`), più **sempre** `pass_rng` (`:2798`, FP) e `dwell_time_for` solo con `D5_DWELL_TIME` acceso (`:2791-2793` a `a389cadb`, `:2792-2794` a `a99bb3d4`, D-5);
**non** passa `rwr_catalogue`, disponibile solo chiamando
`resolve_engagement` direttamente (capitolo 9 §9.6). Nuovi errori: `TypeError` se `coordination_of` non è una
mappa di stringhe, `ValueError` se due forze di lati diversi stanno nello stesso dominio (lanciati da `_build_domains`, `:2177-2217`; dichiarati nel docstring a `:4408-4413`, che dal 2026-11-11 elenca anche `pass_rng` mancante con una direzione a più passaggi).

`apply_engagement_result(result, *forces)` (`:4488-4569`) applica un `EngagementResult` agli
asset reali: `DamageEvent` con `Damage_Model.apply_damage_event` (nell'ordine di produzione, i
cui delta sono coerenti con quell'ordine), `AmmunitionEvent` con `Mobile.consume_ammunition(rounds,
weapon=...)`, `InterceptionEvent` con `Mobile.consume_interceptor_stock(interceptions,
weapon=...)`. Dal 2026-09-26 i due tipi di evento portano il campo `weapon` (v. §4.19): i consumi
si riapplicano nell'ordine temporale con cui lo stato ombra li ha prodotti — a parità di istante
prima i lanci poi le intercettazioni (`:4533-4542`) — perché con la scorta per arma un consumo
sull'aggregato e un'intercettazione sulla stessa voce non commutano quando la voce si esaurisce.
Un asset non trovato è registrato e saltato, non un errore. La funzione costruisce la mappa degli asset
sull'**unione** di tutte le forze passate (`:4511-4518`): per questo, con la difesa di salva per dominio
(§4.29), un `InterceptionEvent` il cui intercettore appartiene a un'altra forza del dominio viene applicato
correttamente purché il chiamante passi tutte le forze della run (`run_session` passa `*component`, capitolo 6
§6.1). La funzione non cambia con la F4: nessuna riga nuova, solo un chiamante che le passa viste di missione
al posto di blocchi.

## 4.13 Diagramma D4 — tipi di dominio dell'ingaggio

Per leggibilità, il diagramma è diviso in due parti: i tipi "di lavoro" (ciò che accade durante
la risoluzione) e i tipi "di esito" (ciò che esce da `resolve_engagement`). `ShotSpec.max_range`/
`stock_per_round` e il campo `weapon` di `AmmunitionEvent`/`InterceptionEvent` sono le aggiunte
del 2026-09-24/2026-09-26 (controllo di portata, §4.17; scorta per arma, §4.19). I cinque campi di
`ForceOutcome` dopo `max_shock` (`temper`, `breakpoint`, `morale`, `force_ratio`,
`unanswered_fraction`, `:958-962`) sono del 2026-09-29: spiegano l'esito di disingaggio (§4.21) e
valgono `None`/`0.0` per una forza senza dottrina o con la modalità deterministica. Il campo `block_id`
(`:963`) è della F4b (2026-10-08): il blocco d'appartenenza di una forza che è una vista di missione, `None`
se la forza è il blocco stesso (§4.27). In `InterceptionEvent` `asset_id` è l'intercettore e `force_id` la
forza **difesa**; dalla F4b++ i due possono appartenere a forze diverse dello stesso dominio (§4.29). In
`SalvoResolution` il campo `capacity` è, dal 2026-09-28, un **tetto** (§4.5) e `intercepted` può
essere minore di `min(interceptable_rounds, capacity)`. Dalla F6-B1 (`15ac3d3d`) `EngagementResult` porta anche
`activity_ends` (le **fini di attività** scattate nella run, `ActivityEnd`, `:780-785`) e il risolutore riceve
`ActivityCriteria` (`:742-776`): v. §4.31. **Dal 2026-11-06/11/10** (D-5, FP, VA, `a389cadb`): `Detection` porta sei campi in più, tutti con default `None` (`:767-789`): `exposure_s` e
`dwell_time_s` (permanenza e periodo di rivisita usati dalla legge D-5, §4.36; `None` se la legge non è stata applicata a quell'estrazione) e i quattro campi del rilevamento per passaggio
`pass_index`, `pass_count`, `pass_start`, `pass_end` (indice del passaggio, passaggi della direzione nella finestra, inizio e fine del passaggio ritagliati alla finestra; `None` per l'estrazione unica di
una direzione con zero o un passaggio, §4.35); `ShotSpec` porta i tre campi di quota della VA, `min_altitude`, `max_altitude`, `max_target_z` (§4.4, §4.37).

```mermaid
classDiagram
    class ShotSpec {
        +float accuracy
        +float destroy_capacity
        +int rounds
        +str weapon
        +float time_of_flight
        +bool interceptable
        +float cycle_time
        +float max_range
        +int stock_per_round
        +frozenset intercept_domains
        +float min_altitude
        +float max_altitude
        +float max_target_z
    }

    class Detection {
        +str observer_id
        +str target_id
        +float sensor_range
        +float distance_cpa
        +float probability
        +float draw
        +bool detected
        +float time
        +float exposure_s
        +float dwell_time_s
        +int pass_index
        +int pass_count
        +float pass_start
        +float pass_end
    }

    class Salvo {
        +int salvo_id
        +float t_launch
        +float t_impact
        +str shooter_id
        +str target_id
        +str target_force_id
        +int rounds
        +ShotSpec spec
    }

    class SalvoResolution {
        +float time
        +str force_id
        +tuple salvo_ids
        +int rounds
        +int interceptable_rounds
        +int capacity
        +int intercepted
        +int wasted
        +tuple losses
        +float shock
        +float erosion
    }

    Salvo "1" --> "1" ShotSpec : spec
    SalvoResolution "1" o-- "many" Salvo : salvo_ids
```

```mermaid
classDiagram
    class ForceOutcome {
        +str force_id
        +str side
        +str outcome
        +float time
        +tuple triggers
        +int committed
        +int lost
        +float erosion
        +float max_shock
        +float temper
        +float breakpoint
        +float morale
        +float force_ratio
        +float unanswered_fraction
        +str block_id
    }

    class AmmunitionEvent {
        +float time
        +str asset_id
        +int rounds
        +str weapon
    }

    class InterceptionEvent {
        +float time
        +str asset_id
        +int interceptions
        +str force_id
        +tuple salvo_ids
        +str weapon
    }

    class EngagementResult {
        +float t_start
        +float t_end
        +tuple~ForceOutcome~ forces
        +tuple~Detection~ detections
        +tuple~Salvo~ salvos
        +tuple~SalvoResolution~ resolutions
        +tuple~DamageEvent~ damage_events
        +tuple~AmmunitionEvent~ ammunition_events
        +tuple~InterceptionEvent~ interception_events
        +tuple~ActivityEnd~ activity_ends
        +outcome_of(force_id) ForceOutcome
        +ammunition_consumed() dict
        +ammunition_consumed_by_weapon() dict
        +interceptions_consumed() dict
    }

    class ActivityEnd {
        +float time
        +str asset_id
        +str reason
    }

    class ActivityCriteria {
        <<in ingresso, da Session_Simulator>>
        +frozenset winchester_weapons
        +float damage_threshold
        +frozenset target_ids
        +dict destroyed_targets
        +float until
        +int reference_health
    }

    EngagementResult "1" o-- "many" ForceOutcome
    EngagementResult "1" o-- "many" AmmunitionEvent
    EngagementResult "1" o-- "many" InterceptionEvent
    EngagementResult "1" o-- "many" ActivityEnd
    ActivityCriteria ..> ActivityEnd : quando un criterio scatta
```

## 4.14 Diagramma D5 — sequenza della coda eventi dentro un ingaggio

Esempio minimo: un tiratore, un bersaglio, una salva intercettabile, saturazione parziale. Il
diagramma è quello della stesura iniziale, aggiornato nei passi della risoluzione della salva e
del disingaggio e, a `84a47670`, nei passi in cui la F4 ha cambiato qualcosa: il rilevamento (un osservatore
a terra non estrae), la chiamata alla fire control (`_fire_control`, con la keyword `target_grounded` solo per
i bersagli a terra) e la risoluzione della salva (intercettori del *dominio* della forza colpita, canali già
spesi nello stesso istante). Le regole di scelta del bersaglio aggiunte dopo (priorità ai lanciatori,
saturazione, tetto "due missili", attesa) sono nei diagrammi di §4.24-4.25, il calcolo di B(t)
in quello di §4.21, e le tre nozioni della F4 hanno un diagramma proprio (D32, D33, D34).

`heapq` con chiave `(t, tipo, id, sequenza)`; tipi nell'ordine `LANCIO(0) < IMPATTO(1) <
RISOLUZIONE(2) < RIDECISIONE(3) < RIESAME(4)` (§4.11; il quinto tipo, `_WAKE`, è della F7a e nel diagramma non compare:
§4.32). Il passo `_fire_control` è, dalla F7a, la chiamata alla fire control **più** le regole di bersaglio di missione del
tiratore, se ne ha (§4.32). Le estrazioni RNG sono annotate dove avvengono. Per semplicità il passo
`fire_control(shooter, target)` è mostrato come se restituisse una sola `ShotSpec`: dal
2026-09-26 può restituire una sequenza, con la scelta della prima arma con scorta intercalata fra
la fire control e l'accodamento del lancio — il dettaglio è nel diagramma di §4.19, per non
sovraccaricare questo.

```mermaid
sequenceDiagram
    participant Run as _EngagementRun
    participant Q as coda heapq
    participant RNG as rng (iniettato)
    participant FC as fire_control (iniettata)
    participant DM as Damage_Model

    Run->>Run: _detect() — per ogni ContactWindow, direzione A verso B poi B verso A
    alt osservatore in grounded (aereo a terra, F4c)
        Note over Run: _detect_direction esce subito: nessuna estrazione, sensori spenti
    else osservatore normale
        Run->>RNG: random() [estrazione di rilevamento]
        RNG-->>Run: draw
        Run->>Run: detection_probability(d_cpa, portata) confrontata con draw
        Note over Run: se rilevato: seen_by[dominio] e identified_by[dominio], poi t_ready = t_detezione + ReactionProfile.total
    end

    Run->>Run: _schedule_next(shooter) per ogni tiratore con candidati (non a terra)
    Run->>Run: _fire_control(shooter, target)
    Run->>FC: fire_control(shooter, target) oppure (..., target_grounded=True) se il bersaglio e' a terra e la firma lo accetta
    FC-->>Run: una ShotSpec (o una sequenza ordinata)
    Run->>Q: push(t_fire, LANCIO, shooter_id, payload congelato)

    Q->>Run: pop (t_fire, LANCIO, shooter_id)
    Run->>Run: _on_launch: verifica lanciatore/bersaglio ancora validi (_gone: il bersaglio non e' di una forza rotta, salvo gli aerei a terra)
    Run->>Q: push(t_impact, IMPATTO, target_force_id, salvo)
    Run->>Run: _schedule_next(shooter, t_fire + refire_interval)

    Q->>Run: pop (t_impact, IMPATTO, force_id)
    Run->>Run: _on_impact: raggruppa in _PendingGroup entro salvo_window
    Run->>Q: push(t_impact + salvo_window, RISOLUZIONE, force_id)

    Q->>Run: pop (t_resolve, RISOLUZIONE, force_id)
    Run->>Run: intercettori = domain_interceptors del dominio della forza colpita, e i canali gia' spesi nello stesso istante per altre forze del dominio si sottraggono
    Run->>Run: tetto capacity = somma delle disponibilita' (canali meno spesi, scorta) — §4.5
    Run->>Run: per salva, per intercettore (ordine F): BI _admissible (filtro per dominio, sempre attivo dal 2026-12-03), L1 _may_intercept (bersaglio immediato dentro la zona dell'arma) e R-INT _in_time (§4.24, §4.26)
    Note over Run: colpi fermati per salva, nell'ordine (impatto, salva), con intercepted <= min(interceptable_rounds, capacity)

    loop per ogni colpo non intercettato
        Run->>RNG: random() [estrazione di danno, una per colpo]
        RNG-->>Run: draw
        Run->>DM: build_damage_event(target, accuracy, destroy_capacity, draw)
        DM-->>Run: DamageEvent
    end

    Run->>Run: _check_doctrine: erosion/shock (solo asset non a terra) vs soglia di rottura B(t) (§4.21)
    alt soglia superata
        Run->>Run: state.outcome = DISENGAGED, force_id in broken_forces
    else operative_left == 0
        Run->>Run: state.outcome = DESTROYED, force_id in broken_forces
    else
        Run->>Run: HELD, nessun cambiamento
    end
```

## 4.15 Diagramma D6 — stati di una forza durante un ingaggio

Aggiornato a `84a47670`: la forza di cui il diagramma descrive gli stati è la forza d'ingaggio, cioè (dalla F4b)
tipicamente una **missione**; la nota sulle forze che non possono disingaggiarsi comprende ora anche le forze di
soli aerei a terra (F4c, §4.30) e la vista di missione di un blocco non militare (§4.27).

```mermaid
stateDiagram-v2
    [*] --> HELD: forza costruita con asset operativi impegnati
    HELD --> HELD: evento-salva risolto, nessuna soglia superata
    HELD --> DISENGAGED: erosion >= B(t) OPPURE shock >= soglia shock modulata (con perdite minime, vedi 4.21)
    HELD --> DESTROYED: operative_left == 0 (annientamento)
    DISENGAGED --> DESTROYED: salve gia' in volo distruggono gli asset rimasti (annientamento prevale sul disingaggio gia' deciso)
    DISENGAGED --> [*]: fine ingaggio, forza in broken_forces
    DESTROYED --> [*]: fine ingaggio, forza in broken_forces

    note right of DISENGAGED
        Solo le forze che possono
        ritirarsi (_can_disengage):
        Military, o una vista di
        missione di un blocco Military.
        Un Block non militare, e una
        forza di soli aerei a terra,
        non hanno questo stato:
        subiscono fino a DESTROYED
        o restano HELD.
    end note
```

## 4.16 `Logic/Fire_Control.py`: selezione dell'arma dai registri (D10)

Modulo satellite (2026-09-24, decisione utente, v. proposta B1
`Analysis/Document/Proposta_Efficacia_Antiaerea.md`; aggiornato 2026-09-26, decisione A5 della
proposta A, `Analysis/Document/Proposta_Munizioni_Compatibili_e_Rotte_Attacco.md`; aggiornato di
nuovo il 2026-09-26 per il cannone di bordo, decisione A2, commit `8bd69727`, e il 2026-09-27 per
la gittata delle bombe, decisione B6, commit `6754bf1c`, v. §4.20), che **non tocca** il contratto
di `Engagement_Resolver`: fornisce una `fire_control` che consulta i registri d'arma reali
(`Aircraft_Weapon_Data`, `Ground_Weapon_Data`, `Ship_Weapon_Data`) invece della tabella a ruoli di
test (`Test/Scenario_Fixtures.py`), da iniettare al posto di quest'ultima senza toccare il
chiamante:

```python
fire_control = make_registry_fire_control()
run_session(order, forces_a, forces_b, fire_control, ...)   # rotte dalle missioni di `order`
```

Dal 2026-09-26 la fire control restituisce **tutte** le armi adatte del tiratore, come tupla di
`ShotSpec` **in ordine di preferenza** (`Fire_Control.py:14-17`), non solo la migliore: il
risolutore spara con la prima che ha ancora scorta per quel modello d'arma (`_first_with_stock`,
v. §4.4 e §4.19). Per ogni coppia (tiratore, bersaglio), la catena (`Fire_Control.py:19-68`, righe
di questo paragrafo sempre relative a questo file, non a `Engagement_Resolver.py`):

1. **Armi candidate del tiratore**, dal registro giusto per la sua classe (`_candidate_weapons`,
   `:458-521`): `Vehicle` → `Vehicle_Data._registry[model].weapons` → `GROUND_WEAPONS`; `Ship` →
   `Ship_Data._registry[model].weapons` → `SHIP_WEAPONS`; `Aircraft` → i piloni del loadout
   **assegnato** (`Aircraft.assigned_loadout`) → `AIR_WEAPONS`, **più il cannone di bordo**
   (decisione A2, 2026-09-26, `:483-493`, v. §4.16bis) se il loadout gli assegna colpi; senza
   loadout assegnato, nessuna arma candidata (cannone compreso). Qualunque altro asset
   (`Structure`, ...): nessuna arma.
2. **Chiave del bersaglio** (`:33-44`): per un aereo in volo, la sottoclasse di
   `Context.get_air_target_class` (dal registro del modello, con fallback `'Aircraft'` se l'arma
   non ha quella riga); per un aereo **a terra** (keyword `target_grounded=True`, F4c, §4.30) la chiave
   di superficie `'Soft'` di un aereo parcheggiato (`parked_target_class`, `Logic/Fire_Control.py:542-553`,
   `target_key(target, grounded=...)`, `:555-590`); per ogni altro bersaglio,
   `get_weapon_target_class(get_target_classification(asset_type))` — nessuna classificazione
   trovata, nessun tiro (`None`).
3. **Filtro di adeguatezza** (`:45-57`): un bersaglio aereo richiede una riga aerea nel template
   dell'arma (sono state aggiunte solo alle armi antiaeree: un cannone da carro o un ATGM non è
   mai candidato contro un aereo); un bersaglio di superficie richiede almeno un task che non sia
   puramente antiaereo (`AIR_ONLY_TASKS`, `:219`) — un SAM o un AAM non spara mai a superficie,
   anche se il template ha righe terrestri "inutili"; in ogni caso Pk = accuracy ×
   destroy_capacity deve essere > 0.
4. **Filtro di quota** (solo bersagli aerei, v. sotto).
5. **Ordine di preferenza — decisione A5, "compromesso Pk/costo"** (`:59-68`, `rank_weapons`,
   `:698-734`): **tutte** le armi adatte, ordinate per punteggio decrescente
   (`preference_score`, `:686-695`):

   ```
   punteggio = Pk / costo ** WEAPON_COST_EXPONENT     (Pk = accuracy x destroy_capacity)
   ```

   applicata **solo se tutte** le armi adatte della coppia hanno un `cost` positivo nel registro
   (`WEAPON_COST_EXPONENT = 0.5`, **STIMA DICHIARATA** non tarata, `:252-273`); altrimenti si
   ripiega sulla sola Pk (criterio precedente al 2026-09-26). Oggi hanno il costo tutte le armi
   di `Aircraft_Weapon_Data`, un solo modello su ~110 di `Ground_Weapon_Data` (2A46M) e nessuno
   di `Ship_Weapon_Data`: per veicoli e navi la mancanza di un costo dichiarato fa quindi
   ricadere sulla sola Pk, senza inventare costi. A parità di punteggio: Pk maggiore, poi nome
   del modello, poi tipo d'arma (tie-break deterministico). I valori sono letti **grezzi** da
   `efficiency[classe][dimensione]`, mai dagli scorer di pianificazione (`calc_weapon_efficiency`
   usa il `random` di modulo e romperebbe il determinismo di sessione).

Il **perché** del compromesso (`:252-266`, dichiarato, non tarato): con scorte finite per arma
(v. §4.19) la massima Pk da sola spende sempre i missili migliori anche su bersagli leggeri; la
pura efficienza economica (`WEAPON_COST_EXPONENT = 1`) preferirebbe sempre la bomba da costo 3
al missile da costo 100 anche con Pk molto minore. `0.5` sta nel mezzo: un'arma che costa 4 volte
tanto deve avere Pk doppia per essere preferita. Il punteggio è invariante per l'unità del costo
(un fattore di scala comune non cambia l'ordine): i `cost` dei registri, che non dichiarano
l'unità (plausibilmente migliaia di USD), non vanno quindi normalizzati.

### Quota (`:70-92`)

La quota corrente è `asset.position.z` [m]: il motore non aggiorna `position` durante la sessione
(le rotte sono consumate dal `Contact_Scheduler`, non scritte sull'asset), quindi per un aereo in
rotta a quota costante coincide con la quota di volo di partenza. **Questo vale a VA spenta** (default fino al 2026-12-03), o quando la chiamata non porta le quote (senza tratti):
con `VA_ENGAGEMENT_ALTITUDE_BAND` acceso (**default dal 2026-12-03**, `Engagement_Resolver.py:638`) il risolutore passa invece le quote **all'istante della decisione**, ricavate dai tratti, attraverso la keyword facoltativa `altitudes` (§4.4, §4.37). Unità verificate per registro:
`Ground_Weapon_Data`/`Ship_Weapon_Data` — `min_altitude`/`max_altitude` in **metri**, relativi al
tiratore; `Aircraft_Weapon_Data` — `max_height` in **km**, quota assoluta. Armi senza dato di
quota (CIWS, cannoni navali, autocannoni, HMG): il vincolo diventa geometrico — una traiettoria
non sale oltre la propria portata — non una costante stimata. Se la posizione di tiratore o
bersaglio non è disponibile, il filtro **non si applica** (stessa politica "None = non modellato"
di munizioni e carburante, v. capitolo 7 §7.6).

### `air_range_m` vs `range_m` (`_air_range_m`, `:412-424`)

Per un'arma terra-aria il cui registro dichiara `range` come `{direct, indirect}`, contro un
bersaglio **aereo** si usa la portata di tiro **diretto** (a vista), non quella indiretta contro
superficie: un cannone AA S-68 con `indirect` 12 km ingaggia un aereo solo entro `direct` 4 km.
Per `Ship`/`Air` esiste solo l'unica portata del registro.

### Velocità stimata e tempo di volo (`_speed_ms`, `:427-443`; `shot_spec_for`, `:745-790`)

`_speed_ms` legge `speed`/`muzzle_speed` dal registro; per gli AAM di `Aircraft_Weapon_Data`
converte `max_speed` (in Mach) tramite `SPEED_OF_SOUND_MS = 340.3` m/s (atmosfera ISA a 15 °C:
una definizione, non una stima); per i siluri converte i nodi in m/s tramite `KNOT_MS`.
`time_of_flight = ENGAGEMENT_RANGE_FRACTION × max_range / velocità` quando il registro dà
entrambi — **STIMA DICHIARATA**: si assume l'ingaggio a metà portata
(`ENGAGEMENT_RANGE_FRACTION = 0.5`, `:228`), non nota alla fire control (la distanza vera la
calcola il risolutore, dopo); altrimenti `DEFAULT_TIME_OF_FLIGHT_S` per categoria (`:234`, ordini
di grandezza non tarati).

### Campi derivati della `ShotSpec` (`:111-150`, `shot_spec_for`, `:824-882`; righe di `shot_spec_for` riverificate il 2026-11-13 dopo la VA)

- `weapon`: nome del modello d'arma — dal 2026-09-26 anche la chiave della scorta consumata (v.
  §4.19).
- `max_range` [m] (**controllo di portata del risolutore**, v. §4.17): la portata del registro
  convertita in metri; contro un bersaglio aereo, per le armi terrestri, la portata di tiro
  diretto; `None` quando il registro non dichiara una portata. **Dal 2026-09-27 (decisione B6,
  commit `6754bf1c`, v. §4.20)** questo vale ancora per un aereo bersaglio, ma non più per le
  bombe contro un bersaglio di **superficie**: per quelle, `max_range` (gittata obliqua) e
  `time_of_flight` (tempo di caduta) vengono dalla balistica di rilascio di
  `Logic/Weapon_Delivery.bomb_engagement_estimate`, non dal registro. Restano senza vincolo di
  portata solo le tre bombe senza dati di rilascio (KGBU-2AO/2PTAB/96r, D4 — chiusa il 2026-09-28: oggi nessuna) e i
  casi senza posizione nota di tiratore o bersaglio.
- `interceptable`: `True` per missili e bombe guidate (`type == 'Guided bombs'`); `False` per
  proiettili, razzi non guidati, bombe a caduta libera e siluri (calcolo in `shot_spec_for`, `:842-848`,
  **invariato** dalla BI: `interceptable` dice se il colpo è un'arma intercettabile in generale, `intercept_domains`
  da **chi** può considerarlo un bersaglio).
- `intercept_domains` (BI, 2026-11-08; regola dell'utente del 2026-11-07, §4.24): `intercept_domains_for(weapon)`
  (`:804-821`), valorizzato **sempre** (è un dato dell'arma, come `interceptable`: nessuna cache della fire control dipende
  dall'interruttore). `None` se la classe di munizione dell'arma non è nota (`munition_class`, `:766-801`); altrimenti i
  domini `'land'` e/o `'naval'` della classe (`AD_TARGET_DOMAINS`, `:299`) più il dominio navale per le classi
  `anti_ship`, `arm`, `tactical` (`AD_SIZE_GATED_NAVAL`, `:300`) se il flag `ad_detectable` del registro (o il suo
  default di classe, `AD_DETECTABLE_DEFAULT`, `:302`, **STIMA** [S]) è vero. Una classe nota dà sempre un `frozenset`, anche
  vuoto. Tabella completa in §4.24.
- `min_altitude`, `max_altitude`, `max_target_z` (VA, 2026-11-10; §4.37), nel blocco a `Logic/Fire_Control.py:864-873`, valorizzati **sempre** (anche a VA spenta; li legge il risolutore solo con l'interruttore acceso): per un
  **bersaglio aereo** (`is_air`) e un'arma di dominio `ground` o `ship` con `min_alt` e `max_alt` entrambi dichiarati dal registro, la fascia **relativa al tiratore** `(min_altitude, max_altitude)` = `(min_alt, max_alt)` [m]; per un
  bersaglio aereo e un'arma di dominio `air`, il tetto **assoluto** `max_target_z` = `max_height_m` (il `max_height` del registro, km → m: `_Weapon.__init__`, `:395`); altrimenti i tre campi restano `None`. Nessuna quota minima
  nel registro delle armi d'aereo (decisione VA-3 (b)).
- `rounds`/`cycle_time`: per le armi a tiro rapido (`fire_rate >= AUTOMATIC_FIRE_RATE_RPM = 200`
  colpi/min) un colpo della `ShotSpec` è una **raffica** di `GUN_BURST_ROUNDS = 50` colpi; per le
  armi a tiro singolo un colpo è un proietto; per missili/bombe/razzi/siluri `rounds =
  SALVO_ROUNDS` per categoria e `cycle_time = None` (intervallo del profilo di reazione).
- `stock_per_round` (decisione A3, 2026-09-26, `:142-145`): unità di scorta consumate da UN
  colpo della salva — `GUN_BURST_ROUNDS` per le armi a tiro rapido (un colpo è una raffica: uno
  Shilka con 2000 colpi spara 40 raffiche, non 2000 colpi), `1` per tutte le altre. Un cannone
  senza `fire_rate` nel registro resta a `1` (non si sa se sparerebbe a raffiche).

### Memoizzazione (`:172-179`)

La scelta è una funzione **pura** di (tiratore: classe, modello, loadout; bersaglio: chiave,
dimensione; quote): ogni fire control creata da `make_registry_fire_control` ha una propria cache
per quella chiave, senza stato che dipenda dall'ordine delle chiamate — il determinismo di
sessione non cambia (due run con lo stesso seed restano identiche, cache calda o fredda). Le armi
candidate sono memoizzate per (classe, modello, loadout); le scelte per (tiratore, chiave del
bersaglio, dimensione, quote).

### Cosa non fa (`:181-190`)

Non modula la Pk con la posizione nell'inviluppo (distanza, aspetto): valori di template. Non
conta le munizioni: è pura, e la scorta per arma la legge il risolutore dallo stato ombra (v.
§4.19) — l'ordine di preferenza non dipende dalla scorta residua né dalla missione. Il filtro per tipo di
missione (decisione A4, rimandata fino a `a784a9e7`) è dalla F7a un **involucro separato** che non cambia
l'ordine né la memoizzazione di questa fire control, `Fire_Control.restrict_by_policy` (§4.33). Non distingue stealth,
contromisure o ECM. Nessun componente LLM, nessun uso del modulo `random`.

```mermaid
flowchart TD
    A["shooter, target"] --> B{"classe del tiratore"}
    B -->|Vehicle| C1["Vehicle_Data.weapons -> GROUND_WEAPONS"]
    B -->|Ship| C2["Ship_Data.weapons -> SHIP_WEAPONS"]
    B -->|Aircraft| C3["piloni di assigned_loadout -> AIR_WEAPONS<br/>+ cannone di bordo (A2, v. 4.16bis)"]
    B -->|altro| C4["nessuna arma -> None"]
    C1 --> D["armi candidate"]
    C2 --> D
    C3 --> D
    D --> E{"bersaglio aereo in volo?"}
    E -->|si| F1["chiave = get_air_target_class (fallback 'Aircraft')"]
    E -->|no| F2["chiave = get_weapon_target_class<br/>(aereo a terra: chiave 'Soft', parked_target_class)"]
    F1 --> G["filtro adeguatezza: riga aerea nel template + filtro quota"]
    F2 --> G2["filtro adeguatezza: task non solo antiaereo"]
    G --> H["Pk = accuracy x destroy_capacity > 0"]
    G2 --> H
    H --> I["rank_weapons: tutte le armi adatte,<br/>ordinate per Pk/costo^0.5 (o sola Pk senza costo)"]
    I --> J["tupla ordinata di ShotSpec<br/>(max_range, stock_per_round, interceptable, ...)"]
    J --> K["risolutore: _first_with_stock<br/>prova in ordine, prima con scorta vince"]
```

## 4.16bis Il cannone di bordo come arma candidata (decisione A2, 2026-09-26, commit `8bd69727`)

I 13 cannoni interni reali erano già completamente modellati nei registri (Pk, portata, cadenza,
v. `AIR_WEAPONS['CANNONS']`/`['MACHINE_GUNS']`), ma **esclusi** da `_candidate_weapons` e i loro
colpi scartati dalla scorta per arma della Proposta A (§4.19): mancava solo l'associazione
aereo → cannone. Colmata con un nuovo campo opzionale `gun` di `Aircraft_Data`
(`Asset/Aircraft_Data.py`, validato da `_validate_gun`): il nome **esatto** di una voce di
`AIR_WEAPONS` (`str`, un solo cannone), oppure un `dict {modello: colpi del carico completo
reale}` per un armamento **misto** (il solo caso reale: il MiG-15bis porta un N-37 da 40 colpi più
due NR-23 da 80). Assente/`None`: nessun cannone d'ingaggio modellato — bombardieri strategici,
trasporti, AWACS/ISR, droni e tanker, e le torrette difensive di coda dei bombardieri (Tu-22M,
Tu-95MS, Tu-142, Il-76MD), non sono armi d'ingaggio nel senso di questo modulo. **Anomalia dati
segnalata, non risolta**: l'AJ/ASJ 37 Viggen ha `gun_rounds` nel loadout ma nessun cannone interno
proprio nel registro (l'Oerlikon-KCA appartiene alla variante JA 37; l'AJ 37 portava storicamente
un pod ADEN esterno, non modellato) — lasciato senza `gun` piuttosto che assegnargli un'arma
sbagliata.

`get_aircraft_gun_rounds(model, gun_rounds)` (`Asset/Aircraft_Data.py:3745-3773`) converte i colpi
del loadout (`stores['gun_rounds']`) nella scorta per arma del cannone: `{gun: gun_rounds}` per un
cannone singolo; per un armamento misto, ripartizione **proporzionale** ai colpi del carico
completo reale dichiarato in `gun`, con parte intera per difetto e i colpi residui assegnati uno
alla volta ai resti maggiori (a parità, nome del cannone) — deterministico, somma sempre
`gun_rounds`, voci a 0 colpi omesse. Restituisce `{}` (nessun vincolo) se il modello non ha `gun`,
non è nel registro, o `gun_rounds` non è un intero positivo.

Tre punti consumano la stessa funzione, con lo stesso risultato per costruzione:

- `Aircraft.stores_from_registry()` (`Asset/Aircraft.py:271-278`, v. §7.6): il cannone ottiene la
  **propria** voce di scorta, mai sommata a quella di un'arma dei piloni — fino a questa data i
  colpi del cannone finivano nello scalare aggregato e pagavano i missili (il difetto del
  contatore aggregato di §4.19, "un A-10 con 4 Maverick ne lanciava 642");
- `Fire_Control._candidate_weapons` (`Logic/Fire_Control.py:483-493`): il cannone è candidato
  **solo** se il loadout gli assegna colpi (`get_aircraft_gun_rounds(...)` non vuoto), con la
  stessa voce di `AIR_WEAPONS` delle altre armi del loadout — da qui in poi segue esattamente la
  stessa catena di adeguatezza/quota/ranking del resto del capitolo;
- la fire control stessa (`make_registry_fire_control`, righe citate sopra), che quindi
  restituisce anche il cannone fra le opzioni ordinate.

**Comportamento cambiato**: un aereo in missione CAP (o comunque senza altre armi adatte contro un
bersaglio di superficie) può ora ingaggiarlo col cannone di bordo — prima non sparava affatto.
La fire control dai registri non filtra per tipo di missione (il cannone è un'arma candidata generica); dalla F7a lo fa
l'involucro `restrict_by_policy` (§4.33), che per esempio toglie il cannone a un CAP contro il suolo (la tabella
`Context.MISSION_WEAPON_POLICY` non ha per il CAP nessuna regola contro le classi di superficie, quindi non ammette
nessuna arma) e lo lascia a una missione CAS o Strike (i cannoni dei registri aerei hanno task `Strike`, tre anche `CAS`:
verificato sul registro `AIR_WEAPONS`), mentre lo toglie a una SEAD (task `SEAD` soltanto).

## 4.17 Controllo di portata: `ShotSpec.max_range` e il rimando `not_before` (D11)

Decisione utente 2026-09-24 (docstring del modulo, «Controllo di portata», `Logic/Engagement_Resolver.py:118-142`). Prima di questa data il tiro
partiva al primo istante utile dopo rilevamento + latenza, **qualunque fosse la distanza**: una
fire control che restituiva un'arma da 20 km faceva sparare un aereo rilevato a 60 km. Ora, se
`ShotSpec.max_range` è dichiarato, il **lancio** parte solo quando la distanza 3D
tiratore-bersaglio è ≤ `max_range`.

La geometria "bersaglio entro la portata" è isolata (primo caso dei futuri "volumi d'ingaggio",
v. il commento a `:1871-1880`) in due funzioni sostituibili, senza toccare la schedulazione:

- **`engagement_intervals(legs_shooter, legs_target, max_range, band=None)`** (`:1885-1915`): con i tratti
  di rotta di entrambi e senza `band`, è esattamente `Contact_Scheduler.range_intervals` — la stessa geometria
  esatta già usata per il rilevamento (sfera di raggio `max_range` centrata sul tiratore,
  soluzione esatta di `|dr + dv·s| <= R` su ogni sottointervallo a velocità relativa costante).
- **`engagement_intervals_without_legs(t_cpa, distance_cpa, t_end, max_range)`** (`:1918-1936`):
  ripiego quando `resolve_engagement` è chiamato senza `legs` — la sola `ContactWindow` non
  ricostruisce la distanza nel tempo, il solo dato certo è il massimo avvicinamento: `distance_cpa`
  ignota → nessun vincolo (`[(-inf, +inf)]`); `distance_cpa > max_range` → mai in portata (`[]`);
  altrimenti `[(t_cpa, t_end)]` (prima del CPA il tiro aspetta il CPA, dopo il CPA la distanza non
  è verificabile e il tiro è ammesso fino a fine finestra).

`_EngagementRun._range_entry(shooter_id, candidate, max_range, t_from, band=None)` (`:3375-3417`) usa una
delle due per trovare il primo istante ≥ `t_from` con il bersaglio in portata, memoizzato per
`(tiratore, bersaglio, max_range)` (con la VA acquisita anche la `band`) in `self.range_cache` (`:2043`). Il candidato vale fino a `candidate.t_end`: con la FP, per l'osservatore
con la portata minore, è la **fine del passaggio** e non la fine della finestra (§4.35).

`_schedule_next` (`:2727-2925`, il controllo di portata a `:2904-2920`) applica il controllo al
momento della scelta del tiro, **dopo** aver scelto l'arma con scorta (v. §4.19: la fire control
è consultata e la prima opzione con scorta è già fissata prima del controllo di portata, non il
contrario — v. il limite dichiarato più sotto):

- `t_in_range is None` → il candidato è **esaurito** (`candidate.exhausted = True`), come un
  `fire_control` che restituisce `None`, ma solo per quella coppia/finestra;
- `t_in_range > t_fire` → il candidato è **rimandato** (`candidate.not_before = t_in_range`, campo
  di `_Candidate`, `:1759`) e la scelta si ripete: il tiratore, nel frattempo, può ingaggiare un
  altro bersaglio già in portata;
- `t_in_range <= t_fire` → il lancio parte a `t_fire`.

**R4 rispettato**: la portata è valutata allo **scheduling** (prima del lancio), il payload resta
congelato al lancio, che avviene poi all'istante già calcolato. Il controllo non estrae numeri
casuali: l'ordine delle estrazioni RNG resta invariato, e con `max_range=None` il percorso di
codice è identico a quello precedente al 2026-09-24 — nessuna regressione per chi non passa una
fire control con controllo di portata.

**Limite dichiarato (2026-09-26, v. §4.19 e capitolo 9 §9.1): la scelta per scorta precede il
controllo di portata.** `_schedule_next` chiama prima `_first_with_stock` (scelta dell'arma fra
le opzioni della fire control con scorta disponibile) e solo sul risultato applica
`_range_entry`. Se l'opzione preferita (Pk/costo più alta) ha ancora scorta ma è fuori portata,
il candidato è rimandato o esaurito **anche se** un'opzione successiva della stessa `fire_control`
— meno preferita, magari già esaurita per stock più basso o con `max_range` maggiore — sarebbe
già in portata: il tiratore non "scende" alla seconda opzione per motivi di portata, solo per
motivi di scorta. Non è stato corretto: richiederebbe che `_first_with_stock` conoscesse anche la
geometria della finestra, oggi calcolata solo dopo la scelta dell'arma.

**Dalla VA (2026-11-10, §4.37) il volume del controllo non è più sempre la sola sfera.** Con `VA_ENGAGEMENT_ALTITUDE_BAND` acceso (default dal 2026-12-03) la `ShotSpec` può dichiarare, oltre a `max_range`, una fascia di quota
(`min_altitude`/`max_altitude`, relative al tiratore) o un tetto assoluto (`max_target_z`): `engagement_intervals` riceve allora una `band` e restituisce **sfera ∩ fascia**, `_range_entry` la usa come chiave di memoizzazione
e `_schedule_next` passa `band=self._band_of(spec)` (`:2911-2912`). Spenta, `_band_of` dà sempre `None` e il percorso è quello descritto sopra, identico.

Per isolare il solo controllo di portata, il diagramma mostra la fire control come se
restituisse direttamente la `ShotSpec` scelta: il passo intermedio "prima opzione con scorta"
(`_first_with_stock`, appena descritto) è nel diagramma di §4.19.

```mermaid
sequenceDiagram
    participant Sched as _schedule_next
    participant FC as fire_control (iniettata)
    participant RE as _range_entry
    participant Q as coda eventi

    Sched->>FC: fire_control(shooter, target)
    FC-->>Sched: ShotSpec scelta (con max_range, dopo _first_with_stock)

    alt max_range is None
        Sched->>Q: push(t_fire, LANCIO, ...)
    else max_range dichiarato
        Sched->>RE: _range_entry(shooter, candidate, max_range, t_fire)
        RE-->>Sched: t_in_range oppure None

        alt t_in_range is None
            Sched->>Sched: candidate.exhausted = True
            Note over Sched: mai in portata nella finestra:<br/>come un fire_control che restituisce None
        else t_in_range > t_fire
            Sched->>Sched: candidate.not_before = t_in_range
            Note over Sched: rimandato: il tiratore intanto<br/>sceglie un altro bersaglio già in portata
        else t_in_range <= t_fire
            Sched->>Q: push(t_fire, LANCIO, ...)
        end
    end
```

## 4.18 Nebbia di guerra: fattore di rilevamento da ricognizione (D12)

Vive anch'essa in `Engagement_Resolver.py` (attività C, 2026-09-25), come costruttori del fattore
già iniettato `detection_factor`, lo stesso punto usato dal meteo (§4.2,
`weather_detection_factor_fn`): **il motore non cambia**, chi non passa questi fattori ottiene
esattamente il comportamento precedente (`:1184-1191`); **nessun codice di produzione passa questi fattori a una sessione** (verificato a `fd2af921`: solo test e scenari, capitolo 9 §9.1 «Fog-of-war reale»). La nebbia è **per lato** (ognuno vede
secondo la propria ricognizione) e **statica**: l'istantanea è presa **prima** della sessione
(decisione utente, niente nebbia dinamica né RNG nel motore); il fattore non consuma l'RNG di
sessione — sposta solo la soglia di `detection_probability`, l'estrazione di rilevamento avviene
comunque, una per direzione, nell'ordine del contratto (`:1184-1191`).

### `recon_detection_factor_fn(seen_block_ids, observer_side, unseen_factor, seen_factor=1.0)` (`:1469-1506`)

La callable `(observer, target) -> float` di un lato: `seen_factor` se il blocco del bersaglio è
nell'istantanea `seen_block_ids` oppure è dello stesso lato dell'osservatore (le proprie forze
sono note); `unseen_factor` altrimenti (blocco non confermato dalla ricognizione, o bersaglio
senza blocco). Per un osservatore di lato diverso da `observer_side` (o senza blocco/lato) il
fattore è `1.0`: la nebbia di un lato non tocca l'altro — per applicarla a entrambi si combinano
due fattori.

### `combine_detection_factors(*fns)` (`:1509-1543`)

Un solo `detection_factor` dal **prodotto** di più componenti (meteo, nebbia Blue, nebbia Red),
ognuno riportato in [0, 1] prima del prodotto: serve a passare a `resolve_engagement` un'unica
callable quando più degradazioni si applicano insieme.

### `region_recon_detection_factor(region, observer_side, ...)` (`:1619-1664`)

Costruisce il fattore per un lato dall'istantanea di ricognizione di una `Region`, con la
**stessa ricetta** di `Region.update_military_priorities(use_recon=True)`:

```
seen = Tactical_Analysis.build_recon_cp_snapshot(
    region.get_recon_reports(enemySide(observer_side))
).keys()
```

L'istantanea è scattata **qui**, una sola volta, prima di lanciare la sessione (`:1394`).
`unseen_factor` è poi modulato dall'efficienza di ricognizione dell'osservatore
(`recon_unseen_factor`, `:1546-1575`):

```
e      = side_recon_efficiency(region, observer_side)     # in [0,1], 0.0 se assente
unseen = UNSEEN_DETECTION_FACTOR + (seen_factor - UNSEEN_DETECTION_FACTOR) × RECON_EFFICIENCY_FOG_RELIEF × e
```

con `UNSEEN_DETECTION_FACTOR = 0.5` e `RECON_EFFICIENCY_FOG_RELIEF = 0.5` (`:569-583`, **STIME
DICHIARATE**, nessuna fonte del progetto le fornisce, da ricalibrare). Con ricognizione nulla
(`e=0`) il fattore resta `0.5`; con ricognizione massima (`e=1.0`) sale a `0.75` — **mai** fino a
`1.0`: anche la ricognizione migliore non rende un blocco NON confermato equivalente a uno
confermato, ne dimezza solo lo svantaggio (razionale dichiarato: cueing su settori coperti/tracce
parziali, non conferma).

`side_recon_efficiency(region, side)` (`:1578-1616`) è l'efficienza di ricognizione di un **lato**,
aggregata come il **massimo** fra le sue `Military` nella regione
(`Military.get_recon_efficiency()`, mediana per blocco degli asset con ruolo `RECONNAISSANCE`).
Scelta deliberata: basta un buon sensore per "illuminare" l'area — una regione con cinque
battaglioni corazzati e un solo ottimo squadrone da ricognizione non deve risultare poco
ricognita. **Diversa** da `Region.get_region_recon_efficiency`, che fa la **media** su tutti i
blocchi `Military` del lato (inclusi quelli senza asset di ricognizione, che valgono 0.0): quella
misura quanto la ricognizione è diffusa nel lato, resta intatta con un caso d'uso diverso — non va
confusa con l'aggregazione usata qui, che misura invece se l'area è "illuminata" da almeno un
buon sensore. Limite dichiarato: il massimo ignora la copertura geografica (un buon sensore
illumina tutta la regione, ovunque sia).

`observer_side == 'Neutral'` non è un lato belligerante (stesso guard di
`update_military_priorities`): warning e fattore neutro, `1.0` ovunque (`:1389-1392`).

Blocchi osservatori/osservati selezionati come in `Region.get_recon_reports`
(`get_blocks_by_criteria(side, category='Military')`, `:1594`, `:1601`): osservatori e osservati seguono
quindi la stessa regola — **ma** v. il bug noto su questo filtro in capitolo 9, §9.1, che impatta
sia questa funzione sia `get_recon_reports`.

Verificato su scenario S9 con una `Region` vera (memoria di sessione 2026-09-25): tasso di
rilevamento Blue 0.948 (bersaglio visto) → 0.726 (ricognizione buona) → 0.496 (bersaglio non
visto, ricognizione nulla).

```mermaid
flowchart TD
    subgraph Istantanea["Istantanea pre-sessione, region_recon_detection_factor"]
        A["build_recon_cp_snapshot(region.get_recon_reports(nemico))"] --> B["seen_block_ids"]
        C["side_recon_efficiency: MAX su Military.get_recon_efficiency() del lato"] --> Dd["recon_unseen_factor(e):<br/>unseen = 0.5 + 0.5 x 0.5 x e"]
    end
    B --> E["recon_detection_factor_fn(seen_block_ids, unseen_factor)"]
    Dd --> E
    E --> F["fattore nebbia (observer, target)"]
    G["weather_detection_factor_fn (meteo)"] --> H["combine_detection_factors"]
    F --> H
    H --> I["detection_factor(observer, target)<br/>iniettato in resolve_engagement"]
```

## 4.19 Scorta per modello d'arma: `Asset/Weapon_Stores.py` (decisione A1/A3, 2026-09-26)

### Il difetto che ha motivato la riscrittura

Fino al 2026-09-26 la scorta di un asset era **un contatore scalare aggregato**
(`Mobile.ammunition`, introdotto dalla decisione R3 del 2026-09-23): la fire control sceglieva
un'arma per nome (`ShotSpec.weapon`), ma il risolutore scalava sempre lo stesso scalare,
**indipendentemente** da quale arma fosse stata scelta. Difetto verificato con un caso reale
(`Analysis/Document/Proposta_Munizioni_Compatibili_e_Rotte_Attacco.md §1`): un A-10 con 4
AGM-65D Maverick a bordo ne lanciava **642**, pagati dai colpi del cannone di bordo nello stesso
contatore; un BMP-2 con 4 missili Konkurs poteva lanciarne 252.

### Stato primario e viste

`Mobile._stores: Optional[Dict[str, int]]` = `{modello_arma: quantità}` (`Asset/Mobile.py:357`)
è ora lo stato primario; `ammunition`/`interceptor_stock` sono **viste calcolate** su di esso,
tramite funzioni **pure** condivise fra l'asset reale e lo stato ombra del risolutore
(`Asset/Weapon_Stores.py`, 298 righe, senza stato né import di dominio né uso di `random`):
questo garantisce che le due implementazioni non possano divergere (l'ombra non può concedere
una salva che l'asset reale non potrebbe poi pagare).

Per un'arma richiesta `weapon`, la contabilità distingue **quattro forme della scorta**
(`Weapon_Stores.py:21-37`):

1. `stores is None` → **pool anonimo** (`anonymous`): il comportamento precedente al 2026-09-26,
   usabile da qualunque arma — la forma degli stub di test e di chi imposta `Mobile.ammunition =
   n` a mano (`Mobile.py:770-794`).
2. `weapon` presente in `stores` → **la sua voce**, e solo quella.
3. `weapon` in `unmodelled` → **arma reale senza dato di scorta** (`Mobile.UNIT_COUNTED_WEAPON_TYPES`:
   mitragliatrici, CIWS — il registro dà il numero di armi installate, non i colpi): nessun
   vincolo, non paga né è pagata da altre armi.
4. `weapon` `None` o nome estraneo all'asset (tabelle di fuoco di test, fire control che non
   dichiara l'arma) → **l'aggregato**: la richiesta è pagata dall'insieme delle voci, nell'ordine
   `drain_order` (`Weapon_Stores.py:155-172`: prima le armi non-AD, poi i cannoni AD, poi i
   missili AD, a parità il nome del modello) — la scelta conservativa per chi non ha
   informazione per arma, con lo stesso totale e stesso esaurimento di prima del 2026-09-26. La
   fire control dai registri (`Logic/Fire_Control.py`, §4.16) sceglie solo armi del registro
   dell'asset, quindi non passa mai da questo caso.

Le funzioni principali (`Weapon_Stores.py`): `total_stock` (`:119-124`, la vista `ammunition`),
`available_stock` (`:127-139`, unità spendibili da un'arma), `has_stock` (`:142-152`, almeno
un'arma può ancora sparare), `consume_stock` (`:175-212`, muta `stores` sul posto e ritorna le
unità consumate — mai sotto zero: con scorta insufficiente consuma il residuo e lo dichiara nel
valore di ritorno).

### Intercettori: stessa voce dell'arma offensiva, regola F

`interceptor_weapons = {modello: è_cannone}` elenca le armi **intercettrici** dell'asset
(`Mobile.interceptor_weapons_from_registry`, `Asset/Mobile.py:1058-1128`): le armi AD di
`Mobile.air_defense_volume` (v. capitolo 7 §7.5) **ristrette dal 2026-09-28 a quelle che
dichiarano il task `Anti_Missile`** (regola D, §4.24) ed estese ai CIWS navali, trattati come
cannoni AD con scorta `impianti × rounds_per_mount` (`_mount_rounds`, `Asset/Mobile.py:215-227`).
Con `stores` presente e `interceptor_weapons`
non vuoto, la scorta di intercettori è (`interceptor_stock`, `Weapon_Stores.py:228-234`):

```
sum(stores[missile] per ogni missile AD) + sum(stores[cannone] // ROUNDS_PER_GUN_INTERCEPT per ogni cannone AD)
```

e un'intercettazione consuma 1 missile o `ROUNDS_PER_GUN_INTERCEPT = 100` colpi **dalla stessa
voce** usata dal fuoco offensivo: un lanciatore che intercetta e tira diretto con lo stesso
missile scala naturalmente lo stesso numero. **La vecchia regola del "SAM puro"
(`Mobile.interceptor_shares_ammunition`, tre condizioni sul registro, introdotta il 2026-09-23
perché un contatore aggregato non poteva condividere per arma) è stata eliminata**: non serve più
un caso speciale — un M6-Linebacker (Stinger condivisi con l'intercettazione, M242 separato) o un
Arleigh Burke (SM-2/ESSM condivisi, Harpoon/Mk-45 separati) sono corretti per costruzione, senza
bisogno di rilevare il caso "solo missili". Ordine di consumo — **regola F** della proposta SAM
(`interceptor_order`, `Weapon_Stores.py:237-239`; fra asset, `interceptor_rank`, `Weapon_Stores.py:242-249`, §4.24): prima i cannoni, poi i missili, a parità il
nome del modello. Senza vista attiva (pool anonimo, o scorta impostata a mano col setter) la
scorta di intercettori resta il pool anonimo `anonymous_interceptors`, distinto dalle munizioni
come prima del 2026-09-26.

`plan_interceptions`/`apply_interception_plan` (`Weapon_Stores.py:252-293`) calcolano e applicano
la ripartizione per arma di un numero di intercettazioni **senza mutare** `stores` nel primo
passo (per lo stato ombra, v. sotto) e mutandolo nel secondo (per l'asset reale, v. `Mobile.
consume_interceptor_stock`, `Mobile.py:1023-1056`).

### Come lo consuma il risolutore: `_first_with_stock` e `_on_launch`

Allo **scheduling** (`_schedule_next`, `:2727-2925`), il risolutore chiede alla `fire_control`
tutte le opzioni adatte (v. §4.16) e prende la **prima** la cui arma ha scorta per almeno un
colpo (`_first_with_stock`, `:3356-3373`):

```
colpi = min(spec.rounds, scorta_disponibile // spec.stock_per_round)     con scorta vincolante
colpi = spec.rounds                                                      con scorta non vincolante (None)
```

Se nessuna opzione ha scorta, il candidato è trattato come se la fire control avesse restituito
`None`: quel bersaglio non verrà più ingaggiato da questo tiratore (v. §4.16). Il numero di colpi
così calcolato viaggia **congelato** nel payload del lancio, insieme alla `ShotSpec` (R4, §4.9).

Al **lancio** (`_on_launch`, `:3516-3607`), il consumo effettivo è `rounds * spec.stock_per_round`
unità dalla voce dell'arma scelta (`:2922-2935`); se la scorta si è erosa fra scheduling e lancio
— può succedere quando un'intercettazione nel frattempo ha consumato la stessa voce, v. sopra — il
lancio è annullato come un bersaglio già fuori combattimento, difendendo l'invariante "la scorta
non va mai sotto zero" (`:2925-2931`). L'`AmmunitionEvent` prodotto porta l'arma e le **unità di
scorta** consumate (colpi × `stock_per_round`, non i soli colpi), e viene poi riapplicato
all'asset reale da `apply_engagement_result` (§4.12) nello stesso ordine temporale in cui lo
stato ombra li ha prodotti.

### Diagramma D13 — dalla fire control al consumo di scorta

```mermaid
flowchart TD
    A["_schedule_next: bersaglio scelto"] --> B["fire_control(shooter, target)<br/>-> tupla ordinata di ShotSpec (§4.16)"]
    B --> C{"opzione i: arma ha scorta<br/>per almeno 1 colpo?"}
    C -->|si| D["colpi = min(rounds, scorta // stock_per_round)<br/>payload congelato: ShotSpec + colpi"]
    C -->|no, altre opzioni| C
    C -->|no, nessuna opzione| E["candidato esaurito<br/>(come fire_control -> None)"]
    D --> F{"ShotSpec.max_range<br/>dichiarato?"}
    F -->|si| G["_range_entry (§4.17):<br/>rimando/esaurimento per portata"]
    F -->|no| H["push LANCIO in coda"]
    G -->|in portata| H
    H --> I["_on_launch: scorta ancora sufficiente?"]
    I -->|si| J["consume(weapon, colpi x stock_per_round)<br/>AmmunitionEvent(weapon, unita')"]
    I -->|erosa da un'intercettazione nel frattempo| K["lancio annullato,<br/>_schedule_next per il prossimo bersaglio"]
    J --> L["salva in volo -> impatto -> eventuale intercettazione<br/>sulla STESSA voce se l'arma e' anche AD (regola F)"]
```

## 4.20 Bombe: gittata e tempo di caduta dalla balistica di `Weapon_Delivery` (decisione B6, 2026-09-27, commit `6754bf1c`)

Fino al 2026-09-27 le bombe a caduta libera (`AIR_WEAPONS['BOMBS']`) non hanno `range` né dato di
velocità nel registro: `shot_spec_for` produceva quindi `max_range = None` (nessun controllo di
portata, v. §4.17) e `time_of_flight = DEFAULT_TIME_OF_FLIGHT_S['bomb']` — un F-16 armato di bombe
libere poteva sganciarle da qualunque distanza entro il rilevamento. Con B6 il risolutore riusa,
per le sole bombe contro un bersaglio di **superficie** (`kind == 'bomb' and not is_air`,
`Logic/Fire_Control.py:760-761`), la **stessa** balistica del pianificatore d'attacco
(`Logic/Weapon_Delivery.bomb_engagement_estimate`, v. §7.9): "una fisica, un pianificatore, due
esecutori" — il DES e un futuro adapter DCS condividono la stessa legge di caduta, non due
implementazioni che potrebbero divergere.

**Quota di rilascio** (`make_registry_fire_control`, `Logic/Fire_Control.py:855-869`): la
differenza di quota fra tiratore e bersaglio (`shooter_z - target_z`, entrambe da `asset.position.z`,
la stessa fonte del filtro di quota di §4.16), letta anche per un tiratore aereo contro un
bersaglio di superficie — prima di B6 le quote si leggevano solo per bersagli **aerei** (filtro
d'inviluppo); ora anche per questo caso (`bomber = not is_air and shooter_key[0] == 'Aircraft'`).
La **velocità** è `attack.speed` del loadout assegnato (`_attack_speed_kmh`, `:885-893`), `None`
se il loadout non dichiara un profilo `attack` (nessuna bomba, o loadout senza dati) — in quel
caso `bomb_engagement_estimate` usa il centro della finestra di velocità dell'arma.

`bomb_engagement_estimate` (v. §7.9) sceglie un rilascio **livellato** (picchiata a metà fascia se
il livellato non è ammesso dalla finestra), e porta quota/velocità fuori finestra al valore
ammesso più vicino — lo stesso comportamento dichiarato dell'IA di DCS ("will choose closest
altitude"): il risolutore non rifiuta un aereo troppo alto o troppo veloce per l'arma, gli assegna
la soluzione balistica al bordo della finestra. Il risultato (`ReleaseSolution`) alimenta
`ShotSpec.max_range = slant_range_m` (gittata **obliqua**, coerente con la sfera di portata che il
risolutore confronta in §4.17: con un rilascio livellato l'ingresso nella sfera coincide col punto
di sgancio) e `ShotSpec.time_of_flight = fall_time_s` (`Logic/Fire_Control.py:770-772`).

Senza dati di rilascio (erano le tre KGBU-2AO/2PTAB/96r; D4 chiusa il 2026-09-28, oggi nessuna bomba) o senza le due posizioni,
`release` resta `None` e il comportamento è quello precedente a B6 (nessun vincolo di portata,
tempo di volo di ripiego): **non una regressione silenziosa**, lo stesso ramo di codice che girava
prima del 2026-09-27 per ogni bomba.

**Memoizzazione** (v. "Memoizzazione" sopra): la chiave della cache delle scelte include ora le
quote anche per un tiratore aereo contro un bersaglio di superficie (non solo contro un bersaglio
aereo), perché la gittata di una bomba dipende dalla quota di sgancio — la purezza della funzione
non cambia, cambia solo la granularità della chiave.

**Limiti dichiarati** (v. anche capitolo 9, §9.1, e il docstring di `Weapon_Delivery.py`): la
geometria della picchiata/cabrata non entra nel tratto valutato qui, solo nella balistica (gittata
e caduta); la sfera di portata del DES non ha una distanza minima, quindi un aereo già sopra il
bersaglio "sgancia" comunque; quota e velocità fuori finestra sono portate (clampate) al bordo
ammesso invece di far fallire il tiro.

## 4.21 Soglia di rottura stocastica (D1-D9, 2026-09-29, commit `72c7f7c8`)

Documento di decisione: `Analysis/Document/Proposta_Soglia_Rottura_Stocastica.md` (approvata il
2026-09-29; le decisioni D1-D9 e D4a-D4e sono al suo §10). Sostituisce le due soglie fisse del
disingaggio (§4.7) con una **distribuzione**: "forze analoghe cedono a livelli di perdita molto
diversi" (proposta §1). Il disingaggio resta per **forza intera** (decisione P1).

### La formula (`_breakpoint`, `:4191-4234`; dottrina in `Context/Doctrine.py:60-178`)

```
B(t)      = logistic( logit(mu_eff(t)) + dispersion * z )            z = Phi^-1(u)
mu_eff(t) = clamp( erosion * M * R(t) * U(t) * P ,  median_bounds )
```

| Simbolo | Cosa | Dove nel codice |
|---|---|---|
| `erosion` | **mediana** della soglia di rottura (default 0.30); `1.0` = "combatte fino all'annientamento", nessuna modulazione (`:3521-3524`) | `Doctrine.py:161`, `:132` |
| `u`, `z` | **tempra** della forza: quantile `u` estratto **una volta** per forza e per ingaggio, `z = Phi^-1(u)` (`statistics.NormalDist().inv_cdf`), `u` limitato a `[1e-9, 1-1e-9]`; estratta solo se `dispersion > 0` **e** `breakpoint_rng` è fornito, altrimenti `z = 0` (soglia alla mediana modulata) | `_init_breakpoints`, `:4031-4066` |
| `dispersion` | σ della logit-normale (default 0.5: circa 90% delle soglie fra 0.16 e 0.49 attorno a 0.30, `Doctrine.py:123-124`) | `Doctrine.py:163` |
| `M` | morale: `1 + morale_weight × (2m − 1)`, neutro se `morale_for` è `None` o dà `None` (default `morale_weight = 0.3`) | `_morale_of`, `:4068-4082`; `:4204-4205` |
| `R(t)` | rapporto di forze percepito: `clamp(rho ** force_ratio_exponent, force_ratio_bounds)` (esponente 0.5, limiti 0.6-1.5); neutro se `rho` non è definito | `_perceived_ratio`, `:4126-4169`; `:4207-4213` |
| `U(t)` | fuoco senza risposta: `1 − unanswered_fire_weight × frazione` (peso 0.3) | `_unanswered_fraction`, `:4180-4189`; `:4215-4216` |
| `P` | postura: `defensive_posture_factor` (1.2) se tutti gli asset con tratti di rotta sono fermi per tutto l'ingaggio | `_stationary`, `:4100-4116`; `:4218-4219` |
| `median_bounds` | limiti di `mu_eff` (0.05, 0.95), applicati **solo** se il prodotto dei fattori ≠ 1 | `:3546-3550` |
| `shock` | resta una soglia alla mediana (0.20): durante l'ingaggio vale `(shock/erosion) × B(t)` e scatta solo se la salva ha tolto almeno `shock_min_losses` asset (default 2) | `_check_doctrine`, `:4009-4019` |

`B(t)` è ricalcolata a **ogni** risoluzione di salva contro la forza (docstring del modulo,
`:108`), perché `R(t)` e `U(t)` dipendono da ciò che la forza ha percepito entro `t`. Tutti i valori
numerici sono **STIME DI PARTENZA DICHIARATE**, non dati validati (`Doctrine.py:115-127`): da
ricalibrare con il processo ATCAL interno, mai con coefficienti dei documenti Lanchester ingeriti.
I due lati hanno **gli stessi** valori di default (`Doctrine.py:128-131`).

**Compatibilità** (`Doctrine.py:110-113`, `DISENGAGEMENT_NEUTRAL`, `:147-157`): le chiavi oltre
`erosion`/`shock` sono facoltative; se mancano valgono i valori neutri (dispersione 0, morale 0,
esponente 0, peso del fuoco senza risposta 0, postura 1, perdite minime dello shock 1) e la soglia
è quella fissa di prima. La tabella di default `DEFAULT_DISENGAGEMENT_THRESHOLDS`
(`Doctrine.py:174-178`) dichiara invece tutti i parametri. Validazione in
`validate_disengagement_thresholds` (`:231-278`) e `_validate_optional` (`:197-228`);
`disengagement_parameter(entry, key)` (`:356-364`) restituisce il valore o il neutro.

### Da dove viene ciascun ingresso

- **Tempra**: flusso casuale **separato** (decisioni D1, D8). In `run_session` è
  `order.rng(mission_id=None, event_id=temper_event_id(*forze), counter=ordinale dell'episodio)` (0 per il primo
  episodio di quell'insieme di forze: tempra **nuova** per ogni episodio, G4a;
  `Logic/Session_Simulator.py:1017-1027`, `:2774-2776`), con tag `'temper'` diverso da `'engagement'`:
  estrarre la tempra non sposta le estrazioni di rilevamento e danno (§4.11).
- **Morale**: ingresso `morale_for(force) -> [0, 1] | None`. Il risolutore **non** legge
  `Block.morale` (`Block/Block.py:434-449`: vale `0.0` quando manca il dato, quindi "sconosciuto"
  diventerebbe "morale nullo", e nessun modulo registra gli esiti delle missioni, proposta §2.1).
  Un valore fuori `[0, 1]` è trattato come sconosciuto con un warning (`:3402-3405`). Nessun
  chiamante di produzione fornisce `morale_for` né `enemy_estimate_for`: `run_session` li inoltra
  soltanto (capitolo 9, §9.1).
- **Rapporto di forze percepito** `rho` (`:3451-3494`): per le forze **aeree** (tutti gli asset
  impegnati *che possono combattere* sono `Aircraft`, `state.air`, `:3372-3377`: gli aerei *sempre* a terra non
  contano, §4.30) `rho = aerei propri operativi /
  (air_force_ratio_scale × minaccia)`, con minaccia = somma dei pesi dei nemici percepiti entro `t`
  (`_air_threat`, §4.22-4.23: E(N) con la scorta di **dotazione** stimata, perché chi osserva non
  conosce quella residua; 1 per i caccia); per le forze di **superficie**
  `rho = Σ surface_threat_weight propri / Σ surface_threat_weight nemici` (SAM puri a peso 0). I
  nemici distrutti sono esclusi, quelli danneggiati inclusi. Con `enemy_estimate_for` (stima a priori
  dal C2/ricognizione, nella stessa misura) la forza nemica è il **massimo** fra stima e rilevato.
  Rapporto non definito (minaccia o forza propria nulle) → `None` → fattore neutro. **Dalla F4b+ i nemici
  percepiti sono quelli rilevati dal *dominio* di coordinamento della forza** (§4.28), non dalla sola forza;
  la forza propria resta quella della missione. **Dalla F4c** gli aerei a terra hanno peso nullo da entrambe
  le parti (§4.30).
- **Percezione dei nemici** (`seen_by[dominio][asset] = primo istante`, chiavato per **dominio di
  coordinamento** dalla F4b+, §4.28; senza `coordination_of` il dominio è la forza): alimentata dal
  rilevamento dei sensori di una qualunque forza del dominio (`_perceive`, `:2386-2390`, chiamata in
  `_detect_direction`, `:2363`) e, per una forza aerea, dalla RWR (§4.23).
- **Fuoco senza risposta**: `loss_shooters` registra, per ogni asset messo fuori combattimento, il
  tiratore e l'istante (`:3262-3264`); la frazione è la quota di quei tiratori **non ancora
  percepiti** dal dominio della forza al momento della perdita (`:4180-4189`).
- **Postura**: `_stationary` è `True` se ogni asset impegnato con tratti di rotta ha tutti i tratti
  fermi (tolleranza `STATIONARY_EPS = 1e-6` m, `:624`), `None` se nessuno ha tratti. Si legge **dai tratti di
  rotta** (`self.legs`), non dalla postura continua della F4c: la postura `Defense` dichiarata sulla vista
  residua (§4.30) non entra in questo fattore; un'unità ferma senza missione ha comunque tratti fermi
  (`static_legs`) e quindi `P` si applica come prima.

### Cosa il risolutore restituisce per spiegare l'esito

`ForceOutcome` porta `temper`, `breakpoint`, `morale`, `force_ratio`, `unanswered_fraction`
(`:938-962`, §4.13), valorizzati solo per le forze con dottrina e (per `temper`) con dispersione e
flusso dedicato.

### Esiti misurati (proposta §7, 2026-09-29)

| Scenario | Prima | Dopo |
|---|---|---|
| S1 senza CAS (Blue-Armor, 5 carri) | rottura alla 1ª perdita in 7 repliche su 8 | 3 su 8, sempre sotto artiglieria non rilevata e con tempra bassa |
| S1 con CAS (Red-Line) | ritirata in 8 su 8 | ritirata in 8 su 8, fra la 1ª e la 3ª perdita, sempre sotto fuoco senza risposta (gli A-10 non sono rilevati) |
| S5 (4 F-15E, dottrina di default) | sempre fermi al 1° strato | 4 fermi al 1° strato, 2 arrivano al Buk |

Sono misure della proposta (non rieseguite per questo aggiornamento): vanno lette come effetto
qualitativo dichiarato dal progetto, non come numeri calibrati.

*Diagramma D22 — composizione della soglia di rottura B(t) (§4.21).*

```mermaid
flowchart TD
    D["Dottrina di lato<br/>erosion (mediana), dispersion, pesi"] --> MU["mu_eff = clamp(erosion x M x R x U x P)"]
    M["M: morale_for(forza)<br/>1 + peso x (2m - 1)"] --> MU
    R["R: rho = forza propria / nemica percepita<br/>clamp(rho^esponente, limiti)"] --> MU
    U["U: 1 - peso x quota perdite<br/>da tiratori non rilevati"] --> MU
    P["P: forza ferma<br/>fattore di postura difensiva"] --> MU
    T["tempra: u da breakpoint_rng<br/>z = inv_cdf(u), una volta per forza"] --> LG["B = logistic(logit(mu_eff) + dispersion x z)"]
    MU --> LG
    LG --> E{"erosione cumulata >= B ?"}
    LG --> S{"perdite salva >= shock_min_losses<br/>e shock >= (shock/erosion) x B ?"}
    E -->|si| DIS["DISENGAGED (TRIGGER_EROSION)"]
    S -->|si| DIS2["DISENGAGED (TRIGGER_SHOCK)"]
```

## 4.22 Efficacia difensiva antiaerea E(N) e pesi di minaccia (D4a-D4e, 2026-09-29, commit `72c7f7c8`, `4d225ffb`)

Modulo nuovo: `Context/Air_Defense_Efficacy.py` (725 righe). Risponde a una domanda che la combat
power non sa porre: quanto pesa, nel rapporto di forze percepito, un SAM, un'AAA o una nave? SAM,
AAA ed EWR valgono 0 nelle tabelle di efficacia per definizione e `Military.air_defense_power()`
(capitolo 7, §7.5) è un'altra grandezza su un'altra scala; contare un Kub come un Buk, d'altra
parte, non distingue difese di capacità molto diversa (docstring `:1-8`). La decisione D4 della
proposta (conteggio puro) è stata **respinta** dall'utente.

### E(N): aerei abbattuti attesi (`expected_kills`, `:356-397`)

Per un asset di difesa aerea e `N` aerei nemici che attraversano la sua zona:

```
E(N) = N * (1 - prod_w (1 - p_w) ** (K_w / N))
```

- `p_w` — potenza dell'arma antiaerea `w` contro **un** aereo: `accuracy × destroy_capacity` della
  riga `efficiency['Aircraft_Attacker']['med']` del registro d'arma (aereo d'attacco di taglia
  media, tipo A-10: `REFERENCE_TARGET_CLASS`/`SIZE`, `:67-68`), per i cannoni riferita a una
  raffica (`GUN_BURST_ROUNDS`, v. §4.16); correzioni per modello possibili in `EFFICACY_CORRECTIONS`
  (D4c, oggi vuota, `:78`). Funzione `_single_shot_p`, `:178-192`.
- `K_w` — ingaggi possibili mentre un aereo attraversa la zona: `min(quota di tempo-canale ×
  canali × cicli, scorta_w // colpi_per_ingaggio)`. I `canali` sono `Mobile.engagement_channels('air')`
  (default 1, `_channels`, `:218-225`). I `cicli` (`_cycles`, `:195-215`) sono gli ingaggi
  successivi possibili nel tempo di esposizione `T = 2 × portata / REFERENCE_AIRCRAFT_SPEED`
  (200 m/s, `:72`: attraversamento lungo il diametro, D4b): il primo dopo acquisizione + sequenza di
  lancio + tempo di volo a metà portata (`Air_Route_Manager.threat_reaction_times`, la stessa stima
  del profilo di reazione, §7.3), i successivi ogni sequenza di lancio + tempo di volo (durata della
  raffica per i cannoni).
- Gli ingaggi sono distribuiti uniformemente sugli `N` aerei e ogni aereo si abbatte una volta
  sola: per `N = 1` è la letalità contro un aereo, per `N` grande tende a `Σ K_w p_w`.

`air_defense_efficacy(asset, n, stock=None)` (`:453-466`) restituisce E(N), oppure `None` se
l'asset non è un asset di difesa aerea noto (modello ignoto, nessuna arma antiaerea con dati di
efficacia, aereo: nessuna eccezione per dato mancante). La parte statica (modello → `ADProfile` di
`ADWeaponProfile`, `:93-125`) è in cache per `(modello, categoria, canali, dotazione)`
(`air_defense_profile`, `:330-353`; `clear_cache`, `:134-139`).

### Sistema di puntamento condiviso (richiesta dell'utente, 2026-09-29; `_director`, `:237-258`)

Le armi guidate dallo **stesso** sistema di puntamento non si sommano come indipendenti:
ripartiscono i suoi canali nel tempo di esposizione. Dentro un sistema si impiega prima l'arma più
letale finché ha scorta, poi la successiva nel tempo-canale che resta (Tunguska: prima i 9M311, poi i
2A38M); in `expected_kills`, `time_left[director]` tiene la quota di tempo-canale ancora libera e i
profili sono ordinati per `(director, −p, arma)` (`:378`, `:425-443`). Per un **veicolo** con radar
aria le armi non a guida autonoma (guida diversa da `'IR'`, `AUTONOMOUS_GUIDANCE`, `:90`) condividono
`'radar'` e i canali dell'asset; le armi IR e i cannoni senza radar puntano da sé (un canale per
arma). Per una **nave** i SAM condividono il `'director'`; ogni tipo di CIWS ha il proprio radar,
con un canale per impianto (quantità del registro).

### Scorta nella stima: dotazione, non residua

`expected_kills(profile, n, stock=None)` usa la scorta passata se c'è, altrimenti la **dotazione**
(`full_stock`, da `Asset.stores_from_registry()`, `_full_stock`, `:261-265`). La percezione di una
forza (`_air_threat`, §4.23) non passa mai la scorta: chi osserva un sistema AD non sa quanti
missili gli restano e può solo presumere la dotazione (decisione dell'utente, 2026-09-29): un SAM
che ha sparato tutto continua a pesare come se fosse carico (limite dichiarato, proposta §8).

### Pesi di minaccia (D4d, D4e)

- `air_threat_weight(asset, n, stock=None)` (`:518-545`) — per una forza **aerea** che valuta: E(N)
  per un asset AD, `1` per i caccia (`AIR_TO_AIR_TYPES = ('Fighter', 'Fighter_Bomber')`, `:87`), `0`
  per il resto (un carro non minaccia un aereo).
- `surface_threat_weight(asset)` (`:445-462`) — per una forza di **superficie**: `1` per ogni asset
  che può colpire bersagli di superficie (mezzi da combattimento, aerei non da trasporto/
  ricognizione/AWACS `NON_COMBAT_AIRCRAFT_TYPES`, AAA con impiego terrestre), `0` per i SAM puri; gli
  asset senza dati di registro pesano `1` (non si esclude ciò che non si conosce). La stessa regola
  vale per la forza propria.

Tutte le stime (classe di riferimento, velocità, raffica) sono **dichiarate** e da ricalibrare con
ATCAL (`:50-52`).

## 4.23 RWR, categorie SAM e minaccia percepita per classe (R-CLS) (2026-09-29/30, commit `4d225ffb`, `d261062c`, `440a8823`)

Dati: `Asset/Aircraft_Rwr_Data.py` (191 righe, v. capitolo 7 §7.10). Logica di percezione:
`Context/Air_Defense_Efficacy.py:479-725`. Documenti: `Proposta_Soglia_Rottura_Stocastica.md` §5,
`Proposta_Uso_Classi_Settori_RWR.md`, `Ricerca_RWR_2026_09_29.md`.

### Percezione RWR: chi sa di essere ingaggiato, e quando

Un aereo "sa" di essere ingaggiato da un sistema di difesa aerea se il suo RWR identifica la
categoria del sistema quando il radar di quest'ultimo lo illumina. Sul lato del sistema:

- **Categoria SAM** (`sam_category`, `:523-562`): `VSHORAD`, `SHORAD`, `MRSAM`, `LRSAM`. Fonte
  primaria `SAM_WEAPON_CATEGORY` (`:500-516`, classificazione per sistema missilistico fornita
  dall'utente, `Analysis/Document/classificazione_sam_1950_2000.md`, con le varianti navali ricondotte al
  sistema terrestre di derivazione, annotato); per i veicoli senza arma in tabella, ripiego dai
  `roles` del registro (`LORAD→LRSAM`, `MERAD→MRSAM`, `SHORAD`, `AAA→VSHORAD`: vince la categoria più
  alta, `:586-587`); per le navi dalla portata del SAM più lungo (soglie `SHIP_SAM_LONG_RANGE_KM = 100`,
  `SHIP_SAM_MEDIUM_RANGE_KM = 30`, **stima dichiarata**, `:588-589`), `VSHORAD` se ha solo CIWS.
- **Chi emette** (`emits_radar`, `:565-577`): le navi sempre; i veicoli solo con radar aria. Un
  veicolo con puntamento ottico o cercatore IR (Strela-1/10, Chaparral, Linebacker, ZSU-57-2, VADS)
  non accende nessun RWR.

Sul lato dell'aereo (`rwr_identifies`, `:580-591`): l'RWR del modello riconosce la categoria se questa
sta in una delle sue classi (`rwr_categories`). `rwr_perception(aircraft, emitter)` (`:668-688`)
dice **quando** la minaccia è percepita:

| Modalità rilevate dall'RWR | Istante di percezione |
|---|---|
| comprende `search` (ricerca) | `PERCEIVED_AT_DETECTION`: quando il radar del sistema rileva l'aereo |
| solo `track`/`guidance` (es. SPO-10) | `PERCEIVED_AT_LAUNCH`: al lancio contro l'aereo (approssimazione dichiarata: il tracciamento comincia qualche istante prima) |
| nessuna | mai |

Nel risolutore: `_detect_direction` (`:2370-2372`) chiama `_perceive_rwr` all'istante di
rilevamento; `_on_launch` (`:3594-3598`) al lancio. `_perceive_rwr` (`:2392-2399`) mette l'emettitore in
`seen_by` del **dominio** della forza dell'aereo (conta nel rapporto di forze e rende "con risposta" le perdite
che causa) e registra la **classe** RWR in cui cade (`rwr_class_of`, `:652-663`), anch'essa chiavata per dominio
(`rwr_class`, F4b+, §4.28). Un aereo **a terra** ha l'RWR spento: le due condizioni sopra non valgono per lui
(`not self._grounded_in(target.id, window)`, `:2017`; `not self.grounded.at(target.id, time)`, `:2959`; §4.30).

### Regola R-CLS: la minaccia nota solo per classe pesa sulla classe (2026-09-30, commit `440a8823`)

Un emettitore percepito **solo** dall'RWR è noto per classe, non per sistema: lo SPO-15 mette
lo Shilka e il Tunguska nella stessa classe, lo SPO-10 vede un "SAM" generico. Il suo peso nel
rapporto di forze (`_air_threat`, `:2401-2432`):

1. **identificato** dai sensori del **dominio** della forza entro `t` (`identified_by`, `:2364-2365`) → E(N) del
   **sistema esatto**;
2. altrimenti, se l'RWR lo ha percepito → E(N) **media della classe**: la classe più fine fra
   quelle degli aerei illuminati entro `t` (`min(classi, key=(len, sorted))`, `:2070`: la
   formazione si scambia le informazioni via radio — dalla F4b+ il perimetro dello scambio è il dominio di
   coordinamento, §4.28), calcolata da `class_threat_weight`
   (`:775-933`) sui sistemi del catalogo che emettono, la cui categoria sta nella classe, **dello
   stesso dominio** dell'emettitore (`emitter_domain`, `:640-649`: terra o mare — il pilota sa se
   sorvola il mare, e senza il filtro le navi, con E(N) ≈ N, dominerebbero ogni classe);
3. se il catalogo non ha sistemi in quella classe (`None`) → E(N) del sistema.

Il catalogo di default (`default_rwr_catalogue`, `:683-703`) è l'insieme dei modelli dei registri
veicoli e navi che emettono, hanno una categoria e un'efficacia nota, costruiti come asset leggeri
dal solo modello; `resolve_engagement(rwr_catalogue=...)` lo può sostituire con uno ristretto
all'inventario del nemico. Le medie sono in cache per `(classe, dominio, N)`. Decisioni dell'utente
(2026-09-30): Q1 media (non massimo), Q2 un sensore della forza che rileva l'emettitore lo identifica
esattamente, Q3 settori, `ewr` e `confidence` rimandati al modulo rotte/evasione e al SEAD: nessun
codice di produzione legge `sectors`/`ewr`/`confidence` (il campo esiste in `AIRCRAFT_RWR`, ma nessun
consumatore fuori dal modulo dei dati e dai test).

Effetto: un RWR grossolano fa percepire una minaccia più o meno forte del vero (la classe generica
può anche **sottostimare**: nella proposta, un MiG-21 illuminato da un Buk vale 1,69 invece di
1,98), quindi il rapporto percepito e la soglia di rottura cambiano in conseguenza: meno informazione,
stima più incerta. Misura della proposta sugli scenari: 866 calcoli di minaccia, 41 con peso di
classe, **esiti identici** (gli scenari usano aerei con RWR digitali, le cui classi hanno una sola
categoria); l'effetto forte di SPO-15/SPO-10 è coperto solo dai test unitari.

*Diagramma D23 — peso di un nemico percepito da una forza aerea: sistema esatto o classe RWR (§4.23).*

```mermaid
flowchart TD
    A["nemico percepito dal dominio della forza aerea entro t"] --> B{"identificato dai sensori<br/>del dominio (identified_by)?"}
    B -->|si| X["peso = E(N) del sistema esatto"]
    B -->|no, solo RWR| C["classi RWR degli aerei illuminati<br/>(rwr_class)"]
    C --> D["classe piu' fine: min su (len, sorted)"]
    D --> E["class_threat_weight:<br/>E(N) media del catalogo<br/>(emettitori, nella classe, stesso dominio)"]
    E --> F{"catalogo vuoto per quella classe?"}
    F -->|si| X
    F -->|no| Y["peso = E(N) media della classe"]
```

## 4.24 Difesa dai missili (A6): regole D, F, L1, L2, L3 (2026-09-28, commit `37ca477e`, `aedd7fa5`, `24a43d10`, `6f31333e`)

Documenti: `Analysis/Document/Proposta_Regole_Allocazione_SAM.md` (§7, approvata il 2026-09-28; le
decisioni Q1-Q6 sono al §7.7) e `Proposta_Dati_Anti_Missile.md`. Il difetto d'origine: un Strela-10
con 8 missili ne spendeva 8 sui Maverick in arrivo invece di tenerli per gli aerei, perché ogni asset
con un volume di difesa aerea intercettava ogni colpo intercettabile della forza, senza guardare né
da dove fosse partito né chi l'avesse lanciato (proposta §1, §7.2). Le regole dottrinali date
dall'utente (§7.1): (1) la difesa aerea dà la **massima priorità, di tempo e di numero di armi**,
all'aereo che ha lanciato un'arma aria-superficie, se è entro il suo raggio d'intercettazione; (2) sono
bersagli legittimi **solo** le armi autonome lanciate a distanza considerevole dalla zona, e solo se il
sistema che intercetta è in grado di colpirle. **La regola (2) è stata ristretta dalla BI** (2026-11-07/08, v. «Regola
BI» sotto): quali colpi contano come «armi autonome» lo decide la classe della munizione. La restrizione vale **sempre** dal 2026-12-03 (regola senza interruttore). *Storia:* fino al
2026-12-01 (interruttore `BI_AD_TARGET_RULE`, default `False`; acceso di default dal 2026-12-01, eliminato il 2026-12-03)
il comportamento era quello descritto dalle regole di questa sezione senza alcun filtro di
classe: **ogni** missile e ogni bomba guidata (`ShotSpec.interceptable`) era un bersaglio per ogni intercettore della
regola D, salvo L1 e R-INT.

### Regola D — capacità dichiarata, per arma (`Anti_Missile`)

Un asset intercetta munizioni solo con un'arma che dichiara il task `Anti_Missile` (Q6: un solo task
per missili, bombe plananti e droni). Un Strela-10 o uno Shilka restano armi antiaeree
(`air_defense_volume`, fuoco contro aerei) ma **non** sono intercettori.

- Dati: `Context.GROUND_WEAPON_TASK['Anti_Missile']` (`Context/Context.py:367-375`); task assegnato a
  6 armi terrestri (9M331 del Tor, 9M38 del Buk, 5V55R dell'S-300PS, 9M311 e 2A38M del Tunguska,
  Oerlikon-KDA-35mm del Gepard) e già presente su 12 armi navali (9 SAM e i 3 CIWS: Phalanx, AK-630,
  Type-730); Osa e Stinger restano esclusi (D-AM1, proposta §4).
- Codice: `Mobile.INTERCEPTOR_TASK = 'Anti_Missile'` (`Asset/Mobile.py:208`),
  `interceptor_weapons_from_registry` (`:1072-1137`, filtro: dati di quota, task `Anti_Air` **e**
  `Anti_Missile`; dal 2026-11-24 il filtro è la funzione di modulo `_is_interceptor_weapon`, `:211-221`, condivisa con
  `interceptor_envelopes`, la zona per arma della regola L1 rivista, `:1139-1216`) e `interceptor_capability()`
  (`:1218-1230`: `True`/`False`, o `None` se il registro non descrive armi del modello); `Military.salvo_interceptors` (`Block/Military.py:652-715`) include
  gli asset con capacità `True` e, per quelli con capacità `None` (stub, modelli ignoti), ricade sulla
  regola precedente (esiste una `ThreatAA`). I CIWS entrano come cannoni AD con scorta
  `impianti × rounds_per_mount` (D-AM2, §4.19).
- Esiti dei test cambiati dalla regola, dichiarati nella proposta dati §6: S13, il FARP con Shilka +
  Strela-10 non ha più intercettori; S11, difesa sostituita con Gepard + Tor per avere casi di scorta
  d'intercettazione; S1 con CAS, i Maverick non vengono più intercettati.

### Regola F — ordine di consumo

Dentro l'asset: prima i cannoni, poi i missili, a parità il nome del modello
(`Weapon_Stores.interceptor_order`, `:237-239`, già esistente, §4.19). **Fra** asset (nuova,
2026-09-28): prima gli intercettori a soli cannoni (scorta dedicata, si consuma per prima), poi gli
altri, a parità l'id (`Weapon_Stores.interceptor_rank`, `:242-249`). L'ordine è lo stesso in
`Military.salvo_interceptors` e in `_EngagementRun._interceptors_of` (`:1934-1955`), ed è parte del
contratto di riproducibilità. Dalla F4b++ l'ordine vale sugli intercettori di **tutte le forze del dominio**
della forza colpita, riordinati globalmente da `_build_domains` con la stessa chiave `(rango F, id)`
(`:1898-1901`), indipendentemente dall'ordine di passaggio delle forze (§4.29). Un aereo a terra non è mai un
intercettore (`_interceptors_of` lo scarta, `:1945`).

### Regola L1 — idoneità del colpo (`_may_intercept`, `:3725-3753`); rivista il 2026-11-24, accesa il 2026-11-25, senza interruttore dal 2026-11-25

**Enunciato (decisione dell'utente, 2026-11-25).** *«Se il lanciatore spara da dentro la zona dell'arma e
l'intercettore può già colpirlo, è un bersaglio: le sue salve non si intercettano.»* In ogni altro caso il colpo è
intercettabile da `i`, salvo gli altri vincoli (salva intercettabile, regola D, canali e scorta, BI, R-INT).
Documento: `Analysis/Document/Proposta_Revisione_L1_Lanciatore_Bersaglio.md` (decisioni dell'utente del 2026-11-24:
a = 2, c = 2, d = 2, e = 1; scelta A sulla condizione (2), 2026-11-25). Il difetto della regola precedente (§4.26 e
Proposta §1.2): il lanciatore era un «bersaglio» per la sola geometria, anche se l'intercettore non lo vedeva o non
poteva colpirlo, e la zona era quella di armi che non intercettano.

**Nessun interruttore.** Dal 2026-11-25 (`Proposta_L1_Pulizia_Interruttore.md`; blocchi A `13046d5f`, B `b0e3f813`, C
`436a0ef0`, merge `bbaa61c1`) in `Logic/Engagement_Resolver.py` non esistono più né `L1_IMMEDIATE_TARGET_RULE` né un
campo di `_EngagementRun` che lo legga: `_may_intercept` (`:3725-3753`) applica direttamente la regola rivista, il cui
corpo (che prima stava in un metodo a parte, `_may_intercept_revised`) è entrato in `_may_intercept` con le stesse
chiamate nello stesso ordine. Memoizza per `(intercettore, salva)` in `may_intercept_cache` (`:2054`): ogni coppia è
risolta una volta sola. **Nessuna estrazione RNG.** Storia dell'interruttore (temporaneo, nato `False` il 2026-11-24 e
acceso il 2026-11-25) nel riquadro all'inizio del capitolo e nel capitolo 9 §9.1.

**Le due condizioni (entrambe necessarie per escludere il colpo).** La coppia (intercettore `i`, salva `S`) è
**esclusa** (`_may_intercept` restituisce `False`) solo se:

1. **Dentro la zona.** Il punto di lancio di `S` è nel cilindro (raggio **e** fascia di quota) di **almeno una** arma
   `Anti_Missile` di `i` (unione delle zone per arma, non un involucro unico). Le zone sono quelle di
   `Mobile.interceptor_envelopes` (`Asset/Mobile.py:1139-1216`): per ogni arma intercettrice del modello la tupla
   `(modello d'arma, raggio [m], quota minima [m], quota massima [m])`, **relative** all'asset (quote AGL come la base
   del cilindro di `air_defense_volume`), con la **stessa selezione** di `interceptor_weapons_from_registry` (funzione
   di modulo `_is_interceptor_weapon`, `:211-221`: dati di quota, task `Anti_Air` se il record lo dichiara, task
   `Anti_Missile`, quota massima > 0; CIWS navali compresi); raggio per le navi `range` [km] × 1000, per i veicoli
   `range['direct']` [m]; armi con raggio ≤ 0 escluse; un modello d'arma ripetuto conta una volta. Dati di registro,
   nessuna stima nuova (le quote dei CIWS sono già dichiarate «STIMA B» nel registro). Il risolutore le legge con
   `_interceptor_envelopes` (`:3691-3708`, memoizzato in `envelope_cache`, `:2066`) e confronta
   `horizontal <= radius and bottom <= height <= top` (`:3748`): **il bordo conta come dentro**, nessun margine,
   nessuna fascia di transizione (decisione e = 1). Posizioni di lanciatore e intercettore **all'istante del lancio**
   (`_position_at`, `:3676`; l'intercettore può essere in moto, come una nave).
2. **Bersaglio immediato** (`_immediate_target`, `:3780-3812`): «può già colpirlo» significa due cose insieme.
   * **Rilevato** dall'intercettore all'istante del lancio, **come R-INT**: `_detection_time_of(i, lanciatore, t_L)`
     (`:3755-3778`, la stessa funzione di R-INT, §4.26, FP-5 (d): conta il rilevamento nel passaggio che contiene il
     lancio) non è `None` ed è `<= t_L + TIME_EPS`; altrimenti il lanciatore non è un bersaglio. Rilevamento **per
     asset** (come R-INT), non per forza né per dominio.
   * **Ingaggiabile con un'arma con scorta a portata**: esiste un candidato di `i` sul lanciatore, del passaggio del
     lancio (`t_ready <= rilevamento + total + TIME_EPS`; i candidati di passaggi precedenti passano questo filtro ma
     li esclude il controllo successivo su `t_end`), con `t_fire = max(t_ready, t_L)` entro `t_end + TIME_EPS`, per cui
     `_in_range_at(i, indice, candidato, t_fire)` (`:3308-3330`) è vero. `_in_range_at` è lo stesso controllo che L2
     applica al pool prioritario (`_schedule_next`, `:2911-2913`): prima opzione della fire control **con scorta**
     (`_first_with_stock`, `:3411-3428`, sulla fire control iniettata ristretta dalle regole di bersaglio di missione
     di `i`, `_fire_control`, `:3237`) e controllo di portata (`_range_entry`, `:3430`); senza portata dichiarata
     (`spec.max_range is None`) l'arma è ingaggiabile.

**Che cosa NON entra nella condizione (2)** (scelta A dell'utente, SD-1; Proposta §2.1). Si riusa **solo**
`_in_range_at` (con il controllo su `t_end`), cioè l'ultimo passo del pool prioritario di L2; **non** si applicano gli
altri filtri del ciclo `viable` di `_schedule_next` (`:2865-2903`): `candidate.exhausted` (`:2868`), bersaglio non
operativo o disingaggiato (`:2873`), `candidate.not_before` (`:2881-2882`), fine attività del tiratore (`:2888`),
intercettore a terra (`:2892`) e **ROE dipendente dal tempo** `_is_deferred` (`:2899`). Quindi la condizione (2) **non**
coincide con «lo stesso pool prioritario di L2». Né entra lo stato del lanciatore **dopo** il lancio (abbattuto, a terra,
forza rotta: SD-6). Scorta e regole di bersaglio sono lette allo stato della **risoluzione**, non del lancio (R-1, v.
capitolo 9 §9.1).

**Dato mancante = non modellato** (SD-4). Se `interceptor_envelopes` manca (metodo assente: stub, oggetti non `Mobile`),
restituisce `None` o vuoto o voci malformate, oppure manca una posizione, `_may_intercept` lascia `allowed = True`
(si intercetta, salvo gli altri vincoli) — `:3739-3744`. **Nessun ripiego** su `air_defense_volume`: reintrodurrebbe la
zona di armi che non intercettano.

**Posizione nel ciclo di allocazione.** L'ordine non cambia: nella condizione di `_on_resolve`
`free <= 0 or not _admissible or not _may_intercept or not _in_time` (`:3974-3975` a `bbaa61c1`; `:3965-3966` a `a9b0d30a`) la regola L1 è dopo canali/scorta e
BI e prima di R-INT; per una coppia già scartata prima, L1 non è nemmeno valutata (per un colpo che la BI non ammette
la regola L1 non cambia nulla). Una coppia esclusa da L1 non consuma né canali né scorta: il colpo passa al
successivo intercettore nell'ordine F.

**Regola del 2026-09-28, eliminata (solo storia).** Fino al 2026-11-25 il colpo era intercettabile da `i` solo se il punto
di lancio era **fuori** dal volume d'intercettazione V_I di `i`, quello di `Mobile.air_defense_volume` (cilindro con raggio
= portata massima di **tutte** le armi antiaeree dell'asset e fascia fra la quota minima e massima di quelle armi;
capitolo 7 §7.5): bordo = dentro, **nessuna condizione sul lanciatore**. **Perché è stata sostituita.** Il V_I include
armi che non intercettano (per una nave `air_defense_volume` legge solo i `MISSILES_SAM`, per un veicolo ogni arma
`Anti_Air` anche senza `Anti_Missile`): la corvetta Molniya e la fregata Rezky avevano 12 km (SA-N-4) invece dei 4 km
dell'AK-630, l'unica loro arma `Anti_Missile`; e un lanciatore dentro la zona era «bersaglio» anche se l'intercettore non
lo vedeva o non poteva colpirlo (Proposta di revisione §1.2). **Quando e con quale effetto.** Sostituita dalla regola
rivista il 2026-11-25 (accensione `3bd4058b`): sulla fotografia di 1219 esecuzioni cambiarono 6 esecuzioni, sempre con più
intercettazioni e meno perdite per il difensore; la fotografia nuova (`79e500e9`) la ha assorbite. Il codice che la
realizzava (`_may_intercept_volume`, `_interception_zone` con la sua `zone_cache`) è stato **eliminato** con la pulizia
(blocco C, `436a0ef0`): non è più riproducibile con alcuna impostazione; per rieseguirla serve il codice di un commit
fino a `170f4e0b`. Il V_I (`air_defense_volume`) non è più letto dal risolutore: resta in `Mobile` per il pianificatore di
rotta, per i blocchi e per i riepiloghi (capitolo 7 §7.5, §7.8).

**Che cosa resta delle decisioni del 2026-09-28.** Q1 (zona valutata sull'**intercettore singolo**: un Tor lontano dal
lanciatore intercetta anche se il Buk della stessa forza ha il lanciatore a tiro) **resta**: la regola è per coppia
(intercettore, salva). Q2 («i colpi lanciati dentro la zona **non si intercettano mai**: il lanciatore è un bersaglio,
non si inseguono i suoi colpi») è **sostituita**: non si intercettano solo i colpi di un lanciatore che l'intercettore
vede e può già colpire; se è dentro la zona ma non ancora rilevato (o rilevato ma fuori portata, senza scorta, senza
arma adatta, vietato dalla fire control), i suoi colpi si intercettano. L'allocazione per salva e il ruolo di tetto di
`capacity` sono in §4.5.

**Due esempi dalle esecuzioni.** (a) *S19AD, seme `S19-4`, Tor avanzato.* L'A-10C `cas1` lancia due AGM-65D a ~9,7 e ~9,5
km dal Tor, dentro i 12 km del 9M331 (la zona per arma coincide con il V_I: è l'unica arma antiaerea del Tor), a ~163 s,
**prima** che il Tor lo rilevi (~184 s): la condizione (1) c'è, la (2) no; con la regola rivista il Tor intercetta 2 colpi
(0 prima) **[a BI spenta; dal 2026-12-01, con la BI accesa di default, quei 2 Maverick non sono bersagli di una difesa terrestre e il Tor non li ferma: `S19AD/S19-4/tor_forward_ifv_only` cambia, v. «Regola BI»; dal 2026-12-03 lo stato a BI spenta non esiste più]**. (b) *S35, `naval_maverick_off` (variante a BI spenta, **tolta il 2026-12-03** con l'interruttore BI: l'esempio è storico), fregata Rezky.* I Maverick partono a 7,1-14,7 km dalla nave; le 7 coppie escluse dalla
regola precedente avevano lanci a 7,1-11,1 km, dentro i 12 km del V_I della SA-N-4. La Rezky vede e ha a portata
l'A-10C (la condizione (2) c'è), ma la zona è quella dell'AK-630, 4 km e fascia 0-3000 m: la condizione (1) manca e i
colpi si intercettano. Nei due casi la direzione è una sola: **più intercettazioni, meno perdite del difensore**.

**Effetto sulla fotografia installata (1219 esecuzioni; `Rapporti/L1_Esecuzioni_Cambiate.md`, sonda del blocco 4,
2026-11-25).** Su 414 coppie (intercettore, salva) valutate, la regola rivista non ne esclude **nessuna**; la regola
del 2026-09-28, valutata sulla stessa traiettoria, ne avrebbe escluse 14 (S16 6, S19AD 1, S35-ADTGT 7), tutte con R-INT
che avrebbe lasciato intercettare (sulla traiettoria della regola precedente, 412 coppie, le escluse erano 13: la
Proposta §1.2 e §1.5; le due traiettorie divergono dopo le prime intercettazioni diverse). Con
la regola rivista accesa (il 2026-11-25) cambiarono **6 esecuzioni su 1219** (1213 identiche, 0 nuove, 0 mancanti): `S16/S16-3`,
`S19AD/S19-4/tor_forward_ifv_only`, `S35-ADTGT/S35-ADTGT-0..3/naval_maverick_off`; in tutte più intercettazioni e meno
perdite per il difensore (es. Red-Port di `S16-3` e Red-Navy delle 4 di S35 da `destroyed` a `held`). **La fotografia
nuova da 1219 è installata** (`79e500e9`, su autorizzazione esplicita dell'utente): il confronto con la fotografia dà
`IDENTICAL` (1219 identiche), prima e dopo la pulizia dell'interruttore (`85c7b8cc`; suite 4991 test OK). **Limite**: nessuna delle 1219 esecuzioni fotografate esercita il
ramo «bersaglio immediato dentro la zona = non si intercetta» (la fotografia coincide con «nessuna L1»): è
provato solo da test unitari (`Test_Engagement_Resolver.TestL1ImmediateTarget`, con zone, rilevamento, portata,
scorta, ROE, bordo, dato mancante e «nessuna estrazione»; vi sono migrati i casi di `TestLauncherInsideInterceptionZone`).
Il ramo opposto («lanciatore dentro la zona ma non ancora rilevato: i suoi colpi si intercettano») ha anche un test di
scenario, **dal 2026-12-03** `TestS35L1UnseenLauncher` (`Test/Test_Session_Scenarios_S35.py:290`, 2 test, fuori dalla
fotografia; v. «Regola BI» sotto), con armi che la BI ammette. *Storia:* fino al 2026-12-03 quel ramo era provato dal seme
`S19-4` di S19AD a BI spenta (`TestS19AdTargetRule`, in `TestS19AirDefenceAllocation` fino al 2026-12-01) e dal test 13 di
`TestS35AirDefenceTargets` (variante `naval_maverick_off`); entrambi sono stati tolti con l'interruttore BI. V. capitolo 9 §9.1.

### Regola L2 — priorità di bersaglio (`_schedule_next`, pool prioritario `:2930-2932`)

Nella scelta del bersaglio, i candidati che hanno **lanciato un'arma aria-superficie contro la forza
del tiratore** (`launchers_against`, `_is_launcher_against`, `:3323-3325`) e sono ingaggiabili a
portata al loro istante di tiro (`_in_range_at`, `:3327-3349`) formano il pool **prioritario**:
la scelta si fa solo fra loro, anche se non sono al primo istante utile (`:2948`), con la copertura di
sempre (`_engaged_shooters`: più lanciatori → il lavoro si ripartisce fra le difese; uno solo → tutti
su di lui). Non c'è un numero di colpi maggiorato: la salva è quella della `fire_control` (Q3).
Come per le altre regole, il lanciatore deve essere già un **candidato** del tiratore, cioè già
rilevato: il lancio non lo rivela da solo (Q5). I lanciatori prioritari sono esenti dalla saturazione
della dottrina di tiro (§4.25), non dal tetto.

### Regola L3 — prelazione e tempo di assegnazione (`_register_launcher`, `:2743-2793`; `_on_decide`, `:2795-2801`)

Quando un **aereo** lancia per la prima volta un'arma contro un bersaglio **non aereo** — o contro un aereo
**a terra**, che è un bersaglio di superficie (`_on_launch`, `:2963-2967`; F4c, §4.30) — `_register_launcher`
lo inserisce in `launchers_against` **del dominio di coordinamento della forza colpita** (`:2759`; dal
2026-10-11, §4.28: prima della F4b+ era la forza colpita, e prima della F4b il blocco). I
tiratori di quel dominio che lo hanno fra i **propri** candidati e a portata, che non sono già impegnati su un
lanciatore né già in ridecisione, **rinunciano** al lancio programmato su un bersaglio non
prioritario (incrementando `launch_generation`, il contatore di annullamento già usato da
`_on_launch`, `:2882-2885`: R4 resta rispettata, un evento si annulla, non si riscrive) e
**ridecidono dopo il proprio `refire_interval`** (VAL + COM + ATT del profilo di reazione,
`t_decide = time + refire_interval`, `:2777`): è il "tempo di valutazione e assegnazione" richiesto
dall'utente alla decisione Q3, senza costanti nuove. La ridecisione è un evento `_DECIDE`, ultimo a
parità d'istante (§4.11), preso **alla fine** di quel tempo con i lanciatori noti allora: nella prima
stesura si ridecideva subito e due lanciatori simultanei finivano entrambi sotto il fuoco delle
stesse difese invece di essere ripartiti (proposta §7.10).

### Regola BI — quali colpi una difesa aerea considera bersagli (2026-11-07/08, commit `61df9437`, `0f275d55`, `8ac1b0f7`)

Documenti: `Analysis/Document/Proposta_Bersagli_Intercettabili_Difesa_Aerea.md` (regole R-BI, decisioni BI-1..BI-12 del
2026-11-07 e P-1..P-7 del 2026-11-08) e, per i dati dei missili, `Proposta_Dati_Bersagli_Intercettabili.md` (decisioni
D1-D6). Righe di codice riverificate il 2026-11-13 (a `a389cadb`; prima erano quelle del 2026-11-10, spostate dalla VA e dalla FP), quelle del risolutore ricontrollate il 2026-12-01 a `b7a76cb2` e **di nuovo il 2026-12-03 a `a9b0d30a`** (quelle del filtro, del conteggio e dei test); `Logic/Fire_Control.py` non sposta righe con la pulizia (cambia una riga di commento). **Stato attuale: la regola è sempre attiva, senza interruttore** (dal 2026-12-03, `Proposta_BI_Pulizia_Interruttore.md`, nota in testa al capitolo). *Storia:* nata dietro l'interruttore `BI_AD_TARGET_RULE` (2026-11-08, spento di default), accesa di default il 2026-12-01 (`Proposta_BI_Accensione.md`: 7 esecuzioni cambiate, tutte S19AD), interruttore eliminato il 2026-12-03 (nessuna esecuzione cambiata). Il testo che segue descrive la regola, che non è cambiata in nessuno dei tre passaggi.

**La regola dell'utente (2026-11-07, riportata nella sostanza).** Una difesa antiaerea (SAM o AAA) può considerare un
**missile** bersaglio solo se (1) appartiene alle categorie dei missili **balistici** e/o **cruise**, chiunque li lanci, e/o
(2) le sue **dimensioni** sono tali da essere rilevato dai sensori della difesa (traccia radar comparabile a quella di un
aereo, di un cruise o di un balistico). Ne discende che: tutti i missili aria-superficie dei cacciabombardieri sono
**esclusi** dalle difese **terrestri**; i missili aria-nave sono bersagli dei sistemi **navali** se le dimensioni sono
compatibili; **tutte le bombe e tutti i razzi** sono esclusi da difese terrestri e navali. Questo **restringe** la regola
(2) del 2026-09-28 (sopra), che dichiarava legittimi «le armi autonome lanciate a distanza considerevole»: prima della BI
era «arma autonoma» ogni missile e ogni bomba guidata (`kind == 'missile'` o bombe `Guided bombs`,
`Logic/Fire_Control.py:841-846`). **Non lo è più** dal 2026-12-01, e dal 2026-12-03 senza alternativa: non c'è più
alcuna costante né campo da impostare (`_EngagementRun.__init__` tiene solo la cache del dominio, `ad_domain_cache`,
`Logic/Engagement_Resolver.py:2055`). *Storia:* fino al 2026-12-03 il filtro dipendeva da `BI_AD_TARGET_RULE` (`False` fino
al 2026-12-01, poi `True`, a `:632` di `b7a76cb2`), letto una volta per run in `_EngagementRun.__init__` nel campo
`self.ad_target_rule` (`:2064` di `b7a76cb2`); a interruttore spento il comportamento era quello precedente, senza filtro.
Lo stato spento oggi si riproduce solo dalla storia git (codice fino a `1b1d8251`, nel checkout principale).

**La regola in sintesi (stato attuale, invariato dal 2026-12-01).** Una difesa aerea ferma solo i colpi che il **suo dominio** (terrestre o
navale) può considerare bersagli. **Maverick, ARM, ATGM e bombe guidate non sono bersagli delle difese terrestri**; i
**navali** fermano gli **antinave** e i missili `ad_detectable`; **cruise** e **balistici** sono bersagli di **entrambi i
domini**; AAM, SAM, bombe, razzi, cannoni e siluri non sono bersagli di nessuno; le armi della **tabella di test** (`test:*`,
`intercept_domains = None`) sono **fuori dal filtro** (BI-8 (a): nessun vincolo). Il dettaglio per classe è nella tabella
sotto; l'effetto sulla fotografia in fondo a questa sottosezione.

**Chi decide che cosa (decisione BI-9).** La **fire control**, che conosce l'arma, dichiara in `ShotSpec.intercept_domains`
quali domini possono considerare il colpo un bersaglio; il **risolutore** si limita a filtrare l'intercettore per dominio.
Il core non conosce né classi né dimensioni.

1. **Classe di munizione** (`munition_class(weapon)`, `Logic/Fire_Control.py:766-801`). Dichiarata nel registro
   (`data['munition_class']`, stringa) per i **52 `MISSILES_ASM`** (44 aerei in `Asset/Aircraft_Weapon_Data.py`, 8 navali in
   `Asset/Ship_Weapon_Data.py`): 10 `cruise` (i 9 aerei Kh-55, Kh-101, Kh-555, Kh-65, KD-20, KD-63, KD-63B, Kh-59, Kh-59M e il
   Tomahawk), 17 `anti_ship` (10 aerei e 7 navali), 7 `arm`, 18 `tactical` (conteggi letti eseguendo i registri il
   2026-11-10). Per le altre armi la classe è **derivata** da categoria e task, senza dato nuovo: bombe → `guided_bomb`
   (`type == 'Guided bombs'`) o `bomb`; razzi, cannoni, siluri → `rocket`, `gun`, `torpedo`; missili `MISSILES_AAM` → `aam`;
   missili terrestri con task `Anti_Tank` → `atgm`; missili con task `Anti_Air` (terrestri) o `MISSILES_SAM` (navali) →
   `sam`; altrimenti `None`.
2. **Dimensione** (`ad_detectable`, `True`/`False`, nei soli `MISSILES_ASM`): **flag binario** dichiarato nel registro,
   **32 `True` e 20 `False`** (24 `True` e 20 `False` fra gli aerei, 8 `True` fra i navali). Nessun diametro, massa o RCS
   viene letto dal motore: `diameter_mm` e `mass_kg` sono dati di supporto scritti nei registri per documentare il metro
   di scelta (diametro ≤ 304,8 mm **e** massa ≤ 304 kg = `False`; diametro ≥ 343 mm **e** massa ≥ 515,25 kg = `True`; la
   lunghezza è esclusa) e sono verificati solo dai test dei dati. Il **Maverick** (AGM-65D, AGM-65K, RB-75T) è `False` per
   decisione dell'utente (BI-6), contro ogni difesa. Classi e flag sono **stime di progetto [S]** su fonti aperte, non dati
   tarati (capitolo 9, «Bersagli intercettabili»).
3. **Domini** (`intercept_domains_for(weapon)`, `:804-821`): `None` se la classe è ignota (arma non a registro o non
   classificabile: nessun vincolo, comportamento precedente, BI-8); altrimenti l'insieme di `AD_TARGET_DOMAINS` per la
   classe (`:299`: `ballistic` e `cruise` → `{'land', 'naval'}`, nessuna altra classe), più `'naval'` se la classe è in
   `AD_SIZE_GATED_NAVAL` (`:300`: `anti_ship`, `arm`, `tactical`) **e** il flag `ad_detectable` del registro è vero (se il
   registro non lo dichiara, vale `AD_DETECTABLE_DEFAULT`, `:302`: `True` per `cruise`, `ballistic`, `anti_ship`, `False` per
   `arm` e `tactical`, **stima [S]**; sui registri veri il default non è mai usato: tutte le 52 voci dichiarano il flag).
   Una classe nota dà **sempre** un `frozenset`, anche vuoto. `shot_spec_for` lo passa a `ShotSpec` (`:880`).

| Classe | Domini che possono fermarla | Voci a registro | Nota |
|---|---|---|---|
| `ballistic` | terrestre e navale | nessuna | previsto dalla regola; nessun missile balistico nei registri |
| `cruise` | terrestre e navale | 10 | `ad_detectable` è dichiarato `True` ma **non è letto** (la classe non è in `AD_SIZE_GATED_NAVAL`); include il Kh-59, portato anche da Su-30/Su-34 (decisione BI-2) |
| `anti_ship` | navale se `ad_detectable` | 17 | non bersaglio delle difese terrestri |
| `arm` | navale se `ad_detectable` | 7 | missili antiradar, mai bersagli delle terrestri (BI-3) |
| `tactical` | navale se `ad_detectable` | 18 | Maverick `False`: mai bersaglio, contro nessuna difesa |
| `aam`, `sam`, `atgm`, `guided_bomb`, `bomb`, `rocket`, `gun`, `torpedo` | nessuno (`frozenset` vuoto) | derivate | piccoli, non balistici né cruise; «tutte le bombe e tutti i razzi» (BI-4) |

*Diagramma D130 — dall'arma ai domini che ne possono intercettare il colpo (`munition_class` e `intercept_domains_for`, §4.24; livello L4, verificato a `a389cadb`).*

```mermaid
flowchart TD
    W["arma del registro"] --> C{"munition_class dichiarata<br/>nel registro?"}
    C -->|si| K["classe dichiarata<br/>(52 MISSILES_ASM)"]
    C -->|no| DER{"classe derivabile da<br/>categoria e task?"}
    DER -->|no| NONE["intercept_domains = None<br/>nessun vincolo (BI-8)"]
    DER -->|si| D["classe derivata<br/>bomb, rocket, gun, torpedo, aam, atgm, sam"]
    K --> T["domini = AD_TARGET_DOMAINS della classe<br/>(ballistic e cruise: land e naval, le altre: vuoto)"]
    D --> T
    T --> S{"classe in AD_SIZE_GATED_NAVAL<br/>e ad_detectable vero?"}
    S -->|si| N["si aggiunge naval"]
    S -->|no| OUT["frozenset dei domini, anche vuoto"]
    N --> OUT
```

4. **Filtro nel risolutore** (righe a `a9b0d30a`). `_ad_domain(shadow)` (`Logic/Engagement_Resolver.py:3702-3707`, decisione BI-5) classifica
   l'**intercettore**: `'naval'` se è una nave (`validate_class(shadow.asset, 'Ship')`), altrimenti `'land'`; il valore è
   memoizzato per id in `ad_domain_cache` (`:2055`). `_admissible(shadow, salvo)` (`:3709-3715`) è vero se
   `salvo.spec.intercept_domains is None`; altrimenti solo se il dominio dell'intercettore è fra quelli della
   salva (fino al 2026-12-03 era vero anche a interruttore spento). È chiamata nel ciclo di allocazione di `_on_resolve` **dopo** il controllo di canali e scorta e **prima** di L1 e
   R-INT (`:3965-3966`): per una coppia (salva, intercettore) esclusa L1 e R-INT non sono nemmeno valutate (nessun effetto
   sugli esiti: né l'una né l'altra estrae). Nessuna estrazione: cambia **chi** ferma
   un colpo, e dove cambia cambia il numero di colpi che arrivano al danno (e quindi le estrazioni di danno successive, come
   per L1 e R-INT).

**Che cosa non cambia.** La regola D (chi può intercettare), L1 e R-INT (meccanismo), la saturazione di Hughes, le scorte
(un missile antiaereo non speso su un colpo escluso resta per le salve offensive), L2 e L3 (non leggono `interceptable`).
Cambia il conteggio `SalvoResolution.interceptable_rounds`, che non include le salve a domini dichiarati e vuoti
(`:3903-3906` a `a9b0d30a`); `capacity` resta invece la somma delle disponibilità di tutti gli intercettori, non filtrata per dominio.

**Effetti tipici (la regola come è oggi, dal 2026-12-01).** Un Tor (terrestre) non ferma più i Maverick (`tactical`): era il caso di S19AD
`tor_rear` (la sonda B-1 del blocco 2, 2026-11-08, aveva verificato che, accendendo l'interruttore, cambiano **esattamente** le sei esecuzioni
`S19AD/S19-0..5/tor_rear`, senza alcuna intercettazione del Tor e con più eventi di danno; la sonda di accensione del 2026-12-01,
fatta dopo la L1 rivista, ne ha trovata **una in più**, `S19AD/S19-4/tor_forward_ifv_only`: i 2 Maverick che il Tor fermava per la L1 rivista
arrivano al danno, `Rapporti/BI_Esecuzioni_Cambiate.md`). Un Buk ferma ancora i Kh-59
(`cruise`). Una nave ferma gli antinave `ad_detectable` (AGM-84A) ma non i Maverick. AAM, SAM, ATGM e bombe guidate non sono mai
bersagli, per nessun dominio. **Il criterio di dimensione vale solo per le difese navali** (decisione
BI-12 (a), scelta di progetto [S]): per le terrestri contano solo le classi `cruise` e `ballistic`, quindi un Kh-29 o un Kh-58
(`tactical`/`arm`, con `ad_detectable` vero) può essere fermato da una nave ma mai da un Buk, anche se di taglia simile al
Kh-59 (che lo è perché `cruise`): limite dichiarato nel capitolo 9 e nel commento sopra le costanti `AD_*`
(`Logic/Fire_Control.py:293-297`).

**Verifica: lo scenario S35-ADTGT** (`Test/Test_Session_Scenarios_S35.py`, classe `TestS35AirDefenceTargets`, `:204`,
**10 test**: 3 premesse non vacue, 6 asserzioni e il determinismo; **4 varianti `_on` x 4 semi `S35-ADTGT-0..3` = 16
esecuzioni** nella fotografia; dettaglio in `F4_Differenze_Scenari.md`). Quattro geometrie, fire control dei registri, la regola
BI sempre attiva (`VARIANT_SPEC`, `:59-64`): `land_tactical_on` (4 A-10C con AGM-65D contro 3 BMP-2 e un Tor arretrato: 0
intercettazioni del Tor in ogni seme, nessun `InterceptionEvent`), `land_cruise_on` (2 Su-34 con Kh-59 contro un deposito
difeso da un Buk: il Buk ferma i Kh-59 in ogni seme), `naval_on` (2 F/A-18C con AGM-84A contro la fregata `FF 1135M Rezky`:
la nave ferma gli AGM-84A in ogni seme) e `naval_maverick_on` (2 A-10C con AGM-65D contro la stessa nave: nessuna
intercettazione della nave, almeno un Maverick arriva al danno). *Storia:* fino al 2026-12-03 ogni geometria aveva anche una
variante `_off` (interruttore spento, fissato dalla variante con `patch.object`): 8 varianti, 32 esecuzioni, 16 test (13
asserzioni e 3 premesse); S35 non cambiò con l'accensione di default del 2026-12-01. Con l'eliminazione dell'interruttore
le 4 varianti `_off` e i 6 test che le leggevano (2, 3, 5, 7, 10, 13 della numerazione di prima, commento a `:240-241`) sono
stati tolti; i nomi `_on` sono rimasti per non cambiare le 16 chiavi della fotografia (il suffisso non distingue più nulla).
Il commento di `setUpClass` (`:215`) parla ancora di «8 varianti di un seed»: è un residuo del codice di prima. Due scelte di costruzione da
conoscere (decisioni P-1 e P-2 del 2026-11-08): la nave è la **Rezky** e non l'Arleigh Burke, perché con il V_I di 240 km del
Burke la regola L1 **del 2026-09-28** (oggi eliminata) vietava ogni intercettazione di un lancio da aereo (con la Rezky, V_I di 12 km, i lanci a
distanza maggiore restavano intercettabili); e il sensore `sea` di 20 km dell'A-10C
(`DECLARED_SEA_RANGE_M`, `Test/Test_Session_Scenarios_S35.py:78`) è un **valore di test [S]**, non un dato del registro (che
non ha un sensore marittimo per l'A-10C). **S35 dipende ancora da L1** (v. capitolo 9 §9.1), ma con la regola **rivista**
(accesa il 2026-11-25) per una ragione diversa: la zona della Rezky è quella dell'**AK-630**, 4 km e fascia 0-3000 m (la sua
unica arma `Anti_Missile`), non i 12 km della SA-N-4: gli AGM-84A di `naval_on` partono fuori zona e la nave li ferma (test
6); il Burke resterebbe escluso (zona dell'SM-2, 240 km) solo per i
lanciatori che vede e può già colpire, mentre i colpi di un lanciatore non visto diventano intercettabili. La scelta della Rezky
resta valida. Nei Maverick il filtro di classe viene **prima** di L1: la nave non li considera bersagli e la regola L1 non
cambia nulla. *Storia:* fino al 2026-12-03 dalla L1 dipendevano le 4 varianti `naval_maverick_off` (a BI spenta la nave
intercettava più Maverick e sopravviveva in tutti e 4 i semi: era il 13° test, `test_naval_maverick_off_the_ship_intercepts_and_holds_in_every_seed`,
migrato da `TestS35L1Revised`), tolte con l'interruttore.

**Verifica della L1 con armi ammesse dalla BI: `TestS35L1UnseenLauncher`** (dal 2026-12-03, `Test/Test_Session_Scenarios_S35.py:290`,
**2 test, fuori dalla fotografia**: la classe non è in `UNITS`; stessi semi `S35-ADTGT-0..3`). Sostituisce come caso di
scenario il seme `S19-4` di S19AD a BI spenta (sotto): il lanciatore spara da **dentro** la zona dell'arma intercettrice ma
l'intercettore **non lo ha rilevato**, quindi non è un suo bersaglio immediato e i suoi colpi si intercettano. Due geometrie
(`GEOMETRIES`, `:297-300`): `naval_area_blind` (i 2 F/A-18C di `naval` con AGM-84A contro una `Type 054A`, HHQ-16 con task
`Anti_Missile`, zona L1 di 70 km, `AREA_ZONE_M` `:90`; lanci a circa 23-50 km dalla nave) e `land_layered_blind` (i 2 Su-34
di `land_cruise` con Kh-59 contro il deposito difeso da un `S-300PS`, 5V55R con task `Anti_Missile`, zona L1 di 75 km,
`LAYERED_ZONE_M` `:93`, posto 20 km davanti al deposito, `LAYERED_SAM_X = -20_000.0` `:92`; lanci a circa 63-70 km
dall'S-300). Le distanze sono quelle del docstring del modulo (`:37-40`), non rimisurate qui. L'intercettore non rileva mai gli
attaccanti: `detection_factor` vale **`BLIND_FACTOR = 0.0`** (`:97`, **valore di test [S]**, non un dato di jamming né di
bassa osservabilità) sulle coppie intercettore → attaccante (`_blind`, `:100-103`); il colpo lo scopre comunque col proprio
raggio aereo (R-INT, §4.26). Senza il fattore, dice il docstring (`:41-42`), la nave abbatte gli F/A-18C prima del lancio e
l'S-300 spende i suoi 4 missili sui Su-34. I risultati del risolutore sono catturati senza alterarli (`run_with_results`,
`:169`). Test: `test_premise_launches_from_inside_the_zone_by_unseen_launchers` (`:313`: per seme, lanci dell'arma ammessa,
ognuno a distanza orizzontale minore della zona, nessun rilevamento dei lanciatori da parte dell'intercettore) e
`test_the_interceptor_stops_rounds_of_launchers_it_had_not_seen` (`:332`: per seme, intercettazioni > 0, e ogni
intercettazione dell'intercettore contiene una salva dell'arma ammessa di un attaccante). Il ramo opposto («lanciatore
**rilevato** dentro la zona: colpi non intercettati») resta senza scenario con armi dei registri: lo provano i test unitari
(`TestL1ImmediateTarget`).

### Verifica: lo scenario S19AD

`Test/Test_Session_Scenarios_S19_Air_Defence.py` (commit `aedd7fa5`, capitolo 8 §8.6): 3 BMP-2 con una
difesa a corto raggio, 1-4 A-10C con i soli AGM-65D, dottrina ad oltranza. Esiti qualitativi
(proposta §7.8): Strela-10 in sorvolo, 0 intercettazioni, lo Strela spara i propri missili sugli
A-10C; Strela-10 in standoff, 0 intercettazioni e 0 lanci (conserva gli 8 missili); Tor arretrato
(lanci a 15-19 km, fuori dai 12 km della zona) intercetta; Tor avanzato (lanci a ~9,5 km, dentro)
spara ai lanciatori senza intercettare (**con la regola L1 del 2026-09-28**, oggi eliminata; con la regola in vigore, la rivista, il Tor avanzato spara ai
lanciatori e intercetta solo i colpi di quelli che non aveva ancora rilevato al lancio: nel seme `S19-4` l'A-10C `cas1` lancia a
~163 s e il Tor lo rileva a ~184 s, quindi ne ferma 2 colpi, 0 prima; negli altri 5 semi nulla cambia, v. §4.24).
La proposta registra una **scoperta**: nell'ultimo caso il
motore rispetta la regola per tempistica, non per costruzione (il lanciatore entra nei 12 km prima
che i suoi Maverick arrivino): resta vera per 5 semi su 6. Il caso a geometria controllata (intercettore con scorta in
avanzo e lancio da dentro la zona) è coperto da test unitari: `Test_Engagement_Resolver.TestL1ImmediateTarget` per la
regola (il lanciatore **rilevato e a portata** dentro la zona non si intercetta, quello non rilevato sì; vi sono migrati i casi
della vecchia `TestLauncherInsideInterceptionZone`, eliminata con la regola del 2026-09-28); per il seme `S19-4`,
`TestS19AirDefenceAllocation.test_premise_in_s19_4_the_launcher_fires_before_the_tor_sees_it` e
`test_in_s19_4_the_tor_intercepts_the_launcher_it_had_not_seen` (`Test/Test_Session_Scenarios_S19_Air_Defence.py:259`,
`:269`; costanti di classe `L1_SEED` e `L1_LAUNCHER`; qui erano `TestS19AdL1ImmediateTarget`, eliminata). *(Righe e classe di
questi due test **superate**: spostati il 2026-12-01 in `TestS19AdTargetRule`, **tolti** il 2026-12-03 con l'interruttore BI;
v. il paragrafo seguente.)*

**S19AD con la regola BI (accesa dal 2026-12-01, senza interruttore dal 2026-12-03).** **Un Maverick non è un bersaglio di una
difesa terrestre** (classe `tactical`, `ad_detectable` `False`): in nessuno scenario di `TestS19AirDefenceAllocation` il Tor ferma
un Maverick, e **gli «esiti qualitativi» sopra («Tor arretrato intercetta», «Tor avanzato ferma 2 colpi nel seme `S19-4`»)
sono storia**: valevano a BI spenta, uno stato che dal 2026-12-03 non esiste più. Oggi: **Tor arretrato** (`tor_rear`, lanci a 15-19 km, fuori dai 12 km) 0
intercettazioni in ogni seme, e il Tor spende i missili sugli A-10C (L2/L3: la sola risposta della difesa a un attacco
aria-superficie), con più colpi Red-Line (da 2 a 6-8), meno Maverick lanciati (da 14 a 8) e più A-10C abbattuti; **Tor avanzato** (`tor_forward_ifv_only`) intercetta 0 anche nel seme `S19-4`
(i 2 colpi di `cas1` che la L1 rivista lasciava intercettare arrivano al danno: `S19-4/tor_forward_ifv_only`, Red-Line distrutti
da 1 a 2). **Strela-10**: invariato (non è un intercettore, regola D). Le esecuzioni cambiate sono le 7 di §4.24 («Regola BI»,
effetto sulla fotografia). **I test** (righe a `a9b0d30a`). `TestS19AirDefenceAllocation` (`:130`, la classe fotografata) ha
`test_rear_tor_does_not_intercept_mavericks` (`:213`: in ogni seme tutti i lanci oltre i 12 km, 0 intercettazioni del Tor,
nessun `InterceptionEvent`, colpi del Tor > 0; l'asserzione sugli eventi è stata spostata qui il 2026-12-03 dal test a BI
accesa della classe tolta) e un `test_forward_tor_engages_launchers_and_intercepts_only_unseen_ones` (`:225`) la cui parte sulle
intercettazioni del Tor avanzato è **vera a vuoto** (dichiarato nel docstring, che rimanda a `TestS35L1UnseenLauncher`). Il
file di test ha ora 10 test. *Storia:* dal 2026-12-01 al 2026-12-03 i casi in cui il Tor **intercetta** i Maverick (sessione
`S19-0` Tor arretrato e seme `S19-4` Tor avanzato, a BI spenta con `patch.object`) erano in `TestS19AdTargetRule` (4 test,
fuori dalla fotografia, con la funzione `run_variant_with_results`); classe e funzione sono state **tolte** con l'interruttore
(`a9b0d30a`). **Conseguenza per la copertura**: ogni Maverick è escluso **prima** di L1 (§4.24), quindi
nelle esecuzioni fotografate di S19AD la L1 rivista non è valutata sui Maverick; la sua copertura di scenario con armi dei
registri è `TestS35L1UnseenLauncher` (sopra, ramo «lanciatore non rilevato»), oltre ai test unitari
(`TestL1ImmediateTarget`), e S16 usa armi `test:*` (nessun vincolo BI).

**Limite**: il legame C2 fra le unità non è modellato: una batteria integrata assegna più in
fretta di unità indipendenti, qui ogni tiratore usa il proprio profilo di reazione (da riprendere
con la Fase 0 della gerarchia C2).

*Diagramma D24 — allocazione delle intercettazioni per salva: ordine F, filtro BI (`_admissible`, sempre attivo: senza interruttore dal 2026-12-03), regola L1 (la rivista, senza interruttore dal 2026-11-25) e regola R-INT (§4.5, §4.24); dalla F4b++ gli intercettori sono quelli del dominio della forza colpita (§4.29).*

```mermaid
flowchart TD
    S["salva s dell'evento (ordine impatto, salva)"] --> I{"s.spec.interceptable?"}
    I -->|no| W["tutti i colpi proseguono verso il danno"]
    I -->|si| L["per ogni intercettore del dominio<br/>della forza colpita, nell'ordine F"]
    L --> F{"canali (meno quelli spesi nello stesso istante<br/>per altre forze del dominio) e scorta liberi?"}
    F -->|no| L
    F -->|si| B{"BI: dominio dell'intercettore<br/>fra gli intercept_domains di s?<br/>(sempre attivo, senza interruttore;<br/>sempre si se domini non dichiarati)"}
    B -->|no| L
    B -->|si| G{"L1: lancio dentro la zona di una sua arma<br/>E lanciatore rilevato e a portata<br/>(bersaglio immediato)?"}
    G -->|"si: il lanciatore e un bersaglio,<br/>le sue salve non si intercettano"| L
    G -->|"no: colpo intercettabile"| T{"R-INT: traccia del colpo<br/>e tempo di reagire?"}
    T -->|no| L
    T -->|si| K["take = min(liberi, colpi residui)<br/>colpi fermati su s"]
    K --> L
    L --> R["colpi residui di s -> danno (estrazione per colpo)"]
```

*Diagramma D25 — priorità ai lanciatori: prelazione L3 e ridecisione `_DECIDE` (§4.24).*

```mermaid
sequenceDiagram
    participant A as Aereo lanciatore
    participant R as _EngagementRun
    participant Q as coda eventi
    participant D as Tiratore AD del dominio della forza colpita

    A->>R: _on_launch: lancio contro bersaglio di superficie
    R->>R: _register_launcher(time, aereo, forza colpita)
    R->>R: launchers_against[dominio della forza colpita] += aereo
    R->>D: per ogni tiratore del dominio con l'aereo fra i propri candidati a portata
    R->>R: launch_generation += 1, annulla il lancio programmato
    R->>Q: push(time + refire_interval, DECIDE, tiratore)
    Note over R,Q: il lancio gia' in coda e' annullato dalla generazione (R4)
    Q->>R: pop DECIDE (ultimo tipo a parita' d'istante)
    R->>R: _on_decide -> _schedule_next(tiratore)
    R->>R: pool prioritario = lanciatori a portata (L2), copertura fra loro
    R->>Q: push(t_fire, LANCIO, tiratore) sul lanciatore
```

## 4.25 Dottrina di tiro contro l'overkill (O1-O6, 2026-09-29, commit `22cbe91e`)

Documento: `Analysis/Document/Proposta_Overkill_Tiro.md` (approvata il 2026-09-29). Il problema,
misurato dalla proposta (§1): un tiratore continuava a lanciare sullo stesso bersaglio a ogni
`refire_interval` anche con salve già in volo verso di esso, e tiratori diversi della stessa forza
si sommavano sullo stesso bersaglio: nelle varianti di S19 il 23-44% delle salve arrivava su un
bersaglio **già distrutto** (Tor avanzato: 24 salve su 54).

Due regole, **di lato**, in `Context/Doctrine.py:315-397` (`DEFAULT_FIRE_DOCTRINE`, `:341-345`;
validazione `validate_fire_doctrine`, `:348-383`; lettura `get_fire_doctrine`, `:386-397`):

| Chiave | Default | Significato |
|---|---|---|
| `kill_probability_threshold` | 0.9 (O3, decisione dell'utente) | un bersaglio è **saturo** per un *dominio di coordinamento* (dalla F4b+; senza `coordination_of` coincide con la forza) quando la probabilità che le salve già dirette contro di esso dalle forze del dominio lo distruggano raggiunge la soglia: nessun tiratore del dominio gli aggiunge salve |
| `max_rounds_in_flight` | 2 ("due missili, poi guarda": la dottrina reale `shoot-shoot-look` dei SAM, decisione dell'utente) | un tiratore non lancia su un bersaglio finché ha già in volo verso di esso almeno questo numero di colpi |

Un lato assente dalla tabella, o una chiave `None`, non ha la regola (comportamento precedente al
2026-09-29); `fire_doctrine={}` la disattiva per tutti.

### Come agisce (`_schedule_next`, `:2860-2870`)

1. **Bersagli bloccati** (`_blocked`, `:2966-2979`): il tiratore esclude dal pool i bersagli su cui
   ha già `max_rounds_in_flight` colpi in volo (`_rounds_in_flight`, `:2962-2964`: solo salve **già
   partite** dello stesso tiratore sullo stesso bersaglio, non quelle schedulate) e quelli saturi per
   il suo dominio. La soglia di saturazione è quella della dottrina del lato **del tiratore**
   (`self.force_states[shooter.force_id].fire`, `:2968`).
2. **Saturazione** (`_coverage`, `:2949-2960`): `P_cov = 1 − Π_s (1 − accuracy_s × destroy_capacity_s)^{colpi_s}`
   sulle salve del dominio (di tutte le sue forze, §4.28) dirette al bersaglio, **in volo o schedulate e non
   ancora lanciate**
   (`_force_shots_on`, `:2929-2947`; un lancio schedulato il cui istante è già passato senza
   esecuzione non conta). `accuracy × destroy_capacity` è la probabilità di esito KILL del modello di
   danno per colpo, colpi indipendenti; le **intercettazioni possibili sono ignorate** (O5: stima
   ottimistica, il bersaglio torna scoperto al primo impatto fallito). I lanciatori prioritari (L2) sono
   **esenti dalla saturazione** (O4), non dal tetto.
3. **Attesa** (`_wait`, `:2981-3001`): se tutti i bersagli del pool sono bloccati, il tiratore aspetta il
   primo impatto previsto su uno di essi — anche di una salva di un'altra forza del dominio
   (`_force_shots_on`, `:2992-2994`) — (più `salvo_window`) e ridecide con un evento `_DECIDE`;
   l'attesa non accorcia mai il ciclo di tiro (`max(primo impatto, t_earliest, now)`). Se non c'è
   nessun impatto da aspettare (caso non atteso) il tiratore procede senza il filtro, per non fermarsi
   per sempre.
4. Poi la regola di sempre (§4.4): primo istante utile, copertura, ordine di rilevamento.

Una salva non si spezza: con 0 colpi in volo parte intera anche se ne ha più del tetto (2 Maverick in
una salva, poi si guarda). La scelta resta deterministica (dipende solo dallo stato della coda) e non
introduce estrazioni.

### Esiti misurati (proposta §8, salve sprecate su bersagli già distrutti)

| Scenario | Prima: salve / sprecate | Dopo: salve / sprecate |
|---|---|---|
| S19 Tor avanzato | 54 / 24 | 32 / 0 |
| S19 Strela sorvolo | 72 / 32 | 25 / 0 |
| S19 Tor arretrato | 48 / 11 | 48 / 0 |
| S1 con CAS | 27 / 0 | 27 / 0 |

Effetti sui test dichiarati dalla proposta: in `TestDisengagementErosion` le uccisioni passano da
`t = 2, 4, 6` a `t = 2, 3, 4` (prima il lancio a `t = 3` era deciso contro un bersaglio già
condannato, poi annullato, e si perdeva un ciclo di tiro); in S19 variante Strela gli aerei attaccano
solo i BMP-2 perché il test verifichi ancora il caso d'origine (lo Strela conserva i missili).

*Diagramma D26 — dottrina di tiro in `_schedule_next`: bersagli bloccati, attesa, round-robin (§4.25).*

```mermaid
flowchart TD
    A["_schedule_next: candidati viabili"] --> P{"lanciatori prioritari a portata (L2)?"}
    P -->|si| PP["pool = lanciatori"]
    P -->|no| VV["pool = tutti i viabili"]
    PP --> B["escludi i bloccati: _blocked"]
    VV --> B
    B --> B1{"in volo >= max_rounds_in_flight<br/>dal tiratore sul bersaglio?"}
    B --> B2{"P_cov del dominio >= kill_probability_threshold?<br/>(salve di tutte le forze del dominio, esenti i lanciatori prioritari)"}
    B1 --> O{"pool aperto non vuoto?"}
    B2 --> O
    O -->|si| RR["round-robin: primo istante utile,<br/>copertura, ordine di rilevamento"]
    O -->|no| WT["_wait: ridecisione al primo impatto previsto<br/>(evento DECIDE)"]
    RR --> FC["fire_control, scorta, portata (4.17, 4.19)"]
    FC --> PU["push LANCIO"]
```

## 4.26 Intercettazione con traccia del colpo e tempo di reazione: regola R-INT (2026-09-30, commit `a500fdf3`)

Documento: `Analysis/Document/Proposta_Intercettazione_Reazione.md` (decisioni Q1-Q3 dell'utente,
2026-09-30). Il difetto (§5.4 della proposta SAM): con la sola regola L1 di allora (quella del 2026-09-28, poi sostituita dalla rivista) un intercettore fermava un
colpo purché operativo, con canali e scorta e con il lancio fuori dalla sua zona, **senza** che avesse
rilevato né il colpo né il lanciatore e senza il tempo di reagire. Un Tor che non aveva ancora
finito il proprio ciclo RIV+VAL+COM+ATT sul lanciatore (5-8 s) fermava comunque un Maverick in
arrivo; con `time_of_flight = 0` si intercettava un colpo che non aveva mai volato.

### La regola (`_in_time`, `:3869-3894`)

Un intercettore `I` può fermare i colpi della salva `S` (lanciata a `t_L`, impatto a `t_I`) solo se,
**oltre a L1**: `t_traccia(I, S) + tau(I, S) <= t_I`.

| Caso | `t_traccia` | `tau` |
|---|---|---|
| **Lancio osservato**: `I` aveva già rilevato il lanciatore a `t_L`; **dalla FP (§4.35), con i tratti delle rotte**, vale solo un rilevamento di `I` sul lanciatore **nel passaggio** del lanciatore nel volume di `I` che contiene `t_L` (`_detection_time_of(observer, target, at)`, `:3821-3844`); senza tratti, l'ultimo rilevamento in ordine di lista | `t_L` | `refire_interval` (VAL+COM+ATT) del profilo di reazione di `I` |
| **Colpo scoperto dalla geometria** (lancio non osservato) | primo istante in cui il colpo entra nel raggio di rilevamento aereo di `I` (`_round_track_time`, `:3897-3933`) | `total` (RIV+VAL+COM+ATT) |

Il rilevamento geometrico è **deterministico** (decisione Q2): nessuna estrazione, il flusso RNG non
cambia. Il colpo vola in linea retta a velocità costante dal punto di lancio (posizione del
lanciatore a `t_L`) alla posizione del bersaglio a `t_I`; l'intercettore è fermo nella posizione di
`t_L`; la soluzione è analitica (equazione di secondo grado dell'ingresso del segmento nella sfera
di raggio `detection_range('air')`, `_air_detection_range`, `:3880-3895`). Se il colpo non entra mai
nel raggio, `I` non lo vede e non può fermarlo (`None`). Dato mancante (raggio o posizioni non noti) e
lancio non osservato: `t_traccia = t_L`, `tau = total`. Il vincolo di tempo è **sempre** attivo: un
colpo con tempo di volo nullo non si intercetta mai. Il risultato è memoizzato per
`(intercettore, salva)` (`in_time_cache`, `:2077`). Un intercettore che non soddisfa R-INT è saltato
come uno escluso da L1: il colpo passa al successivo nell'ordine F (§4.24).

**Lettura condivisa con L1 (dal 2026-11-25).** La funzione `_detection_time_of(i, lanciatore, t_L)` non è più usata solo da R-INT:
la regola L1 rivista (§4.24) la legge allo stesso modo per decidere se il lanciatore è un **bersaglio immediato** (condizione
«rilevato all'istante del lancio», `_immediate_target`, `:3859-3862`), con lo stesso significato di «lancio visto» (rilevamento
nel passaggio che contiene il lancio, FP-5 (d), qui sotto) e lo stesso rilevamento per asset. Nessuna estrazione, nessuna
mutazione: chiamarla da L1 non cambia gli esiti.

### Semplificazioni dichiarate (proposta §4)

1. **Tempo di volo dell'intercettore trascurato**: il vincolo è sull'istante di lancio
   dell'intercettore, non sul punto d'incontro (richiederebbe la `fire_control` dell'intercettore
   contro un colpo, che non esiste). Ottimistico per la difesa.
2. **RCS del colpo non modellata**: il colpo è visto alla portata aerea dell'intercettore come un
   aereo. Ottimistico per la difesa.
3. **Traiettoria rettilinea a velocità costante**: nessun profilo di volo né pop-up.
4. **Rilevamento per asset, non per forza né per dominio**: la traccia del lanciatore ottenuta da un altro asset
   della stessa forza non basta (nessun collegamento dati, Fase 0 C2 non fatta). Vale **anche dopo la F4b+**:
   la percezione condivisa del dominio (§4.28) alimenta `seen_by` e `identified_by`, ma R-INT legge i
   rilevamenti del *singolo intercettore* (`_detection_time_of`, `:3821-3844`, dalle `Detection` di
   quell'asset), quindi non anticipa la traccia.

### Dal 2026-11-11: il lancio è «visto» solo dentro il passaggio (FP-5 (d))

Prima del rilevamento per passaggio, «`I` aveva già rilevato il lanciatore» voleva dire: **l'ultimo** rilevamento in ordine di lista di `I` su quel lanciatore, da qualunque finestra
e in qualunque momento (`detected_at`, `:2075`). Con una traccia persa e ripresa quel rilevamento poteva appartenere a un passaggio precedente, già concluso al momento del lancio.
Ora, con i tratti delle rotte, la regola ha un **significato legato al passaggio** (decisione FP-5 = (d)):

1. `_detect_direction` registra, per ogni coppia `(osservatore, bersaglio)`, i **passaggi** (uniti, FP-10) del bersaglio nel volume dell'osservatore, `own_passes_of` (`:2095`, riempito a `:2402-2404`);
   i tempi di rilevamento della coppia stanno in `detection_times_of` (`:2096`, costruito alla prima richiesta, `:3837-3842`).
2. `_detection_time_of(observer_id, target_id, at)` (`at` = l'istante del lancio, **obbligatorio**) trova il **primo passaggio che contiene `at`** (estremi entro `TIME_EPS`) e restituisce il **primo rilevamento
   dentro quel passaggio** (`_detection_time_in_pass`, `:1414-1430`); `None` se nessun passaggio contiene `at` o se in quel passaggio non c'è rilevamento.
3. `_in_time` considera il lancio **osservato** solo se il risultato non è `None` ed è `<= t_L` (più `TIME_EPS`): `t_traccia = t_L`, `tau = refire_interval`. Altrimenti il colpo è una traccia nuova (`_round_track_time`, `tau = total`).

Un lancio che cade **fuori da ogni passaggio** dell'intercettore sul lanciatore è quindi «non visto», anche se l'intercettore aveva rilevato il lanciatore in un passaggio precedente (traccia persa all'uscita dal volume).
**Ripiego senza tratti** (chiamate dirette a `resolve_engagement` senza `legs`: i passaggi non sono calcolati, `key not in own_passes_of`, `:3834-3835`): l'ultimo rilevamento in lista, la regola precedente. **Nessuna estrazione**:
la funzione legge solo `Detection` già prodotte. Con la regola BI (accesa dal 2026-12-01, senza interruttore dal 2026-12-03) R-INT conta solo per i colpi che il filtro BI ammette. Effetto misurato (sonda P-1, 2026-11-11, da `F4_Differenze_Scenari.md`): **0 decisioni R-INT cambiate su 407** nelle esecuzioni
della fotografia di allora; FP-5 (d) non è esercitata da nessuno scenario in sessione (nessuno ha un intercettore che rileva un lanciatore in rientro), ma da test unitari (`TestDetectionPerPass`, `Test/Test_Engagement_Resolver.py:4312`).

*Diagramma D134 — la regola R-INT con il rilevamento per passaggio: `_detection_time_of` e `_in_time` (§4.26, livello L4, verificato a `a389cadb`).*

```mermaid
flowchart TD
    A["_in_time(I, S): lancio a t_L"] --> B["_detection_time_of(I, lanciatore, at = t_L)"]
    B --> C{"passaggi della coppia calcolati?<br/>(key in own_passes_of: tratti di entrambi)"}
    C -->|no, senza tratti| D["ultimo rilevamento in lista<br/>(regola precedente)"]
    C -->|si| E{"un passaggio contiene t_L?<br/>(estremi entro TIME_EPS)"}
    E -->|no| N["None: lancio NON visto"]
    E -->|si| F{"rilevamento di I<br/>dentro quel passaggio?"}
    F -->|no| N
    F -->|si| G["primo rilevamento del passaggio"]
    D --> H{"istante <= t_L (+ TIME_EPS)?"}
    G --> H
    N --> J["colpo = traccia nuova:<br/>_round_track_time, tau = total"]
    H -->|si| K["lancio osservato:<br/>t_traccia = t_L, tau = refire_interval"]
    H -->|no| J
    K --> L["t_traccia + tau <= t_impatto?"]
    J --> L
```

Misura della proposta (§8, S19 su 16 seed, con e senza la regola): esiti **identici**; il Tor ha in
traccia gli A-10C molto prima dei lanci (radar di 25 km) e reagisce in pochi secondi contro circa 20 s di
volo del Maverick. La regola incide sui lanci non osservati, sui colpi fuori dalla copertura radar e
sui tempi di volo brevi. I 19 test del risolutore che intercettavano con tempo di volo nullo
usano ora `REACTION_TOF = 20 s` (proposta §8).

*Diagramma D27 — regola R-INT: traccia del colpo e tempo di reazione (§4.26).*

```mermaid
flowchart TD
    A["salva S, intercettore I (gia' idoneo per L1)"] --> B{"I aveva rilevato il lanciatore<br/>a t_L o prima?"}
    B -->|si, lancio osservato| C["t_traccia = t_L<br/>tau = refire_interval (VAL+COM+ATT)"]
    B -->|no| D["t_traccia = ingresso del colpo nel raggio aereo di I<br/>(deterministico), tau = total (RIV+VAL+COM+ATT)"]
    D --> E{"il colpo entra nel raggio?"}
    E -->|no| N["I non puo' fermare S"]
    E -->|si| F
    C --> F{"t_traccia + tau <= t_impatto?"}
    F -->|si| Y["I puo' fermare i colpi di S"]
    F -->|no| N
```

## 4.27 La forza d'ingaggio è la missione: che cosa legge il risolutore (F4b, `a4d8acf0`, 2026-10-08)

**Decisione** (D3.e del piano della Missione e decisione dell'utente del 2026-10-08): l'unità d'ingaggio del
motore è la **missione**, non il blocco. Due missioni dello stesso blocco ingaggiano e disingaggiano
separatamente, ciascuna con la propria tempra, la propria percezione del rapporto di forze e la propria
soglia di rottura, e nessuna Operazione le lega. Il risolutore **non cambia per questo**: non conosce né
blocchi né missioni, riceve forze (§4.8). Cambia chi gliele passa: `Session_Simulator` costruisce una *vista*
per missione, `Mission_Adapter.MissionForce` (capitolo 6 §6.12), che espone solo ciò che il risolutore legge.

**Che cosa il risolutore legge di una forza** — verifica fatta all'inizio della F4b e riportata nel docstring di
`Mission_Adapter` (`Logic/Mission_Adapter.py:103-116`), controllata qui sul codice:

| Attributo | Dove lo usa il risolutore | Nella vista di missione |
|---|---|---|
| `id` / `name` | `_domain_id` (id, poi name): chiave di `committed`, dei `ForceOutcome`, di `seen_by`, dell'`event_id` RNG | `mission_id` (vista residua: id del blocco) |
| `side` | dottrina di disingaggio e di tiro (`Doctrine`), amico/nemico nella percezione (`_is_enemy`, `:4118-4124`) | lato del blocco |
| `assets` | tutto: ombre, scorte, rilevamento, nebbia di guerra, RWR, carburante, danno | gli asset *reali* del blocco ristretti a quelli della missione (nessuna copia) |
| `salvo_interceptors()` | difesa di salva (`_interceptors_of`, `:2249-2270`) | quella del blocco ristretta agli asset della missione |
| `can_disengage` (booleano, facoltativo) | `_can_disengage`, `:1808-1828`: se dichiarato è preso in parola | calcolato sul blocco (`Military` sì, `Block` non militare no) |
| `block_id` (stringa, facoltativo) | `_build_forces`, `:2151-2155` → `_ForceState.block_id` (`:1787-1788`) → `ForceOutcome.block_id` (`:721`) | id di dominio del blocco |
| la forza intera | passata tale e quale a `morale_for`/`enemy_estimate_for` (`state.force`) | la vista, con `owner_block` che espone il blocco (nessun chiamante di produzione fornisce quei due ingressi) |

Il risolutore **non legge `mission`**, `mission_id`, `postures` né `grounded` della vista (verificato con una
ricerca sul modulo): `grounded` gli arriva da `run_session` come parametro (§4.30) e la postura dichiarata
(`MissionForce.postures`) è solo un dato della vista (capitolo 6 §6.14).

**Che cosa resta *per forza* (cioè per missione).** La tempra estratta una volta (`_init_breakpoints`,
`:3356-3391`), la soglia di rottura B(t) e il suo rapporto di forze (la forza propria è l'insieme dei soli asset
della missione, `_perceived_ratio`, `:4126-4169`), il disingaggio (`broken_forces`, §4.8), `committed`
(chiavato per id di forza: la sessione traduce `SessionOrder.committed`, chiavato per blocco, intersecandolo con
gli asset di ogni missione, capitolo 6 §6.12) e l'esito (`ForceOutcome`, uno per missione, con `block_id`). Cosa
invece è condiviso fra le missioni è nel §4.28.

**Che cosa succede agli asset senza missione.** Un blocco senza missioni entra nel risolutore com'è (stesso id
di prima, nessun `block_id`); gli asset di un blocco con missioni che non stanno in nessuna missione formano la
*vista residua* con l'id del blocco (e `block_id` = id del blocco, nel `ForceOutcome`). Per gli aerei fra
questi vale la postura continua della F4c (§4.30). Un `mission_id` non può coincidere con l'id di un blocco
passato (sarebbero due forze con lo stesso id): `run_session` lo rifiuta con `ValueError`.

**Conseguenza sull'RNG.** Lo stream di un ingaggio è chiavato dall'`event_id`
`['engagement', id ordinati delle forze della run]` (capitolo 6 §6.4): con le missioni gli id sono quelli delle
missioni. A parità di fisica cambiano quindi le estrazioni: nella misura della F4b, per le 270 esecuzioni su 292
con una sola forza d'ingaggio per blocco, riportando l'RNG agli id di blocco il risultato coincide *byte per
byte* con quello della F4a (`Analysis/Document/F4_Differenze_Scenari.md`, sezione F4b): il cambio di
comportamento vero è solo nelle 22 esecuzioni con più missioni per blocco.

**Conseguenza sull'esito.** L'esito di un blocco non è più un `ForceOutcome` ma un insieme (capitolo 2 §2.3,
`SessionOutcome.outcomes_of_block`). Due casi mostrano la differenza: in S19 una missione di un solo asset (lo
Strike, un B-52H) è `DESTROYED` alla prima perdita, mentre per il blocco di 5 aerei di cui faceva parte
quella stessa perdita non bastava a rompere (`S19-2/run`); in S20 le due missioni del blocco finiscono diversamente in 5 seed su 6
(capitolo 8 §8.4).

## 4.28 Dominio di coordinamento: fuoco e percezione condivisi (F4b+, `098671d7`, 2026-10-11)

**Il problema.** Con la missione come forza (§4.27) la dottrina di tiro (§4.25) e la percezione, scritte per
forza, erano diventate *per missione*: quattro A-10C in quattro missioni dello stesso blocco (S19AD standoff)
non vedevano le salve l'uno dell'altro e si concentravano sugli stessi bersagli (16 Maverick invece di 8-10, e
lo Strela-10 sopravvive), e missioni gemelle non si scambiavano i rilevamenti. Decisioni dell'utente del
2026-10-11 (numero 6 per il fuoco, numero 7 per la percezione, opzione B).

**La nozione.** Un *dominio di coordinamento* è un insieme di forze **dello stesso lato**: due forze sono nello
stesso dominio se hanno lo stesso blocco *oppure* appartengono alla stessa Operazione, con unione transitiva. Lo
calcola `Mission_Adapter.coordination_domains` (capitolo 6 §6.13) e lo passa `run_session` come parametro
`coordination_of` (`{force_id: chiave}`); il risolutore ne verifica solo l'invariante dei lati (`_build_domains`,
`:1862-1901`: `ValueError` se due forze di lati diversi hanno la stessa chiave, `TypeError` se la mappa non è
`{str: str}` non vuota). Senza mappa, o per una forza assente, **il dominio è la forza stessa** e il
comportamento è esattamente quello precedente: è così che le chiamate dirette al risolutore e tutti i test
precedenti restano invariati. `_same_domain` (`:2218-2219`) è il confronto.

**Che cosa si condivide** (tutto *istantaneo*: dall'istante in cui il fatto avviene, senza latenza):

| Cosa | Dove | Effetto |
|---|---|---|
| ripartizione del fuoco | `_engaged_shooters` (`:2706-2725`) conta i tiratori del *dominio* già impegnati su un bersaglio | le missioni del dominio si dividono i bersagli (round-robin) |
| saturazione | `_force_shots_on` (`:2929-2947`), `_coverage` (`:2949-2960`), `_blocked` (`:2966-2979`) contano le salve in volo o schedulate di tutte le forze del dominio | un bersaglio già condannato dalle salve di un'altra missione non riceve altre salve |
| attesa | `_wait` (`:2981-3001`) aspetta il primo impatto fra quelli del dominio | |
| lanciatori prioritari (L2/L3) | `launchers_against` chiavato per dominio (`_is_launcher_against` `:3249-3251`, `_register_launcher` `:3277-3327`) | un aereo che attacca una missione è prioritario (ed esente dalla saturazione) per i tiratori di tutte le missioni del dominio **che lo hanno fra i propri candidati** |
| percezione | `seen_by` (`_perceive`, `:2386-2390`), `identified_by` (`:2364`), `rwr_class` (`_perceive_rwr`, `:2392-2399`) chiavati per dominio | un rilevamento (o una percezione RWR) di una forza vale per tutte le forze del dominio; ne dipendono il rapporto percepito (`_perceived_ratio`, `:4136`), il fuoco senza risposta (`_unanswered_fraction`, `:4185`) e il peso di classe R-CLS (`_air_threat`, `:2411`) |
| difesa di salva | `domain_interceptors` (§4.29) | |

**Che cosa NON si condivide.** La tempra, il rapporto di forze (ogni forza lo confronta con i *propri* asset),
la soglia di rottura, il disingaggio, `committed`, il tetto "due missili, poi guarda" (per tiratore e
bersaglio, `_rounds_in_flight`), la soglia di saturazione (dottrina del lato del tiratore) e le estrazioni RNG
(il dominio non ne aggiunge né ne toglie, test `test_the_sharing_draws_no_extra_numbers`). **Nessun cueing del
tiro**: i candidati di tiro restano per osservatore (`candidates`); un tiratore spara solo ai bersagli che ha
rilevato *lui*. Assegnare un bersaglio da un sensore a un tiratore (EWR→SAM, AWACS→caccia, scorta→strike) è
una funzionalità futura, legata alla Fase 0 C2. Anche i tempi R-INT restano del singolo intercettore (§4.26).

**Approssimazione dichiarata.** La condivisione è istantanea, senza latenza di comunicazione né perdite del
canale (data link, voce e C2 non modellati).

**Il dominio vale dentro una run.** Per questo `Session_Simulator` mette nella stessa componente connessa le
forze dello stesso dominio anche se non hanno nemici in comune (`_connected_components`, capitolo 6 §6.3):
senza questo, due missioni di un blocco su fronti disgiunti sarebbero risolte in run separate e non
condividerebbero nulla, mentre il blocco prima della F4b lo faceva.

*Diagramma D32 — che cosa condivide un dominio di coordinamento e che cosa resta per forza (§4.28).*

```mermaid
flowchart LR
    subgraph DOM["dominio di coordinamento: stesso lato, stesso blocco o stessa Operazione"]
        F1["forza M1 (missione)"]
        F2["forza M2 (missione)"]
    end
    DOM -->|condiviso, istantaneo| SH["ripartizione del fuoco e saturazione<br/>attesa dell'impatto<br/>lanciatori prioritari L2 e L3<br/>percezione: seen_by, identified_by, rwr_class<br/>difesa di salva"]
    F1 -.->|resta per forza| PF["tempra e soglia di rottura B(t)<br/>rapporto di forze sui propri asset<br/>disingaggio e committed<br/>ForceOutcome<br/>candidati di tiro per osservatore<br/>tempi R-INT per intercettore"]
    F2 -.-> PF
```

**Effetti misurati negli scenari** (`F4_Differenze_Scenari.md`, sezione "Dominio di coordinamento"): la fotografia
cambia in 8 esecuzioni su 328. S19AD standoff (4 missioni di 4 A-10C nello stesso blocco) torna nell'ordine di
F4a: 8-10 Maverick lanciati e Red-Line distrutta (con la ripartizione per missione erano 16 e lo Strela
sopravviveva); S20 'split' cambia in due seed solo per grandezze fini (rapporto percepito e soglia di rottura
di una missione, perché ora percepisce i nemici rilevati dalla gemella). **S7, S18 e S19 restano invariati**,
contro l'attesa del piano: in quegli scenari ogni missione aveva già rilevato da sé gli stessi nemici a ogni
valutazione (misura in `F4_Differenze_Scenari.md`), e le missioni dello stesso blocco non sparano agli stessi
bersagli.

## 4.29 Difesa di salva per dominio (F4b++, `e6f59d21`, 2026-10-11)

**Il problema.** Prima della F4b, con la forza = blocco, la scorta di un gruppo navale difendeva i trasporti
dello stesso blocco: gli intercettori erano quelli del blocco. Con scorta e trasporti in missioni distinte, la
difesa di salva "per missione" (solo gli intercettori della forza colpita) avrebbe tolto quella difesa. La F4b++
la ripristina estendendo la difesa al dominio (deviazione 8c del piano, conferma dell'utente).

**La regola.** Una salva diretta a un asset della forza X è intercettata dagli intercettori
(`salvo_interceptors`) di **qualunque forza del dominio di X**:

- `_build_domains` raccoglie in `domain_interceptors[dominio]` gli intercettori di tutte le forze del dominio
  (`:1896`) e li riordina con la chiave globale della regola F, `(rango F, id)` (`:1898-1901`): l'ordine è
  **indipendente dall'ordine di passaggio delle forze**; con un dominio di una sola forza coincide con l'ordine
  di `_interceptors_of` (§4.24);
- `_on_resolve` (`:3803-3978`) usa questa lista al posto di `state.interceptors` (`:3831-3832`);
- restano **per intercettore** e invariati: la regola L1 (`_may_intercept`, `:3765-3778`, zona e bersaglio immediato
  dell'intercettore singolo, §4.24), i tempi R-INT
  (`_in_time`, `:3935-3960`, sul rilevamento del singolo intercettore: la percezione condivisa non anticipa la
  traccia), il numero di canali, la scorta di intercettori (R3) e l'ordine di consumo;
- l'`InterceptionEvent` porta come `asset_id` l'intercettore (anche di un'altra forza) e come `force_id` la
  forza *difesa* (`:3237-3239`); `SalvoResolution.capacity` è la somma delle disponibilità degli intercettori
  del dominio (`:3191`).

**Canali condivisi solo nello stesso istante.** I canali di un intercettore valgono *per evento-salva* (§4.5).
Due forze dello stesso dominio risolte nello **stesso istante** (entro `TIME_EPS`) sono servite dagli stessi
canali: `instant_interceptions[dominio] = (istante, {forza colpita: {intercettore: canali spesi}})` registra
quelli già spesi (`:3159-3163`, `:3225-3228`) e la risoluzione di un'altra forza dello stesso dominio nello
stesso istante li sottrae (`spent`, `:3839-3844`, `:3862`). La scorta, invece, è già scalata dal consumo
dell'ombra. Le risoluzioni successive di una *stessa* forza restano a canali pieni, come prima. Verificato da un
test per mutazione: senza il contabile per istante le intercettazioni salgono da 3 a 6 con due trasporti
colpiti nello stesso istante (`test_channels_are_not_counted_twice_in_the_same_instant`).

**Limite.** La condivisione dei canali è per *istante di risoluzione*: due forze del dominio colpite a istanti
diversi ma ravvicinati (meno di `salvo_window`) ricevono ciascuna i canali pieni, come una forza sola che subisce
due eventi-salva distinti.

**Senza `coordination_of`** ogni dominio ha una sola forza: stessi intercettori, stesso ordine, nessuna
sottrazione di canali, comportamento identico (confermato dai test e dalla fotografia).

**Nessuno scenario esercita il caso**: la fotografia è identica (328 su 328 esecuzioni) e non è stata
rigenerata. Una prova fuori repository su una variante di S16, con le corvette in una missione propria e il
resto del porto nella vista residua, ha mostrato la capacità delle risoluzioni sulla vista residua salire da 0
ai canali delle corvette (il dominio funziona), ma le corvette non intercettano per la regola R-INT (non hanno il
tempo di reagire ai colpi diretti alle strutture); con R-INT spenta intercettano. Il caso è coperto da stub nel
risolutore (`TestCoordinationDomainSalvoDefence`).

*Diagramma D33 — difesa di salva per dominio e canali condivisi nello stesso istante (§4.29).*

```mermaid
flowchart TD
    A["salva su un asset della forza X, dominio D"] --> B["_on_resolve per X"]
    B --> C["intercettori = domain_interceptors di D<br/>tutte le forze di D, ordine F globale"]
    C --> E{"altre forze di D risolte<br/>nello stesso istante?"}
    E -->|si| F["canali gia' spesi per loro<br/>in quell'istante sottratti<br/>instant_interceptions"]
    E -->|no| G["canali pieni"]
    F --> H["allocazione per salva<br/>L1 zona e bersaglio immediato, R-INT tempi, canali, scorta"]
    G --> H
    H --> I["InterceptionEvent<br/>asset_id = intercettore, force_id = X"]
    I --> J["scorta scalata nell'ombra<br/>poi riapplicata da apply_engagement_result"]
```

## 4.30 Aerei a terra: postura continua degli asset senza missione e, dalla F5, dipendenza dal tempo (F4c `af2efbe6`, F5-A `e723e82a`, F5-B)

**La decisione della F4c** (utente, 2026-10-11, D1.c del piano della Missione), in due parti:

1. un **aereo senza missione è a terra**: un bersaglio di *superficie* passivo, colpibile da bombe, razzi,
   cannoni e missili aria-suolo, mai ingaggiato come minaccia aerea da SAM, AAA o caccia, che non spara mai;
2. un'**unità terrestre o navale senza missione** è in postura `Defense` *dichiarata*, con il tiro invariato:
   spara a ciò che rileva a portata, come prima (nessun ROE "hold fire"). La postura è solo un dato della vista
   (capitolo 6 §6.14): non cambia estrazioni né esiti. Dalla **F5-B** la postura di ogni asset entra nell'esito
   di sessione (`SessionOutcome.postures`, capitolo 2 §2.3 e capitolo 6 §6.15), non in `ForceOutcome`.

**La F5 (2026-10-11/12) generalizza la nozione senza cambiarne le regole.** Un aereo *con* missione è a terra
anche prima del decollo (partenza dal parcheggio o dalla pista) e, se atterra su una base vera, dopo la fine della
rotta (capitolo 6 §6.15): "a terra" non è più un insieme costante ma una funzione del tempo. Il risolutore riceve
un **`GroundedSchedule`** (capitolo 3 §3.7) invece di un insieme di id: `self.grounded` è costruito con
`GroundedSchedule.of(grounded)` (`Logic/Engagement_Resolver.py:1667-1669`), e l'iterabile di id della F4c resta
ammesso (ogni id è "sempre a terra", `ALWAYS`), quindi con quell'ingresso ogni percorso è quello di prima.

**Dove vive "a terra".** Non nell'`Aircraft` (nessuno stato nuovo, nessuna mutazione degli asset) ma nel
programma `grounded` che la sessione calcola (`Mission_Adapter.grounded_schedule`, capitolo 6 §6.15) e passa sia
allo scheduler (`schedule_contacts(grounded=...)`, capitolo 3 §3.6) sia a ogni `resolve_engagement(grounded=...)`.
Un programma vuoto è il comportamento di prima, percorso per percorso.

**Quale stato legge ciascuna regola.** Poiché lo stato cambia nel tempo, ogni regola legge lo stato *all'istante in
cui si applica* (docstring del modulo, `:255-272`):

| Regola | Istante letto | Dove |
|---|---|---|
| rilevamento come osservatore; RWR al rilevamento | punto medio della **finestra** (lo scheduler spezza le finestre a decollo e atterraggio, quindi lo stato è costante su ognuna) | `_grounded_in`, `:3012-3019`; `_detect_direction`, `:2306`, `:2370` |
| tiro | istante di tiro previsto | `_schedule_next`, `:2837` |
| classificazione verso la fire control | istante del **lancio**: una salva già partita contro un aereo che decolla nel frattempo arriva comunque con l'arma scelta al lancio (payload congelato, R4) e il danno è applicato all'impatto | `_fire_control(shooter, target, time, altitudes=None)`, `:3182-3247` |
| RWR al lancio; lanciatori L2/L3 | istante del lancio | `_on_launch`, `:3596`, `:3601-3604` |
| intercettazione | istante della risoluzione della salva | `_on_resolve`, `:3860` |
| peso di minaccia e dottrina di disingaggio (erosione e shock dei soli combattenti) | istante della valutazione | `_perceived_ratio`, `:4139-4141`; `_on_resolve`, `:3961`, `:3971` |
| `_gone` (un aereo a terra non si ritira con la sua forza) | istante corrente della run | `:3003-3010` |
| **sempre a terra** (`GroundedSchedule.always`: gli aerei senza missione) | tutta la sessione, **fin dalla costruzione della run** | `_build_forces`, `:2138`; `_interceptors_of`, `:2260`; `_schedule_next`, `:2793`; "forza aerea" in `_init_breakpoints`, `:4049` |

La distinzione ha una conseguenza voluta: un aereo a terra *solo per un tratto* è un aereo — la sua forza resta
aerea, ha la dottrina del lato, conta nel rapporto di forze quando è in volo — mentre un aereo *sempre* a terra
è escluso dalla dottrina, dai tiratori e dagli intercettori fin dall'inizio, come nella F4c.

**Che cosa cambia nel risolutore per un aereo a terra** (regole della F4c, ora tutte condizionate allo stato
dell'istante):

- **Non osserva** (`_detect_direction`, `:2306-2309`): esce prima dell'estrazione, quindi nessun consumo di RNG
  come osservatore (lo scheduler gli dà già portata `None`, ma il controllo vale anche per finestre costruite dal
  chiamante). Come **bersaglio** può essere rilevato come ogni altro, ma lo scheduler lo interroga nel modo
  `'ground'` (capitolo 3 §3.5).
- **Non spara** (`_schedule_next`, `:2793`, `:2837`) e **non intercetta** (`_interceptors_of`, `:2260`; `_on_resolve`,
  `:3186`): è passivo.
- **RWR spenta**: non percepisce chi lo illumina (`:2017`) né chi gli spara (`:2959`).
- **È un bersaglio di superficie per la fire control**: `_fire_control` (`:3182-3195`, con `_call_fire_control`, `:3197-3247`) passa
  `target_grounded=True` se la fire control lo dichiara (§4.4). Nei registri (`Fire_Control.make_registry_fire_control`)
  la chiave di efficacia è quella *esistente* di un aereo parcheggiato: il tipo d'aereo
  (`PARKED_TYPE_BY_AIR_TYPE`, `Logic/Fire_Control.py:287-297`) è tradotto in un tipo `Context.Parked_Asset_Type`
  e classificato da `get_target_classification`, oggi sempre `'Soft'` (`parked_target_class`, `:538-551`):
  nessuna classe e nessuna costante numerica nuova. Conseguenze: SAM e AAM, che hanno solo task antiaerei, sono
  esclusi dal filtro di superficie; bombe, razzi, cannoni e ASM sono candidati con la riga `'Soft'` del loro
  template; nessun filtro di quota (il bersaglio è di superficie); per un tiratore aereo la gittata delle bombe
  usa la quota *reale* del bersaglio (`position.z`, B6, §4.20).
- **Chi lo attacca è un lanciatore aria-superficie** per L2/L3 (`:2964-2967`): le difese della base lo
  prioritizzano.
- **Peso di minaccia nullo da entrambe le parti** (`_perceived_ratio`, `:4126-4141`): escluso dai nemici percepiti
  (non è una minaccia per chi lo vede) e dalla forza propria (non è forza combattente). La forza "aerea" si
  decide sui soli asset non *sempre* a terra (`_init_breakpoints`, `:4047-4052`): una base con difese e aerei
  parcheggiati è una forza di superficie.
- **Disingaggio** (§4.7): una forza di soli aerei sempre a terra non ha dottrina; in una forza mista la dottrina
  conta solo chi può ritirarsi; l'annientamento li conta tutti; se la forza disingaggia, restano bersagli (`_gone`).
- **Danno**: invariato. `Damage_Model` è indipendente dalla classe dell'asset e un `Aircraft` colpito da armi di
  superficie è danneggiato e distrutto come ogni altro asset (verificato in S21, S21R e, dalla F5-B, in S22-AIR).

**Domini di coordinamento**: invariati (la vista residua sta nel dominio del suo blocco, §4.28).

*Diagramma D34 — come il programma `grounded` (`GroundedSchedule`) attraversa scheduler, risolutore e fire control (§4.30).*

```mermaid
flowchart TD
    S["Session_Simulator<br/>aerei senza missione (sempre) e di missione<br/>(prima del decollo, dopo l'atterraggio)"] -->|grounded_schedule| G["GroundedSchedule"]
    G --> CS["schedule_contacts, grounded=<br/>bersaglio: modo ground<br/>osservatore: nessuna portata"]
    G --> ER["resolve_engagement, grounded="]
    ER --> D1["_detect_direction: nessuna estrazione<br/>come osservatore, RWR spenta"]
    ER --> D2["_schedule_next: non spara<br/>_interceptors_of: non intercetta"]
    ER --> D3["_fire_control: target_grounded=True<br/>se la fire control lo accetta"]
    D3 --> FC["chiave di superficie Soft, parked_target_class<br/>SAM e AAM esclusi, bombe razzi cannoni ASM candidati"]
    ER --> D4["_perceived_ratio: peso nullo da entrambe le parti"]
    ER --> D5["_check_doctrine: dottrina solo su chi puo' ritirarsi<br/>_gone: restano bersagli dopo il disingaggio"]
```

**Esiti misurati** (`F4_Differenze_Scenari.md`, sezione F4c; capitolo 8 §8.9): in S21 (base mista attaccata da 4
F-16C) 21 MiG-29S parcheggiati su 32 distrutti (0,66), mai sparando, mai intercettando, colpiti solo dall'arma
aria-suolo dello strike, e la base perde 4 asset su 6 ma resta `HELD` (prima della F4c l'erosione 4/6 l'avrebbe
fatta disingaggiare e gli aerei sarebbero diventati irraggiungibili); in S21R (A-10C con la fire control dei
registri) 23 su 24, con le armi della riga `'Soft'` (AGM-65D, Mk-82AIR) e mai l'AIM-9M. Due sessioni della
mini-campagna di agnosticismo (`VAL-agn` 2 e 3), in cui i 2 A-10C di Blue-CAS non avevano missione e prima
sparavano da fermi *in volo*, ora sono a terra e non sparano più: l'utente ha accettato il cambio.

**Limiti dichiarati**: un aereo a terra resta nella sua posizione registrata anche se la quota è di volo (caso
`VAL-agn`: `run_session` non fa persistere la posizione fra le sessioni, D1.d; dalla F8c la persistenza è del conduttore di campagna, capitolo 6 §6.27) — e un aereo che parte dal parcheggio è a terra
nel *primo punto della rotta, alla sua quota*: la rotta deve cominciare sulla base, il motore non la porta a terra;
nessuna fase di rullaggio (un aereo che atterra su una base vera è a terra dall'istante d'arrivo all'ultimo
punto); nessuna protezione di shelter o hangar (un aereo parcheggiato è `'Soft'` come all'aperto); gli aerei a terra
non hanno sensori né RWR e quindi non contribuiscono alla percezione della base; una fire control che non dichiara
`target_grounded` li classifica come gli altri aerei (con un warning); la potatura per blocco dello scheduler conta
ancora velocità e portata degli aerei a terra (conservativa, capitolo 3 §3.6). La F5-B ha reso il programma
dipendente dal tempo **in sessione** (aerei di missione prima del decollo e dopo l'atterraggio su una base vera); la
forma della F4c sopravvive come caso particolare (gli aerei senza missione hanno l'intervallo `ALWAYS`).

## 4.31 Fine di attività: i criteri di missione letti dal risolutore (F6-B1, `15ac3d3d`, 2026-10-12)

**La decisione** (utente, 2026-10-12, D2.a del piano): un criterio di stato della missione — **winchester**, **danno
oltre soglia**, **bersaglio distrutto**, **durata massima** — chiude l'*attività* dell'asset **senza cambiargli la
rotta**: dall'istante della fine l'asset non lancia più salve offensive, ma prosegue **passivo** sulla rotta
pianificata, resta presente, resta bersaglio. (Un criterio che invece *cambia* la rotta, il bingo e il rientro dopo il
disingaggio, è dell'orchestratore e del `Fuel_Model`: capitolo 6 §6.19-6.20.) Il risolutore **non legge la missione**:
riceve `activity_criteria`, una mappa `{asset_id: ActivityCriteria}` che la sessione costruisce dai criteri
dichiarati (`Session_Simulator._activity_plans` / `_activity_criteria`, capitolo 6 §6.18).

**`ActivityCriteria`** (`Logic/Engagement_Resolver.py:742-776`, dataclass congelato):

| Campo | Significato |
|---|---|
| `winchester_weapons` | modelli d'arma (voci della scorta per arma) il cui esaurimento chiude l'attività; scatta quando **tutti** sono a zero nello stato ombra. Vuoto = criterio non attivo |
| `damage_threshold` | frazione di salute persa oltre la quale l'asset chiude l'attività (*mission kill*); `None` = non attivo |
| `target_ids` | id degli asset bersaglio; scatta quando sono tutti distrutti. Vuoto = non attivo |
| `destroyed_targets` | `{target_id: istante}` dei bersagli già distrutti *fuori* da questa run (ingaggi già risolti, o persi per carburante a un istante noto a monte), anche futuro rispetto agli eventi della run |
| `until` | istante dal quale l'asset non lancia più, **fine nota a monte**: durata massima, winchester già all'inizio, bingo con rientro (F6-B2) e, dal G4a, disingaggio o fine di attività in un episodio precedente. Il motivo lo riporta la sessione |
| `reference_health` | salute di riferimento della soglia di danno (G4a): `None` = la salute all'ingresso nella run; in sessione la salute d'**inizio sessione**, perché il danno di episodi diversi si sommi |

**Che cosa fa il risolutore.**

- **Niente nuovi lanci dalla fine**: `_schedule_next` esce se `t_earliest >= activity_end` (`:2801-2805`) e scarta un
  tiro previsto dopo la fine (`:2336-2338`); un lancio già schedulato per un istante non anteriore alla fine è
  annullato in `_on_launch` (`:3539-3544`) e dalla *generazione* di lancio incrementata da `_end_activity` (come la
  prelazione L3, §4.24; `:2194-2207`). Le salve **già partite arrivano comunque** (payload congelato, R4).
- **Tutto il resto continua**: l'asset rileva e condivide i rilevamenti, percepisce con l'RWR, conta nel rapporto di
  forze e nella dottrina della sua forza, e **intercetta** le salve dirette al suo dominio (la difesa di salva non è
  un ingaggio offensivo: scelta dichiarata).
- **Valutazione deterministica, nessuna estrazione** (`_check_activity`, `:2655-2689`): dopo ogni lancio (`:3588-3589`)
  e ogni risoluzione di salva (`:3282-3284`), per asset in ordine di id, con la precedenza fissa **danno, winchester,
  bersaglio distrutto** (rilevante solo se scattano nello stesso istante); un asset distrutto o già a fine attività non
  è più valutato. All'avvio (`time = -inf`, `targets_only=True`, `:2082`) si valutano solo i bersagli già distrutti
  fuori dalla run: un winchester già all'inizio lo dichiara il chiamante con `until`.
- **`_activity_end_time`** (`:2625-2637`) è la prima fra la fine scattata nella run e `until`; è ciò che
  `_schedule_next` e `_on_launch` consultano. `_targets_destroyed_at` (`:2639-2653`) restituisce l'istante in cui tutti
  i bersagli sono distrutti (nella run, via `destroyed_at`, o fuori, via `destroyed_targets`), il primo dei due per
  ciascun bersaglio.
- **Esito**: le fini scattate sono in `EngagementResult.activity_ends` (`ActivityEnd(time, asset_id, reason)`, con
  `reason` in `ACTIVITY_REASONS = (damage, winchester, target_destroyed)`, `:641-644`), nell'ordine in cui sono
  scattate. Senza criteri (default) ogni percorso è quello di prima: stesse estrazioni, stessi esiti.

```mermaid
flowchart TD
    CR["ActivityCriteria per asset<br/>(dalla sessione)"] --> INIT["costruzione della run:<br/>initial_health, bersagli gia' distrutti fuori"]
    INIT --> EV["dopo ogni lancio e ogni risoluzione di salva:<br/>_check_activity"]
    EV --> D{"danno >= soglia?<br/>winchester a zero?<br/>bersagli tutti distrutti?"}
    D -->|"si, nell'ordine danno, winchester, bersaglio"| END["_end_activity:<br/>ActivityEnd registrata,<br/>lancio programmato annullato (generazione)"]
    D -->|no| EV
    END --> PASS["asset PASSIVO: nessun nuovo lancio<br/>(_schedule_next, _on_launch),<br/>salve gia' partite arrivano,<br/>resta presente, bersaglio, intercettore"]
    UP["until: fine nota a monte<br/>(durata, bingo, passivita' da episodi precedenti)"] --> PASS
```

*Diagramma D37 — come il risolutore applica la fine di attività (§4.31).*

**`Fire_Control.weapon_category(domain, model)`** (`Logic/Fire_Control.py:314-336`, F6-B1) è il piccolo contributo
del modulo di selezione dell'arma: restituisce la categoria d'arma del registro del dominio (chiave di primo livello,
per esempio `'MISSILES_AAM'`, `'CANNONS'`) che contiene il modello, o `None`. È la stessa categoria con cui la fire
control dai registri seleziona le armi (§4.16) e serve al criterio **winchester** di `EndCriteria` per individuare, fra
le voci della scorta di un asset, quelle da controllare (capitolo 6 §6.18).

**Limiti dichiarati** (docstring e `F4_Differenze_Scenari.md`, sezione F6 passo B1): nel risolutore il criterio del
bersaglio distrutto vede solo le distruzioni della propria run e degli ingaggi già risolti (ordine della coda di
sessione), non una distruzione in un ingaggio risolto *dopo*, anche se anteriore nel tempo; fine di attività
all'istante del lancio che esaurisce le armi (winchester) o della risoluzione (danno, bersaglio): nessuna latenza di
valutazione; i bersagli `POINT`/`AREA`/`ZONE` non sono rappresentabili (decisione 12 della F7a: non c'è nessun asset da distruggere,
nemmeno per una missione di fuoco su posizione della F7b) e il criterio è ignorato con un warning dalla sessione; dalla F7a
per un bersaglio `GROUP` il criterio può essere ristretto a un sottoinsieme (`Target.asset_ids`, capitolo 6 §6.18); `abort_on_threat` non è letto.

## 4.32 Regole di bersaglio di missione: lo strato T della F7a (`9f87a3ad`, decisioni dell'utente del 2026-10-18)

**La decisione.** La missione decide *chi* si ingaggia e *con che arma*. Il piano di intervento è
`Analysis/Document/Proposta_F7_Bersagli_Filtro_Armi.md` (§2 e §5): due strati con interruttori indipendenti
(`Session_Simulator.F7_WEAPON_POLICY` e `F7_TARGET_RULES`, capitolo 6 §6.22). Questa sezione è lo **strato T**, l'unico che
vive nel risolutore (lo strato W, la politica d'armi per tipo di missione, è un involucro della `fire_control`: §4.33).
Il risolutore **non legge la `Mission`**: riceve `target_rules` (`{asset_id: TargetRules}`), una struttura per asset come
`ActivityCriteria` (§4.31), che la sessione costruisce dalle regole e dal bersaglio *dichiarati* della missione
(`Mission_Adapter.target_rules`, capitolo 6 §6.22) **solo** per gli asset la cui missione dichiara una ROE diversa da
`weapon_free` o armi designate. Senza regole (mappa vuota, il default) ogni percorso è quello di prima: stesse chiamate alla
fire control, stesse estrazioni, stessi esiti.

**`TargetRules`** (`Logic/Engagement_Resolver.py:802-869`, dataclass immutabile; gli insiemi di id sono validati da `_id_set`,
`:788-799`):

| Campo | Significato |
|---|---|
| `roe` | una delle ROE (`ROE_LEVELS`, `:652-657`): `weapon_free` (default), `priority_designated`, `only_designated`, `return_fire`, `weapon_hold`. Sono gli stessi *valori* di `Command.Mission_Types.AIR_ROE`/`SURFACE_ROE`, ripetuti come stringhe perché il risolutore non importa `Command` (come `ACTIVITY_*`); un test ne verifica l'uguaglianza |
| `designated_ids` | id degli asset **nemici** designati dalla missione (bersaglio `ASSET` o `GROUP`, già filtrati per lato dalla sessione) |
| `designated_area` | `(x, y, raggio)` [m] orizzontali dell'area designata (bersaglio `POINT`/`AREA`/`ZONE`); il raggio è quello *efficace* (v. capitolo 6 §6.22); `None` = nessuna area |
| `designated_weapons` | modelli d'arma designati (v. sotto) |
| `air_self_defence` | l'esenzione d'autodifesa aerea di `only_designated`: vale per i tipi di missione aerea la cui politica d'armi dà alla classe aria la regola `self_defence`: le missioni aria-suolo (CAS, Strike, Pinpoint_Strike, SEAD, Anti_Ship) **e** Recon, AWACS, Tanker, Transport (tabella di §4.33, `Context/Context.py:662-680`; `Logic/Mission_Adapter.py:1991-1992`); **non** CAP, Fighter_Sweep, Intercept, Escort (regola `any`), né terra e mare (politica `None`) (*corretto il 2026-11-20; la frase originale, «vale per le missioni aria-suolo», taceva Recon, AWACS, Tanker e Transport*) |
| `known_hostile_ids` | asset che hanno già lanciato contro il dominio di coordinamento del tiratore in episodi precedenti della sessione (memoria di `return_fire`) |
| `attack_point` | `(x, y, z)` [m] del punto `ATTACK` della missione sulla rotta *dell'asset* (con l'offset di formazione), per la fine dell'attacco di `priority_designated`; `None` = nessun punto `ATTACK` |
| `known_destroyed_ids` | designati già distrutti negli episodi precedenti (fine dell'attacco per distruzione) |

**Dove si applica.** `_fire_control` (`:3182-3195`) chiama `_call_fire_control` (§4.4) e poi `apply_target_rules`
(`:885-924`) sulla risposta. Poiché ogni punto in cui il risolutore interroga la fire control passa da `_fire_control` — la
scelta del bersaglio in `_schedule_next`, il controllo di portata `_in_range_at` (§4.17), la prelazione L2/L3 (§4.24) — la
regola vale ovunque, nello stesso punto dei filtri della fire control. `apply_target_rules` è una **funzione pura**
(`rules`, `result`, e quattro booleani: `designated`, `hostile`, `air_target`, `after_attack`): restituisce `None` (il tiratore
non ingaggia), `result` stesso se tutte le opzioni restano, oppure la tupla delle opzioni tenute nello stesso ordine.

**Designato.** `_is_designated` (`:3021-3036`): il bersaglio è fra gli id designati, oppure — con un'area — la sua posizione
orizzontale all'istante del tiro è entro il raggio efficace (`designated_area`); posizione ignota = non designato. Un
bersaglio non *rilevato* dal tiratore non è un candidato: **la designazione non dà rilevamento** (nessun cueing, come per
il resto del modulo, capitolo 9 §9.1).

**Le cinque ROE** (`apply_target_rules`, `rules_defer`):

| ROE | Effetto |
|---|---|
| `weapon_free` | nessuna restrizione (sulle ROE; le armi designate si applicano comunque, v. sotto) |
| `weapon_hold` | nessun tiro: `None` per ogni coppia (le *intercettazioni* di salva restano: `_on_resolve` non interroga la fire control, è un atto difensivo) |
| `return_fire` | solo contro tiratori **ostili**: quelli che hanno già lanciato una salva contro il dominio di coordinamento del tiratore (`hostile_by_domain`, aggiornato in `_on_launch` a `:3582-3584`, o `known_hostile_ids` degli episodi precedenti). Contro un non ostile il candidato è *rimandato* (sotto) |
| `only_designated` | solo i designati; **esenzione** dell'autodifesa aria-aria: un aereo nemico in volo si ingaggia anche se non designato, se `air_self_defence` |
| `priority_designated` (solo aerei) | due fasi (sotto); i bersagli aerei (autodifesa e combattimento aria-aria) non cambiano |

Le ROE valide per dominio sono in `Command/Mission_Types.py:247-251`: l'aria ha tutte e cinque, **terra e mare solo
`weapon_free`, `return_fire`, `weapon_hold`**. `only_designated` e `priority_designated` sono quindi, di fatto, ROE di
missioni aeree; `return_fire` e `weapon_hold` funzionano identiche in qualunque dominio (il risolutore non conosce il dominio
della missione).

**`priority_designated` a due fasi** (correzione dell'utente del 2026-10-18; diagramma D44):

- **Avvicinamento** (prima della fine dell'attacco): nessun tiro sulle opportunità di *superficie*, anche se rilevate — un
  aereo che sorvola una colonna andando al bersaglio non spara, non consuma armi e carburante d'ingaggio né apre un episodio;
  il designato si ingaggia quando è rilevato e a portata.
- **Dopo l'attacco**: le opportunità sono ammesse con le armi residue (le armi designate restano riservate, v. sotto); il
  designato ha la **precedenza** (`_designated_first`, `:3108-3120`, applicata a `:2863`: `pool = priority or
  self._designated_first(shooter, viable) or viable`, cioè dopo la priorità L2 e prima del round-robin) **solo se è rilevato
  e a portata**; altrimenti si spara alle opportunità (non si resta in attesa).
- **Fine dell'attacco** (`_attack_over`, `:3084-3091`): il designato distrutto (`_designated_destroyed`, `:3071-3082`: *tutti*
  gli id designati distrutti, nella run o in `known_destroyed_ids`) **oppure** l'aereo ha *effettivamente* raggiunto e superato
  il punto `ATTACK` lungo i suoi tratti **reali** (`_attack_pass_time`, `:3044-3069`): attese, ritardi e ri-pianificazioni
  compresi, non l'ETA pianificata. L'istante è la fine dell'ultimo tratto fermo sul punto dopo l'arrivo; il tratto "finisce
  sul punto" se dista al più `ATTACK_POINT_TOLERANCE_M = 1,0` m (`:648`, rumore di arrotondamento delle coordinate, *non* un
  margine fisico). Senza punto `ATTACK`, o con un punto mai raggiunto sui tratti reali (aereo ri-pianificato prima, tratti
  troncati), **l'attacco non finisce mai**: l'aereo resta in avvicinamento (comportamento conservativo, dichiarato). Il
  risultato è memoizzato per run (`attack_pass`, `:1954`).

**Armi designate** (`designated_weapons`, in `apply_target_rules`): sul bersaglio designato si tengono **solo** le opzioni con
un'arma designata, *nessun ripiego* (esaurite quelle, il tiratore non ingaggia il designato); su un bersaglio non designato
le armi designate sono **riservate**, cioè escluse, sotto qualunque ROE. Il filtro agisce sulla sequenza di `ShotSpec` della
fire control (le opzioni in ordine di preferenza): se ne restano tutte, `result` è lo stesso oggetto; se nessuna, `None`.

**Candidati rimandati, non esauriti.** Un `None` della fire control segna il candidato `exhausted` per la finestra (§4.17):
giusto per ciò che non cambia (arma inadatta, `weapon_hold`, designazione fissa). Ma due esclusioni dipendono dal **tempo**:
`return_fire` contro un non ostile (che può diventare ostile) e `priority_designated` in avvicinamento contro un'opportunità
di superficie (che sarà ammessa dopo l'attacco). Per queste `_schedule_next` consulta `_is_deferred` (`:3093-3106`, a `:2844`)
*prima* di chiamare la fire control: il candidato è escluso dalla scelta ma **non** marcato `exhausted`, e il tiratore è
riesaminato da un evento `_WAKE` (tipo 4, `:667`; nessuna estrazione RNG) nei tre casi seguenti:

1. **un nuovo ostile** lancia contro il suo dominio (`_react_to_hostile`, `:3122-3144`, chiamata da `_on_launch` a
   `:2969-2970`): dopo il `refire_interval` del tiratore, il tempo di valutare la minaccia come nella reazione L3; solo per i
   `return_fire` del dominio colpito che hanno il lanciatore fra i candidati non esauriti, e non per chi ha già un lancio
   programmato o una ridecisione pendente (lo riesaminerà dopo il lancio);
2. **l'istante di passaggio sul punto `ATTACK`** (`_schedule_phase_wakes`, `:3146-3158`, a inizio run, dopo il primo
   `_schedule_next` di ogni tiratore, `:4244`);
3. **la distruzione del designato** (`_wake_after_destruction`, `:3160-3169`, a fine risoluzione di salva `:3954-3955`, una
   volta per tiratore).

`_on_wake` (`:3171-3180`) non tocca i lanci già programmati: richiama `_schedule_next(tiratore, istante)`.

*Diagramma D43 — come `_fire_control` e `_schedule_next` applicano le regole di bersaglio.*

```mermaid
flowchart TD
    S["_schedule_next: per ogni candidato del tiratore"] --> DF{"_is_deferred?<br/>return_fire contro non ostile,<br/>o priority_designated in avvicinamento<br/>contro opportunita' di superficie"}
    DF -->|si| SKIP["candidato escluso dalla scelta,<br/>NON esaurito: lo risveglia un _WAKE"]
    DF -->|no| POOL["pool: priorita' L2, poi _designated_first<br/>(solo priority_designated, designato a portata), poi tutti"]
    POOL --> FC["_fire_control: _call_fire_control<br/>poi apply_target_rules"]
    FC --> H{"weapon_hold, o only_designated<br/>su un non designato<br/>(salvo autodifesa aerea)?"}
    H -->|si| NONE["None: candidato esaurito per la finestra"]
    H -->|no| W{"armi designate dichiarate?"}
    W -->|no| OUT["risposta della fire control invariata"]
    W -->|si| DES{"bersaglio designato?"}
    DES -->|si| K1["tiene solo le armi designate"]
    DES -->|no| K2["tiene solo le armi NON designate"]
    K1 --> EMPTY{"nessuna opzione?"}
    K2 --> EMPTY
    EMPTY -->|si| NONE
    EMPTY -->|no| OUT2["sequenza ristretta, stesso ordine"]
```

*Diagramma D44 — le due fasi di `priority_designated`.*

```mermaid
stateDiagram-v2
    [*] --> Avvicinamento
    Avvicinamento --> DopoAttacco: punto ATTACK raggiunto e superato sui tratti reali
    Avvicinamento --> DopoAttacco: tutti i designati per id distrutti
    note right of Avvicinamento
        Opportunita' di superficie rimandate
        (nessun tiro, nessuna arma consumata);
        designato se rilevato e a portata;
        bersagli aerei invariati.
        Senza punto ATTACK la fase non finisce.
    end note
    note right of DopoAttacco
        Opportunita' ammesse con le armi residue
        (le armi designate restano riservate);
        precedenza al designato solo se rilevato
        e a portata (dopo la priorita' L2).
    end note
```

*Diagramma D45 — `return_fire`: il tiratore attende un ostile e ne è risvegliato.*

```mermaid
sequenceDiagram
    participant Q as coda heapq
    participant RUN as _EngagementRun
    participant B as tiratore return_fire
    participant R as lanciatore avversario

    RUN->>B: _schedule_next: il candidato R non e' ostile, _is_deferred
    Note over B: nessun lancio, candidato non esaurito
    R->>RUN: _on_launch: salva contro il dominio di B
    RUN->>RUN: hostile_by_domain[dominio di B] aggiunge R
    RUN->>RUN: _react_to_hostile (R e' nuovo)
    RUN->>Q: push(t + refire_interval di B, _WAKE, B)
    Q->>RUN: pop _WAKE, _on_wake(B)
    RUN->>B: _schedule_next(B, t): R e' ostile, ammesso
    RUN->>Q: push(t_fire, LANCIO, B, payload congelato)
```

**Memoria degli episodi.** Il risolutore non ricorda nulla fra una run e l'altra: sono gli *ingressi* a portare la storia.
`known_hostile_ids` e `known_destroyed_ids` li ricava la sessione prima di ogni episodio (capitolo 6 §6.22); dentro la stessa run
il risolutore tiene `hostile_by_domain` (`:1951`) e reagisce al lancio di un nuovo ostile come descritto sopra.

**Limiti dichiarati.**

- **Designazione geometrica valutata alla prima decisione** (limite dichiarato, non implementato per decisione dell'utente del
  2026-10-18): l'appartenenza all'area è valutata alla prima decisione sulla coppia; un bersaglio fuori area a quell'istante è
  escluso come un `None` della fire control (candidato esaurito per la finestra) anche se poi entra nell'area.
- La fine dell'attacco per **distruzione** vale solo per i designati *per id* (`designated_ids`), non per quelli geometrici
  (area).
- La priorità è **solo locale** (per tiratore): nessuna coordinazione fra i tiratori della stessa missione.
- `weapon_free` con armi designate resta una regola: le armi designate sono riservate sui non designati anche con la ROE di
  default.
- Nessuna estrazione RNG nuova (§4.11); un filtro che cambia una scelta sposta però le estrazioni di danno successive dello
  stesso ingaggio.

## 4.33 Politica d'armi per tipo di missione: lo strato W della F7a (`restrict_by_policy`)

**Che cos'è.** Una restrizione delle *armi* (non dei bersagli) in base al **tipo di missione** e alla **classe del
bersaglio**: un CAP non bombarda, una SEAD spara solo missili antiradar sulla difesa aerea, una Strike non mitraglia le navi.
Sta **fuori** dal risolutore, in `Logic/Fire_Control.py`, come *involucro puro* della `fire_control`: il risolutore riceve una
fire control che restituisce meno opzioni e non sa perché (diagramma D46). Il docstring del modulo ne è la fonte
(`Logic/Fire_Control.py:147-158`).

**La tabella.** `Context.MISSION_WEAPON_POLICY` (`Context/Context.py:662-683`, F7a; funzione di lettura
`mission_weapon_policy(domain, mission_type)`, `:686-700`) associa a ogni tipo di missione **aerea** una regola per ciascuna
*classe di bersaglio* (`TARGET_CLASSES`, `:634-638`: `air`, `air_defence`, `ship`, `surface`). Una regola è `any` (tutte le
armi), `self_defence` (tutte le armi, ma solo se il loadout dell'asset ha `self_escort_capability`, altrimenti nessuna),
oppure un **insieme di task d'arma** dei registri (`Aircraft_Weapon_Data`: `Strike`, `CAS`, `SEAD`, `Anti_Ship`,
`Pinpoint_Strike`, `A2A`); una classe **assente** vuol dire "non ingaggiabile". **Terra e mare hanno `None`**: nessun vincolo
d'arma nella F7a (valgono solo le ROE); le chiavi `'ground'` e `'sea'` sono presenti per una tabella futura (`Fire_Support`,
`Shore_Bombardment`).

| Tipo di missione aerea | contro aereo | contro difesa aerea | contro nave | contro altra superficie |
|---|---|---|---|---|
| CAP, Fighter_Sweep, Intercept, Escort | qualunque arma | — | — | — |
| Recon, AWACS, Tanker, Transport | autodifesa | — | — | — |
| CAS | autodifesa | task `CAS` o `Strike` | task `CAS` o `Strike` | task `CAS` o `Strike` |
| Strike | autodifesa | task `Strike` | task `Strike` | task `Strike` |
| Pinpoint_Strike | autodifesa | task `Pinpoint_Strike` o `Strike` | idem | idem |
| SEAD | autodifesa | task `SEAD` | — | — |
| Anti_Ship | autodifesa | — | task `Anti_Ship` | — |

(I 13 tipi aerei di `Context.MISSION_TYPES['air']` sono tutti coperti, verificato sul codice.) **La tabella è una SCELTA DI
PROGETTO, non un dato tarato**, confermata dall'utente il 2026-10-18 riga per riga: il vocabolario dei task d'arma non
coincide con quello dei tipi di missione (l'AGM-65D non ha il task `CAS`), perciò la CAS ammette `{CAS, Strike}`; il Maverick
sulla CAS lo impone l'arma *designata* (`MissionAsset.weapons`, §4.32), non questa tabella.

**Le classi di bersaglio.** `Fire_Control.target_class(target, grounded=False)` (`Logic/Fire_Control.py:593-611`) legge il tipo
da `type(target).__name__`, come il resto del modulo: `air` = aereo in volo; `ship` = `Ship`; `air_defence` = `Vehicle` con
`isSAM`, `isAAA` o `isEWR` (le navi con SAM restano `ship`); `surface` = ogni altro bersaglio di superficie, **compresi gli aerei
a terra** (`grounded` True, F4c, §4.30). `weapon_tasks(domain, model)` (`:359-371`) restituisce i task del modello nel registro
del dominio di missione (`'air'|'ground'|'sea'`), `None` se il modello non è a registro (arma non modellata, per esempio
`test:*`), insieme vuoto se è a registro senza elenco `task` valido.

**`WeaponPolicy`** (`:989-1031`, dataclass immutabile: `mission_id`, `domain`, `rules` come mappa immutabile, `self_escort`) e il
suo metodo `allows(weapon, target_class_name)` (`:1008-1031`), nell'ordine: arma assente dai registri → **`True`**, nessun vincolo
(stessa politica "non modellato = nessun vincolo" di munizioni e carburante); classe senza regola → `False`; `any` → `True`;
`self_defence` → `self_escort`; insieme di task → intersezione non vuota con i task dell'arma.

**`restrict_by_policy(fire_control, policy_of)`** (`:1034-1110`) è l'involucro. `policy_of` è `{asset_id: WeaponPolicy}`:
- tiratore **senza** politica → il risultato della base, lo *stesso oggetto*;
- altrimenti le opzioni della base (`None`, una `ShotSpec` o una sequenza) sono filtrate con
  `policy.allows(spec.weapon, target_class(target, grounded))`: tutte tenute → lo stesso oggetto della base (memoizzazione e
  identità invariate); nessuna → `None`; alcune → la tupla delle tenute, nello stesso ordine; una risposta non valida della base
  passa tale e quale (la rifiuta il risolutore);
- la firma dell'involucro dichiara `target_grounded` **solo se la base lo dichiara**
  (`Engagement_Resolver.accepts_target_grounded`, `:1861-1863`, su `accepts_keyword`, `:1839-1858`), così l'introspezione del risolutore resta la stessa, e
  inoltra `target_grounded=True` alla base solo quando il risolutore lo passa; `TypeError` se `fire_control` non è chiamabile o
  `policy_of` non è una mappa.

*Diagramma D46 — `WeaponPolicy.allows`: una opzione d'arma contro una classe di bersaglio.*

```mermaid
flowchart TD
    A["opzione (arma, classe del bersaglio)"] --> T{"arma a registro?<br/>weapon_tasks non e' None"}
    T -->|no| YES["ammessa: nessun vincolo"]
    T -->|si| R{"regola per la classe?"}
    R -->|nessuna| NO["esclusa: classe non ingaggiabile"]
    R -->|any| YES
    R -->|self_defence| S{"loadout con self_escort_capability?"}
    S -->|si| YES
    S -->|no| NO
    R -->|insieme di task| X{"task dell'arma e regola<br/>hanno un elemento in comune?"}
    X -->|si| YES
    X -->|no| NO
```

**Chi riceve la politica.** `Mission_Adapter.weapon_policies(missions, assets)` (capitolo 6 §6.22) costruisce una `WeaponPolicy`
per ogni asset delle missioni **aeree**; `self_escort` viene dal loadout *assegnato* dell'aereo
(`AIRCRAFT_LOADOUTS[modello][loadout]['self_escort_capability']`), `False` se manca. `run_session` avvolge la fire control con
`restrict_by_policy` **prima di ogni suo uso** (tutti gli episodi e la ri-pianificazione). A `_check_missions` il loadout che la
missione dichiara per un asset deve coincidere con `assigned_loadout` dell'aereo (`ValueError`), perché il motore usa il
secondo e la politica deve leggere lo stesso loadout della missione.

**Correzione dati A-10C (`3cbb4226`, decisione 8 della F7, 2026-10-18).** I 5 loadout dell'A-10C II con AIM-9M avevano
`self_escort_capability = False` (un dato incoerente: portano un missile aria-aria); la F7a li lasciò com'erano. L'utente li ha
corretti a `True` in `Asset/Aircraft_Loadouts.py` (il loadout "Low Level Bomb Run", senza AIM-9, resta `False`); nessun cambio di
codice. Effetto verificato: **4 esecuzioni** della fotografia cambiate, tutte `S28-CLASS/*/self_defence` (l'A-10C in CAS ora
tira l'AIM-9M ai MiG, prima non tirava mai), 966 identiche (capitolo 8 §8.11).

**Limiti dichiarati.** Terra e mare senza restrizioni d'arma; un'arma *sempre* esclusa da una politica non si esaurisce mai,
quindi non fa scattare il criterio `winchester` (capitolo 6 §6.18); la tabella non distingue fra una missione CAS contro un
carro e contro una nave; il caso negativo dell'autodifesa (loadout senza capacità) è provato con un loadout di test nei test
unitari, non negli scenari (nessun loadout reale lo esercita dopo la correzione A-10C).

## 4.34 Arma per il fuoco su posizione: `area_fire_weapon` e `area_fire_pk` (F7b, `dcedc541`)

Il fuoco su posizione (capitolo 6 §6.23) **non passa dalla `fire_control` iniettata** né dal risolutore: non c'è un bersaglio
rilevato. Usa due funzioni di `Logic/Fire_Control.py`, che leggono gli stessi registri (docstring: `:170-181`).

- **`AREA_FIRE_TASKS = {'Artillery', 'Naval_Gunfire_Support', 'Land_Attack'}`** (`:1118`): i task d'arma dei registri che
  identificano il fuoco indiretto su una posizione (artiglieria di terra in `Ground_Weapon_Data`; fuoco navale d'appoggio e
  attacco a terra in `Ship_Weapon_Data`). Le armi di kind `missile` sono **escluse** (decisione 15e): il fuoco su posizione di un
  missile, intercettabile e guidato, non è modellato.
- **`AreaWeapon`** (`:1121-1139`, dataclass immutabile): `model`, `caliber_mm` (dal registro, `None` se non dichiarato o non
  positivo), `max_range_m` (la maggiore fra tiro diretto e indiretto per le armi terrestri, `_range_m`, `:417-430`; `None` = nessun
  vincolo), `time_of_flight`, `stock_per_round` e `entry` (il record candidato `_Weapon`, per le righe d'efficacia).
- **`area_fire_weapon(shooter, distance_m, weapon=None, stock_of=None)`** (`:1142-1184`): solo tiratori `Vehicle` e `Ship` (un
  aereo non spara su posizione nella F7b, decisione 15a). Fra le armi candidate (stesso ordine di `_candidate_weapons`,
  `:458-521`) esclusi i `missile`: con `weapon` dichiarata (`params['weapon']` dell'azione) **solo quel modello**, qualunque siano i
  suoi task; altrimenti la prima con almeno un task in `AREA_FIRE_TASKS`. Fra queste la prima la cui portata copre `distance_m`
  (nessun vincolo se il registro non la dichiara) e, se `stock_of` è dato (`modello -> unità | None`, `Mobile.stock_of`), con
  scorta per almeno un colpo. Senza `stock_of` la scorta non è considerata (la sessione lo usa per stimare l'istante d'impatto che
  *ordina* l'evento). `time_of_flight` e `stock_per_round` sono quelli di `shot_spec_for` (`:745-790`, §4.16: tempo di volo =
  `ENGAGEMENT_RANGE_FRACTION` x portata / velocità; un'arma a tiro lento ha `stock_per_round = 1`).
- **`area_fire_pk(weapon, target, grounded=False)`** (`:1187-1206`): la `destroy_capacity` della riga del template per la
  classe del bersaglio, con la stessa catena `target_key` / `_cell` della fire control (§4.16); `None` se il bersaglio non è
  classificabile, non ha riga, ha Pk (accuracy x destroy_capacity) nulla, **oppure è un aereo in volo** (un impatto al suolo non
  lo colpisce). Un aereo a terra è un bersaglio di superficie, come nella fire control.

*Esempio verificato sul registro* (non un numero tarato): la 2S19-Msta ha l'arma `2A64-152mm` (task `Artillery`, portata
indiretta 24 700 m, velocità alla volata 810 m/s, calibro 152 mm, cadenza 8 colpi/min): `area_fire_weapon` la sceglie a 14,5 km,
con tempo di volo 0,5 x 24 700 / 810 = **15,2 s** e `stock_per_round = 1`; la sua scorta è 50 colpi (`Vehicle_Data`).

```mermaid
classDiagram
    class TargetRules {
        +str roe
        +frozenset designated_ids
        +tuple designated_area
        +frozenset designated_weapons
        +bool air_self_defence
        +frozenset known_hostile_ids
        +tuple attack_point
        +frozenset known_destroyed_ids
    }
    class WeaponPolicy {
        +str mission_id
        +str domain
        +Mapping rules
        +bool self_escort
        +allows(weapon, target_class_name) bool
    }
    class AreaWeapon {
        +str model
        +float caliber_mm
        +float max_range_m
        +float time_of_flight
        +int stock_per_round
    }
    class resolve_engagement {
        <<risolutore>>
    }
    class restrict_by_policy {
        <<involucro della fire_control>>
    }
    class Area_Fire {
        <<Logic/Area_Fire>>
    }
    resolve_engagement ..> TargetRules : target_rules, strato T
    restrict_by_policy ..> WeaponPolicy : policy_of, strato W
    Area_Fire ..> AreaWeapon : area_fire_weapon
```

*Diagramma D47 — i tipi nuovi della F7 e chi li consuma (§4.32-4.34).*

## 4.35 Rilevamento per passaggio nella portata propria (FP, 2026-11-11; senza interruttore dal 2026-11-13)

Documenti: `Analysis/Document/Proposta_Finestre_Per_Passaggio_Portata_Propria.md` (decisioni FP-1..FP-10 dell'utente, 2026-11-07/08) e `Proposta_FP_Pulizia_Interruttore.md` (eliminazione dell'interruttore).
Commit: `c1f39787` (blocco 1A), `fb1dc1f7` (1B, passaggi e `pass_rng`), `770cdb2b` (1C, R-INT), `a22b3930` (1D, cablaggio in sessione), `f97f2738` (blocco 2, scenario S33); regola **accesa** il 2026-11-12 (`28df28b8`) e
**senza interruttore** dalla pulizia (`2c89ca88`, testi `a389cadb`): la costante `FP_PER_PASS_DETECTION` **non esiste più** nel codice, né i rami `pass_rng is None`.

**La regola dell'utente (2026-11-06, vincolante).** Per una coppia di asset nemici il rilevamento di un osservatore si valuta **per singolo passaggio del bersaglio nel volume di rilevamento proprio dell'osservatore**,
indipendentemente dalla finestra dell'altro asset. Se il bersaglio esce e rientra nel volume dell'osservatore sono **due passaggi distinti**, ciascuno con la sua permanenza, la sua estrazione di rilevamento e (se
differente) la sua finestra d'ingaggio; **mai la somma delle permanenze**. **Il difetto che la regola corregge.** Una `ContactWindow` ha il suo intervallo `[t_start, t_end]` sulla portata **maggiore** delle due parti
(`Logic/Contact_Scheduler.py:197-240`, §3.5). L'osservatore con la portata **minore** (tipicamente un SAM o un'AAA contro un aereo con radar a lungo raggio) può vedere il bersaglio entrare nel proprio volume, uscirne e
rientrare **dentro la stessa finestra**: prima della FP il risolutore faceva comunque **una sola estrazione per finestra e direzione**, con la distanza minima dell'intera finestra, e il candidato al tiro valeva fino alla
fine della finestra (cioè anche dopo l'uscita dal volume dell'osservatore). La sonda P-0 (2026-11-07) non trovò nessuna direzione con più passaggi nelle 1009 esecuzioni della fotografia di allora (il caso nasce solo da
rotte con virate: un tratto rettilineo attraversa al più una volta un volume convesso), ma trovò **44 esecuzioni** in cui il candidato valeva oltre l'uscita dal volume, cambiate poi dalla regola (v. sotto e §8.14).

**Termini.** *Finestra* = la `ContactWindow` (portata maggiore). *Passaggio* = intervallo continuo in cui il bersaglio è entro la portata **propria** dell'osservatore, dopo l'unione di FP-10. *Passaggio unito* = due o più intervalli
consecutivi separati da un'uscita non più lunga del `dwell_time_s` del sensore, trattati come uno solo (dall'inizio del primo alla fine dell'ultimo). *Finestra d'ingaggio* = l'intervallo di validità del candidato al tiro
(`_Candidate.t_end`, §4.10).

### Come si calcolano i passaggi

Tutto dai tratti di rotta (`Leg`) di entrambi gli asset, nel risolutore (decisione FP-1 = B-R: né lo scheduler né la finestra cambiano). Le funzioni, in ordine di chiamata:

| Funzione | Riga | Cosa fa |
|---|---|---|
| `_EngagementRun._dwell_of(window, observer, target)` | `:2493` | Periodo di rivisita [s] del sensore dell'osservatore contro il bersaglio, o `None`: senza lettore (`dwell_time_for` `None`, cioè interruttore D-5 spento in sessione) o senza dato. Il modo di rilevamento è `GROUNDED_DETECTION_MODE` se il bersaglio è a terra, altrimenti `detection_mode_for(target.asset)`. Il valore passa da `_check_dwell` (`:1201`: `None` o 0 → `None`; `TypeError`/`ValueError` per valori non validi). |
| `_EngagementRun._own_intervals(observer_id, target_id, own_range, radius=None)` | `:2476` | Intervalli in cui il bersaglio è nella **sfera di raggio `own_range`** (o `radius`, il raggio estratto, per l'istante di rilevamento) centrata sull'osservatore: `Contact_Scheduler.range_intervals` sui tratti. `None` se manca il tratto di uno dei due. È l'**unico punto di chiamata del volume proprio** nel risolutore (decisione VA-6 (a)): un volume di rilevamento diverso dalla sfera si sostituisce qui senza toccare la logica dei passaggi (deve restare contenuto nella sfera di raggio `own_range`, perché le finestre dello scheduler sono costruite su quella). |
| `_join_passes(intervals, max_gap)` (funzione di modulo) | `:1319` | Unione FP-10: due intervalli consecutivi con `inizio_successivo − fine_precedente <= max_gap + TIME_EPS` (l'uguaglianza unisce) diventano uno. `max_gap` `None` = nessuna unione. |
| `_EngagementRun._own_passes(window, observer_id, target_id, own_range, dwell=None)` | `:2504` | Lista ordinata di `(lo, hi, start, end)`: `(start, end)` è il passaggio (unito) che **tocca** la finestra, `[lo, hi]` lo stesso ritagliato alla finestra. `None` senza i tratti di entrambi (ripiego). |

### Che cosa fa `_detect_direction` (`:2301-2384`)

Chiamata due volte per finestra (a→b poi b→a) da `_detect` (`:2280`), nell'ordine canonico delle finestre. Dopo le due uscite senza estrazione (portata assente o non positiva; osservatore a terra, `:2303-2309`),
legge il fattore ambientale (`:2314`) e il `dwell` (`:2319`), poi `passes = self._own_passes(...)` (`:2325`):

| Caso | Che cosa succede | Estrazioni |
|---|---|---|
| `passes is None` (manca un tratto: chiamata diretta senza `legs`) | **ripiego senza tratti**: l'estrazione unica di prima, con distanza minima della finestra, candidato fino a `t_end`, permanenza D-5 da `_exposure_time` (`:2462`, solo con `dwell`); i passaggi della coppia **non** sono registrati | una, da `rng` |
| nessun passaggio tocca la finestra (lista vuota) | permanenza D-5 **0** (`pass_exposure = 0.0`, `:2337`, FP-6: prima la dava `_exposure_time`, sempre 0 con i tratti); l'estrazione e la Pd sono quelle della finestra (distanza minima oltre la portata propria: Pd 0) | una, da `rng` |
| **un** passaggio | permanenza D-5 = `min(end, window.t_end) − start`, **non** tagliata all'inizio della finestra (`:2342`); **FP-3 (a)** (sotto): se `other_range` è definita e positiva e `own_range < other_range`, il candidato vale fino a `hi`, la fine del passaggio (`:2344-2348`); `Detection` senza `pass_index` | una, da `rng` |
| **due o più** passaggi | delega a `_detect_passes` (`:2332-2334`) e **esce** | una per passaggio |

In tutti i casi con i tratti i passaggi della coppia sono registrati in `own_passes_of[(osservatore, bersaglio)]` (`:2329-2330`): serviranno a R-INT (FP-5 (d), §4.26). Con un passaggio solo la distanza minima della finestra coincide con quella del
passaggio: se il bersaglio entra mai nel volume proprio, il massimo avvicinamento dell'intera finestra cade dentro quell'unico passaggio.

### Un'estrazione per passaggio: `_detect_passes` (`:2550-2604`)

Per ogni passaggio `(lo, hi, start, end)`, nell'ordine di tempo (indice 0, 1, …):

1. **Controllo**: se `self.pass_rng is None` solleva `ValueError` (`:2560-2562`) **prima di ogni estrazione**: è un errore di chiamata, non un ripiego (decisione U-2 della pulizia). La direzione non estrae nulla.
2. **Permanenza D-5 del proprio passaggio** (FP-6 = (a)): con `dwell` non `None`, `exposure = max(0, min(end, window.t_end) − start)` e `pass_factor = factor × dwell_factor(exposure, dwell)` (`:2569-2573`); mai la somma delle permanenze.
3. **Estrazione** (`:2575`): il passaggio **0** estrae da `self.rng` (lo stream dell'ingaggio, nella posizione dell'estrazione unica di prima); i passaggi **dal secondo in poi** estraggono da `self.pass_rng` (decisione FP-2 = O3).
4. **Distanza del passaggio** (FP-4 = (a)): `_pass_cpa(window, osservatore, bersaglio, lo, hi)` (`:2528-2538`) ricalcola il CPA sui tratti ritagliati a `[lo, hi]` (`clamp_legs` + `closest_point_of_approach`): `(t_cpa, distanza)`; per un passaggio unito
   il massimo avvicinamento dell'unione. Se il CPA non è calcolabile (non atteso) ricade su quello della finestra, con un `logger.debug`.
5. **Pd e rilevamento**: `probability = detection_probability(distanza, own_range, pass_factor)` se la distanza è entro la portata, altrimenti 0; `detected = draw < probability`. Se rileva: `detection_radius` e
   `_pass_detection_time` (`:2540-2548`: primo istante, **dentro il passaggio**, in cui la distanza scende sotto il raggio estratto, via `_own_intervals(..., radius)`; ripiego il CPA del passaggio), poi percezione
   (`_perceive`, `identified_by`, RWR) come in `_detect_direction`.
6. **FP-3 (a): fine del tiro all'uscita dal volume** (`:2594-2598`): il candidato nasce se `t_ready <= hi + TIME_EPS` ed è valido **fino a `hi`**, la fine del passaggio ritagliata alla finestra: all'uscita dal volume proprio la traccia è persa;
   al rientro serve un nuovo rilevamento (il passaggio successivo). Le salve **già lanciate** non cambiano: arrivano comunque (R4). Il candidato porta `t_cpa` e `distance_cpa` **del passaggio**.
7. **`Detection`** (`:2600-2604`): sempre una per passaggio, anche se non rilevato, con `pass_index`, `pass_count` (passaggi della direzione), `pass_start = lo`, `pass_end = hi` ed `exposure_s`/`dwell_time_s` se la D-5 è applicata.

*Diagramma D131 — `_detect_direction`: dal calcolo dei passaggi alle estrazioni (§4.35; livello L4, verificato a `a389cadb`; la sequenza di chiamate è D82, quella di `_detect_passes` D133).*

```mermaid
flowchart TD
    S["_detect_direction(finestra, osservatore, bersaglio,<br/>own_range, other_range)"] --> G{"own_range assente o non positiva,<br/>oppure osservatore a terra?"}
    G -->|si| X["esce: nessuna estrazione"]
    G -->|no| F["factor = detection_factor, se iniettato<br/>dwell = _dwell_of (None senza D-5 o senza dato)"]
    F --> P["passes = _own_passes(...)<br/>intervalli nel volume proprio,<br/>uniti se l'uscita non supera il dwell (FP-10)"]
    P --> T{"passes e None?<br/>(manca un tratto)"}
    T -->|si| R["ripiego senza tratti:<br/>distanza e CPA della finestra,<br/>candidato fino a t_end,<br/>permanenza = _exposure_time (solo con dwell)"]
    T -->|no| O["own_passes_of della coppia += passaggi<br/>(serve a R-INT, FP-5 d)"]
    O --> N{"quanti passaggi toccano la finestra?"}
    N -->|"due o piu"| M["_detect_passes: ValueError se pass_rng e None,<br/>una estrazione per passaggio (D133),<br/>candidato fino a hi del passaggio (FP-3 a)"]
    N -->|"nessuno"| Z["permanenza 0"]
    N -->|"uno"| U["permanenza del passaggio;<br/>FP-3 a: candidato fino a hi<br/>se la portata propria e la minore"]
    Z --> E["una estrazione da rng,<br/>Pd con la distanza minima della finestra"]
    U --> E
    R --> E
    E --> D["se rileva: istante, percezione, RWR, candidato;<br/>sempre: Detection"]
```

### FP-10: i passaggi ravvicinati si uniscono

Un'uscita **non più lunga** del periodo di rivisita (`dwell_time_s`) del sensore non interrompe la traccia: il tracciamento è predittivo, e i due intervalli sono **un** passaggio (una estrazione, CPA e permanenza del passaggio unito). **L'unione avviene solo se il
dwell è noto**, cioè con la D-5 accesa e un sensore che lo dichiara (dal 2026-11-18 i 53 modelli con valore di §4.36, e la D-5 è accesa di default): senza dwell `_join_passes` non unisce e un'uscita di pochi secondi crea un passaggio nuovo e un'estrazione in più (limite, capitolo 9). In sessione la
cosa **non è esercitata dalle 1103 esecuzioni preesistenti** (la fotografia di prima della S36): S33 accende D-5 con un dwell di test di 2 s [S] sulla ZSU-57-2, ma le uscite fra i passaggi (100-130 s) sono molto più lunghe e **non si uniscono**. **Dal 2026-11-18 l'unione effettiva è provata da S36-PASSES** (capitolo 8 §8.14; 16 esecuzioni, `NEW` fino al 2026-11-18 e nella fotografia installata dal 2026-11-19): un A-10C con due passaggi da 1 s nel volume della ZSU-57-2 (dwell del **registro**, 3,2 s); con un'uscita di 1 s (≤ dwell) la D-5 accesa dà **una sola** `Detection` la cui permanenza è l'**arco intero, uscita compresa (3,0 s), non la somma dei passaggi (2,0 s)**, perché `_join_passes` (`:1319`) sostituisce i due intervalli con `(inizio del primo, fine dell'ultimo)` e la permanenza è `max(0, min(fine, t_end della finestra) − inizio)` di quel passaggio unito (`:2347` per l'estrazione unica, la stessa formula in `_detect_passes`, `:2577`); con un'uscita di 5 s (> dwell) restano due passaggi da 1,0 s ciascuno, ognuno con la propria `g`. **L'unione toglie anche un'estrazione** (`join_on`: una `Detection`, `join_off`: due); vedi sotto «Ordine delle estrazioni».

### Effetti sugli altri meccanismi

- **R-INT** (§4.26, FP-5 (d)): il lancio è «visto» solo se l'intercettore ha rilevato il lanciatore **nel passaggio che contiene il lancio**.
- **D-5** (§4.36, FP-6 (a)): la permanenza è quella del **proprio** passaggio, mai la somma; nessun passaggio = 0.
- **Candidati e portata d'arma** (§4.17): `t_end` del candidato è la fine del passaggio (FP-3 (a)); `_range_entry` lo usa come limite, quindi l'osservatore con la portata minore non lancia salve **nuove** dopo l'uscita.
- **Ordine delle estrazioni** (§4.11): `rng` invariato in numero e posizione; `pass_rng` cresce solo con direzioni a più passaggi **dopo l'unione FP-10**: con la D-5 accesa e un dwell dichiarato due passaggi separati da un'uscita ≤ dwell diventano uno e la seconda estrazione (quella di `pass_rng`) **non c'è** (S36-PASSES, `join_on` contro `join_off`: una `Detection` contro due; la prima estrazione è la stessa in tutte le varianti: `test_draw_streams_are_shared` e `test_merge_removes_the_second_draw`, capitolo 8 §8.14).
- **Pianificatore di rotta** (decisione FP-9 = (a)): non cambia (`Path.max_detection_probability` resta il peggiore degli attraversamenti, non la probabilità cumulativa che il DES dà con più passaggi; limite, capitolo 9).

### Cosa è stato cambiato dalla regola (storia, dalla fotografia) e cosa è verificato

Con la regola accesa (2026-11-12) la differenza rispetto alla fotografia precedente fu di **44 esecuzioni cambiate su 1009** (965 identiche), **tutte per FP-3 (a)** (153 salve della difesa in meno, mai in aumento; in diverse esecuzioni un aereo perso in meno); nessuna per
passaggi multipli (0 direzioni a più passaggi nella fotografia), nessuna per FP-5 (d), nessuna per FP-6/FP-10 (D-5 allora spenta nella fotografia; dal 2026-11-18 accesa, e la fotografia resta identica ma non mette alla prova la legge, §4.36): dettaglio in `F4_Differenze_Scenari.md`, sezione FP. La pulizia (eliminazione dell'interruttore) ha dato **0 esecuzioni cambiate**
(`UNCHANGED (1103)`). Copertura: i test unitari `TestDetectionPerPass` (24 test, `Test/Test_Engagement_Resolver.py:3987`; conteggio dei metodi `test_` letto nel file) e `TestDwellTimeInTheResolver`, `TestPerPassDetectionStream` (2 test: `pass_rng` sempre passato e `pass_event_id` distinto e indipendente dall'ordine) in `Test/Test_Session_Simulator.py:269` e lo scenario
S33-PASSES (capitolo 8 §8.14). **Limiti** (capitolo 9, da Proposta FP §5.2): senza tratti nessun passaggio; fine del tiro all'uscita dal volume (le salve già lanciate proseguono); R-INT «non visto» fuori dal passaggio; passaggi tangenti o di durata nulla contano; passaggio
diviso da un decollo/atterraggio = due finestre = due estrazioni; unione solo con D-5 e dwell; finestre e pianificatore con la tolleranza numerica; **il numero di estrazioni non è visibile nel confronto con le 1103 esecuzioni installate** (le `Detection` non vi sono registrate): dal 2026-11-18 lo è per le sole unità S36, che hanno la voce `detections` (capitolo 8 §8.7).

## 4.36 Permanenza nel volume (D-5, 2026-11-06; dati estesi dalla DW-9 e interruttore `D5_DWELL_TIME` ACCESO di default dal 2026-11-18)

Documenti: `Analysis/Document/Proposta_Dwell_Time_Rilevamento.md` (decisioni DW-1..DW-9 dell'utente, 2026-11-06: meccanismo e primi dati), `Analysis/Document/Proposta_Dwell_Estensione_DW9.md` (**DW-9 rivista**, decisioni DW9-1..DW9-10, 2026-11-17: i valori per le altre famiglie di sensori), `Analysis/Document/Registro_Dwell_Stimati.md` (le stime e le loro bande). Commit: `8943b292` (blocco A: dato, legge, interruttore, scenario S32), `effb0dcf` (blocco B: il pianificatore usa la stessa legge), `dd93b8c7`, `2699bcef`, `c075aeef` (DW-9, blocchi 1-5: i dati), `ef8f657e` (accensione dell'interruttore).

**Il problema.** Un sensore che scandisce (un radar che ruota) offre al bersaglio **un'occasione di rilevamento a ogni passaggio del fascio**, cioè ogni `dwell_time_s` [s] (periodo di rivisita = 60 / giri al minuto). Se il bersaglio resta nel volume meno di
un periodo, può non essere mai illuminato. La legge precedente (`detection_probability`) dipende solo dalla distanza.

**La legge** (`dwell_factor(exposure_s, dwell_time_s)`, `Engagement_Resolver.py:1282-1304`):

```
g = min(1, permanenza / dwell_time_s)           Pd = g * Pd(d_cpa)
```

`g` è la probabilità che almeno un'occasione (fase dell'antenna uniforme) cada nella permanenza. **Forma: scelta di progetto [S]** con giustificazione geometrica, **nessuna costante**. Si riduce esattamente alla legge precedente per permanenza ≥ periodo o per periodo non
dichiarato (`dwell_time_s` `None` o 0 → `g = 1.0`). È un **fattore** moltiplicato per quello ambientale (`factor × dwell_factor`), quindi `detection_radius` resta la sua inversa esatta. `TypeError` per argomenti non numerici o booleani, `ValueError` per permanenza
negativa o non finita. **La legge non è cambiata con la DW-9**: sono cambiati i dati che la alimentano e il valore di default dell'interruttore.

**Il dato.** `dwell_time_s` è una chiave **opzionale** del dizionario del sensore nel registro (`radar`, `TVD` o `visual`) e, da DW9-2, la accompagna la chiave **documentale** `search_model` (nome del radar o della funzione di ricerca a cui il valore si riferisce; **nessun codice la legge**: la presenza di `search_model` se e solo se c'è `dwell_time_s` è imposta dal test `test_every_dwell_names_its_search_radar`, `Test/Test_Dwell_Data.py`). **Il dwell è il periodo della sola funzione di RICERCA** del sensore (quella che dà `acquisition_range`), anche quando il campo `model` del sensore nomina il radar di inseguimento (Fire Dome, Flap Lid): il motore lo legge solo con la portata di acquisizione, mai per inseguimento o tiro (commento di `Asset/Vehicle_Data.py:3700-3709`).

Dopo la DW-9 sono **53 i modelli con valore** (conteggio sul codice: 28 chiavi `'dwell_time_s'` in `Vehicle_Data.py` — 30 righe contengono la stringa, 2 sono i commenti di testa `:3700` e `:4759` —, 22 in `Ship_Data.py`, 3 in `Aircraft_Data.py`; il test di completezza `test_every_sensor_in_scope_has_a_value_or_a_reason` verifica l'insieme esatto): **43 nuovi** (19 di fonte, 24 stimati [S]) più i **10 EWR** già dichiarati, riallineati. Per famiglia (valori in secondi, `Test/Test_Dwell_Data.py` e `Test/Test_EWR_Data.py:472-478` sono la copia per i test):

| Famiglia | Modelli | Valore [s] | Natura |
|---|---|---|---|
| SAM/AAA con radar (9) | ZSU-23-4 Shilka 7,3; Gepard 1,0; 2K22 Tunguska 1,82; 9A33 Osa 1,82; Roland 1,0; 9K331 Tor 3,0; 2K12 Kub 3,5; 9K37 Buk 9,0; S-300PS 12,0 | 1,0-12,0 | di fonte: Gepard, Osa, Roland, Tor, Kub; **stimati [S]**: Shilka (valore di una variante, attribuzione [S]), Tunguska, Buk (fonte non verificata), S-300PS |
| SAM con TVD (4) e AAA a vista (2) | Strela-1, Chaparral, Strela-10, M6 Linebacker (`TVD`); ZSU-57-2, M163 VADS (`visual`) | **3,2** per tutti | **stima [S]** da Poe 1974 (passata del settore da osservatori a terra, 1,75-6,0 s, centrale), **APPROSSIMAZIONE**: la vista non ha un periodo di rivisita ma una probabilità cumulata a ogni colpo d'occhio (Koopman); da rivedere con una legge cumulativa (`Asset/Vehicle_Data.py:3747-3753`) |
| EWR (13 con valore su 15) | SCR-270 60; Freya 60; P-12 6; P-18 6; P-37 14,1; 1L13 14,1; 55Zh6 10; AN/TPS-43 10; AN/FPS-117 10; AMES Type 7 30; AMES Type 80 15; Wassermann 60; P-14 17,3 | 6-60 | di fonte: tutti salvo **stimati [S]** Freya, Wassermann, AN/FPS-117 (per confronto con un analogo) e AMES Type 80 (interpretazione di «4, fino a 6» come regime base 4) |
| Navi (22 con valore su 23) | 5,0 (famiglia AN/SPS-49 e AN/SPY-1); 7,1 (Fregat-MA, Head Net, Strut Curve, Band Stand, Type 381); 10,0 (Top Pair, Moskva); 2,0 (Type 382, Type 364) | 2,0-10,0 | 12 di fonte, **10 stimati [S]** (v. `Registro_Dwell_Stimati.md`); un solo valore per il dizionario `radar` del record (ricerca aerea): i bersagli navali sono lenti, la permanenza supera sempre il periodo (`Asset/Ship_Data.py:467-470`) |
| AWACS (3) | E-3A 10; E-2D 10; A-50 10 | 10,0 | rotodome a 6 giri/min; l'A-50 è fonte debole [S] (fonte divulgativa unica) |

**Senza valore** (3 record, ciascuno con il motivo nel test `NO_DWELL`): **Chain-Home** (antenna fissa a illuminazione continua), **Mammut** (schiera fissa senza cadenza e senza analogo), **Type 093** (sonar passivo in ascolto continuo). **Gli aerei diversi dagli AWACS sono esclusi per decisione dell'utente**: nessun loro `radar` o `TVD` dichiara il dwell (`test_non_awacs_aircraft_declare_no_dwell`).

**Regole di scelta del valore (DW9-10, che sostituisce DW-2 del contratto precedente; commenti in `Asset/Vehicle_Data.py:3700-3709` e `:4759-4763`).** Valore **fisso per sensore**, solo ricerca: nessuna dipendenza da distanza, modo o carico del radar (v. «Rinvio dichiarato» sotto). Dove la fonte dà un intervallo di giri/min: se cita un **regime normale** (base, default, regolare) si usa quello; altrimenti il **valore centrale**, media geometrica degli estremi del periodo `√(T_min · T_max)` arrotondata a un decimale (stima di progetto [S]: dà lo stesso risultato partendo dai giri/min o dai secondi). Esempi verificati sul codice: P-37 e 1L13, 3-6 giri/min = 20-10 s → 14,1; AMES Type 7, 0,5-8 giri/min = 120-7,5 s → 30,0; P-14, 2-6 giri/min = 30-10 s → 17,3. Il **P-12** resta a 6 s (10 giri/min, fonte principale) con una fonte discordante dichiarata nella banda 6-30 s: non è un valore centrale. **La banda di incertezza** (intervallo di fonte o degli analoghi) sta nel commento del codice (`Banda <min>-<max> s.`) e nel registro `Registro_Dwell_Stimati.md`, che elenca le **24 stime [S]** con valore, banda, etichetta, base e cosa serve per chiuderle; **non** nei dati letti dal motore.

Lettori: `Mobile.detection_dwell_time(mode, range_type)` (`Asset/Mobile.py:1692`: il dwell del sensore con la portata **massima**, a parità il primo di `DETECTION_SENSORS` = `radar`, `TVD`, `visual` (`:84`); esclude il visivo con `D4C_VISUAL_SENSOR` spento (default `True`, `:93`); `None` se non dichiarato), `Mobile.sensor_dwell_time(sensor)` (`:1676`, usato dal pianificatore) e il loro
helper `_sensor_dwell_s` (`:1572`, mai un'eccezione); nel risolutore il lettore di default `registry_dwell_time(observer, target, mode)` (`Engagement_Resolver.py:1307`).

**Chi la attiva.** Solo il chiamante che passa `dwell_time_for` a `resolve_engagement` (il cui default è `None`: le chiamate dirette che non lo passano restano a sola distanza): in sessione lo fa `Session_Simulator.engage` **solo con `D5_DWELL_TIME` acceso** (`Session_Simulator.py:2792-2794`). **Dal 2026-11-18 l'interruttore è `D5_DWELL_TIME = True`** (`Engagement_Resolver.py:596`, commit `ef8f657e`; era `False` a `:591` fino a `a389cadb`): la D-5 è quindi **accesa di default**, nessun codice di produzione la spegne (la spengono i test, con `patch.object`) e la leggono `Session_Simulator`, `Air_Route_Manager` (`:1132`) e i test. **L'interruttore resta come alternativa valida**: spento, la chiamata è quella di prima e `_dwell_of` dà sempre `None` (legge di sola distanza): nessun `dwell_factor`,
nessuna unione dei passaggi (FP-10), `Detection.exposure_s` e `dwell_time_s` restano `None`. Il motivo dell'accensione (decisione dell'utente) è la prova S-5 (sotto): con l'interruttore acceso sul codice committato nessuna delle 1103 esecuzioni fotografate cambia.

**La permanenza** (calcolata prima della `_draw`, **senza estrarre nulla**). Dai tratti, la permanenza del **passaggio** in portata propria a cui l'estrazione appartiene (`_own_passes`, unito se separato da uscite ≤ dwell, FP-10), **mai la somma** (FP-6 = (a)); 0 se nessun passaggio tocca la
finestra. **Non è tagliata all'inizio della finestra** (DW-4): l'intervallo che la contiene conta dal suo inizio vero, così spezzare una finestra (decollo/atterraggio, ritaglio d'episodio) non riduce la Pd per un artefatto. Senza tratti (chiamate dirette), `_exposure_time(window, own_range, other_range)`
(`:2467`) è il **solo ripiego**: tutta la finestra se la portata propria è la maggiore (o l'altra è `None`), altrimenti l'intervallo reciproco `t_mutual_end − t_mutual_start` se esiste, altrimenti 0. `Detection.exposure_s` e `dwell_time_s` registrano i due valori usati. (I `:riga` di questo paragrafo e dei seguenti, salvo diversa indicazione, sono a `a99bb3d4`.)

**RNG.** Il calcolo della permanenza sta prima di `_draw` e non estrae nulla: per una **stessa** `Detection` l'estrazione è la stessa con l'interruttore acceso e spento e **cambia solo la soglia**, come per `detection_factor` (verificato da S36 su ogni unità: `test_same_draws_and_no_extra_detection` di S36-GRAZE e S36-CUT, `draw` e `distance_cpa` uguali fra acceso e spento; la legge non aggiunge rilevamenti: un rilevamento acceso lo è anche spento; e con `g < 1` un rilevamento che avviene comunque non è più precoce, `test_detection_is_never_earlier`). **Eccezione, corretta rispetto alla frase «numero e ordine delle estrazioni invariati in ogni stato dell'interruttore» che il manuale (e il docstring del modulo, `Engagement_Resolver.py:195-196`, che il manuale non modifica) riportava fin qui**: con l'interruttore acceso e un dwell dichiarato l'**unione FP-10** (`_join_passes`) riduce il **numero** di passaggi, quindi di estrazioni di `pass_rng` (S36-PASSES: `join_on` una `Detection`, `join_off` due). Senza dwell, o con l'interruttore spento, `_join_passes` non unisce e il numero di estrazioni è quello di prima.

**Il pianificatore la replica.** `Air_Route_Manager.Path.compute_detection_metrics` (`Logic/Air_Route_Manager.py:1098-1212`, capitolo 7 §7.8) calcola la `detection_probability` di ogni tratto con la **stessa** legge, compresa la permanenza D-5 quando `D5_DWELL_TIME` è acceso e il `dwell_time_s`
della minaccia non è `None` (i tratti contigui dello stesso volume sono un solo attraversamento, come una finestra del DES, anche su più edge); a interruttore spento le metriche sono identiche a prima. Con l'interruttore acceso di default, **le metriche di rilevamento dei percorsi dei pianificatori cambiano per ogni minaccia il cui sensore ha un dwell** (sensore scelto da `build_detection_threat`, `:741`, che legge il dwell a `:799` con `Mobile.sensor_dwell_time`): **non ho misurato quanto sui percorsi reali**, la fotografia non esercita i pianificatori aerei con questa metrica (affermazione non verificata qui). Dal 2026-11-18 5 test unitari (`TestDetectionMetricsWithRegistryDwell`, `Test/Test_Threat_AA_Factory.py:550`) provano la metrica su attraversamenti costruiti a mano con i dwell reali: la D-5 accesa **riduce** `max_detection_probability` (S-300PS a 100 m con 6 s su 12 s: Pd dimezzata; Tor e Buk a bassa quota), ma **la rotta scelta non cambia**, perché la chiave di scelta non legge la Pd (`PathCollection.best_path_key`, test `test_best_path_key_ignores_the_switch`). È una **metrica di pianificazione**, non un vincolo.

**Prove dell'accensione** (`Analysis/Document/Rapporti/Sonde_Dwell_D5/LEGGIMI.md`, script e log versionati; sonde di sola lettura, nessuna fotografia installata). **S-4** (2026-11-18): tre passate in memoria con D-5 accesa e i dwell raccomandati, tutti ai **minimi** e tutti ai **massimi** delle bande: **1103 esecuzioni IDENTICHE** in ciascuna (506,7 / 504,5 / 508,8 s). **S-5**: interruttore acceso sul codice committato, nessun valore iniettato: **1103 IDENTICHE** (502,8 s). Suite `Ran 4925`, `OK (skipped=7)` e confronto con la fotografia 1103 identiche sono **numeri dichiarati dal messaggio del commit `a99bb3d4` e dalla memoria di progetto: non rieseguiti per questo aggiornamento**.

**Limite delle 1103 esecuzioni preesistenti (la fotografia installata fino al 2026-11-18): non mettono alla prova la legge con i dwell reali (scritto il 2026-11-18; dal 2026-11-18, stesso giorno, coperto in parte dalla serie S36, che dal 2026-11-19 è nella fotografia da 1219).** La S-5 ha registrato le 93 chiamate con `g < 1`: **77** hanno `g = 0` ma la Pd era già 0 (bersaglio fuori portata, quindi nessun effetto), **16** sono di S32 con il dwell **di prova** da 600 s dichiarato dallo scenario. Con i dwell reali (1-12 s per i valori dei registri) il bersaglio resta nel volume più di un periodo e `g = 1`. Quindi «1103 identiche» dice che **accendere la legge non altera nessuna esecuzione fotografata**, non che la legge sia stata verificata con permanenze brevi. Questo resta vero per le **1103 esecuzioni preesistenti** (oggi parte delle 1219 installate).

**Il limite coperto da S36.** La serie S36 (capitolo 8 §8.14 «S36»; `Test/Test_Session_Scenarios_S36.py`, 29 test; **116 esecuzioni, `NEW` fino al 2026-11-18 e nella fotografia da 1219 installata dal 2026-11-19**) mette un osservatore reale, con il dwell **del registro**, davanti a bersagli che restano nel volume meno del dwell, con tre leve: **A**, passaggio radente (ZSU-57-2 e A-10C a 155,56 m/s, permanenze 1,6-6,4 s), **B**, taglio della finestra a fine sessione (la permanenza è il tempo rimasto), **C**, osservatore mobile (E-3A contro MiG-29S, permanenza 5,0 s); più sei famiglie di sensori (Strela-10, Tor, Buk, S-300PS, P-37, FFG-46) e gli estremi della banda di incertezza (valori di prova, via `declare_dwell`). Sul codice, verificato dai test: `exposure_s` = tempo della corda (`places=6`), `Pd` = `min(1, permanenza/dwell) × Pd` della legge di prima, **stessa estrazione** e stessa distanza al massimo avvicinamento con la legge accesa e spenta, nessun rilevamento aggiunto, con `g ≥ 1` esito e istante **identici** a quelli di prima, e dwell più corto ⇒ Pd più alta. La fotografia non registrava le `Detection`: S36 aggiunge la voce `detections` **solo per le sue cinque unità** (capitolo 8 §8.7), scelta dell'utente (R2).

**Con i dwell reali nessuna salva cambia mai.** Il tiratore lancia solo se `t_ready = istante del rilevamento + reazione ≤ fine del candidato` (`:2379` e `:2381`; `:2597` e `:2600` per un'estrazione per passaggio) e il candidato finisce con il passaggio (FP-3 (a)); con `g < 1` il passaggio dura meno del dwell, quindi servirebbe **reazione < dwell**, e nei registri la reazione di ogni tiratore lo supera: ZSU-57-2 5,1 s contro 3,2 s; Strela-10 5,6 contro 3,2; Tor 6,5 contro 3,0 (`Context/Reaction_Profile.py:170`); Buk 27,1 contro 9,0; S-300PS 28,0 contro 12,0 (`:178`); navi 31,0 (profilo di ripiego) contro 5,0 (valori letti con `profile_for_asset` per questo aggiornamento). **Unica eccezione, la ZSU-23-4 Shilka (reazione 5,1 s, dwell 7,3 s)**, ma il passaggio radente avviene a ~20 km, oltre la portata del suo cannone: la variante con salva (Shilka in sessione corta) è stata scartata come artificiale. Conseguenza: **la legge si prova sulle `Detection`, non su salve o danni**, e un cambio della D-5 che non tocca il tiro resta invisibile in tutte le esecuzioni senza la voce `detections` (le 1103 installate).

**Proprietà dell'unione FP-10 (S36-PASSES).** Per due passaggi brevi separati da un'uscita ≤ dwell (`join`) la D-5 accesa dà **una** `Detection` con permanenza = **arco intero, uscita compresa** (1 + 1 + 1 = 3,0 s), **non la somma dei passaggi** (2,0 s); con un'uscita > dwell (`split`) restano due `Detection` da 1,0 s con la propria `g`. Vedi §4.35 «FP-10» per i `:riga` e per l'estrazione in meno.

**Limiti residui provati o dichiarati da S36** (dettaglio in capitolo 9 §9.1 «Permanenza nel volume (D-5)»): (1) **`range_type`** — `registry_dwell_time` non lo passa (`:1350` a `fd2af921`; `:1307` a `a99bb3d4`): su un record con due sensori a portata aria (F-16C Block 52d, dwell di prova) il test `test_registry_reader_ignores_the_tracking_winner` fissa che il dwell è sempre quello del vincitore di acquisizione; (2) **taglio di sessione** (leva B): la Pd dipende dalla durata scelta per la sessione e un passaggio a cavallo di due sessioni concatenate ha due estrazioni indipendenti con la permanenza tagliata (**verificato con sonde temporanee il 2026-11-19**, non rieseguibili dalla suite; per gli aerei fuori contratto; dettaglio in capitolo 9 §9.1 «Taglio di sessione e sessioni concatenate»); (3) **il pianificatore** con la D-5 accesa riduce `max_detection_probability` ma **non cambia la rotta scelta** (la chiave di scelta non legge la Pd): 5 test unitari fuori dalla fotografia; una regola nuova sarebbe una Proposta separata. Gli estremi della banda sono **valori di prova**, non dati; la tolleranza `places=6` sulla permanenza copre l'errore d'arrotondamento della corda.

**Rinvio dichiarato: dwell dipendente da distanza, modo e carico del radar.** Alternative esaminate (`Proposta_Dwell_Estensione_DW9.md` §3.4) e scartata per ora: un dwell funzione della distanza (F2) o del modo/carico del radar (F3). La linea decisa dall'utente (F1) è il valore fisso, per quattro motivi: (a) la distanza è già in `Pd(d)`: un dwell crescente con la distanza la conterebbe due volte; (b) **il motore non ha uno stato di modo del radar** (RWS/TWS non modellati; il parametro `mode` di `detection_dwell_time` è il dominio del bersaglio aria/terra/mare, non il modo del radar); (c) per i radar meccanici l'intervallo di fonte è geometrico (settore contro giro completo), non di distanza; (d) sensibilità misurata dalle sonde S-1/S-2 (dwell uniforme di 2/6/10/30/60/120 s = 0/0/3/17/45/464 rilevamenti persi su 29 483; a 10 s, 2 esecuzioni cambiate su 1009): nell'intervallo dei sensori reali la scelta del valore dentro la banda pesa poco, e la S-4 lo conferma sui valori nuovi (tre passate, 1103 identiche). Il rinvio va fatto **insieme all'orizzonte radar nel DES e a una legge cumulativa** (Koopman/esponenziale). Riferimento qualitativo: `Analysis/Document/Dinamica dei Tempi di Aggiornamento Radar - Google Gemini.md` (priorità dei bersagli, modo, settore, integrazione di più impulsi, clutter), **che non contiene numeri utilizzabili**.

**Altri limiti** (Proposta §5.2, capitolo 9): la D-5 **non accorcia le rotte contro gli EWR** (con periodi di 6-60 s la corda a Pd ridotta è di pochi km: l'effetto «volo basso non visto» richiederebbe un orizzonte radar nel DES, assente: blocco C rimandato, DW-7); **solo riduzione** (nessun
cumulo di scansioni su permanenze lunghe); **un solo sensore per asset** (quello della portata massima); permanenza sui tratti, non sullo stato; **nessun dwell sul tracciamento dei colpi** (R-INT, `_round_track_time`); **portata e dwell vengono dallo stesso sensore solo con `range_type = 'acquisition_range'` e solo se il sensore vincente ha il dwell**: `registry_dwell_time` chiama `reader(mode)` senza `range_type` (quindi con il default `acquisition_range`, `Asset/Mobile.py:98`), mentre `run_session(range_type=...)` può passare allo scheduler un altro tipo di portata (parametro di `run_session`, `Session_Simulator.py:2194`, passato a `schedule_contacts` a `:2413`; con `engagement_range` le finestre sono «a tiro» (`Engagement_Resolver.py:4336`) ma il dwell resta quello della ricerca: **non verificato su una sessione**; dal 2026-11-18 il solo comportamento del lettore è fissato da un test unitario su un record a due sensori, v. sopra); **vista e TVD sono un'approssimazione** (3,2 s stimati, v. tabella); **il pianificatore e il DES possono scegliere sensori diversi** (il `dwell_time_s` della `DetectionThreat` è quello del sensore col raggio effettivo maggiore, `Air_Route_Manager.py:750-751`).

**Verifica**: la serie **S36** (capitolo 8 §8.14 «S36»: S36-GRAZE 16, S36-CUT 8, S36-PASSES 16, S36-FAMILIES 28, S36-BAND 48 = 116 esecuzioni, nella fotografia da 1219 installata dal 2026-11-19 e **sostituita il 2026-11-20** da una nuova da 1219 con la Pd al bordo a 0,2: le 116 esecuzioni S36 sono **tutte cambiate** rispetto alla precedente, capitolo 8 §8.7; `Test/Test_Session_Scenarios_S36.py`, **30 test dal 2026-11-20**: i 29 di prima più `TestPdEdgeOnGraze`, fuori dalla fotografia, capitolo 8 §8.14 «S36»), i 2 test `TestDwellOfTwoSensorRecord` in `Test/Test_Dwell_Data.py:255` (sensore vincente e limite `range_type`) e i 5 test `TestDetectionMetricsWithRegistryDwell` in `Test/Test_Threat_AA_Factory.py:550` (metriche del pianificatore con i dwell reali); scenario **S32-DWELL** (capitolo 8 §8.14: `off`, `long`, `short`, `ewr_off`, `ewr_on`, 5 varianti × 4 semi = 20 esecuzioni nella fotografia), `TestDwellFactor` (6 test; `test_switch_is_on_by_default` dal 2026-11-18) e `TestDwellTimeInTheResolver` (12 test) in `Test/Test_Engagement_Resolver.py` (`:3950`, `:4458`), `Test/Test_Mobile.py` (`TestDetectionDwellTime`, lettori), **`Test/Test_Dwell_Data.py` (nuovo, 10 test: valori per famiglia, completezza del perimetro, `search_model`, esclusione degli aerei non AWACS; **12 dalla S36**, con `TestDwellOfTwoSensorRecord`)**, `Test/Test_EWR_Data.py:481-495` (valori dei 13 EWR), `TestDwellTimeSwitch` (2 test: lettore passato solo con l'interruttore acceso; il test `test_switch_on_passes_the_registry_reader` non applica più nessuna patch perché l'acceso è il default) in `Test/Test_Session_Simulator.py:235`, `TestDetectionMetricsWithDwell` in `Test/Test_Air_Route_Manager.py:2010`.

## 4.37 Quota nel volume d'ingaggio (VA, 2026-11-10; interruttore `VA_ENGAGEMENT_ALTITUDE_BAND` acceso di default dal 2026-12-03)

Documento: `Analysis/Document/Proposta_Allineamento_Volumi_DES_Pianificatore.md` (decisioni VA-1..VA-8, VA-2.1 e VA-8r dell'utente, 2026-11-07). Commit `585dbc65` (blocco 1: primitive dello scheduler, risolutore, fire control), `5d87f03d` (blocco 2: scenario S34-BAND). Accensione: `Analysis/Document/Proposta_VA_Accensione.md`, commit `5140d5e8` (merge `08c87ff1`, 2026-12-03). *Righe di questa sezione verificate a `5140d5e8`.*

**Il problema.** Nel pianificatore di rotta le minacce contraeree sono **cilindri** con quota minima e massima (i dati dei sistemi contraerei distinguono l'altezza massima dalla distanza massima); nel DES il volume d'ingaggio dell'arma era una **sfera** (`max_range`, distanza 3D) e il filtro
di quota della fire control era **statico** (sulla posizione di partenza degli asset). Un'arma con fascia 25-5000 m e portata 10 km non poteva essere modellata né nel tempo né nella quota.

**La regola, a interruttore acceso.** Il volume d'ingaggio è **sfera ∩ fascia**, valutato **nel tempo** sui tratti delle rotte:

1. **Quote all'istante della decisione (VA-2 (d))**: la fire control che dichiara la keyword `altitudes` (§4.4) riceve le quote di tiratore e bersaglio **all'istante `t_fire`**, interpolate dai tratti (`_altitudes_at`, `:3479-3508`), invece della posizione di partenza.
2. **Sfera ∩ fascia nel controllo di portata (VA-1, VA-3 (b))**: `_range_entry(..., band)` usa `engagement_intervals(legs_shooter, legs_target, max_range, band)` (`:1935-1965`): `range_intervals` (sfera) intersecata con `altitude_intervals` per la fascia **relativa al tiratore**
   (`min_altitude`/`max_altitude`) e, se dichiarato, per il tetto **assoluto** `max_target_z` (`relative=False`), con `intersect_intervals` (`Logic/Contact_Scheduler.py:955` e `:1013`, nuove con la VA: sui sottointervalli a velocità costante di `range_intervals` la quota è lineare nel tempo,
   quindi ogni sottointervallo dà al più un intervallo). La `band` è `(min_altitude, max_altitude, max_target_z)` della `ShotSpec` (`_band_of`, `:3469-3477`: `None` a VA spenta, ramo a `:3471`, o con i tre campi `None`).
3. **Rinvio della decisione (VA-2.1 (i))**: un bersaglio **aereo** fuori fascia all'istante della decisione **non esaurisce** il candidato se un'arma adatta entrerà in sfera ∩ fascia più tardi nella finestra d'ingaggio: `_altitude_deferral` (`:3510-3561`) interroga la fire control con
   `altitudes=(None, None)` (quote ignote: nessun filtro di quota), cerca fra le opzioni con scorta e `max_range` il primo ingresso in sfera ∩ fascia e, se è dopo `t_fire`, imposta `candidate.not_before` a quell'istante (la decisione si ripete lì); se l'ingresso è già a `t_fire` (bordo della
   fascia: stessa disuguaglianza, arrotondamento diverso) restituisce direttamente quella opzione; altrimenti il candidato è esaurito come prima.

La disuguaglianza è **una sola** (quella di `Fire_Control.in_altitude_envelope`, `Logic/Fire_Control.py:650-678`), valutata in **due istanti**: la fire control la applica all'istante della decisione (sceglie l'arma), il risolutore la stessa sui tratti dall'istante della decisione in poi
(sceglie l'istante di lancio), con gli **stessi dati di registro**, copiati nella `ShotSpec`. L'interruttore è letto **una volta per run** (`self.altitude_band`, `:2098`), così un test lo sostituisce nel modulo. **Dove agisce in `_schedule_next`**: sulla chiamata della fire control (`:2937`),
sul rinvio (`:2939-2945`) e sul controllo di portata (`:2961-2962`); e in `_in_range_at` (`:3309-3314` e `:3324`, regola L2: un rinvio **non** è «a portata adesso» e non muta il candidato).

**Stato dell'interruttore.** Dal 2026-12-03 il default è **`True`** (`Logic/Engagement_Resolver.py:638`): la regola sopra vale in ogni sessione, anche in campagna, dove la fire control è quella dei registri (`Session_Simulator` la avvolge con `restrict_by_policy`, `Logic/Session_Simulator.py:2300-2304`). L'accensione non ha cambiato **nessuna** delle 1203 esecuzioni della fotografia (`402da00b`): fuori da S34 gli aerei volano alla quota di partenza, quindi la quota dell'istante coincide con quella di partenza e nessuna scelta d'arma, nessun ingresso nel volume e nessun rinvio cambia; le varianti di S34-BAND fissano lo stato da sé (`Proposta_VA_Accensione.md` §1.3 e §5, sonda in `Rapporti/VA_Esecuzioni_Cambiate.md`). Il primo effetto osservabile è quindi atteso nelle sessioni con rotte a quota variabile (decolli, salite, discese d'attacco), anche sulla gittata delle bombe, che usa la quota di sgancio dell'istante (Proposta §6, R-1 e R-2). Le `ShotSpec` di test non sono toccate (v. «Limiti» sotto): allinearle **non era un prerequisito** dell'accensione (Proposta §1.5, Q-VA-2 (a)). L'interruttore **resta nel codice**; la sua eliminazione è da pianificare (Proposta §7). Test a guardia del default: `test_switch_is_on_by_default` (`Test/Test_Engagement_Resolver.py:2343`).

**A interruttore spento** (stato di default fino al 2026-12-03; oggi solo se un test o una sonda lo spegne): `_band_of` e `_altitudes_at` dànno sempre `None`, la fire control riceve la chiamata di sempre, la chiave della cache di `_range_entry` resta quella di prima e il filtro di quota della fire control resta statico sulla posizione di partenza. **Nessuna estrazione nuova né spostata in nessuno dei due stati.**
**Ripiego senza tratti** (chiamate dirette a `resolve_engagement` senza `legs`): nessuna quota all'istante (`_altitudes_at` → `None`), la fascia è ignorata, come la portata.

**Allineamento col pianificatore (VA-4 (a))**: per involucro: sfera ∩ fascia ⊆ cilindro del pianificatore, quindi «sicuro» per il pianificatore è sicuro anche per il DES; il pianificatore non cambia (è conservativo negli angoli del cilindro: vede pericolo dove il DES non spara).

*Diagramma D132 — dove agisce la fascia di quota in `_schedule_next`: decisione, rinvio e controllo di portata (§4.37; livello L4, verificato a `a389cadb`).*

```mermaid
flowchart TD
    A["_schedule_next: t_fire scelto per il candidato"] --> B["_fire_control(tiratore, bersaglio, t_fire)<br/>con altitudes all'istante t_fire,<br/>se VA acceso e la fire control le dichiara"]
    B --> C{"_first_with_stock:<br/>un'opzione con scorta?"}
    C -->|si| H["spec e colpi"]
    C -->|no| D["_altitude_deferral(tiratore, candidato, t_fire)"]
    D --> E{"VA acceso, tratti e keyword altitudes,<br/>bersaglio aereo non a terra?"}
    E -->|no| X["nessun rinvio:<br/>candidato esaurito come prima"]
    E -->|si| F["fire control con altitudes = None, None<br/>(nessun filtro di quota):<br/>opzioni con scorta e max_range"]
    F --> G{"qualche opzione entra in sfera e fascia<br/>nella finestra (_range_entry con band)?"}
    G -->|no| X
    G -->|"si, dopo t_fire"| R["not_before = primo ingresso:<br/>decisione rinviata"]
    G -->|"si, gia a t_fire"| I["si usa quell'opzione<br/>(bordo della fascia)"]
    I --> H
    H --> M{"spec.max_range dichiarato?"}
    M -->|no| L["lancio a t_fire"]
    M -->|si| N["_range_entry(.., band = _band_of(spec)):<br/>sfera e fascia nel tempo"]
    N -->|"mai"| X2["candidato esaurito"]
    N -->|"ingresso dopo t_fire"| R2["not_before = ingresso:<br/>candidato rimandato"]
    N -->|"entro t_fire"| L
```

**Limiti** (Proposta §5.2, capitolo 9): **prima arma con scorta, senza ripiego per la portata** (fuori dal rinvio di quota, se l'arma preferita non entra mai nella propria sfera il candidato si esaurisce anche se un'altra potrebbe ingaggiare: è il limite del §4.17); sfera ∩ fascia è una
**prima approssimazione** (gli inviluppi reali hanno portata ridotta a bassa quota e vicino al tetto e una zona morta interna: nessun dato nel registro); **portata minima e cono di silenzio** non modellati; quota relativa al tiratore (armi di superficie) o assoluta (armi d'aereo), **senza terreno**
(`altitude_reference='AGL'` dei punti di missione non è letto); il **rilevamento** resta sferico nel DES e cilindrico nel pianificatore; le `ShotSpec` di test (`Scenario_Fixtures.SHOTS`) non hanno portata né fascia e non dichiarano `altitudes`, quindi la regola non le tocca; una `ShotSpec`
con fascia o tetto ma **senza** `max_range` non riceve nessun controllo nel tempo (il rinvio salta le opzioni senza `max_range`: la regola «una disuguaglianza, due istanti» vale lì solo all'istante della fire control). **Verifica**: scenario **S34-BAND** (capitolo 8 §8.14), `TestEngagementAltitude`
(15 test dal 2026-12-03, con `test_switch_is_on_by_default`; 14 prima) in `Test/Test_Engagement_Resolver.py:2309`, `TestAltitudeIntervals` (5) e `TestIntersectIntervals` (2) in `Test/Test_Contact_Scheduler.py`, `TestFireControlAltitude` e `TestAltitudeBand` in `Test/Test_Fire_Control.py` (conteggi dei metodi `test_` letti nei file). **Limite noto della copertura di S34** (dopo l'accensione, da affrontare in una Proposta separata): S34-BAND esercita solo il **limite superiore** della fascia di un'arma terrestre (il 9M33 dell'Osa: l'A-10C sale o scende fra 3000 e 6000 m, `Test/Test_Session_Scenarios_S34.py:22-27`), **non** il limite inferiore di quota (per esempio sotto i 25 m minimi del 9M33, `Asset/Ground_Weapon_Data.py:2612`), **non** le fasce delle armi navali e **non** il tetto assoluto `max_target_z` delle armi d'aereo.
